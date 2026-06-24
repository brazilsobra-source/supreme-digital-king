import asyncio
from typing import Any, Dict, List

from core.redis_bus import MessageBus
from core.utils import logger


class AISwarm:
    def __init__(self) -> None:
        self.bus = MessageBus()
        self.peers: List[Dict[str, Any]] = []

    async def register_peer(self, peer_id: str, capabilities: List[str]) -> None:
        self.peers.append({"id": peer_id, "caps": capabilities})
        logger.info("U28: Swarm peer joined: %s", peer_id)

    async def delegate_task(self, task: str) -> str:
        for peer in self.peers:
            caps = peer.get("caps") or []
            if any(cap in task for cap in caps):
                await self.bus.publish(f"swarm_task_{peer['id']}", {"task": task})
                return f"Task delegated to {peer['id']}"
        return "No capable peer found."


async def run_forever() -> None:
    swarm = AISwarm()

    async def handler(data: Dict[str, Any]) -> None:
        action = (data.get("action") or "").strip()

        if action == "register":
            await swarm.register_peer(str(data.get("peer_id", "")), data.get("caps") or [])
            return

        if action == "delegate":
            result = await swarm.delegate_task(str(data.get("task", "")))
            await swarm.bus.publish("speak", {"text": result})
            return

    await swarm.bus.subscribe("swarm_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = AISwarm
