#!/bin/bash
# Supreme Digital King – Full Auto Test Suite
set -e

PROJ="$HOME/Desktop/kali_ai_assistant/digital-king-futuristic"
cd "$PROJ"
echo "🔍 Supreme Digital King – Full System Auto Test"
echo "================================================"

# 1. Project structure
echo -n "1.  Project structure: "
[ -d core ] && [ -d god_units ] && [ -d dashboard ] && [ -f beb_main.py ] && echo "✅" || echo "❌"

# 2. Python syntax
echo -n "2.  Python syntax: "
find . -name "*.py" -exec python3 -m py_compile {} \; 2>/dev/null && echo "✅" || echo "❌"

# 3. Core imports
echo -n "3.  Core imports: "
python3 -c "from core.utils import load_config; from core.hybrid_brain import HybridBrain" 2>/dev/null && echo "✅" || echo "❌"

# 4. God unit imports
echo -n "4.  God unit imports: "
python3 -c "from god_units import u01_cyberguard, u42_system_health" 2>/dev/null && echo "✅" || echo "❌"

# 5. Redis
echo -n "5.  Redis: "
redis-cli ping 2>/dev/null && echo "✅" || echo "❌ (not running, dashboard may still work)"

# 6. Docker
echo -n "6.  Docker: "
docker info --format '{{.ClientInfo.Version}}' 2>/dev/null && echo "✅" || echo "❌ (optional)"

# 7. Config flags
echo -n "7.  voice.enabled & allow_voice_capture: "
grep -q "voice.enabled: true" config.yaml && grep -q "allow_voice_capture: true" config.yaml && echo "✅" || echo "❌"

# 8. Voice backend deps
echo -n "8.  Voice backend deps: "
python3 -c "import pvporcupine; import pvrecorder; import faster_whisper; import nltk; print('OK')" 2>/dev/null && echo "✅" || echo "❌"

# 9. BEB launch & dashboard basic

pkill -f beb_main.py 2>/dev/null || true
python3 beb_main.py --no-background-units --dashboard-port 8765 > /tmp/beb_run_test.log 2>&1 &

sleep 3
curl -s http://127.0.0.1:8765/health | grep -qi "ok" && echo "✅" || \
curl -s http://127.0.0.1:8765/status | grep -qi "dashboard" && echo "✅" || echo "❌"

# 10. API command
echo -n "10. API command: "
curl -s -X POST http://127.0.0.1:8765/api/command -H "Content-Type: application/json" -d '{"command":"echo test"}' | grep -q "SIMULATED\|test" && echo "✅" || echo "❌"


# 11. WebSocket payload
echo -n "11. WebSocket payload: "
timeout 6 python3 - <<'PY' 2>/dev/null
import asyncio, json
import websockets

async def test():
    async with websockets.connect('ws://127.0.0.1:8765/ws') as ws:
        msg = await asyncio.wait_for(ws.recv(), timeout=5)
        data = json.loads(msg)
        assert 'metrics' in data and 'bio' in data and 'tasks' in data
        print("✅")
asyncio.run(test())
PY
res=$?
if [ "$res" -eq 0 ]; then
  echo ""
else
  echo "❌"
fi

# 12. /tmp/beb_response.txt writeable
echo -n "12. /tmp/beb_response.txt writeable: "
touch /tmp/beb_response.txt && echo "✅" || echo "❌"

echo ""
echo "================================================"
echo "Test completed. If all ✅, your system is fully operational."
echo "Next step: Income Automation Mode (U43)"
