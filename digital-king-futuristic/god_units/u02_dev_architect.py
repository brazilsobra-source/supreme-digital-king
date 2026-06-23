from __future__ import annotations

from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.utils import logger
from god_units import BaseUnit, make_bus, run_guarded_loop


class DevArchitect(BaseUnit):
    name = "u02_dev_architect"
    description = "Blueprint strategist for maintainable system design."
    domain = "development"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "planning",
            "architecture": "modular event-driven assistant",
            "quality_gates": ["compile", "health endpoint", "safe-mode invariant"],
            "environment": context.get("environment", {}),
        }


async def run_forever() -> None:
    brain = HybridBrain()
    bus = make_bus()

    async def generate() -> None:
        prompt = "Generate a Python function to calculate factorial with error handling. Return only the code."
        code = await brain.think(prompt)
        await bus.publish("code:new", {"unit": "U02", "code": code})
        logger.info("U02: New code generated and sent for review.")

    await run_guarded_loop("U02", 3600, generate)


UNIT_CLASS = DevArchitect
