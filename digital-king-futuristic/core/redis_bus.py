from __future__ import annotations

"""Redis-compatible event buses with safe in-process fallback."""

import asyncio
import json
import threading
from collections import defaultdict, deque
from typing import Any, Awaitable, Callable, Deque, Dict, List

from core.utils import logger, safe_json_dumps, utc_now_iso

try:
    import redis.asyncio as aioredis
except ModuleNotFoundError:  # pragma: no cover - depends on optional install state
    aioredis = None  # type: ignore[assignment]


class RedisBus:
    """Synchronous in-process bus used by the dashboard/orchestrator."""

    def __init__(self, history_limit: int = 100) -> None:
        self._subs: Dict[str, List[Callable[[Dict[str, Any]], Any]]] = {}
        self._history: Deque[Dict[str, Any]] = deque(maxlen=max(1, history_limit))
        self._lock = threading.RLock()

    def publish(self, topic: str, payload: Dict[str, Any]) -> None:
        event = {
            "topic": topic,
            "payload": payload,
            "timestamp": utc_now_iso(),
        }
        with self._lock:
            self._history.append(event)
            handlers = list(self._subs.get(topic, [])) + list(self._subs.get("*", []))
        for handler in handlers:
            try:
                handler(event)
            except Exception as exc:
                logger.debug("RedisBus handler failed: %s", exc)

    def subscribe(self, topic: str, handler: Callable[[Dict[str, Any]], Any]) -> Callable[[], None]:
        with self._lock:
            self._subs.setdefault(topic, []).append(handler)

        def unsubscribe() -> None:
            with self._lock:
                handlers = self._subs.get(topic, [])
                if handler in handlers:
                    handlers.remove(handler)

        return unsubscribe

    def history(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._history)


class _AsyncMemoryBroker:
    def __init__(self) -> None:
        self.channels: Dict[str, list[asyncio.Queue[Dict[str, Any]]]] = defaultdict(list)
        self.lock = asyncio.Lock()

    async def publish(self, channel: str, payload: Dict[str, Any]) -> None:
        async with self.lock:
            queues = list(self.channels.get(channel, []))
        for queue in queues:
            await queue.put(payload)

    async def subscribe(self, channel: str) -> asyncio.Queue[Dict[str, Any]]:
        queue: asyncio.Queue[Dict[str, Any]] = asyncio.Queue()
        async with self.lock:
            self.channels[channel].append(queue)
        return queue

    async def unsubscribe(self, channel: str, queue: asyncio.Queue[Dict[str, Any]]) -> None:
        async with self.lock:
            if queue in self.channels.get(channel, []):
                self.channels[channel].remove(queue)



# Ensure all MessageBus instances share the same in-memory broker fallback.
_MEMORY_BROKER = _AsyncMemoryBroker()



class MessageBus:
    """Async Redis pub/sub facade.

    If Redis or the Python client is unavailable, it falls back to an in-memory
    broker so unit code can still run during local development and tests.
    """

    def __init__(self, host: str = "localhost", port: int = 6379, *, use_redis: bool = True) -> None:
        self.host = host
        self.port = int(port)
        self.use_redis = use_redis and aioredis is not None
        self.redis = aioredis.Redis(host=host, port=port, decode_responses=True) if self.use_redis else None

    async def publish(self, channel: str, data: Dict[str, Any]) -> None:
        payload = dict(data)
        payload.setdefault("timestamp", utc_now_iso())
        if self.redis is not None:
            try:
                await self.redis.publish(channel, safe_json_dumps(payload))
                return
            except Exception as exc:
                logger.warning("Redis publish failed; using memory bus: %s", exc)
                self.redis = None
        await _MEMORY_BROKER.publish(channel, payload)

    async def subscribe(
        self,
        channel: str,
        callback: Callable[[Dict[str, Any]], Awaitable[None] | None],
    ) -> None:
        if self.redis is not None:
            try:
                pubsub = self.redis.pubsub()
                await pubsub.subscribe(channel)
                async for msg in pubsub.listen():
                    if msg.get("type") == "message":
                        await self._deliver(callback, json.loads(msg["data"]))
                return
            except Exception as exc:
                logger.warning("Redis subscribe failed; using memory bus: %s", exc)
                self.redis = None

        queue = await _MEMORY_BROKER.subscribe(channel)
        try:
            while True:
                await self._deliver(callback, await queue.get())
        finally:
            await _MEMORY_BROKER.unsubscribe(channel, queue)

    async def close(self) -> None:
        if self.redis is not None:
            await self.redis.aclose()

    async def _deliver(
        self,
        callback: Callable[[Dict[str, Any]], Awaitable[None] | None],
        payload: Dict[str, Any],
    ) -> None:
        try:
            result = callback(payload)

            # Most common case: callback is async and returns a coroutine object.
            if result is None:
                return

            if asyncio.iscoroutine(result):
                await result
                return

            # Some wrappers return coroutine-like objects (implements __await__).
            awaitable = getattr(result, "__await__", None)
            if awaitable is not None:
                await result  # type: ignore[misc]
                return

            # If callback returned something unexpected, do not silently drop it
            # (helps catch future wiring mistakes).
            logger.debug(
                "Bus callback returned non-awaitable value of type %s; ignoring.",
                type(result).__name__,
            )
        except Exception as exc:
            logger.error("Bus callback error: %s", exc)
