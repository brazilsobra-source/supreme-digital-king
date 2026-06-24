#!/bin/bash
# ============================================
# SUPREME DIGITAL KING – ULTIMATE REALITY ACTIVATOR
# NOTE:
# - This script is best-effort (does not assume all API keys/tools are available).
# - It avoids destructive edits to critical code (dashboard/server/beb_main.py).
# ============================================
set -e

PROJ_DIR="/home/love/Desktop/kali_ai_assistant/digital-king-futuristic"
cd "$PROJ_DIR"

echo "⚡ Activating all features to REAL mode..."

# ---------- 1. স্যাটেলাইট ট্র্যাকিং (N2YO API) ----------
echo "🛰️ Setting N2YO Satellite API..."
N2YO_KEY="${N2YO_KEY:-YOUR_N2YO_API_KEY}"
if [ -f config.yaml ]; then
  python3 - <<'PY'
import os, yaml
p='config.yaml'
with open(p,'r',encoding='utf-8') as f:
    cfg=yaml.safe_load(f) or {}
key=os.environ.get('N2YO_KEY','YOUR_N2YO_API_KEY')
if key and key!='YOUR_N2YO_API_KEY':
    cfg['n2yo_api_key']=key
with open(p,'w',encoding='utf-8') as f:
    yaml.safe_dump(cfg,f,sort_keys=False)
PY
else
  echo "config.yaml not found; skipping N2YO activation."
fi

# ---------- 2. ফাইন্যান্স এম্পায়ার (Alpaca + CoinGecko) ----------
echo "💰 Activating live trading data..."
if [ -f config.yaml ]; then
  python3 - <<'PY'
import yaml
p='config.yaml'
with open(p,'r',encoding='utf-8') as f: cfg=yaml.safe_load(f) or {}
# live mode
cfg['stock_paper_mode']=False
cfg['alpaca_base_url']=cfg.get('alpaca_base_url','https://api.alpaca.markets')
with open(p,'w',encoding='utf-8') as f: yaml.safe_dump(cfg,f,sort_keys=False)
PY
fi

# ---------- 3. ইমেজ ইন্টেলিজেন্স (Google Vision API) ----------
echo "🖼️ Enabling real image analysis (best-effort)..."
GOOGLE_VISION_KEY="${GOOGLE_VISION_KEY:-YOUR_GOOGLE_VISION_KEY}"
if [ -f config.yaml ] && [ "$GOOGLE_VISION_KEY" != "YOUR_GOOGLE_VISION_KEY" ]; then
  # Best-effort: don't rewrite server logic if the project uses a different vision backend.
  python3 - <<'PY'
import os, yaml
p='config.yaml'
with open(p,'r',encoding='utf-8') as f: cfg=yaml.safe_load(f) or {}
cfg['google_vision_api_key']=os.environ.get('GOOGLE_VISION_KEY')
with open(p,'w',encoding='utf-8') as f: yaml.safe_dump(cfg,f,sort_keys=False)
PY
  echo "Google Vision key set in config.yaml. (dashboard/server endpoint remains simulation unless wired elsewhere)"
else
  echo "GOOGLE_VISION_KEY not set; skipping Vision activation."
fi

# ---------- 4. ভয়েস ক্লোনিং (XTTS) ----------
echo "🎙️ Enabling real voice cloning (best-effort)..."
if python3 -c "import TTS" >/dev/null 2>&1; then
  echo "TTS already installed."
else
  pip install -q TTS || true
fi
# download best-effort
python3 - <<'PY'
try:
  from TTS.api import TTS
  TTS(model_name='tts_models/multilingual/multi-dataset/xtts_v2', progress_bar=False)
  print('XTTS model downloaded (or already cached).')
except Exception as e:
  print('XTTS preload skipped:', e)
PY

# ---------- 5. সাইবার ওয়ার রুম (nmap + metasploit) ----------
echo "⚔️ Enabling penetration testing tools (best-effort)..."
if command -v nmap >/dev/null 2>&1; then echo "nmap found"; else sudo apt update && sudo apt install -y nmap || true; fi
if [ ! -f /usr/bin/msfconsole ]; then
  echo "metasploit not found; skipping automatic install (may require interactive setup)."
fi

# ---------- 6. রোবট/ড্রোন কমান্ড (MAVLink) ----------
echo "🤖 Installing drone/robot control (best-effort)..."
pip install -q pymavlink || true

# ---------- 7. কোয়ান্টাম কম্পিউটিং (IBM Quantum) ----------
echo "⚛️ Enabling IBM Quantum (best-effort)..."
if ! python3 -c "import qiskit_ibm_provider" >/dev/null 2>&1; then
  pip install -q qiskit-ibm-provider || true
fi
# Set token only if provided
IBM_TOKEN="${IBM_QUANTUM_TOKEN:-}" 
if [ -n "$IBM_TOKEN" ]; then
  python3 - <<'PY'
import os
from qiskit_ibm_provider import IBMProvider
IBMProvider.save_account(os.environ['IBM_QUANTUM_TOKEN'], overwrite=True)
print('IBM account saved.')
PY
else
  echo "IBM_QUANTUM_TOKEN not provided; skipping IBMProvider account save."
fi

# ---------- 8. ব্লকচেইন মনিটর ----------
echo "⛓️ Activating blockchain tracker..."
pip install -q web3 || true

# ---------- 9. ভয়েস ওয়েক-ওয়ার্ড ফিক্স ----------
echo "🎤 Fixing voice wake-word (best-effort)..."
# Don't destructively change config; only validate Porcupine if module exists.
if python3 -c "import pvporcupine" >/dev/null 2>&1; then
  echo "pvporcupine available."
else
  echo "pvporcupine not available; wake-word may remain disabled."
fi

# ---------- 10. সব ইউনিট রিস্টার্ট ----------
echo "🔄 Restarting Supreme Digital King..."
pkill -f "python3 beb_main.py" 2>/dev/null || true
sleep 2
nohup python3 beb_main.py > /tmp/dk_ultimate.log 2>&1 &
sleep 4

echo "👑 Ultimate mode activation complete (best-effort)."
echo "Dashboard: http://localhost:8765"
echo "Logs: /tmp/dk_ultimate.log"

echo "Next: run with API keys, e.g."
echo "  export N2YO_KEY='...' GOOGLE_VISION_KEY='...' IBM_QUANTUM_TOKEN='...'"
echo "  ./make_it_ultimate.sh"

