import asyncio
import subprocess
import tempfile
from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class BugBountyHunter:
    def __init__(self) -> None:
        self.brain = HybridBrain()
        self.bus = MessageBus()

    async def scan_github_repo(self, repo_url: str) -> str:
        if not repo_url:
            return "scan_repo failed: repo_url missing"

        with tempfile.TemporaryDirectory(prefix="u25_repo_") as tmp:
            # clone
            subprocess.run(["git", "clone", repo_url, tmp], check=False, capture_output=True)

            # bandit (optional)
            bandit_out = ""
            try:
                p = subprocess.run(["bandit", "-r", tmp], capture_output=True, text=True)
                bandit_out = (p.stdout or "") + (p.stderr or "")
            except Exception as exc:  # pragma: no cover
                bandit_out = f"bandit unavailable: {exc}"

            prompt = (
                "Find security vulnerabilities in this code audit output and suggest a bounty-style report:\n"
                f"{bandit_out[:3000]}"
            )
            report = await self.brain.think(prompt)
            return report

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()
        if action == "scan_repo":
            return await self.scan_github_repo(str(params.get("url", "")))
        return "Unknown bounty command."


async def run_forever() -> None:
    hunter = BugBountyHunter()

    async def handler(data: Dict[str, Any]) -> None:
        result = await hunter.handle_command(str(data.get("action")), data.get("params") or {})
        await hunter.bus.publish("speak", {"text": result})

    await hunter.bus.subscribe("bounty_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = BugBountyHunter

# Added by upgrader
async def run_dalfox(target: str):
    import subprocess
    result = subprocess.run(['dalfox', 'url', target, '--silence'], capture_output=True, text=True, timeout=300)
    return result.stdout
