from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

from core.utils import logger, load_config
from god_units import BaseUnit, allow_system_mutation, run_guarded_loop


class SystemAutomator(BaseUnit):
    name = "u12_system_automator"
    description = "Automated systems operator for dry-run workflows."
    domain = "automation"
    risk_level = "medium"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "orchestrating",
            "automation": "Routine workflows maintained.",
            "dry_run": bool(context.get("safe_mode", True)),
            "actions": ["validate config", "emit health events", "prepare manual steps"],
        }


async def run_forever() -> None:
    config = load_config()

    async def cleanup() -> None:
        if not allow_system_mutation(config):
            logger.info("U12: temp cleanup skipped; system mutation disabled.")
            return
        tmp_dir = Path("/tmp")
        count = 0
        for item in tmp_dir.iterdir():
            if item.name.startswith("digital_king_temp") and item.is_file():
                os.remove(item)
                count += 1
        if count:
            logger.info("U12: Cleaned %s temp files.", count)

    await run_guarded_loop("U12", 3600, cleanup)


UNIT_CLASS = SystemAutomator
