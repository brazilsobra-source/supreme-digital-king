import os
import sys
import time
import subprocess

import webview


PROJECT_ROOT = "/home/love/Desktop/kali_ai_assistant/digital-king-futuristic"
DEFAULT_PORT = 8765


def _venv_python() -> str:
    # Prefer local venv python if present, otherwise fall back to system python.
    candidate = os.path.join(PROJECT_ROOT, ".venv", "bin", "python3")
    return candidate if os.path.exists(candidate) else sys.executable



def _is_port_open(port: int, host: str = "127.0.0.1") -> bool:
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        try:
            return sock.connect_ex((host, port)) == 0
        except Exception:
            return False


def start_backend(port: int) -> None:
    # Start Redis (idempotent enough for our use-case)
    try:
        subprocess.run(
            ["redis-server", "--daemonize", "yes"],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass

    # Start the full master (beb_main) which already wires units + dashboard + WS.
    # If something is already listening, skip spawning.
    if _is_port_open(port):
        return

    subprocess.Popen(
        [_venv_python(), "beb_main.py", "--no-background-units", "--dashboard-port", str(port)],
        cwd=PROJECT_ROOT,
        env=os.environ.copy(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Give FastAPI time to come up
    for _ in range(50):
        if _is_port_open(port):
            break
        time.sleep(0.1)


def main() -> None:
    port = int(os.environ.get("DIGITAL_KING_PORT", str(DEFAULT_PORT)))

    os.chdir(PROJECT_ROOT)

    start_backend(port)

    webview.create_window(
        title="👑 SUPREME DIGITAL KING",
        url=f"http://127.0.0.1:{port}/",
        width=1280,
        height=800,
        resizable=True,
    )

    webview.start()


if __name__ == "__main__":
    main()

