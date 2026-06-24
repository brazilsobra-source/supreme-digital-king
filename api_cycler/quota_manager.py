from __future__ import annotations

import threading
import time
from collections import defaultdict
from typing import Any, Dict

from core.utils import as_dict, coerce_int, load_config, logger


class QuotaManager:
    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        full_config = load_config()
        self.config = config or as_dict(full_config.get("api_cycler"))
        self.keys = as_dict(full_config.get("free_api_keys"))
        self.max_requests = coerce_int(
            self.config.get("max_requests_per_window", self.config.get("max_requests", 1000)),
            1000,
            minimum=1,
        )
        self.reset_interval = coerce_int(self.config.get("reset_interval_seconds", 3600), 3600, minimum=1)
        self._count = 0
        self._denied = 0
        self._window_start = time.time()
        self._lock = threading.Lock()
        self.usage: dict[str, list[float]] = defaultdict(list)
        self.key_index: dict[str, int] = defaultdict(int)

    def _reset_if_needed(self) -> None:
        now = time.time()
        if now - self._window_start >= self.reset_interval:
            self._window_start = now
            self._count = 0
            self._denied = 0

    def allow(self, cost: int = 1) -> bool:
        cost = max(1, int(cost))
        with self._lock:
            self._reset_if_needed()
            if self._count + cost <= self.max_requests:
                self._count += cost
                return True
            self._denied += 1
            return False

    def get_key(self, service: str) -> str:
        keys = self.keys.get(service, [])
        if not keys:
            raise KeyError(f"No API keys configured for {service}")
        idx = self.key_index[service] % len(keys)
        self.key_index[service] += 1
        self.usage[service].append(time.time())
        logger.info("API key selected for %s: index %s", service, idx)
        return str(keys[idx])

    def status(self) -> Dict[str, Any]:
        with self._lock:
            self._reset_if_needed()
            reset_at = self._window_start + self.reset_interval
            return {
                "max_requests": self.max_requests,
                "used": self._count,
                "remaining": max(0, self.max_requests - self._count),
                "denied": self._denied,
                "reset_interval_seconds": self.reset_interval,
                "reset_in_seconds": max(0, round(reset_at - time.time(), 2)),
                "services": sorted(self.keys.keys()),
            }
