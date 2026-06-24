import asyncio
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional

from core.redis_bus import MessageBus
from core.utils import logger, load_config


# NOTE: Your IntentRouter maps `income` -> `income_command`.
# This unit subscribes to `income_manager_command` by design below.
# We will also accept `income_command` for compatibility.

INCOME_UNITS = {
    # unit_label: (redis_channel, action, params)
    "U17_youtube": (
        "youtube_command",
        "upload_video",
        {"topic": "trending tech review", "privacy": "public"},
    ),
    "U18_stock": (
        "stock_command",
        "auto_trade",
        {"symbol": "AAPL"},
    ),
    "U20_social": (
        "social_command",
        "post",
        {"platform": "instagram", "topic": "AI technology"},
    ),
    "U29_advanced_income": (
        "income_command",
        "find_opportunity",
        {"domain": "tech"},
    ),
    "U37_market_emperor": (
        "market_command",
        "stock_price",
        {"symbol": "TSLA"},
    ),
}


@dataclass
class Job:
    job_id: int
    unit: str
    action: str
    status: str
    start_time: str


class IncomeManager:
    def __init__(self) -> None:
        self.bus = MessageBus()
        self.config = load_config()
        self.active_jobs: Dict[int, Job] = {}

    async def start_income_automation(self, target_amount: Optional[float] = None) -> str:
        if target_amount is None:
            target_amount = self.config.get("income_target", 100)

        report: list[str] = []
        job_id = 1

        for unit_label, (channel, action, params) in INCOME_UNITS.items():
            try:
                await self.bus.publish(
                    channel,
                    {
                        "action": action,
                        "params": params,
                        # keep a trace id so downstream can correlate
                        "meta": {"job_id": job_id, "unit": unit_label, "target_amount": target_amount},
                    },
                )
                self.active_jobs[job_id] = Job(
                    job_id=job_id,
                    unit=unit_label,
                    action=action,
                    status="dispatched",
                    start_time=datetime.now().isoformat(),
                )
                report.append(f"✅ {unit_label} activated with {action}")
                job_id += 1
            except Exception as exc:
                logger.error("IncomeManager dispatch failed %s: %s", unit_label, exc)
                report.append(f"❌ {unit_label} failed: {exc}")

        summary = f"Income automation started with target ${target_amount}. " + " | ".join(report)
        await self.bus.publish("speak", {"text": summary})
        return summary

    async def check_status(self) -> str:
        if not self.active_jobs:
            return "No active income jobs at the moment."
        lines: list[str] = []
        for job_id in sorted(self.active_jobs.keys()):
            job = self.active_jobs[job_id]
            lines.append(f"Job {job.job_id}: {job.unit} -> {job.action} ({job.status})")
        return "\n".join(lines)

    async def handle_command(self, action: str, params: Dict[str, Any] | None = None) -> str:
        params = params or {}
        if action == "start":
            target = params.get("target")
            return await self.start_income_automation(target_amount=target)
        if action == "status":
            return await self.check_status()
        return "Unknown income command. Use 'start' or 'status'."


async def run_forever() -> None:
    """Entry point used by beb_main.py unit runner."""

    manager = IncomeManager()

    async def _cmd_handler(evt: Dict[str, Any]) -> None:
        try:
            action = evt.get("action")
            params = evt.get("params") or {}
            if not action:
                return

            result_text = await manager.handle_command(action, params)
            await manager.bus.publish("speak", {"text": result_text})
        except Exception as exc:
            logger.error("IncomeManager command handler error: %s", exc)
            try:
                await manager.bus.publish("speak", {"text": f"IncomeManager error: {exc}"})
            except Exception:
                # avoid cascading failures
                return

    # Subscribe to both channel names for compatibility.
    # - canonical: income_manager_command
    # - optional: income_command (matches IntentRouter mapping)
    await manager.bus.subscribe("income_manager_command", _cmd_handler)
    await manager.bus.subscribe("income_command", _cmd_handler)

    # keep alive forever (subscribe loops are awaited forever; this line is unreachable)
    while True:
        await asyncio.sleep(3600)

