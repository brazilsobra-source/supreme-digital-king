from __future__ import annotations

import asyncio
import json
from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class IntentRouter:
    def __init__(self) -> None:
        self.brain = HybridBrain()
        self.bus = MessageBus()

    async def route(
        self,
        text: str,
        sentiment: Dict[str, float] | None = None,
        user_lang: str = "en",
    ) -> None:
        sentiment = sentiment or {}

        prompt = f"""
You are a STRICT JSON-only router.
Your ONLY job: output a valid JSON object.
No greetings. No explanations. No markdown. No extra keys.
The output must be parseable by json.loads.

Required keys:
{{
  "intent": one of [kali, youtube, stock, pc_control, social, learn, general],
  "action": specific action string (e.g., "nmap_scan", "upload_video", "buy_stock"),
  "params": {{}} (dictionary),
  "speak": "" (short text to say back)
}}

User language: {user_lang}
Command: {text!r}
Sentiment: {sentiment!r}

Return ONLY the JSON object.
"""



        response = await self.brain.think(prompt)

        # Primary: strict JSON parsing
        # LLM sometimes returns non-JSON text. We extract the first JSON object block.
        def _safe_parse_intent(text: str) -> dict[str, Any] | None:
            if not isinstance(text, str) or not text.strip():
                return None
            try:
                return json.loads(text)
            except Exception:
                pass

            # Extract first {...} block from the model output
            import re

            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except Exception:
                    return None
            return None

        data = _safe_parse_intent(response)
        if data is not None:
            intent = data.get("intent", "general")
            action = data.get("action", "")
            params = data.get("params", {})
            speak_text = data.get("speak", "")
        else:
            # Fallback: keyword-based routing when model returns plain text
            logger.warning(
                "Intent parsing failed; falling back to keyword routing. response=%r",
                response[:200],
            )
            lowered = response.lower()


            def _has_any(words: list[str]) -> bool:
                return any(w in lowered for w in words)

            if _has_any(["nmap", "scan", "hack", "security", "firewall", "vault", "threat"]):
                intent, action, params, speak_text = "kali", "nmap_scan", {"target": "127.0.0.1"}, "ঠিক আছে স্যার, স্ক্যান শুরু করছি।"
            elif _has_any(["stock", "trade", "market", "price", "aapl", "apple"]):
                intent, action, params, speak_text = "stock", "stock_price", {"symbol": "AAPL"}, "স্টক প্রাইস চেক করছি।"
            elif _has_any(["youtube", "video", "upload", "channel"]):
                intent, action, params, speak_text = "youtube", "upload_video", {}, "ইউটিউব প্রসেসিং করছি (ডেমো)।"
            elif _has_any(["learn", "teach", "education", "lesson", "course"]):
                intent, action, params, speak_text = "learn", "learn_url", {"url": "https://en.wikipedia.org/wiki/Artificial_intelligence"}, "লেসন শুরু করছি (ডেমো)।"
            else:
                # Last resort: speak-friendly fallback
                answer = await self.brain.think(f"User said: {text}. Respond in your personality.")
                await self.bus.publish("speak", {"text": answer})
                return

        

        channel_map = {
            "kali": "kali_command",
            "youtube": "youtube_command",
            "stock": "stock_command",
            "pc_control": "pc_command",
            "social": "social_command",
            "learn": "learn_command",
            "vault": "vault_command",
            "voiceclone": "voiceclone_command",
            "distributed": "distributed_command",
            "bounty": "bounty_command",
            "heal": "heal_command",
            "twin": "twin_command",
            "swarm": "swarm_command",
            "income": "income_command",
            "translate": "translate_command",
            # new U31–U42 intents
            "account": "account_command",
            "chat": "chat_command",
            "companion": "companion_command",
            "story": "story_command",
            "alliance": "alliance_command",
            "omniscient": "omniscient_command",
            "market": "market_command",
            "cyber": "cyber_command",
            "hive": "hive_command",
            "robot": "robot_command",
            "futurist": "futurist_command",
            "health": "health_command",
        }


        if intent in channel_map and action:
            await self.bus.publish(channel_map[intent], {"action": action, "params": params})
            if speak_text:
                await self.bus.publish("speak", {"text": speak_text, "lang": user_lang})
            logger.info("Routed intent=%s action=%s", intent, action)
            return

        # General fallback: ask brain for a friendly response in user language
        answer = await self.brain.think(f"Answer this in {user_lang}. Command: {text!r}")
        await self.bus.publish("speak", {"text": answer, "lang": user_lang})


