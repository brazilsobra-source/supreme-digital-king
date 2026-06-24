from __future__ import annotations

import asyncio
import random
from typing import Any, Dict

from core.redis_bus import MessageBus
from core.utils import logger


class DailyCompanion:
    name = "u33_daily_companion"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        self.city_default = (config or {}).get("city_default", "Dhaka")
        self._quotes = [
            "Believe in yourself!",
            "Stay positive.",
            "Today is a new day.",
            "Small steps every day.",
        ]

    async def get_weather(self, city: str) -> str:
        # Simulation-safe placeholder (no external calls by default)
        await asyncio.sleep(0)
        return f"Weather in {city}: sunny, 25°C (simulation)."

    async def get_quote(self) -> str:
        await asyncio.sleep(0)
        return random.choice(self._quotes)

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "morning_routine":
            city = str(params.get("city") or self.city_default)
            weather = await self.get_weather(city)
            quote = await self.get_quote()
            msg = f"Good morning! {weather} {quote}"
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "message": msg}

        if action == "reminder":
            task = str(params.get("task") or "your task")
            msg = f"Reminder: {task}"
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "message": msg}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        res = await self.execute({"action": action, "params": params})
        # execute already published speak; nothing else needed
        return

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "DailyCompanion":
        return DailyCompanion(config)


UNIT_CLASS = DailyCompanion


async def run_forever() -> None:
    unit = DailyCompanion()
    await unit.bus.subscribe("companion_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = DailyCompanion()
    return await unit.execute(context)

