from __future__ import annotations

import asyncio
import time
from typing import Any, Dict, Optional

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class OmniscientBrain:
    """U36: Omniscient Brain (living-core style).

    Design goals for safety & stability:
    - No external URL fetching by default (simulation-safe).
    - Self-analysis uses /tmp/beb_response.txt tail only.
    - Evolution is represented as a *plan* and a spoken message (no code rewrite).
    - If needed, can be expanded later with explicit guardian/authorization.
    """

    name = "u36_omniscient_brain"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()
        self.config = config or {}

        # Schedule: default 02:00 local time
        core_cfg = self.config.get("core") if isinstance(self.config.get("core"), dict) else {}
        self.schedule_hour = int(core_cfg.get("u36_schedule_hour", 2))
        self.schedule_minute = int(core_cfg.get("u36_schedule_minute", 0))
        self.schedule_enabled = bool(core_cfg.get("u36_schedule_enabled", True))

        # Lightweight in-memory memory
        self._memory: list[dict[str, str]] = []

        # Guardrails (no code patching)
        self.allow_evolution_actions = bool(core_cfg.get("u36_allow_evolution_actions", False))

    def _tail_conversation(self, max_lines: int = 200) -> str:
        try:
            with open("/tmp/beb_response.txt", "r", encoding="utf-8") as f:
                lines = f.readlines()[-max_lines:]
            return "".join(lines)
        except Exception:
            return ""

    async def learn_from_url(self, url: str) -> None:
        # Simulation-safe: we don't fetch remote content.
        url = str(url).strip()
        msg = f"Learned from {url} (simulation)."
        await self.bus.publish("speak", {"text": msg, "lang": "en"})
        self._memory.append({"url": url, "summary": msg})

    async def analyze_and_evolve(self) -> None:
        logger.info("U36: Starting daily auto-analysis...")

        conv = self._tail_conversation(max_lines=200)
        if not conv.strip():
            msg = "U36: No recent conversation logs found for analysis."
            await self.bus.publish("speak", {"text": msg, "lang": "en"})
            return

        analysis_prompt = (
            "Analyze the following user-AI conversation. Identify any mistakes the AI made, "
            "any requests it couldn't fulfill, and suggest specific improvements or new capabilities "
            "the AI should develop. Output as JSON with keys: "
            "'mistakes', 'user_needs', 'suggestions', 'new_skills_to_learn'."
            "\n\nConversation:\n"
            f"{conv[-3000:]}"
        )

        analysis = await self.brain.think(analysis_prompt)
        logger.info("U36: Self-analysis result (raw): %s", analysis)

        # Speak a succinct message. Don't rewrite code automatically.
        msg = "U36: Auto-analysis complete. I have improvement ideas—check when you're ready."
        await self.bus.publish("speak", {"text": msg, "lang": "en"})

        # Optional: generate a plan message only
        if self.allow_evolution_actions:
            _ = await self.brain.think(
                "Based on these suggestions, produce a safe high-level evolution plan (no code). "
                f"Analysis: {analysis}"
            )

    async def run_scheduler(self) -> None:
        while True:
            try:
                if self.schedule_enabled:
                    now = time.localtime()
                    if (
                        now.tm_hour == self.schedule_hour
                        and now.tm_min == self.schedule_minute
                    ):
                        await self.analyze_and_evolve()
                        await asyncio.sleep(60)
            except Exception as exc:
                logger.error("U36 scheduler error: %s", exc)
            await asyncio.sleep(30)

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "learn_url":
            url = str(params.get("url") or "")
            await self.learn_from_url(url)
            return {"unit": self.name, "status": "ok", "message": f"Started learning from {url} (simulation)."}

        if action in {"analyze_me", "self_analyze", "analyze"}:
            await self.analyze_and_evolve()
            return {"unit": self.name, "status": "ok", "message": "Self-analysis started."}

        if action == "ask":
            question = str(params.get("question") or "")
            if not question:
                return {"unit": self.name, "status": "ignored"}
            prompt = f"You are an omniscient assistant. Answer safely. Question: {question}"
            answer = await self.brain.think(prompt)
            await self.bus.publish("speak", {"text": answer, "lang": "en"})
            return {"unit": self.name, "status": "ok", "reply": answer}

        return {"unit": self.name, "status": "ignored"}

    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "")
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "OmniscientBrain":
        return OmniscientBrain(config)


UNIT_CLASS = OmniscientBrain


async def run_forever() -> None:
    unit = OmniscientBrain()
    asyncio.create_task(unit.run_scheduler())
    await unit.bus.subscribe("omniscient_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = OmniscientBrain()
    return await unit.execute(context)

