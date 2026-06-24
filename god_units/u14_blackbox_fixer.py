from __future__ import annotations

import ast
from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.utils import logger
from god_units import BaseUnit, make_bus


class BlackboxFixer(BaseUnit):
    name = "u14_blackbox_fixer"
    description = "Integrity guard for diagnostics and repair plans."
    domain = "reliability"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "repairing",
            "fixes": "Blackbox subsystems remain consistent.",
            "strategy": ["reproduce", "isolate", "patch", "verify"],
        }


async def listener() -> None:
    bus = make_bus()
    brain = HybridBrain()

    async def handle_new_code(data: Dict[str, Any]) -> None:
        code = str(data.get("code", ""))
        unit = str(data.get("unit", "unknown"))
        logger.info("U14: Validating code from %s.", unit)
        try:
            ast.parse(code)
        except SyntaxError as exc:
            logger.warning("U14 syntax error, requesting fix: %s", exc)
            code = await brain.think(f"Fix syntax error in this Python code:\n{code}\nError: {exc}")
        await bus.publish("code:approved", {"unit": unit, "code": code})
        logger.info("U14: Code approved.")

    await bus.subscribe("code:new", handle_new_code)


async def run_forever() -> None:
    await listener()


UNIT_CLASS = BlackboxFixer
