import asyncio

from core.redis_bus import MessageBus, RedisBus


def test_redisbus_publish_and_subscribe_sync():
    bus = RedisBus(history_limit=10)
    received = []

    def cb(evt):
        received.append(evt)

    unsub = bus.subscribe("topic-a", cb)
    bus.publish("topic-a", {"x": 1})
    assert len(received) == 1
    assert received[0]["topic"] == "topic-a"
    assert received[0]["payload"]["x"] == 1

    unsub()
    bus.publish("topic-a", {"x": 2})
    assert len(received) == 1  # unchanged


def test_memory_bus_publish_and_subscribe_single_message():
    bus = MessageBus(use_redis=False)
    received = []
    event = asyncio.Event()

    async def cb(payload):
        received.append(payload)
        if payload.get("hello") == "world":
            event.set()

    async def runner():
        sub_task = asyncio.create_task(bus.subscribe("topic-a", cb))
        try:
            # Give subscribe a tick to register queue on in-memory broker
            await asyncio.sleep(0.01)
            await bus.publish("topic-a", {"hello": "world"})
            await asyncio.wait_for(event.wait(), timeout=1.0)
            assert any(evt.get("hello") == "world" for evt in received)
        finally:
            sub_task.cancel()
            try:
                await sub_task
            except asyncio.CancelledError:
                pass

    asyncio.run(runner())


def test_memory_bus_callback_can_be_sync():
    bus = MessageBus(use_redis=False)
    received = []
    event = asyncio.Event()

    def sync_cb(payload):
        received.append(payload)
        if payload.get("n") == 42:
            event.set()

    async def runner():
        sub_task = asyncio.create_task(bus.subscribe("topic-b", sync_cb))
        try:
            await asyncio.sleep(0.01)
            await bus.publish("topic-b", {"n": 42})
            await asyncio.wait_for(event.wait(), timeout=1.0)
            assert any(evt.get("n") == 42 for evt in received)
        finally:
            sub_task.cancel()
            try:
                await sub_task
            except asyncio.CancelledError:
                pass

    asyncio.run(runner())
