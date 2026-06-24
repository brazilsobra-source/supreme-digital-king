from __future__ import annotations

from collections import deque
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any, Dict, Tuple

from core.utils import coerce_bool, coerce_int, ensure_directory, logger, sanitize_text, utc_now_iso


class EvoEnvironment:
    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        config = config or {}
        self.seed_mode = sanitize_text(config.get("seed_mode", "futuristic"), limit=80)
        self.max_scenarios = coerce_int(config.get("max_scenarios", 25), 25, minimum=1)
        self.docker_enabled = coerce_bool(config.get("docker_enabled"), False)
        self.temp_dir = ensure_directory(config.get("temp_dir", "sandbox_temp"))
        self._history: deque[Dict[str, Any]] = deque(maxlen=self.max_scenarios)

    def status(self) -> Dict[str, Any]:
        return {
            "seed_mode": self.seed_mode,
            "state": "initialized",
            "scenario_count": len(self._history),
            "max_scenarios": self.max_scenarios,
            "docker_enabled": self.docker_enabled,
            "temp_dir": str(self.temp_dir),
        }

    def simulate(self, scenario: str) -> Dict[str, Any]:
        clean_scenario = sanitize_text(scenario, limit=240)
        result = {
            "scenario": clean_scenario,
            "timestamp": utc_now_iso(),
            "outcome": f"{self.seed_mode} simulation complete for {clean_scenario}",
            "safety": "dry-run only",
        }
        self._history.append(result)
        return result

    def history(self) -> list[Dict[str, Any]]:
        return list(self._history)


def run_test(code: str, test_code: str = "", timeout: int = 10, docker_enabled: bool = False) -> Tuple[bool, str]:
    """Run generated Python in a constrained temp workspace.

    Docker is used only when explicitly enabled. The fallback still avoids
    mutating the project by running inside a temporary directory.
    """

    safe_timeout = max(1, int(timeout))
    with tempfile.TemporaryDirectory(prefix="digital_king_sandbox_") as temp_dir:
        test_path = Path(temp_dir) / "test.py"
        test_path.write_text(f"{code}\n\n{test_code}\n", encoding="utf-8")
        if docker_enabled:
            try:
                import docker

                client = docker.from_env()
                container = client.containers.run(
                    "python:3.12-slim",
                    command=f"timeout {safe_timeout} python /code/test.py",
                    volumes={temp_dir: {"bind": "/code", "mode": "ro"}},
                    working_dir="/code",
                    detach=True,
                    mem_limit="256m",
                    network_disabled=True,
                )
                result = container.wait(timeout=safe_timeout + 5)
                logs = container.logs().decode(errors="replace")
                container.remove(force=True)
                success = result.get("StatusCode") == 0
                logger.info("Sandbox Docker test %s", "passed" if success else "failed")
                return success, logs
            except Exception as exc:
                logger.error("Docker sandbox error: %s", exc)
                return False, str(exc)

        try:
            env = dict(os.environ)
            env.pop("PYTHONPATH", None)
            result = subprocess.run(
                [sys.executable, str(test_path)],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=safe_timeout,
                env=env,
                check=False,
            )
            output = (result.stdout or "") + (result.stderr or "")
            success = result.returncode == 0
            logger.info("Sandbox local test %s", "passed" if success else "failed")
            return success, output
        except subprocess.TimeoutExpired:
            return False, f"Timed out after {safe_timeout}s"
        except Exception as exc:
            return False, str(exc)
