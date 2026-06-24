from __future__ import annotations

from typing import Any, Dict

from core.redis_bus import MessageBus


class AIHiveQueen:
    name = "u39_ai_hive_queen"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        self.clones: list[str] = []

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "spawn_clone":
            name = str(params.get("name") or "worker_1")
            if name not in self.clones:
                self.clones.append(name)
            msg = f"Clone '{name}' spawned (simulation)."
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        if action == "list_clones":
            msg = "Active clones: " + ", ".join(self.clones) if self.clones else "No clones active."
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        await self.execute({"action": str(data.get("action") or ""), "params": data.get("params") or {}})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "AIHiveQueen":
        return AIHiveQueen(config)


UNIT_CLASS = AIHiveQueen


async def run_forever() -> None:
    unit = AIHiveQueen()
    await unit.bus.subscribe("hive_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = AIHiveQueen()
    return await unit.execute(context)

