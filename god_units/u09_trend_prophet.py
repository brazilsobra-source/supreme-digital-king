from __future__ import annotations

import asyncio
from typing import Any, Dict

from core.utils import logger, load_config
from god_units import BaseUnit, allow_network, run_guarded_loop


class TrendProphet(BaseUnit):
    name = "u09_trend_prophet"
    description = "Trend analyst for market and culture signals."
    domain = "analytics"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "observing",
            "trend": "Stability is forecast across monitored domains.",
            "sources": "configured feeds only",
        }


async def run_forever() -> None:
    config = load_config()

    async def trend_graph() -> None:
        if not allow_network(config):
            logger.info("U09: trend scan skipped; external network disabled.")
            return
        try:
            import matplotlib.pyplot as plt
            from pytrends.request import TrendReq
        except ModuleNotFoundError as exc:
            logger.info("U09: trend dependencies unavailable: %s", exc)
            return

        def _run() -> bool:
            pytrends = TrendReq(hl="en-US", tz=360)
            pytrends.build_payload(["machine learning"], timeframe="today 1-m")
            df = pytrends.interest_over_time()
            if df.empty:
                return False
            df.plot(title="ML Search Trend")
            plt.savefig("trend.png")
            plt.close("all")
            return True

        if await asyncio.to_thread(_run):
            logger.info("U09: Trend graph saved.")

    await run_guarded_loop("U09", 43200, trend_graph)


UNIT_CLASS = TrendProphet
