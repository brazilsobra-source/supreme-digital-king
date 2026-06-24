from __future__ import annotations

"""Hybrid local/cloud brain with deterministic safe fallback."""

import asyncio
from typing import Any, Dict

from core.utils import (
    as_dict,
    coerce_bool,
    coerce_float,
    load_config,
    logger,
    looks_like_placeholder,
    sanitize_text,
    utc_now_iso,
)

try:
    import aiohttp
except Exception:  # pragma: no cover - optional dependency / may fail due to system typing
    aiohttp = None  # type: ignore[assignment]


try:
    import litellm
except ModuleNotFoundError:  # pragma: no cover - optional before install
    litellm = None  # type: ignore[assignment]


INTENT_KEYWORDS = {
    "security": {"security", "cyber", "firewall", "vault", "threat", "scan", "risk"},
    "development": {"code", "build", "bug", "deploy", "deployment", "architecture", "test", "fix"},
    "business": {"wealth", "market", "job", "trend", "content", "career"},
    "learning": {"learn", "course", "teach", "education", "study", "lesson"},
    "simulation": {"simulate", "scenario", "forecast", "crisis", "quantum"},
}

UNIT_HINTS = {
    "security": ["u01_cyberguard", "u10_firewall_titan", "u11_vault_keeper"],
    "development": ["u02_dev_architect", "u12_system_automator", "u14_blackbox_fixer"],
    "business": ["u04_wealth_engine", "u07_content_storm", "u08_job_hunter", "u09_trend_prophet"],
    "learning": ["u06_edu_portal"],
    "simulation": ["u03_vision_weaver", "u05_quantum_sim", "u13_evo_seed", "u15_crisis_oracle"],
}


class HybridBrain:
    def __init__(self, weight: float = 0.5, config: Dict[str, Any] | None = None) -> None:
        self.config = config or load_config()
        core_cfg = as_dict(self.config.get("core"))
        self.weight = coerce_float(core_cfg.get("hybrid_weight", weight), 0.5, minimum=0.0)
        self.local_url = "http://localhost:11434/api/generate"
        self.local_tags_url = "http://localhost:11434/api/tags"
        self.local_model = core_cfg.get("local_model") or self.config.get("local_model", "qwen2.5-coder:14b")
        self.allow_local = coerce_bool(core_cfg.get("allow_local_ollama"), True)
        self.allow_cloud = coerce_bool(core_cfg.get("allow_cloud_ai"), False)

    def analyze(self, prompt: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        clean_prompt = sanitize_text(prompt, limit=1000)
        context = context or {}
        tokens = {token.strip(".,!?;:()[]{}\"'").lower() for token in clean_prompt.split()}
        matched = [
            intent
            for intent, keywords in INTENT_KEYWORDS.items()
            if tokens.intersection(keywords)
        ]
        if not matched:
            matched = ["general"]
        recommended_units: list[str] = []
        for intent in matched:
            recommended_units.extend(UNIT_HINTS.get(intent, []))
        recommended_units = list(dict.fromkeys(recommended_units))
        safe_mode = bool(context.get("safe_mode", True))
        response = self._compose_response(clean_prompt, matched, recommended_units, safe_mode)
        # Company-mode persona wrapper (deterministic + safe; does not depend on external LLM).
        cfg = self.config or {}
        if coerce_bool(cfg.get("company_mode"), False):
            response = f"হ্যাঁ স্যার—{response}"
        elif str(cfg.get("assistant_personality") or "").strip().lower() == "girlfriend":
            response = f"হ্যাঁ স্যার—{response}"

        # Compute IQ/EQ signals (side-channel for dashboards / logging).
        analysis = self.analyze_response(clean_prompt, response, context.get("sentiment"))
        try:
            logger.info("IQ/EQ: iq=%s eq=%s", analysis.get("iq"), analysis.get("eq"))
        except Exception:
            pass

        return {
            "timestamp": utc_now_iso(),
            "prompt": clean_prompt,
            "intent": matched[0],
            "all_intents": matched,
            "confidence": round(min(0.95, 0.45 + (len(recommended_units) * 0.08) + min(self.weight, 1.0) * 0.2), 2),
            "recommended_units": recommended_units,
            "safe_mode": safe_mode,
            "response": response,
            "analysis": analysis,
        }



    async def think(self, prompt: str, force_cloud: bool = False, use_fallback: bool = False) -> str:
        clean_prompt = sanitize_text(prompt, limit=12000)
        if not force_cloud and self.allow_local and await self._is_ollama_alive():
            local_response = await self._local_query(clean_prompt)
            if local_response:
                return local_response
        if force_cloud or self.allow_cloud:
            return await self._cloud_query(clean_prompt, fallback=use_fallback)
        return self.analyze(clean_prompt, {"safe_mode": True})["response"]

    def think_sync(self, prompt: str) -> str:
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.think(prompt))
        return self.analyze(prompt, {"safe_mode": True})["response"]

    async def _local_query(self, prompt: str) -> str:
        if aiohttp is None:
            return ""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.local_url,
                    json={"model": self.local_model, "prompt": prompt, "stream": False},
                    timeout=120,
                ) as resp:
                    if resp.status != 200:
                        logger.warning("Ollama returned HTTP %s", resp.status)
                        return ""
                    data = await resp.json()
                    return sanitize_text(data.get("response", ""), limit=12000)
        except Exception as exc:
            logger.warning("Local model error: %s", exc)
            return ""

    async def _cloud_query(self, prompt: str, fallback: bool = False) -> str:
        if litellm is None:
            return self.analyze(prompt, {"safe_mode": True})["response"]
        if fallback:
            model = "gpt-4o-mini"
            api_key = self.config.get("openai_api_key", "")
        else:
            model = "moonshot/moonshot-v1-128k"
            api_key = self.config.get("kimi_api_key", "")
        if looks_like_placeholder(api_key):
            logger.warning("Cloud model key for %s is missing or placeholder.", model)
            if not fallback:
                return await self._cloud_query(prompt, fallback=True)
            return self.analyze(prompt, {"safe_mode": True})["response"]
        try:
            response = await asyncio.to_thread(
                litellm.completion,
                model=model,
                messages=[{"role": "user", "content": prompt}],
                api_key=api_key,
            )
            return sanitize_text(response.choices[0].message.content, limit=12000)
        except Exception as exc:
            logger.error("Cloud model error: %s", exc)
            if not fallback:
                return await self._cloud_query(prompt, fallback=True)
            return "I'm unable to process that right now."

    async def _is_ollama_alive(self) -> bool:
        if aiohttp is None:
            return False
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.local_tags_url, timeout=2) as resp:
                    return resp.status == 200
        except Exception:
            return False

    def analyze_response(
        self,
        user_text: str,
        response_text: str,
        sentiment: Dict[str, float] | None = None,
    ) -> Dict[str, Any]:
        """Compute lightweight IQ/EQ signals without hard dependencies.

        IQ: response complexity proxy (word-count based).
        EQ: based on sentiment['compound'] if provided; otherwise 0.
        """
        response_text = response_text or ""
        user_text = user_text or ""

        words = len(response_text.split())
        iq_score = min(100, max(0, words * 2))

        compound = 0.0
        if sentiment and isinstance(sentiment, dict):
            try:
                compound = float(sentiment.get("compound", 0.0))
            except Exception:
                compound = 0.0

        # Map compound [-1..1] -> [0..100]
        eq_score = min(100, int(abs(compound) * 100))

        return {
            "iq": iq_score,
            "eq": eq_score,
            "sentiment": sentiment or {},
            "signals": {"user_words": len(user_text.split()), "response_words": words},
        }

    def _compose_response(
        self,
        prompt: str,
        intents: list[str],
        recommended_units: list[str],
        safe_mode: bool,
    ) -> str:
        intent_text = ", ".join(intents)
        unit_text = ", ".join(recommended_units) if recommended_units else "core orchestration"
        safety_text = "Safe-mode dry-run policies are active." if safe_mode else "Safe-mode is disabled by config."
        return f"Intent: {intent_text}. Routing: {unit_text}. {safety_text} Prompt accepted: {prompt[:160]}"

