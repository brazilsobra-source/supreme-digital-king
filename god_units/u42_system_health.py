from __future__ import annotations

from typing import Any, Dict, List

import os

import psutil

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger, load_config


class HealthCheck:
    name = "u42_system_health"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        cfg = config or load_config()
        self.bus = MessageBus(host=cfg.get("redis_host") or "localhost", port=cfg.get("redis_port") or 6379)
        self.brain = HybridBrain(weight=0.5, config=cfg)

    async def run_diagnostic(self) -> str:
        issues: List[str] = []

        if not os.path.exists("digital_king.ppn") and not os.path.exists("digital-king-futuristic/digital_king.ppn"):
            issues.append("Wake-word file missing (digital_king.ppn).")

        try:
            cpu = psutil.cpu_percent(interval=0.0)
            mem = psutil.virtual_memory().percent
            disk = psutil.disk_usage("/").percent
            if cpu > 90:
                issues.append(f"CPU high: {cpu:.1f}%")
            if mem > 90:
                issues.append(f"Memory high: {mem:.1f}%")
            if disk > 90:
                issues.append(f"Disk full: {disk:.1f}%")
        except Exception as e:
            issues.append(f"Resource check failed: {e}")

        if not issues:
            return "All systems healthy, my king."

        prompt = "Report these system issues to the user in a friendly tone (short):\n" + "\n".join(issues)
        return await self.brain.think(prompt)

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}
        if action != "health_check":
            return {"unit": self.name, "status": "ignored"}

        result = await self.run_diagnostic()
        await self.bus.publish("speak", {"text": result})
        return {"unit": self.name, "status": "ok", "reply": result}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "HealthCheck":
        return HealthCheck(config)


UNIT_CLASS = HealthCheck


async def run_forever() -> None:
    unit = HealthCheck()
    await unit.bus.subscribe("health_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = HealthCheck()
    return await unit.execute(context)

