from __future__ import annotations

from typing import Any, Dict

from core.utils import logger
from god_units import BaseUnit, make_bus, run_guarded_loop


class CrisisOracle(BaseUnit):
    name = "u15_crisis_oracle"
    description = "Oracle for risk and crisis management."
    domain = "risk"
    risk_level = "medium"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "monitoring",
            "advice": "No immediate crises detected.",
            "playbooks": ["pause risky actions", "collect evidence", "notify owner"],
        }


async def run_forever() -> None:
    bus = make_bus()

    async def check_system() -> None:
        try:
            import psutil
        except ModuleNotFoundError as exc:
            logger.info("U15: psutil unavailable; crisis metrics skipped: %s", exc)
            return
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
        if cpu > 90 or mem > 90 or disk > 90:
            alert = {"cpu": cpu, "mem": mem, "disk": disk}
            await bus.publish("crisis_alert", alert)
            logger.critical("U15: System overload: %s", alert)

    await run_guarded_loop("U15", 5, check_system)


UNIT_CLASS = CrisisOracle
