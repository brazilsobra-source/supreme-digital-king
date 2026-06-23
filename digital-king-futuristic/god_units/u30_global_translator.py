import asyncio
from typing import Any, Dict

from core.redis_bus import MessageBus
from core.utils import logger

try:
    from googletrans import Translator  # type: ignore
except Exception:  # pragma: no cover
    Translator = None  # type: ignore


class GlobalTranslator:
    def __init__(self) -> None:
        self.bus = MessageBus()
        self.translator = Translator() if Translator is not None else None

    async def translate(self, text: str, dest: str = "bn") -> str:
        if self.translator is None:
            return "Translation unavailable (googletrans not installed)."

        def _do_translate() -> str:
            res = self.translator.translate(text, dest=dest)
            return res.text

        return await asyncio.to_thread(_do_translate)


async def run_forever() -> None:
    gt = GlobalTranslator()

    async def handler(data: Dict[str, Any]) -> None:
        action = (data.get("action") or "").strip()
        if action != "translate":
            return

        params = data.get("params") or {}
        text = str(params.get("text", ""))
        dest = str(params.get("dest", "bn"))
        translated = await gt.translate(text, dest)
        await gt.bus.publish("speak", {"text": translated})

    await gt.bus.subscribe("translate_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = GlobalTranslator
