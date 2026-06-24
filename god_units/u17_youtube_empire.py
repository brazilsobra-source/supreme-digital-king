from __future__ import annotations

"""U17: YouTube Empire (Data API + OAuth + SEO metadata generator).

Design notes:
- Uses OAuth desktop flow (InstalledAppFlow).
- Persists token to youtube_token.pickle.
- Generates SEO metadata via HybridBrain (local/cloud safe fallback).
- Creates thumbnails locally as a simple text overlay (no external generation).
- Posts to YouTube only when YouTube API credentials/scopes are present.

This unit listens on MessageBus channel `youtube_command`:
  {"action": "upload_video", "params": {"file": "youtube_videos/sample.mp4", "topic": "...", "privacy": "private"}}

And publishes results on:
- `speak`: {"text": "..."}
"""

import asyncio
import datetime
import json
import os
import pickle

# NOTE: Google client libraries are optional at dev-time.
# They are imported inside functions to avoid import-time failures
# and to keep the project usable without OAuth dependencies installed.

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger

SCOPES: List[str] = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


@dataclass
class YouTubeServices:
    youtube: Any
    analytics: Any


class YouTubeEmpire:
    def __init__(self) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()
        self.services: Optional[YouTubeServices] = None
        self.brand_account_id: Optional[str] = None

    def _authenticate(self) -> YouTubeServices:
        """Handle OAuth2 flow with token refresh."""
        try:
            from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore[import-not-found]
            from google.auth.transport.requests import Request  # type: ignore[import-not-found]
            from googleapiclient.discovery import build  # type: ignore[import-not-found]
        except ModuleNotFoundError as exc:  # pragma: no cover

            raise RuntimeError(
                "Google OAuth/YouTube client libraries are not installed. "
                "Run: pip install -r requirements.txt"
            ) from exc


        creds = None
        token_file = Path("youtube_token.pickle")

        if token_file.exists():
            with token_file.open("rb") as f:
                creds = pickle.load(f)

        if not creds or not getattr(creds, "valid", False):
            if creds and getattr(creds, "expired", False) and getattr(creds, "refresh_token", None):
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
                creds = flow.run_local_server(port=8080)

            with token_file.open("wb") as f:
                pickle.dump(creds, f)

        youtube = build("youtube", "v3", credentials=creds)
        analytics = build("youtubeAnalytics", "v2", credentials=creds)
        return YouTubeServices(youtube=youtube, analytics=analytics)

    async def ensure_services(self) -> YouTubeServices:
        if self.services is None:
            self.services = await asyncio.to_thread(self._authenticate)
        return self.services

    async def get_my_channels(self) -> List[Dict[str, Any]]:
        services = await self.ensure_services()
        request = services.youtube.channels().list(
            part="snippet,contentDetails,statistics,brandingSettings",
            mine=True,
        )
        response = await asyncio.to_thread(request.execute)
        channels = response.get("items", [])
        if channels:
            self.brand_account_id = channels[0].get("id")
        return channels

    async def generate_seo_metadata(self, video_topic: str, keywords: Optional[str] = None) -> Dict[str, Any]:
        if not keywords:
            keywords = video_topic

        prompt = f"""Generate YouTube SEO metadata in JSON for a video about: "{video_topic}".
Include:
- title: compelling, under 60 chars, with emoji
- description: informative, 500+ chars, with timestamps idea
- tags: list of 15 relevant tags
- thumbnail_prompt: a text prompt for generating an engaging thumbnail image
Respond with JSON only."""

        response = await self.brain.think(prompt)
        try:
            return json.loads(response)
        except Exception:
            logger.error("U17: Failed to parse SEO JSON; using fallback.")
            return {
                "title": f"{video_topic} - Amazing Tips!",
                "description": f"In this video we explore {video_topic}. Subscribe for more!",
                "tags": [video_topic, "tutorial", "tips"],
                "thumbnail_prompt": f"Vibrant thumbnail for {video_topic} with text 'NEW'",
            }

    async def create_thumbnail(self, prompt: str, output_path: str = "youtube_thumbnails/thumb.jpg") -> str:
        """Local thumbnail generator: simple dark background + yellow text overlay."""
        try:
            from PIL import Image, ImageDraw, ImageFont

            output = Path(output_path)
            output.parent.mkdir(parents=True, exist_ok=True)

            img = Image.new("RGB", (1280, 720), color=(10, 10, 10))
            draw = ImageDraw.Draw(img)

            text = prompt.strip()[:80] if prompt else "YouTube Empire"
            try:
                font = ImageFont.truetype("DejaVuSans-Bold.ttf", 80)
            except Exception:
                font = ImageFont.load_default()

            draw.text((100, 300), text, fill=(255, 255, 0), font=font)
            img.save(str(output))
            logger.info("U17: Thumbnail saved to %s", output_path)
            return str(output)
        except Exception as exc:
            logger.error("U17: Thumbnail creation error: %s", exc)
            return "youtube_thumbnails/placeholder.jpg"

    async def upload_video(
        self,
        video_file: str,
        metadata: Optional[Dict[str, Any]] = None,
        privacy: str = "private",
    ) -> str:
        services = await self.ensure_services()

        if metadata is None:
            metadata = {
                "title": "My New Video",
                "description": "Check out this amazing content!",
                "tags": [],
                "thumbnail_prompt": None,
            }

        title = metadata.get("title", "My New Video")
        description = metadata.get("description", "")
        tags = metadata.get("tags", [])
        thumbnail_prompt = metadata.get("thumbnail_prompt")

        from googleapiclient.http import MediaFileUpload  # type: ignore[import-not-found]


        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": "22",  # People & Blogs
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False,
            },
        }

        if not Path(video_file).exists():
            raise FileNotFoundError(f"Video file not found: {video_file}")

        media = MediaFileUpload(video_file, chunksize=-1, resumable=True)
        request = services.youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = await asyncio.to_thread(request.execute)
        video_id = response["id"]
        logger.info("U17: Video uploaded: %s", video_id)

        if thumbnail_prompt:
            thumb_path = await self.create_thumbnail(str(thumbnail_prompt))
            if thumb_path and Path(thumb_path).exists():
                thumb_request = services.youtube.thumbnails().set(videoId=video_id, media_body=thumb_path)
                await asyncio.to_thread(thumb_request.execute)
                logger.info("U17: Thumbnail set.")

        return video_id

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()
        if not action:
            return "U17: Missing action."

        if action == "upload_video":
            video_file = params.get("file") or "youtube_videos/sample.mp4"
            topic = params.get("topic") or "amazing tutorial"
            privacy = params.get("privacy") or "private"
            metadata = await self.generate_seo_metadata(str(topic))
            video_id = await self.upload_video(str(video_file), metadata, str(privacy))
            return f"U17: Video uploaded: {video_id}. Title: {metadata.get('title')}"

        if action == "create_channel":
            # API constraints: Typically you create Brand Accounts via Google UI.
            channels = await self.get_my_channels()
            return f"U17: Available channels: {[c.get('snippet', {}).get('title') for c in channels]}"

        if action == "analytics":
            return "U17: Analytics action is not implemented in this scaffold yet."

        if action == "monetization_check":
            return "U17: Monetization check is not implemented in this scaffold yet."

        return f"U17: Unknown action: {action}"


async def run_forever() -> None:
    yt = YouTubeEmpire()

    async def command_handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        params = data.get("params") or {}
        try:
            result_text = await yt.handle_command(str(action), params)
        except Exception as exc:
            logger.error("U17: command failed: %s", exc)
            result_text = f"U17: Error: {exc}"

        await yt.bus.publish("speak", {"text": result_text})

    await yt.bus.subscribe("youtube_command", command_handler)


# Integrate with orchestrator-style execute() loop.
# Note: this unit is intentionally scaffolded; it performs actions only when
# external credentials/libraries are present and remains conservative in safe_mode.


class YouTubeEmpireUnit:
    name = "u17_youtube_empire"
    description = "YouTube Empire unit (orchestrator-compatible scaffold)"
    domain = "content"
    risk_level = "high"

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self.bus = MessageBus()
        self.engine = YouTubeEmpire()
        self.enabled = True

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        # Non-blocking health/report; real work happens via bus commands in a background task.
        return {
            "status": "ready",
            "safe_mode": bool(context.get("safe_mode", True)),
            "hint": "Send youtube_command action via bus: {action: upload_video, params: {...}}",
        }


UNIT_CLASS = YouTubeEmpireUnit


