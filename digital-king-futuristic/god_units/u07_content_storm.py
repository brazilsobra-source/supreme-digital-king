from __future__ import annotations

import asyncio
from typing import Any, Dict

from core.utils import as_dict, coerce_bool, load_config, logger
from god_units import BaseUnit, run_guarded_loop


class ContentStorm(BaseUnit):
    name = "u07_content_storm"
    description = "Creative generator for content workflows."
    domain = "content"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "ready",
            "pipeline": ["brief", "outline", "draft", "review"],
            "insight": "Content strategy remains aligned with safety policy.",
        }


async def run_forever() -> None:
    config = load_config()
    safety = as_dict(config.get("safety"))

    async def post_content() -> None:
        if not coerce_bool(safety.get("allow_social_posting"), False):
            logger.info("U07: social posting disabled; draft workflow only.")
            return
        try:
            import tweepy
        except ModuleNotFoundError as exc:
            logger.info("U07: tweepy unavailable; social posting skipped: %s", exc)
            return

        def _post() -> None:
            client = tweepy.Client(
                bearer_token=config.get("twitter_bearer_token"),
                consumer_key=config.get("twitter_api_key"),
                consumer_secret=config.get("twitter_api_secret"),
                access_token=config.get("twitter_access_token"),
                access_token_secret=config.get("twitter_access_secret"),
            )
            client.create_tweet(text="Learning AI is the future! #DigitalKing")

        await asyncio.to_thread(_post)
        logger.info("U07: Tweet posted.")

    await run_guarded_loop("U07", 86400, post_content)


UNIT_CLASS = ContentStorm
