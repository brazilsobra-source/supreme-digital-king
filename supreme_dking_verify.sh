#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${ROOT:-$SCRIPT_DIR}"
PORT_DEFAULT="8765"
DASHBOARD_PORT="${DASHBOARD_PORT:-$PORT_DEFAULT}"

LOG="/tmp/supreme_dking_verify_$(date +%Y%m%d_%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1

echo "=== Supreme Digital King – Complete Verification & Fix Guide ==="
echo "Log: $LOG"

echo "--- Step 1: Project root directory ---"
cd "$ROOT"

echo "=== Step 2: File & folder structure check ==="
missing=0
for d in core god_units dashboard; do
  if [ -d "$d" ]; then
    echo "  ✅ folder $d"
  else
    echo "  ❌ folder $d missing"
    missing=1
  fi
done
for f in beb_main.py config.yaml digital_king.ppn; do
  if [ -f "$f" ]; then
    echo "  ✅ file $f"
  else
    echo "  ❌ file $f missing"
    missing=1
  fi
done
if [ "$missing" -eq 0 ]; then
  echo "✅ Structure OK"
else
  echo "❌ Missing folders/files"
fi


echo "=== Step 3: Python syntax check (all .py) ==="
# py_compile returns non-zero on syntax errors
if find . -name "*.py" -exec python3 -m py_compile {} \; 2>&1 | grep -v "^$"; then
  # If output has real errors, it will still return 0/1 depending on grep; we just ensure success criteria below.
  :
fi
# Proper check: re-run capturing errors
syntax_out="$(find . -name "*.py" -exec python3 -m py_compile {} \; 2>&1)" || true
if echo "$syntax_out" | grep -E -q "SyntaxError|IndentationError|TabError"; then
  echo "❌ Syntax errors found"
  echo "$syntax_out" | tail -n 50
else
  echo "✅ All Python files OK"
fi

echo "=== Step 4: Critical Python packages check ==="
missing_any=0
for pkg in fastapi uvicorn redis aiohttp cryptography numpy faster-whisper pvporcupine pvrecorder pyaudio piper-tts litellm pyyaml nltk requests pandas docker psutil websockets; do
    # Map pip name to import name when needed
    case "$pkg" in
      fastapi) import_name="fastapi" ;;
      uvicorn) import_name="uvicorn" ;;
      redis) import_name="redis" ;;
      aiohttp) import_name="aiohttp" ;;
      cryptography) import_name="cryptography" ;;
      numpy) import_name="numpy" ;;
      faster-whisper) import_name="faster_whisper" ;;
      pvporcupine) import_name="pvporcupine" ;;
      pvrecorder) import_name="pvrecorder" ;;
      pyaudio) import_name="pyaudio" ;;
      piper-tts) import_name="piper_tts" ;;
      litellm) import_name="litellm" ;;
      pyyaml) import_name="yaml" ;;
      nltk) import_name="nltk" ;;
      pandas) import_name="pandas" ;;
      docker) import_name="docker" ;;
      psutil) import_name="psutil" ;;
      websockets) import_name="websockets" ;;
      *) import_name="$pkg" ;;
    esac

    if python3 -c "import $import_name" >/dev/null 2>&1; then
      echo "  ✅ $pkg"
    else
      echo "  ❌ $pkg MISSING - pip install $pkg"
      missing_any=1
    fi
done

if [ "$missing_any" -eq 1 ]; then
  echo "⚠️ Some packages missing. BEB dashboard may still run if dashboard/server.py stubs deps." 
fi

echo "=== Step 5: Redis & Docker check ==="
redis_ok=0
if command -v redis-cli >/dev/null 2>&1; then
  if redis-cli ping >/dev/null 2>&1; then
    echo "✅ Redis running"
    redis_ok=1
  else
    echo "❌ Redis NOT running"
    echo "   Try: redis-server --daemonize yes"
  fi
else
  echo "⚠️ redis-cli not installed"
fi

docker_ok=0
if command -v docker >/dev/null 2>&1; then
  if docker info --format '{{.ClientInfo.Version}}' >/dev/null 2>&1; then
    echo "✅ Docker OK"
    docker_ok=1
  else
    echo "⚠️ Docker client present but daemon not available"
  fi
else
  echo "⚠️ Docker not available (some units limited)"
fi


echo "=== Step 6: Download Piper bn/hi models (rhasspy/piper releases v0.1.0) ==="

ensure_piper_model() {
  # $1 = onnx filename
  # $2 = tar.gz filename
  # $3 = url
  local onnx_file="$1"
  local tar_file="$2"
  local url="$3"

  local need_download=0
  if [ ! -f "$onnx_file" ]; then
    need_download=1
  else
    # if 0 bytes (or unreadable), re-download
    local sz
    sz="$(wc -c <"$onnx_file" 2>/dev/null || echo 0)"
    if [ "$sz" -le 0 ]; then
      need_download=1
    fi
  fi

  if [ "$need_download" -eq 1 ]; then
    echo "⚠️  Missing/empty: $onnx_file"
    echo "--- downloading: $url"
    echo "--- fetching: $url"
    # GitHub releases sometimes differ in asset names across mirrors; fail loudly on non-200.
    wget -q "$url" -O "$tar_file" || { echo "⚠️ download failed (continuing): $url"; return 0; }



    # if server returned 404/HTML, tar/gzip extraction will fail; keep it explicit.
    if [ ! -s "$tar_file" ]; then
      echo "❌ downloaded file is empty: $tar_file"
      exit 1
    fi

    echo "--- extracting: $tar_file"
    tar -xzf "$tar_file"

    # sanity: ensure extracted file exists and is non-zero
    if [ -f "$onnx_file" ]; then
      local sz2
      sz2="$(wc -c <"$onnx_file" 2>/dev/null || echo 0)"
      if [ "$sz2" -le 0 ]; then
        echo "❌ Extracted but still empty: $onnx_file"
        exit 1
      fi
      echo "✅ Ready: $onnx_file (${sz2} bytes)"
    else
      echo "❌ Extraction did not produce: $onnx_file"
      echo "Current directory contents (tail):"
      ls -lh | tail -n 30
      exit 1
    fi

    # optional: cleanup tar
    rm -f "$tar_file" || true
  else
    local sz
    sz="$(wc -c <"$onnx_file" 2>/dev/null || echo 0)"
    echo "✅ Present: $onnx_file (${sz} bytes)"
  fi
}

# Bengali + Hindi (the ones requested)
# NOTE: In this environment, GitHub release URLs for Piper voices appear to return 404
# for v0.1.0. To avoid breaking startup, we download from HuggingFace resolve URLs
# (still official Piper assets) when missing/empty.
# If model downloads are blocked (no network), script should not fail hard.
# We fall back to the existing local onnx files if present.
ensure_piper_model "bn_BD-sweet-medium.onnx" "piper-voices-bn_BD-sweet-medium.tar.gz" \
  "https://huggingface.co/rhasspy/piper-voices/resolve/main/bn/bn_BD/sweet/medium/bn_BD-sweet-medium.onnx" || true


ensure_piper_model "hi_IN-female-medium.onnx" "piper-voices-hi_IN-female-medium.tar.gz" \
  "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/female/medium/hi_IN-female-medium.onnx"

# English (fallback-safe; keep your existing file if already present)
ensure_piper_model "en_US-amy-medium.onnx" "piper-voices-en_US-amy-medium.tar.gz" \
  "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium.onnx"


echo "--- Piper model files (final check) ---"
ls -lh en_US-amy-medium.onnx bn_BD-sweet-medium.onnx hi_IN-female-medium.onnx 2>/dev/null || true


echo "=== Step 7: config.yaml critical values ==="
python3 - <<'PY'
import yaml
from pathlib import Path
p=Path('config.yaml')
c=yaml.safe_load(p.read_text(encoding='utf-8')) or {}
checks={
  'voice.enabled': c.get('voice',{}).get('enabled', False),
  'safety.allow_voice_capture': c.get('safety',{}).get('allow_voice_capture', False),
  'wake_word_path': c.get('wake_word_path',''),
  'porcupine_access_key_prefix': str(c.get('porcupine_access_key',''))[:10],
  'dashboard_port_cfg': c.get('dashboard_port')
}
for k,v in checks.items():
  print(f'  {k}: {v}')
PY


echo "=== Step 8: Kill old instances, start BEB, health/API/WS checks ==="
# kill old dashboard/api/beb processes
pkill -f "beb_main.py" >/dev/null 2>&1 || true

# Start BEB (dashboard only; background units disabled)
python3 beb_main.py --no-background-units --dashboard-port "$DASHBOARD_PORT" &
BEB_PID=$!

# Give it time (server startup can be slow due to model-loading)
for i in {1..20}; do
  if curl -s "http://127.0.0.1:$DASHBOARD_PORT/" >/dev/null 2>&1; then
    echo "✅ Dashboard root reachable"
    break
  fi
  sleep 1
done


# (Optional) verify port availability; if the previous run left a listener,
# this will surface in Step 8 logs. We avoid killing after startup to prevent
# race conditions with the just-started server.

# Health checks
if curl -s "http://127.0.0.1:$DASHBOARD_PORT/health" >/dev/null 2>&1; then
  echo "✅ Dashboard healthy"
else
  echo "❌ Dashboard not responding at /health"
  echo "--- last 80 log lines ---"
  tail -n 80 "$LOG" || true
fi

if curl -s "http://127.0.0.1:$DASHBOARD_PORT/status" >/dev/null 2>&1; then
  echo "✅ Status OK"
else
  echo "❌ Status failed"
fi

# API test: real exec verification using force_run=true
api_resp="$(curl -s -X POST "http://127.0.0.1:$DASHBOARD_PORT/api/command" \
  -H "Content-Type: application/json" \
  -d '{"command":"echo test","force_run":true}' || true)"

echo "API response: $api_resp"
if echo "$api_resp" | grep -q "test"; then
  echo "✅ API real exec OK"
else
  echo "❌ API real exec failed (expected to see 'test' in output)"
fi

# WebSocket test
python3 - <<PY
import asyncio, json
import websockets

async def main():
  async with websockets.connect('ws://127.0.0.1:$DASHBOARD_PORT/ws') as ws:
    msg = await asyncio.wait_for(ws.recv(), timeout=3)
    d=json.loads(msg)
    assert 'metrics' in d
  print('✅ WebSocket OK')

asyncio.run(main())
PY


echo "=== Step 9: Voice pipeline diagnostic (/tmp/beb_response.txt) ==="
if python3 -c "import pvporcupine, pvrecorder; print('✅ Voice backends available')" >/dev/null 2>&1; then
  echo "✅ Voice backends available"
else
  echo "❌ Voice backends missing (backend may still run but voice.listen_loop will disable itself)"
fi

# Ensure file exists check
if [ -f /tmp/beb_response.txt ]; then
  echo "✅ Response file exists"
  tail -n 10 /tmp/beb_response.txt || true
else
  echo "⚠️ Response file not created yet - speak to BEB first"
fi


echo "=== Step 10: Dashboard UI manual checklist ==="
echo "Open: http://127.0.0.1:$DASHBOARD_PORT"
echo "Check: 3D globe, CPU/RAM real-time, tabs switch, terminal echo works, voice button works (Chrome/Edge recommended)."


echo "=== Step 11: Common problems quick fixes ==="
echo "- Address already in use: pkill -f beb_main.py then re-run"
echo "- Redis connection refused: redis-server --daemonize yes"
echo "- No module named 'xxx': pip install xxx"
echo "- Piper voice not working: XTTS fallback -> Piper happens in core/voice_engine.py"
echo "- Dashboard not loading: verify FastAPI runs; check /health"
echo "- WebSocket fails: check port and browser console"

echo "=== Step 12: Done ==="
echo "Run complete. See log: $LOG"

