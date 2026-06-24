from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Dict, List

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


@dataclass
class ChatState:
    memory: List[str]


class ContinuousChat:
    name = "u32_continuous_chat"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()
        self.state = ChatState(memory=[])
        self.max_turns = int((config or {}).get("max_turns", 10))

    async def on_chat(self, text: str) -> str:
        if not text:
            return ""
        self.state.memory.append(f"User: {text}")
        context = "\n".join(self.state.memory[-2 * self.max_turns :])
        prompt = f"{context}\nBEB:"  # let HybridBrain return safe response
        reply = await self.brain.think(prompt)
        self.state.memory.append(f"BEB: {reply}")
        # bound memory
        if len(self.state.memory) > 2 * self.max_turns:
            self.state.memory = self.state.memory[-2 * self.max_turns :]
        return reply

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}
        if action != "chat":
            return {"unit": self.name, "status": "ignored"}
        text = str(params.get("text") or "")
        reply = await self.on_chat(text)
        if reply:
            await self.bus.publish("speak", {"text": reply})
        return {"unit": self.name, "status": "ok", "reply": reply}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        if action != "chat":
            return
        text = str(params.get("text") or "")
        reply = await self.on_chat(text)
        await self.bus.publish("speak", {"text": reply})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "ContinuousChat":
        return ContinuousChat(config)


UNIT_CLASS = ContinuousChat


async def run_forever() -> None:
    unit = ContinuousChat()
    await unit.bus.subscribe("chat_command", unit._cmd_handler)


# orchestrator/unit runners compatibility
async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = ContinuousChat()
    return await unit.execute(context)

