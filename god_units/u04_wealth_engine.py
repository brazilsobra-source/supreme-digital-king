from __future__ import annotations

import asyncio
from typing import Any, Dict

from core.utils import logger, load_config
from god_units import BaseUnit, allow_network, run_guarded_loop


class WealthEngine(BaseUnit):
    name = "u04_wealth_engine"
    description = "Finance planning assistant for educational scenarios."
    domain = "finance"
    risk_level = "medium"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "balanced",
            "advisory_scope": "education_only",
            "portfolio_signal": "stable",
            "risk_note": "No financial advice or trade execution is performed.",
        }


async def run_forever() -> None:
    config = load_config()

    async def check_market() -> None:
        if not allow_network(config):
            logger.info("U04: passive income scan skipped; external network disabled.")
            return
        try:
            import requests

            response = await asyncio.to_thread(
                requests.get,
                "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd",
                timeout=15,
            )
            price = response.json().get("bitcoin", {}).get("usd")
            logger.info("U04: BTC price: $%s", price)
        except Exception as exc:
            logger.warning("U04 price check failed: %s", exc)
        logger.info("U04: Searching for passive income opportunities in observation mode.")

    await run_guarded_loop("U04", 1800, check_market)


UNIT_CLASS = WealthEngine
