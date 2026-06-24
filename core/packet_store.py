import threading
from typing import Any, Dict, List


class PacketStore:
    def __init__(self, maxlen: int = 100) -> None:
        self._lock = threading.Lock()
        self._packets: List[Dict[str, Any]] = []
        self.maxlen = int(maxlen)

    def add(self, pkt: Dict[str, Any]) -> None:
        with self._lock:
            self._packets.append(pkt)
            if len(self._packets) > self.maxlen:
                self._packets = self._packets[-self.maxlen :]

    def get_all(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._packets)


# Global singleton shared by units + dashboard
packet_store = PacketStore()

