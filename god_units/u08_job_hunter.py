from __future__ import annotations

import asyncio
from typing import Any, Dict

from core.utils import logger, load_config
from god_units import BaseUnit, allow_network, make_bus, run_guarded_loop


class JobHunter(BaseUnit):
    name = "u08_job_hunter"
    description = "Opportunity seeker and career analyzer."
    domain = "career"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "scanning",
            "opportunities": "No urgent actions required.",
            "workflow": ["profile audit", "role matching", "application checklist"],
        }


async def run_forever() -> None:
    config = load_config()
    bus = make_bus(config)

    async def scan_jobs() -> None:
        if not allow_network(config):
            logger.info("U08: job feed scan skipped; external network disabled.")
            return
        try:
            import feedparser
        except ModuleNotFoundError as exc:
            logger.info("U08: feedparser unavailable; job scan skipped: %s", exc)
            return

        feed = await asyncio.to_thread(feedparser.parse, "https://www.upwork.com/ab/feed/jobs/rss?q=python")
        for entry in getattr(feed, "entries", [])[:3]:
            job = {"title": getattr(entry, "title", ""), "link": getattr(entry, "link", "")}
            logger.info("U08: Job - %s", job["title"])
            await bus.publish("freelance_job", job)

    await run_guarded_loop("U08", 3600, scan_jobs)


UNIT_CLASS = JobHunter
