from __future__ import annotations

"""U18: Stock Trading King (Paper trading scaffold via Alpaca + TA signals).

This unit listens on MessageBus channel `stock_command`:
  {"action": "check_price"|"signal"|"buy"|"sell"|"account"|"auto_trade", "params": {...}}

Default behavior is safe: requires paper trading base_url and can be gated by
config.orchestrator.safe_mode.

Note: This is a scaffolded implementation; it computes simple SMA crossover
signals. For real trading, expand risk controls, order sizing, and slippage.
"""

import asyncio
from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd

try:
    import yfinance as yf  # type: ignore
except Exception:  # pragma: no cover
    yf = None  # type: ignore



from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import coerce_bool, logger, load_config


@dataclass
class AlpacaClient:
    submit_order: Any
    get_account: Any
    get_position: Any


class StockTrader:
    def __init__(self) -> None:
        self.config = load_config()
        self.bus = MessageBus()
        self.brain = HybridBrain()

        safety_cfg = (self.config.get("safety") or {})
        orchestrator_safe_mode = (self.config.get("orchestrator") or {}).get("safe_mode", True)
        self.safe_mode = bool(orchestrator_safe_mode)

        alpaca_api_key = (self.config.get("alpaca_api_key") or "").strip()
        alpaca_secret_key = (self.config.get("alpaca_secret_key") or "").strip()
        alpaca_base_url = (self.config.get("alpaca_base_url") or "").strip()

        self.trading_enabled = bool(alpaca_api_key and alpaca_secret_key and alpaca_base_url)

        self.alpaca: Optional[AlpacaClient] = None
        if self.trading_enabled:
            self.alpaca = self._init_alpaca(
                key_id=alpaca_api_key,
                secret_key=alpaca_secret_key,
                base_url=alpaca_base_url,
            )
        else:
            logger.warning("U18: Alpaca keys/base_url missing => trading disabled (paper scaffold only).")

    def _init_alpaca(self, key_id: str, secret_key: str, base_url: str) -> AlpacaClient:
        """Import alpaca client lazily and build a minimal wrapper."""
        try:
            from alpaca_trade_api import REST  # type: ignore
        except ModuleNotFoundError as exc:
            raise RuntimeError("alpaca-trade-api not installed; run pip install alpaca-trade-api") from exc

        client = REST(key_id=key_id, secret_key=secret_key, base_url=base_url)
        return AlpacaClient(
            submit_order=client.submit_order,
            get_account=client.get_account,
            get_position=client.get_position,
        )

    async def _df_for_symbol(self, symbol: str, period: str = "3mo") -> pd.DataFrame:
        ticker = yf.Ticker(symbol)
        df = await asyncio.to_thread(ticker.history, period=period)
        if df is None or df.empty:
            return pd.DataFrame()
        if "Close" not in df.columns:
            return pd.DataFrame()
        return df

    async def generate_signals(self, symbol: str) -> str:
        df = await self._df_for_symbol(symbol, period="6mo")
        if df.empty:
            return "HOLD"

        df = df.copy()
        df["SMA_20"] = df["Close"].rolling(window=20).mean()
        df["SMA_50"] = df["Close"].rolling(window=50).mean()

        # Bullish when short SMA > long SMA
        df["Signal"] = np.where(df["SMA_20"] > df["SMA_50"], 1, 0)
        df["Position"] = df["Signal"].diff()

        last_pos = df["Position"].iloc[-1]
        if last_pos == 1:
            return "BUY"
        if last_pos == -1:
            return "SELL"
        return "HOLD"

    async def get_price(self, symbol: str) -> Optional[float]:
        df = await self._df_for_symbol(symbol, period="1d")
        if df.empty:
            return None
        return float(df["Close"].iloc[-1])

    async def place_order(self, symbol: str, qty: int, side: str, order_type: str = "market") -> Any:
        if self.safe_mode:
            logger.info("U18: safe_mode ON => not placing real order. Would place: %s %s x%d", side, symbol, qty)
            return {"paper_only": True, "symbol": symbol, "side": side, "qty": qty, "type": order_type}

        if not self.alpaca:
            return {"error": "alpaca_not_configured"}

        # Alpaca expects qty as int/float
        try:
            order = await asyncio.to_thread(
                self.alpaca.submit_order,
                symbol=symbol,
                qty=qty,
                side=side,
                type=order_type,
                time_in_force="gtc",
            )
            return order
        except Exception as exc:
            logger.error("U18: order error: %s", exc)
            return {"error": str(exc)}

    async def get_account_info(self) -> Dict[str, Any]:
        if not self.alpaca or self.safe_mode:
            return {"safe_mode": self.safe_mode, "note": "account info disabled in safe_mode or alpaca missing"}
        try:
            acct = await asyncio.to_thread(self.alpaca.get_account)
            return {
                "cash": float(acct.cash),
                "buying_power": float(acct.buying_power),
                "portfolio_value": float(acct.portfolio_value),
            }
        except Exception as exc:
            return {"error": str(exc)}

    async def get_position(self, symbol: str) -> Optional[Any]:
        if not self.alpaca or self.safe_mode:
            return None
        try:
            pos = await asyncio.to_thread(self.alpaca.get_position, symbol)
            return pos
        except Exception:
            return None

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()
        params = params or {}

        if action == "check_price":
            symbol = str(params.get("symbol", "AAPL")).upper()
            price = await self.get_price(symbol)
            if price is None:
                return f"U18: Could not fetch price for {symbol}."
            return f"U18: {symbol} price is ${price:.2f}"

        if action == "signal":
            symbol = str(params.get("symbol", "AAPL")).upper()
            sig = await self.generate_signals(symbol)
            return f"U18: Signal for {symbol}: {sig}"

        if action == "buy":
            symbol = str(params.get("symbol", "AAPL")).upper()
            qty = int(params.get("qty", 1))
            res = await self.place_order(symbol, qty, "buy")
            return f"U18: Buy request result: {res}"

        if action == "sell":
            symbol = str(params.get("symbol", "AAPL")).upper()
            qty = int(params.get("qty", 1))
            res = await self.place_order(symbol, qty, "sell")
            return f"U18: Sell request result: {res}"

        if action == "account":
            acct = await self.get_account_info()
            return f"U18: Account: {acct}"

        if action == "auto_trade":
            symbol = str(params.get("symbol", "AAPL")).upper()
            qty = int(params.get("qty", 1))
            sig = await self.generate_signals(symbol)

            if sig == "BUY":
                res = await self.place_order(symbol, qty, "buy")
                return f"U18: Auto-trade BUY => {res}"

            if sig == "SELL":
                pos = await self.get_position(symbol)
                if pos is None:
                    return "U18: No position to sell (or safe_mode active)."
                sell_qty = int(getattr(pos, "qty", qty) or qty)
                res = await self.place_order(symbol, sell_qty, "sell")
                return f"U18: Auto-trade SELL => {res}"

            return "U18: No clear signal, holding."

        return "U18: Unknown stock command."



UNIT_CLASS = StockTrader


async def run_forever() -> None:
    trader = StockTrader()


    async def command_handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        params = data.get("params") or {}
        if not action:
            return
        result_text = await trader.handle_command(str(action), params)
        await trader.bus.publish("speak", {"text": result_text})
        logger.info("U18: %s result queued to speak.", action)

    await trader.bus.subscribe("stock_command", command_handler)

