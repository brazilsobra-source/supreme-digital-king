import json
import os
import subprocess
import threading
import time
from typing import Any, Callable, Optional


class PacketSniffer:
    def __init__(self, interface: str = "eth0") -> None:
        self.interface = interface
        self.process: Optional[subprocess.Popen[str]] = None
        self._stop = threading.Event()

    def start(self, callback: Callable[[dict[str, Any]], None]) -> None:
        root = os.path.dirname(os.path.dirname(__file__))
        sniffer_path = os.path.join(root, "cpp_engine", "network_sniffer")

        if not os.path.exists(sniffer_path):
            raise FileNotFoundError(
                f"Sniffer binary not found: {sniffer_path}. Run `make` in cpp_engine/."
            )

        cmd = [sniffer_path, self.interface]
        # Start with line-buffered text output
        self.process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=os.path.join(root, "cpp_engine"),
            text=True,
            bufsize=1,
        )

        def reader() -> None:
            assert self.process is not None
            assert self.process.stdout is not None
            for line in self.process.stdout:
                if self._stop.is_set():
                    break
                line = line.strip()
                if not line:
                    continue
                try:
                    callback(json.loads(line))
                except json.JSONDecodeError:
                    # ignore non-json lines
                    continue

        threading.Thread(target=reader, daemon=True).start()

    def stop(self) -> None:
        self._stop.set()
        if self.process:
            try:
                self.process.terminate()
            except Exception:
                pass

            try:
                self.process.wait(timeout=2)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass

