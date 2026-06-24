from __future__ import annotations

from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class Storyteller:
    name = "u34_storyteller"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()
        self.default_language = str((config or {}).get("default_language", "bn"))

    async def tell_story(self, genre: str, language: str) -> str:
        prompt = f"Tell a short, engaging {genre} story in {language} language. Keep it safe."
        return await self.brain.think(prompt)

    async def tell_poem(self, language: str, topic: str) -> str:
        prompt = f"Recite a short poem in {language} about {topic}. Keep it friendly and safe."
        return await self.brain.think(prompt)

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "tell_story":
            genre = str(params.get("genre") or "adventure")
            lang = str(params.get("language") or self.default_language)
            story = await self.tell_story(genre, lang)
            await self.bus.publish("speak", {"text": story})
            return {"unit": self.name, "status": "ok", "reply": story}

        if action == "tell_poem":
            lang = str(params.get("language") or self.default_language)
            topic = str(params.get("topic") or "love")
            poem = await self.tell_poem(lang, topic)
            await self.bus.publish("speak", {"text": poem})
            return {"unit": self.name, "status": "ok", "reply": poem}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "Storyteller":
        return Storyteller(config)


UNIT_CLASS = Storyteller


async def run_forever() -> None:
    unit = Storyteller()
    await unit.bus.subscribe("story_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = Storyteller()
    return await unit.execute(context)

