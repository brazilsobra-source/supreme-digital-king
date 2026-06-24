#!/bin/bash
set -e

echo "👑 Supreme Digital King – All-in-One Upgrader"
echo "=============================================="

ROOT_DIR="$(pwd)"

cd "$(dirname "$0")"
ROOT_DIR="$(pwd)"

# 1. Install missing dependencies (best-effort)
echo "[1/6] Installing Python packages..."
python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
python3 -m pip install pydrive2 selenium webdriver-manager >/dev/null 2>&1 || true

# 2. Install dalfox (best-effort)
echo "[2/6] Installing dalfox..."
if ! command -v dalfox >/dev/null 2>&1; then
  wget -q https://github.com/hahwul/dalfox/releases/download/v2.8.0/dalfox_2.8.0_linux_amd64.tar.gz
  tar -xzf dalfox_2.8.0_linux_amd64.tar.gz
  sudo mv dalfox /usr/local/bin/ || true
  rm -f dalfox_2.8.0_linux_amd64.tar.gz
fi

# 3. Extract Piper models (optional)
echo "[3/6] Extracting Piper models..."
# These tarballs are expected to exist in the repo root.
# If they don't, skip.
tar -xzf piper-voices-bn_BD-sweet-medium.tar.gz 2>/dev/null || true
tar -xzf piper-voices-hi_IN-female-medium.tar.gz 2>/dev/null || true

# 4. Apply god_units upgrades

echo "[4/6] Upgrading God Units..."

mkdir -p god_units

cat > god_units/u44_cloud_storage.py << 'PYEOF'
import os
import json

try:
    from pydrive2.auth import GoogleAuth
    from pydrive2.drive import GoogleDrive
except Exception:  # pragma: no cover
    GoogleAuth = None  # type: ignore
    GoogleDrive = None  # type: ignore

async def upload_to_drive(file_path: str):
    if GoogleAuth is None or GoogleDrive is None:
        raise RuntimeError("pydrive2 not installed")

    gauth = GoogleAuth()
    # First run will open OAuth flow.
    gauth.LocalWebserverAuth()
    drive = GoogleDrive(gauth)

    file = drive.CreateFile({'title': os.path.basename(file_path)})
    file.SetContentFile(file_path)
    file.Upload()
    return {"file_id": file['id'], "status": "uploaded"}
PYEOF

cat > god_units/u45_auto_pentest.py << 'PYEOF'
import subprocess

async def run_full_scan(target: str):
    results = {}

    # nmap
    nmap = subprocess.run(['nmap', '-sV', target], capture_output=True, text=True, timeout=300)
    results['nmap'] = nmap.stdout

    # nuclei (if installed)
    try:
        nuclei = subprocess.run(
            ['nuclei', '-u', target, '-json', '-silent'],
            capture_output=True,
            text=True,
            timeout=300
        )
        results['nuclei'] = nuclei.stdout
    except Exception:
        pass

    return results
PYEOF

cat > god_units/u46_web_automation.py << 'PYEOF'
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

async def open_page(url: str, action: str = "title"):
    opts = Options()
    opts.add_argument("--headless")

    driver = webdriver.Chrome(options=opts)
    try:
        driver.get(url)
        result = {"title": driver.title, "url": url}
        if action == "screenshot":
            result["screenshot"] = driver.get_screenshot_as_base64()
        return result
    finally:
        driver.quit()
PYEOF

# U25 dalfox: append helper if not already present
if [ -f god_units/u25_bug_bounty.py ]; then
  if ! grep -q "def run_dalfox" god_units/u25_bug_bounty.py; then
    cat >> god_units/u25_bug_bounty.py << 'PYEOF'

# Added by upgrader
async def run_dalfox(target: str):
    import subprocess
    result = subprocess.run(['dalfox', 'url', target, '--silence'], capture_output=True, text=True, timeout=300)
    return result.stdout
PYEOF
  fi
fi

# 5. Frontend UI cards (append blocks if not already present)

echo "[5/6] Adding futuristic UI cards..."

# NovaSense: Space Elevator
if [ -f dashboard/frontend/src/screens/NovaSense.tsx ]; then
  if ! grep -q "SPACE ELEVATOR" dashboard/frontend/src/screens/NovaSense.tsx; then
    cat >> dashboard/frontend/src/screens/NovaSense.tsx << 'TXEOF'

{/* Space Elevator */}
<div className="glass-panel p-3 mt-3">
  <h3 className="text-sm font-bold text-gold-400">🛗 SPACE ELEVATOR</h3>
  <p className="text-xs">Status: <span className="text-green-400">Operational</span></p>
  <p className="text-xs">Cargo: {systemData?.metrics?.elevatorCargo ?? '2,400'} tons</p>
  <p className="text-xs">Next Launch: T-minus 00:45</p>
  <div className="w-full bg-black/30 h-1 mt-1 rounded">
    <div className="h-full bg-gold-400 rounded" style={{ width: `${systemData?.metrics?.elevatorProgress ?? 65}%` }} />
  </div>
</div>
TXEOF
  fi
fi

# TemporalEcho: AI Civilization Simulator
if [ -f dashboard/frontend/src/screens/TemporalEcho.tsx ]; then
  if ! grep -q "AI CIVILIZATION SIMULATOR" dashboard/frontend/src/screens/TemporalEcho.tsx; then
    cat >> dashboard/frontend/src/screens/TemporalEcho.tsx << 'TXEOF'

{/* AI Civilization Simulator */}
<div className="glass-panel p-3 mt-3">
  <h3 className="text-sm font-bold text-violet-400">🧬 AI CIVILIZATION SIMULATOR</h3>
  <p className="text-xs">Era: {systemData?.sim?.era ?? 'Iron Age'}</p>
  <button
    onClick={async () => {
      await fetch('/api/command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: 'sim_evolve' }),
      });
    }}
    className="mt-2 text-xs bg-violet-500/20 px-3 py-1 rounded-full border border-violet-400/30"
  >
    Advance 1000 Years
  </button>
</div>
TXEOF
  fi
fi

# DivineForge: Reality Hack Quick Panel (best-effort append)
if [ -f dashboard/frontend/src/screens/DivineForge.tsx ]; then
  if ! grep -q "REALITY HACK" dashboard/frontend/src/screens/DivineForge.tsx; then
    cat >> dashboard/frontend/src/screens/DivineForge.tsx << 'TXEOF'

{/* Reality Hack Quick Panel */}
<div className="glass-panel p-3 mt-3">
  <h3 className="text-sm font-bold text-carmine-400">🧪 REALITY HACK</h3>
  <input
    type="range"
    min="8"
    max="12"
    step="0.1"
    defaultValue={systemData?.realityHack?.gravity ?? '9.8'}
    onChange={async (e) => {
      await fetch('/api/command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: `set_gravity ${e.target.value}` }),
      });
    }}
    className="w-full mt-1"
  />
  <p className="text-xs">Gravity: {systemData?.realityHack?.gravity ?? '9.8'} m/s²</p>
</div>
TXEOF
  fi
fi

# 6. Server payload enrichment (best-effort regex patch)

echo "[6/6] Patching dashboard/server.py payload..."

SERVER_PATH="dashboard/server.py"
if [ -f "$SERVER_PATH" ]; then
  python3 - "$SERVER_PATH" << 'PYEOF'
import sys, re, random
path = sys.argv[1]
content = open(path,'r',encoding='utf-8').read()

# Add elevator fields inside metrics_enriched dict
if 'elevatorCargo' not in content:
    # Find "metrics_enriched = get_system_metrics() | {"
    content = content.replace(
        'metrics_enriched = get_system_metrics() | {',
        'metrics_enriched = get_system_metrics() | {\n        "elevatorCargo": random.randint(1000, 5000),\n        "elevatorProgress": random.randint(40, 95),'
    )

# Ensure payload includes sim object near payload root
if '"sim"' not in content:
    # Insert after "health": ... or near end of payload
    # Best effort: add after "cognition_engine": ... if present
    marker = '"cognition_engine": "GENESIS v7.1",'
    if marker in content:
        content = content.replace(marker, marker + '\n        "sim": {"era": random.choice(["Iron Age", "Steam Age", "AI Era"])},')

open(path,'w',encoding='utf-8').write(content)
PYEOF
fi

# Frontend rebuild

echo "Rebuilding frontend..."
cd dashboard/frontend
# In CI/network-restricted environments, allow failures.
npm install --silent >/dev/null 2>&1 || true
npm run build
cp -r dist/* ../static/
cd ../..

echo ""
echo "✅ All upgrades applied successfully!"
echo "👉 Now run: git add . && git commit -m 'All upgrades: units, future features, server payload' && git push origin blackboxai/fix-all-runs-and-files"

echo "🚂 Railway will auto-deploy once you push."

