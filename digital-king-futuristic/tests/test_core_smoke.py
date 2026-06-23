"""Lightweight smoke tests for Supreme Digital King core wiring.

Goal: catch obvious import/initialization regressions without requiring
Redis, microphones, or heavyweight unit loops.

Note: if some optional dependencies are missing in your environment,
these tests may fail; keep them as a smoke gate, not a full integration suite.
"""

import pytest


def test_import_hybrid_brain():
    from core.hybrid_brain import HybridBrain  # noqa: F401


def test_import_intent_router():
    from core.intent_router import IntentRouter  # noqa: F401


def test_message_bus_local_mode():
    from core.redis_bus import MessageBus

    bus = MessageBus(use_redis=False)
    assert bus is not None

