import asyncio
from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus


class DigitalTwin:
    def __init__(self) -> None:
        self.brain = HybridBrain()
        self.bus = MessageBus()

    async def simulate(self, scenario: str) -> str:
        prompt = (
            "Simulate the outcome of this scenario for an AI called BEB: "
            f"{scenario}. Predict consequences and suggest actions."
        )
        result = await self.brain.think(prompt)
        return result


async def run_forever() -> None:
    twin = DigitalTwin()

    async def handler(data: Dict[str, Any]) -> None:
        scenario = (data.get("params") or {}).get("scenario", "")
        if scenario:
            prediction = await twin.simulate(str(scenario))
            await twin.bus.publish("speak", {"text": prediction})

    await twin.bus.subscribe("twin_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = DigitalTwin
