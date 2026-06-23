from __future__ import annotations

import asyncio
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List

import psutil

# NOTE: pyautogui/pynput are desktop-interaction deps; keep them imported at runtime.
# If unavailable in headless environments, unit will fail gracefully.
try:
    import pyautogui 

    pyautogui.FAILSAFE = True
except Exception:  # pragma: no cover
    pyautogui = None  # type: ignore[assignment]

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus
from core.utils import logger


class _U19UnitAdapter:
    """Orchestrator adapter for U19.

    The orchestrator only calls execute(context); actual desktop operations are
    handled by run_forever() via the MessageBus channel 'pc_command'.
    """

    name = "u19_computer_controller"
    domain = "system"
    enabled = True

    def __init__(self, _config: Dict[str, Any] | None = None) -> None:
        self._controller = ComputerController()  # lazy/no-op for execute

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "unit": self.name,
            "domain": self.domain,
            "status": "ready",
            "safe_mode": bool(context.get("safe_mode", True)),
            "timestamp": context.get("timestamp_iso"),
            "details": {"note": "U19 accepts desktop commands via MessageBus channel pc_command."},
        }


UNIT_CLASS = _U19UnitAdapter


class ComputerController:

    """U19: Full Computer Controller.

    Commands are received on MessageBus channel: pc_command
    and speech is published to: speak

    Safety note:
    - Desktop control is inherently risky; ensure system safety flags upstream.
    """

    def __init__(self) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()
        self._enabled = pyautogui is not None

    # ----- Mouse & Keyboard -----
    async def mouse_move(self, x: int, y: int, duration: float = 0.5) -> str:
        if not self._enabled:
            return "Mouse control unavailable (pyautogui not installed or not supported)."
        pyautogui.moveTo(x, y, duration=duration)
        return f"Moved mouse to {x},{y}"

    async def mouse_click(self, button: str = "left") -> str:
        if not self._enabled:
            return "Mouse control unavailable (pyautogui not installed or not supported)."
        pyautogui.click(button=button)
        return f"Clicked {button} button"

    async def drag(self, x: int, y: int, duration: float = 0.5, button: str = "left") -> str:
        if not self._enabled:
            return "Drag unavailable (pyautogui not installed or not supported)."
        pyautogui.dragTo(x, y, duration=duration, button=button)
        return f"Dragged to {x},{y}"

    async def type_text(self, text: str, interval: float = 0.05) -> str:
        if not self._enabled:
            return "Keyboard typing unavailable (pyautogui not installed or not supported)."
        pyautogui.write(text, interval=interval)
        return f"Typed: {text}"

    async def press_keys(self, keys: str) -> str:
        if not self._enabled:
            return "Hotkeys unavailable (pyautogui not installed or not supported)."
        # expected format: "ctrl+alt+t" or "win+e"
        pyautogui.hotkey(*[k.strip() for k in keys.split("+") if k.strip()])
        return f"Pressed {keys}"

    # ----- Application Control -----
    async def open_app(self, app_name: str) -> str:
        # Common apps mapping (Linux)
        apps = {
            "browser": "firefox",
            "firefox": "firefox",
            "chrome": "google-chrome",
            "terminal": "gnome-terminal",
            "file manager": "nautilus",
            "code": "code",
            "calculator": "gnome-calculator",
        }
        cmd = apps.get(app_name.lower(), app_name)
        try:
            subprocess.Popen([cmd])
            return f"Opened {app_name}"
        except Exception as e:
            return f"Could not open {app_name}: {e}"

    async def close_app(self, process_name: str) -> str:
        killed = 0
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                name = (proc.info.get("name") or "").lower()
                if process_name.lower() in name:
                    proc.kill()
                    killed += 1
            except Exception:
                continue
        if killed:
            return f"Closed {process_name} ({killed} processes)"
        return f"No process named {process_name} found"

    # ----- File Operations -----
    async def find_files(self, name: str, search_path: str = "/home") -> List[str]:
        results: List[str] = []
        name_l = (name or "").lower()
        if not name_l:
            return results

        for root, _dirs, files in os.walk(search_path):
            for f in files:
                if name_l in f.lower():
                    results.append(os.path.join(root, f))
                    if len(results) >= 10:
                        return results
        return results

    async def copy_file(self, src: str, dst: str) -> str:
        try:
            subprocess.run(["cp", "-r", src, dst], check=True)
            return f"Copied {src} to {dst}"
        except Exception as e:
            return f"Copy failed: {e}"

    async def move_file(self, src: str, dst: str) -> str:
        try:
            subprocess.run(["mv", src, dst], check=True)
            return f"Moved {src} to {dst}"
        except Exception as e:
            return f"Move failed: {e}"

    async def delete_path(self, target: str) -> str:
        try:
            p = Path(target)
            if not p.exists():
                return f"Delete skipped; not found: {target}"
            if p.is_dir():
                subprocess.run(["rm", "-rf", str(p)], check=True)
            else:
                p.unlink()
            return f"Deleted {target}"
        except Exception as e:
            return f"Delete failed: {e}"

    # ----- System Info / Monitoring -----
    async def system_status(self) -> str:
        cpu = psutil.cpu_percent(interval=0.2)
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
        procs = len(psutil.pids())
        return f"CPU: {cpu}%, RAM: {ram}%, Disk: {disk}%, Procs: {procs}"

    async def list_processes(self, limit: int = 10) -> List[Dict[str, Any]]:
        limit = max(1, min(int(limit), 50))
        items: List[Dict[str, Any]] = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = proc.info
                items.append(info)
                if len(items) >= limit:
                    break
            except Exception:
                continue
        return items

    # ----- SELF-UNIT GENERATION (U19-> self-unit generation) -----
    async def create_new_unit(self, unit_id: str, description: str) -> str:
        """Generate a new god unit .py file and write it into god_units/.

        Note: dynamic registration into beb_main for immediate execution is non-trivial;
        we create the file now, and it will run on next restart.
        """

        unit_id = (unit_id or "").strip()
        if not unit_id:
            return "create_unit failed: unit_id missing"

        # Normalize to uXX_name.py style; allow caller to pass u20_xxx.
        filename = unit_id
        if not filename.endswith(".py"):
            filename = f"{filename}.py"
        if not filename.startswith("u"):
            filename = f"u{filename}"

        god_units_dir = Path(__file__).resolve().parent
        target_path = god_units_dir / filename

        prompt = f"""Write a complete, working Python module for a God Unit named {unit_id} for the Supreme Digital King system.

Description: {description}

Requirements:
- The module MUST define: async def run_forever() -> None
- It MUST create a MessageBus from core.redis_bus.MessageBus
- It MUST listen on some channel OR perform periodic tasks (your choice) and publish results to the 'speak' channel using bus.publish('speak', {{'text': ...}})
- Default behavior should be safe and non-destructive.

Implementation style:
- Use async/await where appropriate
- Include any needed imports
- No external network operations unless explicitly requested

Return ONLY the Python code (no markdown, no explanation)."""

        code = await self.brain.think(prompt)
        code = code.strip()
        # Remove markdown fences if any
        if code.startswith("```"):
            code = code[code.find("\n") + 1 :]
        if code.endswith("```"):
            code = code[: -3]
        target_path.write_text(code, encoding="utf-8")
        logger.info("U19: created unit file: %s", target_path)
        return f"Unit created: {target_path.name}. Restart beb_main to activate."

    # ----- Command Router -----
    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()
        p = params or {}

        if action == "mouse_move":
            return await self.mouse_move(int(p.get("x", 0)), int(p.get("y", 0)), float(p.get("duration", 0.5)))
        if action == "click":
            return await self.mouse_click(str(p.get("button", "left")))
        if action == "drag":
            return await self.drag(int(p.get("x", 0)), int(p.get("y", 0)), float(p.get("duration", 0.5)), str(p.get("button", "left")))
        if action == "type":
            return await self.type_text(str(p.get("text", "")), float(p.get("interval", 0.05)))
        if action == "press":
            return await self.press_keys(str(p.get("keys", "")))

        if action == "open":
            return await self.open_app(str(p.get("app", "")))
        if action == "close":
            return await self.close_app(str(p.get("process", "")))

        if action == "find":
            name = str(p.get("name", ""))
            path = str(p.get("path", "/home"))
            res = await self.find_files(name, path)
            return "[" + ", ".join(res) + "]"

        if action == "copy":
            return await self.copy_file(str(p.get("src", "")), str(p.get("dst", "")))
        if action == "move":
            return await self.move_file(str(p.get("src", "")), str(p.get("dst", "")))
        if action == "delete":
            return await self.delete_path(str(p.get("target", "")))

        if action == "system":
            return await self.system_status()
        if action == "processes":
            items = await self.list_processes(int(p.get("limit", 10)))
            return str(items)

        if action == "create_unit":
            return await self.create_new_unit(str(p.get("unit_name", p.get("unit_id", ""))), str(p.get("description", "")))

        return "Unknown pc command."


async def run_forever() -> None:
    controller = ComputerController()

    async def command_handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        params = data.get("params", {})
        if not action:
            return
        result_text = await controller.handle_command(str(action), params)
        await controller.bus.publish("speak", {"text": result_text})
        logger.info("U19: %s done.", action)

    await controller.bus.subscribe("pc_command", command_handler)


# Backward-compatible alias (some scaffolds expect listener style)
async def listener() -> None:  # pragma: no cover
    await run_forever()

