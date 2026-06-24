from __future__ import annotations

from typing import Any, Dict

from core.redis_bus import MessageBus
from core.utils import logger


class MarketEmperor:
    name = "u37_market_emperor"
    domain = "business"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()

    async def get_stock_price(self, symbol: str) -> str:
        # Simulation-safe placeholder (avoid external calls in default mode)
        return f"{symbol} price: $0.00 (simulation)."

    async def get_crypto_price(self, coin: str) -> str:
        return f"{coin} price: $0.00 (simulation)."

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "stock_price":
            sym = str(params.get("symbol") or "AAPL")
            msg = await self.get_stock_price(sym)
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        if action == "crypto_price":
            coin = str(params.get("coin") or "bitcoin")
            msg = await self.get_crypto_price(coin)
            await self.bus.publish("speak", {"text": msg})
            return {"unit": self.name, "status": "ok", "reply": msg}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "MarketEmperor":
        return MarketEmperor(config)


UNIT_CLASS = MarketEmperor


async def run_forever() -> None:
    unit = MarketEmperor()
    await unit.bus.subscribe("market_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = MarketEmperor()
    return await unit.execute(context)

