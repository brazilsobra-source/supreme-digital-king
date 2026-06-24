from __future__ import annotations

from typing import Any, Dict, List

from core.redis_bus import MessageBus
from core.utils import logger, load_config


class AIAllianceKing:
    name = "u35_ai_alliance_king"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        cfg = config or load_config()
        self.bus = MessageBus(
            host=cfg.get("redis_host") or "localhost",
            port=cfg.get("redis_port") or 6379,
        )
        self.allies: List[Dict[str, Any]] = []

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "friend_request":
            ally_url = str(params.get("url") or "")
            # Simulation-safe: store ally_url only
            if ally_url:
                self.allies.append({"url": ally_url, "capabilities": params.get("capabilities") or []})
                msg = f"Alliance formed with {ally_url} (simulation)."
                await self.bus.publish("speak", {"text": msg})
                return {"unit": self.name, "status": "ok", "message": msg}
            return {"unit": self.name, "status": "error", "error": "missing url"}

        if action == "delegate":
            ally_index = int(params.get("ally_index") or 0)
            task = str(params.get("task") or "")
            if 0 <= ally_index < len(self.allies):
                url = self.allies[ally_index]["url"]
                msg = f"Delegated task to {url}: {task[:80]} (simulation)."
                await self.bus.publish("speak", {"text": msg})
                return {"unit": self.name, "status": "ok", "message": msg}
            return {"unit": self.name, "status": "ignored"}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "AIAllianceKing":
        return AIAllianceKing(config)


UNIT_CLASS = AIAllianceKing


async def run_forever() -> None:
    unit = AIAllianceKing()
    await unit.bus.subscribe("alliance_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = AIAllianceKing()
    return await unit.execute(context)

