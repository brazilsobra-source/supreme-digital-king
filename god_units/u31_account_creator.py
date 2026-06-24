from __future__ import annotations

import asyncio
from typing import Any, Dict

from core.redis_bus import MessageBus
from core.utils import logger, load_config


class AccountCreator:
    """On-demand account creator (simulation-safe).

    This unit is intentionally non-destructive: it does not create real accounts
    unless you extend it with explicit, safe automation.
    """

    name = "u31_account_creator"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus(
            host=(load_config().get("redis_host") or "localhost"),
            port=load_config().get("redis_port") or 6379,
        )
        self.config = config or load_config()

    async def create_email(self, provider: str, username: str, password: str) -> str:
        logger.info("U31: Simulating creation of %s account for user=%s", provider, username)
        await asyncio.sleep(0)
        return f"{provider} account '{username}' created successfully (simulation)."

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = (context.get("action") or "").lower()
        params = context.get("params") or {}
        if action != "create_email":
            return {"unit": self.name, "status": "ignored"}

        provider = str(params.get("provider", "gmail"))
        username = str(params.get("username", "user"))
        password = str(params.get("password", "pass123"))
        result = await self.create_email(provider, username, password)
        await self.bus.publish("speak", {"text": result})
        return {"unit": self.name, "status": "ok", "result": result}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = (data.get("action") or "").lower()
        params = data.get("params") or {}
        if action != "create_email":
            return
        result = await self.create_email(
            provider=str(params.get("provider", "gmail")),
            username=str(params.get("username", "user")),
            password=str(params.get("password", "pass123")),
        )
        await self.bus.publish("speak", {"text": result})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "AccountCreator":
        return AccountCreator(config)


UNIT_CLASS = AccountCreator


async def run_forever() -> None:
    """Subscribe to account_command and respond on-demand."""

    unit = AccountCreator()
    bus = unit.bus
    await bus.subscribe("account_command", unit._cmd_handler)


# Backwards compatibility: orchestrator/unit runners call execute(context)
async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = AccountCreator()
    return await unit.execute(context)

