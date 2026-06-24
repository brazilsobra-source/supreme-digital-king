from __future__ import annotations

from typing import Any, Dict

from core.utils import as_dict, load_config, logger, looks_like_placeholder
from god_units import BaseUnit, allow_network, run_guarded_loop

try:
    import aiohttp
except ModuleNotFoundError:  # pragma: no cover
    aiohttp = None  # type: ignore[assignment]


class VisionWeaver(BaseUnit):
    name = "u03_vision_weaver"
    description = "Future-sight composer for long-range planning."
    domain = "strategy"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "forecasting",
            "horizon": "30-60-90",
            "prediction": "Stable trajectory observed with safe-mode controls intact.",
            "watch_items": ["quota pressure", "unit errors", "dashboard availability"],
        }


async def run_forever() -> None:
    config = load_config()

    async def queue_image() -> None:
        if not allow_network(config) or aiohttp is None:
            logger.info("U03: image generation skipped; external network or aiohttp unavailable.")
            return
        keys = as_dict(config.get("free_api_keys")).get("stablehorde", [])
        key = keys[0] if keys else ""
        if looks_like_placeholder(key):
            logger.info("U03: Stable Horde key missing; image generation skipped.")
            return
        payload = {"prompt": "futuristic cityscape, digital painting"}
        headers = {"apikey": key, "Client-Agent": "DigitalKing:2.0"}
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://stablehorde.net/api/v2/generate/async",
                json=payload,
                headers=headers,
                timeout=30,
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    logger.info("U03: Image queued: %s", data.get("id"))
                else:
                    logger.warning("U03: Stable Horde returned HTTP %s", resp.status)

    await run_guarded_loop("U03", 600, queue_image)


UNIT_CLASS = VisionWeaver
