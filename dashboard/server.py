import asyncio
import os
import random
import psutil
import subprocess
from pathlib import Path
from typing import Any, Dict


import uvicorn
from fastapi import FastAPI, WebSocket, File, UploadFile, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

# Avoid importing project-level core at dashboard runtime to keep the dashboard
# runnable even when optional deps are missing.
# (beb_main.py may import core elsewhere; this file should not hard-fail.)
try:
    from core.utils import load_config  # type: ignore
except Exception:  # pragma: no cover
    load_config = None  # type: ignore


app = FastAPI()
config: Dict[str, Any] = {}
try:
    config = load_config()
except Exception:
    config = {}

STATIC_DIR = Path(__file__).resolve().parent / "static"
# Serve all dashboard static assets from /static/*
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
# Also expose /assets/* because Vite builds use absolute /assets/... paths in index.html
app.mount("/assets", StaticFiles(directory=str(STATIC_DIR / "assets")), name="assets")



# ---------------- Data generators ----------------

def get_bio_data() -> Dict[str, Any]:
    return {
        "heart_rate": random.randint(68, 85),
        "stress_index": random.randint(1, 10),
        "bio_sync": round(random.uniform(97.5, 99.9), 1),
        "neural_profile": "Operator Alpha-7",
        "synaptic_flow": random.choice(["ACTIVE", "FOCUSED", "ENHANCED"]),
        "crystal_dynamics": round(random.uniform(70.0, 85.0), 1),
    }


def get_system_metrics() -> Dict[str, Any]:
    return {
        "cpu": psutil.cpu_percent(interval=0.5),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage("/").percent,
        "net_sent": psutil.net_io_counters().bytes_sent,
        "net_recv": psutil.net_io_counters().bytes_recv,
        "data_throughput": round(random.uniform(1.5, 25.0), 1),
        "encryption_level": random.choice([9, 10, 11, 12]),
    }


def get_global_data() -> Dict[str, Any]:
    return {
        "satellites_active": random.randint(100, 500),
        "global_power_usage": round(random.uniform(800, 1200), 1),
        "friendly_nodes": 12,
        "target_lat": 55.40,
        "target_lon": 42.00,
    }


def get_swarm_status() -> list[Dict[str, Any]]:
    return [
        {"agent_id": f"swarm-{i}", "status": random.choice(["active", "idle", "scanning"])}
        for i in range(5)
    ]


def get_task_matrix() -> list[Dict[str, Any]]:
    return [
        {"name": "Quantum Key Gen", "status": "RUNNING"},
        {"name": "Neural Sync", "status": "ACTIVE"},
        {"name": "Blockchain Audit", "status": "PENDING"},
        {"name": "AI Self-Optimize", "status": "ACTIVE"},
    ]


# ---------------- WebSocket ----------------


# ---- Optional real integration via orchestrator cycle history ----
# This keeps the dashboard running even if core/orchestrator wiring fails.
_orchestrator_latest: Dict[str, Any] | None = None
_orchestrator_ready = False


def _safe_start_orchestrator() -> None:
    global _orchestrator_latest, _orchestrator_ready
    if _orchestrator_ready:
        return

    try:
        from core.utils import load_config as _load_config  # type: ignore
        from core.orchestrator import build_orchestrator  # type: ignore

        cfg = _load_config()
        orch = build_orchestrator(cfg)

        def _on_cycle(event: Dict[str, Any]) -> None:
            global _orchestrator_latest
            # event shape: {topic/payload?} for RedisBus
            payload = event.get("payload") if isinstance(event, dict) else None
            if isinstance(payload, dict) and payload.get("units") is not None:
                _orchestrator_latest = payload


        orch.subscribe(_on_cycle)

        import threading

        def _run() -> None:
            orch.start()

        threading.Thread(target=_run, daemon=True).start()
        _orchestrator_ready = True
        print("✅ Orchestrator integration enabled for dashboard WS")
    except Exception as e:
        _orchestrator_ready = False
        print("⚠️ Orchestrator integration disabled:", e)


def _build_frontend_payload_fallback() -> Dict[str, Any]:
    # Keep current mock shape for bio/system.
    # Also provide Phase-2 UI topics: forge + nova so Screen2/Screen3 render live.
    global_data = get_global_data()

    # --- Screen2: Forge ---
    forge_temp = random.randint(9500, 10500)
    forge_core = random.randint(80, 95)
    shield_grid = random.randint(95, 100)
    reserve_power = random.randint(70, 85)

    forge = {
        "weapon": {
            "eta": f"00:{random.randint(10, 59):02d}",
            "progress": random.randint(60, 98),
            "type": random.choice(["রেলগান", "পালস-ড্রাইভ", "প্লাজমা-স্ট্রাইক", "কোয়ান্টাম-শ্যাটার"]),
        },
        "suit": {
            "eta": f"00:{random.randint(5, 45):02d}",
            "progress": random.randint(40, 90),
            "integrity": random.randint(80, 100),
        },
        "drone": {
            "eta": f"01:{random.randint(0, 59):02d}",
            "progress": random.randint(20, 85),
            "count": random.randint(10, 100),
        },
        "graphics": {
            "renderTime": random.choice(["৩ মিনিট", "৬ মিনিট", "৮ মিনিট", "৯ মিনিট"]),
            "progress": random.randint(70, 99),
            "fps": random.randint(90, 160),
        },
        "matter": {
            "status": random.choice(["সক্রিয়", "চার্জিং", "সিংক্রোনাইজিং", "স্থিতিশীল"]),
            "titanium": random.randint(70, 100),
            "graphene": random.randint(50, 95),
        },
    }

    metrics_enriched = get_system_metrics() | {
        "elevatorCargo": random.randint(1000, 5000),
        "elevatorProgress": random.randint(40, 95),
        "thermal": {
            "intake": random.randint(4500, 6500),
            "heatIndex": random.randint(3800, 4500),
            "conversion": round(random.uniform(99.8, 99.99), 2),
            "thrust": random.randint(900, 1400),
            "tempDrop": round(random.uniform(0.0005, 0.002), 4),
        },
        "timeseries": [round(random.uniform(0.8, 15), 1) for _ in range(4)],
        "forgeTemp": forge_temp,
        "forgeCore": forge_core,
        "assemblyLine": random.randint(90, 100),
        "shieldGrid": shield_grid,
        "reservePower": reserve_power,
        "activeSatellites": random.randint(8000, 8500),
        # Dark matter energy
        "darkMatter": round(random.uniform(0.01, 0.05), 2),
        "darkOutput": round(random.uniform(0.8, 1.5), 1),
    }

    # --- Screen3: Nova ---
    nova = { 

        "weapon": {
            "eta": f"00:{random.randint(10, 59):02d}",
            "progress": random.randint(60, 98),
            "type": random.choice(["রেলগান", "পালস-ড্রাইভ", "প্লাজমা-স্ট্রাইক", "কোয়ান্টাম-শ্যাটার"]),
        },
        "suit": {
            "eta": f"00:{random.randint(5, 45):02d}",
            "progress": random.randint(40, 90),
            "integrity": random.randint(80, 100),
        },
        "drone": {
            "eta": f"01:{random.randint(0, 59):02d}",
            "progress": random.randint(20, 85),
            "count": random.randint(10, 100),
        },
        "graphics": {
            "renderTime": random.choice(["৩ মিনিট", "৬ মিনিট", "৮ মিনিট", "৯ মিনিট"]),
            "progress": random.randint(70, 99),
            "fps": random.randint(90, 160),
        },
        "matter": {
            "status": random.choice(["সক্রিয়", "চার্জিং", "সিংক্রোনাইজিং", "স্থিতিশীল"]),
            "titanium": random.randint(70, 100),
            "graphene": random.randint(50, 95),
        },
    }

    # --- Screen3: Nova ---
    nova = {
        "globalTemp": random.randint(4050, 4350),
        "coolingRate": round(random.uniform(-0.08, 0.03), 3),
        "heatCapture": {
            "intake": random.randint(4500, 6500),
            "efficiency": round(random.uniform(98.0, 99.99), 2),
            "thrust": random.randint(900, 1400),
        },
        "bike": {
            "fuelLevel": random.randint(0, 100),
            "range": random.choice(["∞ (যতক্ষণ পৃথিবী গরম)", "৩৬ ঘণ্টা", "অবিরাম-লুপ"]),
            "status": random.choice(["হোলো-রেডি ✅", "টেস্ট-১ পাস ✅", "থার্মাল স্টেবল", "ড্রিফট ক্যালিব্রেট হচ্ছে..." ]),
        },
        "atmosphere": {
            "stormActive": random.choice([True, False]),
            "alienSignal": random.choice(["স্বাভাবিক", "সংকেত সনাক্ত", "উল্কাপাত আসন্ন", "ডিপ-ওশন সাড়া"]),
        },
    }

    # --- Screen4: Temporal Echo ---
    temporal = {
        "currentYear": random.choice([2026, 2030, 2050, 2100]),
        "techDiscovery": random.choice([
            "থার্মাল বাইক বিশ্বব্যাপী ব্যবহৃত (পেট্রল ০%)",
            "পুরো পৃথিবী ৫°সে ঠান্ডা (এই ল্যাবের কৃতিত্ব)",
            "মানব সভ্যতা টাইপ-১ সভ্যতায় উত্তীর্ণ",
            "কৃত্রিম সাধারণ বুদ্ধিমত্তা (AGI) আত্মপ্রকাশ",
        ]),
        "paradoxStatus": random.choice(["স্থির", "সম্ভাব্য", "সমাধানযোগ্য"]),
        "timelineBranches": random.randint(500, 1000),
        "consciousnessBackup": random.choice(["সংরক্ষিত", "আপলোড চলছে", "প্রস্তুত"]),
        # Keep compatibility with Screen4 UI that previously used richer shape
        "timeline": [
            {"year": 2026, "event": "Temporal Echo initialized", "color": "#FFD700"},
            {"year": 2030, "event": "Signals aligned (best-effort)", "color": "#06F7F7"},
            {"year": 2050, "event": "Consciousness steady", "color": "#A855F7"},
        ],
        "futureTech": ["Quantum", "Neural Link", "Space Elevation"],
        "whatIf": {"query": "What if the engine stalls?", "result": "Fallback guardians will recover within safe bounds."},
        "timeDilation": 1.0,
        "multiverse": [{"id": 1, "name": "Epoch-Alpha", "status": "stable"}],
        "consciousness": {"uploaded": False, "avatarName": "Omni-Placeholder"},
    }

    # --- Screen5: Omni-Essence ---
    omni = {
        "matter": {
            "titanium": random.randint(90, 100),
            "graphene": random.randint(80, 99),
            "darkFlux": round(random.uniform(0.01, 0.05), 2),
            # compatibility key (some UI may use dark_matter)
            "dark_matter": round(random.uniform(0.01, 0.05), 2),
        },
        "dna": {
            "human": random.choice([["Homo sapiens"], ["Homo sapiens", "Neanderthal"]]),
            "alien": random.choice([["Proxima-B"], ["Sirius-X"], ["Proxima-B", "Sirius-X"]]),
            "ancient": random.choice(["unknown", "ancient DNA", "ω-archive"]),
        },
        "sourceCode": {"gravity": 6.674, "lightSpeed": 299792, "editable": True},
        "godQuery": {"input": "Meaning?", "output": "You define it."},
        "storage": {"used": f"{random.uniform(10.1, 19.8):.1f} TB", "total": "∞"},
        "portal": {"coordinates": "5.5°N, 42.0°E", "status": random.choice(["ready", "warming", "ready"])} ,
    }

    return {
        "metrics": metrics_enriched,
        "health": {f"U{i:02d}": round(random.uniform(95, 100), 1) for i in range(1, 43)},
        "target": {
            "price": round(random.uniform(12.5, 19.9), 2),
            "lat": global_data["target_lat"],
            "lon": global_data["target_lon"],
            "name": "Alpha Nexus",
        },
        "bio": get_bio_data(),
        "tasks": get_task_matrix(),
        "cognition_engine": "GENESIS v7.1",
        "sim": {"era": random.choice(["Iron Age", "Steam Age", "AI Era"])},
        "quantum_unified": "ACTIVE",
        "global": {
            "satellites_active": global_data["satellites_active"],
            "global_power_usage": global_data["global_power_usage"],
            "friendly_nodes": global_data["friendly_nodes"],
        },
        "swarm": get_swarm_status(),
        "events": [{"timestamp": "2026-05-27T12:00", "message": "Phase 2 activated"}],
        "command_log": list(command_log),
        "packets": (packet_store.get_all()[-20:] if packet_store is not None else []),

        # Phase 2 topics for frontend
        "forge": forge,
        "nova": nova,
        "temporal": temporal,
        "omni": omni,
    }


def _extract_temporal_omni_from_orchestrator(cycle: Dict[str, Any] | None) -> Dict[str, Any]:
    """Minimal best-effort mapping from unit.execute() results.

    NOTE: Most units return control/status/strings, not structured metrics.
    UI already has fallback values; so we only fill fields we can infer safely.
    """
    if not isinstance(cycle, dict):
        return {}

    units = cycle.get("units")
    if not isinstance(units, list):
        return {}

    omni_unit = next((u for u in units if isinstance(u, dict) and u.get("unit") in {"u36_omniscient_brain", "u42_system_health", "u36_omniscient_brain"}), None)
    # We don't have structured omni in current unit implementations; use u42 as a proxy for health/speaks.

    # Temporal: use u09 reply/trend if present.
    temporal: Dict[str, Any] = {
        "timeline": [
            {"year": 2026, "event": "Temporal Echo initialized", "color": "#FFD700"},
            {"year": 2030, "event": "Signals aligned (best-effort)", "color": "#06F7F7"},
            {"year": 2050, "event": "Consciousness steady", "color": "#A855F7"},
        ],
        "futureTech": ["Quantum", "Neural Link", "Space Elevation"],
        "whatIf": {"query": "What if the engine stalls?", "result": "Fallback guardians will recover within safe bounds."},
        "timeDilation": 1.0,
        "multiverse": [{"id": 1, "name": "Epoch-Alpha", "status": "stable"}],
        "consciousness": {"uploaded": False, "avatarName": "Omni-Placeholder"},
    }

    omni: Dict[str, Any] = {
        "matter": {"titanium": 100, "graphene": 85, "darkFlux": 0.01},
        "dna": {"human": ["Homo sapiens"], "alien": ["Proxima-B"], "ancient": "unknown"},
        "sourceCode": {"gravity": 6.674, "lightSpeed": 299792, "editable": True},
        "godQuery": {"input": "Meaning?", "output": "You define it."},
        "storage": {"used": "12.4 TB", "total": "∞"},
        "portal": {"coordinates": "5.5°N, 42.0°E", "status": "ready"},
    }

    # Best-effort overrides from unit outputs when available
    for u in units:
        if not isinstance(u, dict):
            continue
        unit_name = u.get("unit") or u.get("name")
        if unit_name == "u09_trend_prophet":
            reply = u.get("reply") or u.get("message")
            if isinstance(reply, str) and reply.strip():
                temporal["whatIf"]["result"] = reply[:160]
        if unit_name == "u42_system_health":
            reply = u.get("reply") or u.get("message")
            if isinstance(reply, str) and reply.strip():
                omni["godQuery"]["output"] = reply[:160]

    return {"temporal": temporal, "omni": omni}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    _safe_start_orchestrator()

    # Phase 6 (safe): allowlisted-only command execution.
    SAFE_COMMANDS: Dict[str, str] = {
        "echo": "echo",
        "uptime": "uptime",
        "whoami": "whoami",
        "ls": "ls -la",
        "pwd": "pwd",
        "date": "date",
        "hostname": "hostname",
        "python_version": "python3 -V",
        "disk_usage": "df -h /home",
    }

    try:
        while True:
            # 1) Non-blocking command handling (if the client sent something)
            #    We use receive_text with a small timeout by polling with asyncio.wait_for.
            try:
                msg_task = asyncio.create_task(websocket.receive_text())
                message = await asyncio.wait_for(msg_task, timeout=0.01)
                # If we timed out, wait_for raises TimeoutError below.

                if isinstance(message, str) and message.startswith("CMD:"):
                    body = message[4:].strip()
                    if not body:
                        await websocket.send_text("RESULT:❌ empty command")
                    else:
                        # Format: "CMD:<key>" OR "CMD:<key>|<args>".
                        if "|" in body:
                            key, args = body.split("|", 1)
                        else:
                            key, args = body, ""
                        key = key.strip()
                        args = args.strip()

                        allowed = SAFE_COMMANDS.get(key)
                        if not allowed:
                            await websocket.send_text(f"RESULT:❌ unauthorized command: {key}")
                        else:
                            # For safety, only allow arguments for echo.
                            if key != "echo":
                                args = ""

                            full_cmd = f"{allowed} {args}".strip()
                            proc = await asyncio.create_subprocess_shell(
                                full_cmd,
                                stdout=asyncio.subprocess.PIPE,
                                stderr=asyncio.subprocess.PIPE,
                            )
                            stdout, stderr = await proc.communicate()
                            out_text = (stdout.decode(errors="replace") + stderr.decode(errors="replace")).strip()
                            if not out_text:
                                out_text = "✅ command completed (no output)"
                            await websocket.send_text(f"RESULT:{out_text[:4096]}")
            except asyncio.TimeoutError:
                # no incoming command this tick
                pass
            except Exception:
                # ignore command channel errors; continue sending telemetry
                pass

            # 2) Telemetry payload to drive UI
            payload = _build_frontend_payload_fallback()

            if _orchestrator_ready:
                try:
                    real_cycle = _orchestrator_latest
                    payload.update(_extract_temporal_omni_from_orchestrator(real_cycle))
                except Exception:
                    # Never break websocket.
                    pass

            await websocket.send_json(payload)
            await asyncio.sleep(2)
    except Exception as e:
        print("WS error:", e)




# ---------------- Core / shared endpoints ----------------

from collections import deque

try:
    from core.packet_store import packet_store  # type: ignore
except Exception:  # pragma: no cover
    packet_store = None  # type: ignore

command_log: deque[Dict[str, Any]] = deque(maxlen=20)




@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok"}


@app.get("/status")
def status() -> Dict[str, Any]:
    return {
        "dashboard": "running",
        "command_log_len": len(command_log),
    }


@app.get("/events")
def events() -> Dict[str, Any]:
    # SSE placeholder for compatibility with existing README.
    # Full SSE wiring can be added if needed.
    return {"events": [e for e in list(command_log)]}


@app.post("/api/command")
async def execute_command(cmd: dict) -> Dict[str, Any]:

    command = cmd.get("command", "")
    force_run = bool(cmd.get("force_run"))

    # Power-algorithm routing: allow these commands even without shell execution.
    # They must trigger existing unit listeners via MessageBus channels.
    # For safety, we still require force_run=true for these actions.
    if not force_run:
        return {"output": f"[SIMULATED] '{command}' executed. Use force_run=true for authorized tasks."}

    # --- RedisBus/MESSAGE routing (MessageBus fallback works too) ---
    try:
        from core.redis_bus import MessageBus  # type: ignore

        bus = MessageBus()

        def _publish(channel: str, payload: Dict[str, Any]) -> None:
            # publish is async; we await below
            return

        action = str(command).strip().lower()

        # Futurist Engine (U41)
        if action in {"optimize", "quantum_optimize", "forecast", "future_forecast"}:
            if action == "optimize":
                payload = {"action": "optimize"}
            else:
                payload = {"action": "forecast", "data": cmd.get("data") or [1, 2, 3, 4, 5, 6, 7], "periods": cmd.get("periods") or 7}
            await bus.publish("futurist_command", payload)
            return {"output": "U41 Futurist Engine triggered", "published": {"channel": "futurist_command", "payload": payload}}

        # Self Learning (U21)
        if action in {"learn", "recall"}:
            if action == "learn":
                payload = {"action": "learn", "question": cmd.get("question") or "", "answer": cmd.get("answer") or ""}
            else:
                payload = {"action": "recall", "question": cmd.get("question") or ""}
            await bus.publish("learn_command", payload)
            return {"output": "U21 Self Learning triggered", "published": {"channel": "learn_command", "payload": payload}}

        # RL Swarm (U28)
        if action in {"train_agent", "act"}:
            if action == "train_agent":
                payload = {"action": "train", "steps": cmd.get("steps") or 10000}
            else:
                payload = {"action": "act", "observation": cmd.get("observation") or [0, 0, 0, 0]}
            await bus.publish("swarm_command", payload)
            return {"output": "U28 AI Swarm triggered", "published": {"channel": "swarm_command", "payload": payload}}

        # --- Simulation-safe commands below (existing behavior) ---
        # If command isn't one of the known power-algorithms, fall back to shell.

    except Exception as routing_exc:
        command_log.append({"cmd": command, "output": f"ROUTING ERROR: {routing_exc}"[:200]})
        return {"error": str(routing_exc)}

    # If we got here and command isn't a known routed command: do shell execution.
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        output = result.stdout
        resp = {"output": output, "error": result.stderr, "exit_code": result.returncode}
        command_log.append({"cmd": command, "output": (output or "")[:200]})
        return resp
    except Exception as e:
        command_log.append({"cmd": command, "output": f"ERROR: {e}"[:200]})
        return {"error": str(e)}




@app.post("/api/analyze_image")
async def analyze_image(file: UploadFile = File(...)) -> Dict[str, Any]:
    return {
        "status": "success",
        "image_name": file.filename,
        "description": "Image analysis simulation. Replace with real AI vision.",
        "details": {},
    }


@app.post("/api/ai/chat")
async def ai_chat(request: Request) -> Dict[str, Any]:
    payload = await request.json()
    prompt = (payload or {}).get("prompt") or (payload or {}).get("question") or ""

    # Real-ish integration: call HybridBrain if available.
    try:
        from core.hybrid_brain import HybridBrain  # type: ignore

        brain = HybridBrain()
        response_text = brain.think(prompt)

        # HybridBrain.think may be sync or async.
        if asyncio.iscoroutine(response_text):
            response_text = await response_text

        if not isinstance(response_text, str):
            response_text = str(response_text)

        return {"response": response_text}

    except Exception as e:
        # Never break dashboard; keep a deterministic fallback.
        return {"response": f"Fallback answer (HybridBrain unavailable): {prompt}. Error: {e}"}





@app.post("/api/weapon/export")
def export_stl(data: dict) -> Dict[str, Any]:
    return {"status": "stl_exported", "file": "/static/models/weapon.stl"}


@app.get("/api/file/{path:path}")
def read_file(path: str) -> Dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return {"content": f.read()}
    except Exception as e:
        return {"error": "File not found", "details": str(e)}


# ---------------- Phase 2 stubs (Ultimate Power) ----------------


@app.get("/api/satellite/{norad_id}")
def satellite_data(norad_id: int) -> Dict[str, Any]:
    return {
        "norad_id": norad_id,
        "lat": 55.4 + random.uniform(-0.5, 0.5),
        "lon": 42.0 + random.uniform(-0.5, 0.5),
        "alt": random.randint(400, 600),
    }


@app.post("/api/voice/clone")
def clone_voice(sample: UploadFile = File(...)) -> Dict[str, Any]:
    return {"status": "cloned", "message": f"Voice profile for {sample.filename} created (simulated)."}


@app.get("/api/finance/portfolio")
def get_portfolio() -> Dict[str, Any]:
    return {
        "stocks": [{"symbol": "AAPL", "value": 150.25}],
        "crypto": [{"coin": "BTC", "value": 68000}],
        "forex": [{"pair": "EURUSD", "rate": 1.09}],
        "nft": [{"name": "BoredApe", "floor": 34.5}],
    }


@app.post("/api/cyber/redteam")
def redteam_scan(target: str) -> Dict[str, Any]:
    return {"target": target, "vulnerabilities": ["XSS", "SQLi"], "simulation": True}



@app.get("/api/darkweb/scan")
def darkweb_scan() -> Dict[str, Any]:
    return {"leaks": [], "status": "No leaks found (simulated). Add Tor/API for real."}


@app.post("/api/zeroday/generate")
def generate_exploit(software: str = "nginx") -> Dict[str, Any]:
    return {"exploit": f"Simulated exploit for {software}", "risk": "Demo only"}


@app.post("/api/robot/command")
def robot_command(device: str = "drone1", action: str = "takeoff") -> Dict[str, Any]:
    return {"device": device, "action": action, "status": "Simulated"}


@app.get("/api/bci/status")
def bci_status() -> Dict[str, Any]:
    return {"attention": random.randint(40, 80), "meditation": random.randint(30, 70), "simulation": True}


@app.post("/api/quantum/run")
def quantum_run(circuit: dict | None = None) -> Dict[str, Any]:
    return {"result": "00", "counts": {"00": 512, "11": 512}, "simulation": True}


@app.post("/api/swarm/spawn")
def spawn_swarm(count: int = 1) -> Dict[str, Any]:
    return {"spawned": count, "message": "Docker/K8s required for real deployment."}


@app.post("/api/evolve/apply")
def apply_evolution() -> Dict[str, Any]:
    return {"status": "evolved", "note": "Genetically improved module (simulated)."}


@app.post("/api/dsl/evaluate")
def evaluate_dsl(code: str = "print('hello')") -> Dict[str, Any]:
    return {"output": f"DSL code '{code}' executed (simulated)."}


@app.get("/api/predict/timeseries")
def predict_timeseries() -> Dict[str, Any]:
    return {"forecast": [random.uniform(1, 100) for _ in range(10)], "model": "LSTM (simulated)"}


@app.get("/api/metaverse/room")
def metaverse_room() -> Dict[str, Any]:
    return {"room_url": "/static/metaverse_room.html"}


@app.get("/api/global/surveillance")
def global_surveillance() -> Dict[str, Any]:
    return {"threats": 5, "status": "Simulated. Real data requires API keys."}


@app.post("/api/defense/command")
def defense_command(command: str = "status") -> Dict[str, Any]:
    return {"status": "Simulated", "command": command, "note": "Authorization required."}


# ---------------- Frontend ----------------


@app.get("/")
async def root() -> HTMLResponse:
    return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))


def start() -> None:
    # Railway typically sets PORT env var for the externally routed port.
    # Use it when available; fallback to config/dashboard_port or 8765.
    port = int(os.environ.get("PORT") or (config.get("dashboard_port", 8765) or 8765))
    uvicorn.run(app, host="0.0.0.0", port=port)



# Backwards-compatible entrypoint used by beb_main.py

def run_dashboard(host: str, port: int, orchestrator: object, stop_event: object | None = None) -> None:
    _ = orchestrator
    _ = stop_event
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start()

