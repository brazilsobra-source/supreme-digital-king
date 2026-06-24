from __future__ import annotations

import re
from typing import Any, Dict, Optional

from core.hybrid_brain import HybridBrain
from core.utils import as_dict, ensure_directory, load_config, logger
from god_units import BaseUnit, run_guarded_loop
from sandbox.evo_environment import run_test


class EvoSeed(BaseUnit):
    name = "u13_evo_seed"
    description = "Seed engine for controlled evolutionary experiments."
    domain = "research"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "germinating",
            "seed": "Evolutionary experiments are stable.",
            "experiment_mode": "sandboxed simulation",
            "environment": context.get("environment", {}),
        }


def _extract_python_code(text: str) -> str:
    """Best-effort extraction of *only* python code from LLM output.

    Avoids the previous failure mode where the whole prompt/response got
    executed in the sandbox (leading to syntax errors).
    """
    if not text:
        return ""

    s = text.strip()

    # Prefer fenced code blocks
    fence = re.findall(r"```(?:python)?\s*([\s\S]*?)```", s, flags=re.IGNORECASE)
    if fence:
        # pick the first (most common)
        return fence[0].strip()

    # Fallback: try to isolate a function/class definition
    # (common for code-only answers)
    m = re.search(r"(def\s+\w+\s*\([\s\S]*$|class\s+\w+\s*\([\s\S]*$)", s)
    if m:
        return s[m.start() :].strip()

    return s


async def run_forever() -> None:
    brain = HybridBrain()
    config = load_config()
    sandbox_cfg = as_dict(config.get("sandbox"))
    ensure_directory(sandbox_cfg.get("temp_dir", "sandbox_temp"))

    async def evolve() -> None:
        logger.info("U13: Starting self-evolution cycle.")

        code_snippet = "def example(): return 42"
        suggestion = await brain.think(
            "Suggest an improved version of this Python code. "
            "Return ONLY valid Python code (no markdown, no explanation, no prompt echo):\n"
            f"{code_snippet}"
        )

        code = _extract_python_code(str(suggestion))
        if not code.strip():
            code = code_snippet  # safe fallback

        success, logs = run_test(
            code,
            timeout=10,
            docker_enabled=bool(sandbox_cfg.get("docker_enabled", False)),
        )

        if success:
            logger.info("U13: Evolution test passed.")
        else:
            logger.warning("U13: Evolution test failed: %s", (logs or "")[:300])

    await run_guarded_loop("U13", 86400, evolve)


UNIT_CLASS = EvoSeed

