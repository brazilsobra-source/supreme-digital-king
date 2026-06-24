from __future__ import annotations

from typing import Any, Dict

from core.redis_bus import MessageBus
from core.utils import load_config


class CyberOverlord:
    name = "u38_cyber_overlord"
    domain = "security"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        cfg = config or load_config()
        self.safe_mode = bool(cfg.get("kali_safe_mode", True))

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "nmap_scan":
            target = str(params.get("target") or "127.0.0.1")
            if self.safe_mode:
                msg = f"Nmap scan blocked by safe mode (target={target}) (simulation)."
            else:
                msg = f"Nmap scan would run here for {target} (simulation)."
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        if action == "metasploit":
            msg = "Metasploit execution is blocked unless you explicitly disable safe mode (simulation)."
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "CyberOverlord":
        return CyberOverlord(config)


UNIT_CLASS = CyberOverlord


async def run_forever() -> None:
    unit = CyberOverlord()
    await unit.bus.subscribe("cyber_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = CyberOverlord()
    return await unit.execute(context)

