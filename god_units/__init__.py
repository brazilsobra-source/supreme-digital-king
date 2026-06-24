"""God units package for Digital King Futuristic."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict


# Ensure `digital-king-futuristic/` can resolve top-level `core/` imports
# when running from repo root.
_THIS_DIR = Path(__file__).resolve().parent
_PARENT = _THIS_DIR.parent
if str(_PARENT) not in sys.path:
    sys.path.insert(0, str(_PARENT))

from core.redis_bus import MessageBus
from core.utils import as_dict, coerce_bool, load_config, logger, sanitize_text, utc_now_iso



class BaseUnit:
    name = "base_unit"
    description = "Base production-safe unit."
    domain = "general"
    risk_level = "low"

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self.enabled = coerce_bool(self.config.get("enabled"), True)

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not self.enabled:
            return self._result("disabled", {"message": "Unit disabled by configuration."}, context)
        details = self.evaluate(context)
        status = sanitize_text(details.pop("status", "ready"), limit=40)
        return self._result(status, details, context)

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {"status": "ready"}

    def _result(self, status: str, details: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "unit": self.name,
            "domain": self.domain,
            "status": status,
            "risk_level": self.risk_level,
            "description": self.description,
            "safe_mode": bool(context.get("safe_mode", True)),
            "timestamp": context.get("timestamp_iso", utc_now_iso()),
            "details": details,
        }


def unit_config() -> Dict[str, Any]:
    return load_config()


def make_bus(config: Dict[str, Any] | None = None) -> MessageBus:
    config = config or unit_config()
    return MessageBus(host=config.get("redis_host", "localhost"), port=int(config.get("redis_port", 6379)))


def allow_network(config: Dict[str, Any] | None = None) -> bool:
    safety = as_dict((config or unit_config()).get("safety"))
    return coerce_bool(safety.get("allow_active_network_ops"), False)


def allow_system_mutation(config: Dict[str, Any] | None = None) -> bool:
    safety = as_dict((config or unit_config()).get("safety"))
    return coerce_bool(safety.get("allow_system_mutation"), False)


async def run_guarded_loop(
    name: str,
    interval: float,
    action: Callable[[], Awaitable[None]],
) -> None:
    while True:
        try:
            await action()
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.error("%s loop error: %s", name, exc)
        await asyncio.sleep(interval)

__all__ = [
    "BaseUnit",
    "allow_network",
    "allow_system_mutation",
    "make_bus",
    "run_guarded_loop",
    "unit_config",
    "u01_cyberguard",
    "u02_dev_architect",
    "u03_vision_weaver",
    "u04_wealth_engine",
    "u05_quantum_sim",
    "u06_edu_portal",
    "u07_content_storm",
    "u08_job_hunter",
    "u09_trend_prophet",
    "u10_firewall_titan",
    "u11_vault_keeper",
    "u12_system_automator",
    "u13_evo_seed",
    "u14_blackbox_fixer",
    "u15_crisis_oracle",
    "u43_income_manager",
    "u44_cloud_storage",
    "u45_auto_pentest",
    "u46_web_automation",
]


