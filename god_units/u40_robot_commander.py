from __future__ import annotations

from typing import Any, Dict

from core.redis_bus import MessageBus


class RobotCommander:
    name = "u40_robot_commander"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()

    async def send_command(self, device_id: str, command: str) -> str:
        # Simulation-safe placeholder
        return f"Command '{command}' sent to {device_id} (simulation)."

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "control_device":
            device = str(params.get("device") or "lamp")
            cmd = str(params.get("command") or "on")
            msg = await self.send_command(device, cmd)
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        await self.execute({"action": str(data.get("action") or ""), "params": data.get("params") or {}})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "RobotCommander":
        return RobotCommander(config)


UNIT_CLASS = RobotCommander


async def run_forever() -> None:
    unit = RobotCommander()
    await unit.bus.subscribe("robot_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = RobotCommander()
    return await unit.execute(context)

