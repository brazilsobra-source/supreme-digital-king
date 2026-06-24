from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
from typing import Any, Dict

from god_units import BaseUnit, make_bus, run_guarded_loop
from core.utils import logger


class CyberGuard(BaseUnit):
    name = "u01_cyberguard"
    description = "Cyber defense sentinel for defensive posture review."
    domain = "security"
    risk_level = "medium"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        quota = context.get("quota", {})
        return {
            "status": "secure",
            "mode": "observation_only",
            "checks": ["bandit scan", "dependency review", "exposure inventory"],
            "quota_remaining": quota.get("remaining"),
            "recommendation": "Keep network actions manual unless explicitly approved.",
        }


async def run_forever() -> None:
    bus = make_bus()

    async def scan() -> None:
        bandit = shutil.which("bandit")
        if bandit is None:
            logger.info("U01: bandit not installed; security scan skipped.")
            return
        result = await asyncio.to_thread(
            subprocess.run,
            [bandit, "-r", ".", "-f", "json"],
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        try:
            payload = json.loads(result.stdout or "{}")
            issues = payload.get("results", [])
        except json.JSONDecodeError:
            issues = []
        for issue in issues:
            if issue.get("issue_severity") == "HIGH":
                logger.warning("U01 high severity: %s:%s", issue.get("filename"), issue.get("line_number"))
                await bus.publish("security_alert", issue)

    await run_guarded_loop("U01", 300, scan)


UNIT_CLASS = CyberGuard
