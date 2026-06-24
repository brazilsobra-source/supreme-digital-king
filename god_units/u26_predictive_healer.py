import asyncio
from typing import Any, Dict, List

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class PredictiveHealer:
    """Non-destructive predictive healer.

    Previously this unit generated code and published to code:new,
    which caused a feedback loop when the model produced invalid Python
    (leading zeros like 0123).

    This version only:
    - tails /var/log/syslog (if available)
    - collects last 5 error-like lines
    - generates a short diagnosis message (no code)
    - publishes to speak

    It will NEVER publish to code:new.
    """

    def __init__(self) -> None:
        self.brain = HybridBrain()
        self.bus = MessageBus()
        self.crash_log: List[str] = []

    async def monitor_logs(self) -> None:
        import os

        log_path = "/var/log/syslog"
        if not os.path.exists(log_path):
            logger.warning("U26: %s not found; predictive healer idle.", log_path)
            while True:  # pragma: no cover
                await asyncio.sleep(60)

        proc = await asyncio.create_subprocess_exec(
            "tail",
            "-F",
            log_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )

        while True:
            line = await proc.stdout.readline()  # type: ignore[union-attr]
            if not line:
                await asyncio.sleep(0.2)
                continue

            low = line.lower()
            if b"error" in low or b"fail" in low:
                try:
                    self.crash_log.append(line.decode("utf-8", errors="ignore"))
                except Exception:
                    pass

                if len(self.crash_log) >= 5:
                    report = "\n".join(self.crash_log[-5:])

                    # Generate short diagnosis only (no code), to avoid loops.
                    diagnosis = await self.brain.think(
                        "Summarize the likely root cause and safe next steps from these log lines. "
                        "Return a short Bengali/English message only:\n" + report
                    )
                    await self.bus.publish("speak", {"text": diagnosis})
                    self.crash_log = []

            await asyncio.sleep(0.05)

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        return "PredictiveHealer is running via log monitoring (diagnosis only, no code writes)."


async def run_forever() -> None:
    healer = PredictiveHealer()
    asyncio.create_task(healer.monitor_logs())

    async def handler(data: Dict[str, Any]) -> None:
        result = await healer.handle_command(str(data.get("action")), data.get("params") or {})
        await healer.bus.publish("speak", {"text": result})

    await healer.bus.subscribe("heal_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = PredictiveHealer
