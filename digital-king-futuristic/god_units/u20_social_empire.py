from __future__ import annotations

import asyncio
from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger, load_config


class SocialEmpire:

    """U20: Social Empire (Facebook + Instagram + Twitter/X).

    This is a *runtime-safe* scaffold:
    - If platform SDKs are not installed, it will not crash.
    - It routes commands from MessageBus channel `social_command`.

    Expected command format (via intent_router -> social_command):
    {
      "action": "post" | "insight" | "reply_comments",
      "params": {
        "platform": "facebook" | "instagram" | "twitter",
        "topic": "...",
        "image": "path.jpg",
        "media_id": "..."
      }
    }
    """

    def __init__(self) -> None:
        self.config = load_config()
        self.bus = MessageBus()
        self.brain = HybridBrain()

        # Platform clients are optional.
        self.fb = None
        self.insta = None
        self.twitter_client = None

        self._setup_platforms()

    def _setup_platforms(self) -> None:
        # Facebook
        fb_token = self.config.get("fb_page_token")
        if fb_token:
            try:
                from facebook import GraphAPI  # type: ignore

                self.fb = GraphAPI(access_token=fb_token)
            except Exception as exc:  # pragma: no cover
                logger.warning("U20: Facebook SDK unavailable: %s", exc)

        # Instagram
        try:
            from instagrapi import Client  # type: ignore

            self.insta = Client()
            session_file = self.config.get("insta_session_file", "instagram_session.json")
            if session_file:
                try:
                    import os

                    if os.path.exists(session_file):
                        self.insta.load_settings(session_file)
                    else:
                        username = self.config.get("insta_username")
                        password = self.config.get("insta_password")
                        if username and password:
                            self.insta.login(username, password)
                            self.insta.dump_settings(session_file)
                except Exception as exc:  # pragma: no cover
                    logger.warning("U20: Instagram session init failed: %s", exc)
        except Exception as exc:
            logger.warning("U20: instagrapi unavailable: %s", exc)
            self.insta = None

        # Twitter/X
        # NOTE: keys may be missing; scaffold stays inactive if so.
        try:
            import tweepy  # type: ignore

            if self.config.get("twitter_api_key"):
                self.twitter_client = tweepy.Client(
                    bearer_token=self.config.get("twitter_bearer_token"),
                    consumer_key=self.config.get("twitter_api_key"),
                    consumer_secret=self.config.get("twitter_api_secret"),
                    access_token=self.config.get("twitter_access_token"),
                    access_token_secret=self.config.get("twitter_access_secret"),
                )
        except Exception as exc:  # pragma: no cover
            logger.warning("U20: tweepy unavailable or twitter not configured: %s", exc)

    # ----- Content generation -----
    async def generate_social_content(self, topic: str, platform: str) -> str:
        prompt = (
            f"Create a catchy {platform} post about: {topic}. "
            "Include emojis and hashtags. Return only the text."
        )
        content = await self.brain.think(prompt)
        return content.strip()

    # ----- Facebook -----
    async def fb_post(self, message: str, link: str | None = None) -> str:
        if not self.fb:
            return "Facebook not configured."
        try:
            # NOTE: graph API call signatures vary; keep scaffold minimal.
            if link:
                self.fb.put_object(parent_object="me", connection_name="feed", message=message, link=link)
            else:
                self.fb.put_object(parent_object="me", connection_name="feed", message=message)
            return "Facebook post published."
        except Exception as exc:
            return f"Facebook post failed: {exc}"

    async def fb_get_page_insights(self) -> str:
        if not self.fb:
            return "Facebook not configured."
        try:
            insights = self.fb.get_object(
                id="me",
                fields="fan_count,new_like_count,talking_about_count",
            )
            return (
                "Page fans: "
                f"{insights.get('fan_count', 'N/A')}, "
                f"new likes: {insights.get('new_like_count', 'N/A')}"
            )
        except Exception as exc:
            return str(exc)

    # ----- Instagram -----
    async def insta_post_photo(self, image_path: str, caption: str) -> str:
        if not self.insta:
            return "Instagram not configured."
        try:
            self.insta.photo_upload(image_path, caption)
            return "Instagram photo posted."
        except Exception as exc:
            return f"Insta upload error: {exc}"

    async def insta_post_reel(self, video_path: str, caption: str) -> str:
        if not self.insta:
            return "Instagram not configured."
        try:
            self.insta.clip_upload(video_path, caption)
            return "Instagram reel posted."
        except Exception as exc:
            return f"Insta reel error: {exc}"

    async def insta_reply_to_comments(self, media_id: str, reply_text: str = "Thanks!") -> str:
        if not self.insta:
            return "Instagram not configured."
        try:
            comments = self.insta.media_comments(media_id)
            # Avoid self replies
            for comment in comments:
                if getattr(comment.user, "pk", None) != getattr(self.insta, "user_id", None):
                    self.insta.comment_reply(media_id, comment.pk, reply_text)
            return f"Replied to comments on media {media_id}"
        except Exception as exc:
            return str(exc)

    # ----- Twitter -----
    async def tweet(self, text: str) -> str:
        if not self.twitter_client:
            return "Twitter not configured."
        try:
            self.twitter_client.create_tweet(text=text)
            return "Tweet posted."
        except Exception as exc:
            return f"Tweet failed: {exc}"

    # ----- Command Handler -----
    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()
        platform = (params.get("platform") or "facebook").strip().lower()

        if action == "post":
            topic = str(params.get("topic", "technology"))
            if platform == "facebook":
                content = await self.generate_social_content(topic, "Facebook")
                return await self.fb_post(content, link=params.get("link"))
            if platform == "twitter" or platform == "x":
                content = await self.generate_social_content(topic, "Twitter")
                return await self.tweet(content)
            if platform == "instagram":
                image = str(params.get("image", "test.jpg"))
                caption = await self.generate_social_content(topic, "Instagram")
                return await self.insta_post_photo(image, caption)
            return f"Platform {platform} not supported."

        if action == "insight":
            if platform == "facebook":
                return await self.fb_get_page_insights()
            return "Insights only available for Facebook."

        if action == "reply_comments":
            media_id = str(params.get("media_id", ""))
            if platform == "instagram" and media_id:
                return await self.insta_reply_to_comments(media_id, reply_text=str(params.get("reply_text", "Thanks!")))
            return "Reply comments requires instagram media_id."

        return "Unknown social command."


UNIT_CLASS = SocialEmpire


class _U20UnitAdapter:
    name = "u20_social_empire"
    domain = "content"
    enabled = True

    def __init__(self, _config: Dict[str, Any] | None = None) -> None:
        self._engine = SocialEmpire()

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        # Orchestrator-cycle safe: do not perform network calls here.
        return {
            "unit": self.name,
            "domain": self.domain,
            "status": "ready",
            "safe_mode": bool(context.get("safe_mode", True)),
            "timestamp": context.get("timestamp_iso"),
            "details": {"note": "U20 runtime unit adapter; use social_command via MessageBus."},
        }


async def run_forever() -> None:

    empire = SocialEmpire()

    async def command_handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        params = data.get("params") or {}
        if not action:
            return
        try:
            result = await empire.handle_command(str(action), dict(params))
        except Exception as exc:
            logger.exception("U20: command failed: %s", exc)
            result = f"U20: Error: {exc}"
        await empire.bus.publish("speak", {"text": result})
        logger.info("U20: %s done.", action)

    await empire.bus.subscribe("social_command", command_handler)
    # Memory bus subscribe never returns; keep scaffold consistent.
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

