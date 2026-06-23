from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.utils import ensure_directory, logger
from god_units import BaseUnit, run_guarded_loop


class EduPortal(BaseUnit):
    name = "u06_edu_portal"
    description = "Learning gateway for continuous improvement."
    domain = "education"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "curating",
            "learning_tracks": ["secure coding", "automation hygiene", "incident basics"],
            "learning": "Curriculum queue is current and safe.",
        }


async def run_forever() -> None:
    brain = HybridBrain()
    lessons_dir = ensure_directory("lessons")

    async def generate_lesson() -> None:
        topic = "Python list comprehensions"
        content = await brain.think(f"Write a beginner-friendly programming lesson on {topic} in Bengali.")
        filename = Path(lessons_dir) / f"{topic.replace(' ', '_')}.md"
        filename.write_text(content, encoding="utf-8")
        logger.info("U06: Lesson generated: %s", filename)

    await run_guarded_loop("U06", 86400, generate_lesson)


UNIT_CLASS = EduPortal
