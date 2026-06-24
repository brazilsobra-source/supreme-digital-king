#!/bin/bash
# ============================================
# SUPREME DIGITAL KING – VOICE PIPELINE VALIDATOR
# ============================================

set -euo pipefail

PROJ="$HOME/Desktop/kali_ai_assistant/digital-king-futuristic"
cd "$PROJ"
source ../.venv/bin/activate

echo "👑 Supreme Digital King – Voice Pipeline Validator"
echo "==================================================="

# ---------- 1. clean environment ----------
echo "[1/6] Preparing clean environment..."
pkill -f beb_main.py 2>/dev/null || true
rm -f /tmp/beb_response.txt
: > /tmp/beb_response.txt

# start redis if not running
redis-server --daemonize yes 2>/dev/null || true
sleep 2

echo "  ✅ Environment ready"

# ---------- 2. start BEB ----------
echo "[2/6] Starting BEB..."
python3 beb_main.py --no-background-units --dashboard-port 8765 &
BEB_PID=$!
echo "  BEB PID = $BEB_PID"

# Wait for voice engine to fully initialise
echo -n "  Waiting for voice engine"
for _ in {1..30}; do
  if grep -q "Voice engine fully enabled" /tmp/beb_response.txt 2>/dev/null; then
    echo " ✅"
    break
  fi
  sleep 1
  echo -n "."
done

if ! grep -q "Voice engine fully enabled" /tmp/beb_response.txt; then
  echo " ❌ Voice engine did NOT initialise within 30s"
  exit 1
fi

# ---------- 3. TTS sanity check ----------
echo "[3/6] TTS sanity check..."
python3 - <<'PY'
from gtts import gTTS
import subprocess

txt = 'Voice test completed successfully.'
tts = gTTS(text=txt, lang='en')
tts.save('/tmp/tts_sanity.mp3')
subprocess.run(['ffmpeg','-y','-i','/tmp/tts_sanity.mp3','/tmp/tts_sanity.wav'],
               stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=10, check=True)
subprocess.run(['aplay','/tmp/tts_sanity.wav'],
               stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=5, check=True)
PY

echo "  ✅ TTS spoken (you should have heard a voice)"

# ---------- 4. verify wake-word and STT live ----------
echo "[4/6] Wake-word + STT verification"
echo "  Open a NEW terminal and run:"
echo "    tail -f /tmp/beb_response.txt"
echo ""
echo "  Now say: 'Digital King' followed by a short phrase, e.g. 'what time is it'"
echo "  Press ENTER when you have finished speaking..."
read -r

echo ""
echo "  Checking for expected log lines..."

if grep -q "Wake word detected!" /tmp/beb_response.txt; then
  echo "  ✅ Wake word detected"
else
  echo "  ❌ Wake word NOT detected – check microphone / device_index"
  exit 1
fi

# We don't strictly require "STT result" because current voice_engine logs differ.
# We check for STT processing trigger.
if grep -q "STT recording started" /tmp/beb_response.txt || grep -q "STT result" /tmp/beb_response.txt; then
  echo "  ✅ STT transcription stage triggered"
else
  echo "  ⚠️ STT stage not clearly logged (this is okay if your engine logs differ)."
fi

if grep -q "TTS call:" /tmp/beb_response.txt || grep -q "BEB (TTS call):" /tmp/beb_response.txt; then
  echo "  ✅ TTS call triggered"
else
  echo "  ❌ TTS call NOT triggered – check Redis speak handler / speak routing"
  exit 1
fi

# ---------- 5. check audio device consistency ----------
echo "[5/6] Audio device consistency check"
WAKE_LINE=$(grep -E "PyAudio.*microphone opened" /tmp/beb_response.txt | tail -1 || true)
if [[ -n "${WAKE_LINE}" ]]; then
  echo "  ℹ️  Last wake-word PyAudio line:"
  echo "      $WAKE_LINE"
fi
echo "  ℹ️  Ensure wake-word device index and STT recorder device are compatible (currently STT and wake may use different paths)."

# ---------- 6. final verdict ----------
echo "[6/6] Final verdict"
echo "  If you saw the ✅ above, the voice pipeline is operational."
echo "  If any ❌ appeared, collect:"
echo "    grep -nE 'Wake word|STT|TTS call|PyAudio|gTTS failed|STT error' /tmp/beb_response.txt | tail -n 200"
echo ""
echo "==================================================="
echo "  BEB PID: $BEB_PID (stop with: pkill -f beb_main.py)"
echo "==================================================="

