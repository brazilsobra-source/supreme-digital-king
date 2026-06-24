import asyncio
import json
from typing import Any, Dict, Optional

from core.redis_bus import MessageBus
from core.utils import logger

try:
    from p2pnetwork import Node  # type: ignore
except Exception:  # pragma: no cover
    Node = None  # type: ignore


class LearningNode(Node if Node is not None else object):  # type: ignore[misc]
    def __init__(self, host: str, port: int, callback):
        if Node is None:  # pragma: no cover
            raise RuntimeError("p2pnetwork not installed")
        super().__init__(host, port, callback)
        self.callback = callback

    def node_message(self, node, data):
        self.callback(data)


class DistributedLearner:
    def __init__(self) -> None:
        self.bus = MessageBus()
        self.node: Optional[Any] = None
        self.parameters: Dict[str, float] = {}

    async def start_node(self, host: str = "0.0.0.0", port: int = 65432) -> str:
        if Node is None:
            return "Distributed learning unavailable (p2pnetwork not installed)."
        if self.node is not None:
            return "Node already running."

        self.node = LearningNode(host, port, self._on_receive)
        await asyncio.to_thread(self.node.start)
        logger.info("U24: P2P node started on %s:%s", host, port)
        return f"P2P node started on {host}:{port}"

    def _on_receive(self, data: Any) -> None:
        try:
            params = json.loads(data)
            for k, v in params.items():
                if k in self.parameters:
                    self.parameters[k] = (self.parameters[k] + v) / 2
                else:
                    self.parameters[k] = v
            logger.info("U24: Model parameters updated from peer.")
        except Exception:
            return

    async def share_parameters(self, peer_host: str, peer_port: int) -> str:
        if self.node is None:
            return "Node not running."

        def _send() -> None:
            try:
                self.node.connect_to_node(peer_host, peer_port)
                self.node.send_to_nodes(json.dumps(self.parameters))
            except Exception:
                return

        await asyncio.to_thread(_send)
        return f"Parameters shared with {peer_host}:{peer_port}"

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()

        if action == "start":
            return await self.start_node(
                str(params.get("host", "0.0.0.0")),
                int(params.get("port", 65432)),
            )

        if action == "share":
            return await self.share_parameters(
                str(params.get("peer_host", "")),
                int(params.get("peer_port", 0)),
            )

        return "Unknown distributed command."


async def run_forever() -> None:
    learner = DistributedLearner()

    async def handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        result = await learner.handle_command(str(action), data.get("params") or {})
        await learner.bus.publish("speak", {"text": result})

    await learner.bus.subscribe("distributed_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = DistributedLearner
