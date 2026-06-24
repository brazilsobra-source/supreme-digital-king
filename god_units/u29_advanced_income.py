import asyncio
from typing import Any, Dict

from core.hybrid_brain import HybridBrain


class AdvancedIncome:
    def __init__(self) -> None:
        self.bus = None
        self.brain = HybridBrain()

    async def find_opportunity(self, domain: str) -> str:
        prompt = (
            f"Find a creative way to earn money online in {domain} with zero investment. "
            "Provide step-by-step plan."
        )
        return await self.brain.think(prompt)


async def run_forever() -> None:
    gen = AdvancedIncome()

    async def handler(data: Dict[str, Any]) -> None:
        domain = (data.get("params") or {}).get("domain", "AI")
        plan = await gen.find_opportunity(str(domain))
        await gen.bus.publish("speak", {"text": plan})

    # attach bus lazily to keep class minimal
    gen.bus = __import__("core.redis_bus", fromlist=["MessageBus"]).MessageBus()

    await gen.bus.subscribe("income_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = AdvancedIncome
