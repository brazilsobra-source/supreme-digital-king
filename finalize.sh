#!/bin/bash
set -euo pipefail

PROJ_DIR="/home/love/Desktop/kali_ai_assistant/digital-king-futuristic"
cd "$PROJ_DIR"

echo "🚀 Supreme Digital King – Super Power Mode Activation..."

echo "⚙️  Configuring advanced features..."

if [ -f "config.yaml" ]; then
  cp -f config.yaml config.yaml.bak.$(date +%Y%m%d_%H%M%S)
else
  echo "❌ config.yaml not found at $PROJ_DIR" >&2
  exit 1
fi

python3 << 'PYEOF'
import os, yaml

with open('config.yaml','r',encoding='utf-8') as f:
    cfg = yaml.safe_load(f) or {}

def set_path(d, path, value):
    cur = d
    for k in path[:-1]:
        if k not in cur or not isinstance(cur[k], dict):
            cur[k] = {}
        cur = cur[k]
    cur[path[-1]] = value

# Ensure base structures
cfg['allow_cloud_ai'] = True
cfg['allow_active_network_ops'] = True
cfg['allow_social_posting'] = True
cfg['allow_system_mutation'] = False
cfg['docker_enabled'] = True
cfg['require_human_approval_for_risky_actions'] = True

# voice cloning enablement
need_files = ['en_US-amy-medium.onnx','bn_BD-sweet-medium.onnx','hi_IN-female-medium.onnx']
voice_ok = all(os.path.exists(p) for p in need_files)
set_path(cfg, ['voice_cloning','enabled'], bool(voice_ok))

with open('config.yaml','w',encoding='utf-8') as f:
    yaml.safe_dump(cfg, f, default_flow_style=False, sort_keys=False, allow_unicode=True)

print('✅ Config updated. voice_cloning.enabled =', bool(voice_ok))
PYEOF

echo "📦 Checking dependencies (best-effort)..."

# Piper TTS models (download only if missing; wget may fail if network blocked)
try_download () {
  url="$1"
  out="$2"
  if [ ! -f "$out" ]; then
    echo "Downloading $(basename "$out") ..."
    wget -q "$url" -O "$out" || true
  fi
}

try_download "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium/en_US-amy-medium/en_US-amy-medium.onnx" "en_US-amy-medium.onnx"
try_download "https://huggingface.co/rhasspy/piper-voices/resolve/main/bn/bn_BD/sweet/medium/bn_BD-sweet-medium/bn_BD-sweet-medium.onnx" "bn_BD-sweet-medium.onnx"
try_download "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/female/medium/hi_IN-female-medium/hi_IN-female-medium.onnx" "hi_IN-female-medium.onnx"

echo "🔌 Checking Redis & Docker..."
redis-cli ping >/dev/null 2>&1 || redis-server --daemonize yes

# Docker best-effort: if docker isn't available, don't fail
if command -v docker >/dev/null 2>&1; then
  docker info >/dev/null 2>&1 || echo "⚠️ Docker not running; some units may be limited."
else
  echo "⚠️ Docker binary not found; some units may be limited."
fi

echo "🔄 Restarting Digital King..."

# Stop running instance (best-effort)
pkill -f "python3 beb_main.py" || true
sleep 1

nohup python3 beb_main.py > /tmp/digital_king.log 2>&1 &
sleep 3

echo "🩺 Health check..."

# Dashboard port is configured in config.yaml; default 8765.
PORT=$(python3 - <<'PY'
import yaml
cfg=yaml.safe_load(open('config.yaml','r',encoding='utf-8')) or {}
print(cfg.get('dashboard_port',8765))
PY
)

http_code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:${PORT}/ || echo "000")
if [ "$http_code" = "200" ]; then
  echo "✅ Dashboard is online at http://127.0.0.1:${PORT}";
else
  echo "❌ Dashboard not reachable (HTTP $http_code). Check /tmp/digital_king.log";
fi

echo "📋 Last 20 log lines:"
tail -20 /tmp/digital_king.log || true

echo "👑 Supreme Digital King is now in Super Power Mode (best-effort based on keys/deps/network)."

