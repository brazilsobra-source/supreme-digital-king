#!/usr/bin/env bash
set -euo pipefail

echo "Digital King 2.0 - Installer"

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN=python3
else
  PYTHON_BIN=python
fi

if command -v apt >/dev/null 2>&1; then
  if command -v sudo >/dev/null 2>&1; then
    sudo apt update
    sudo apt install -y python3 python3-pip redis-server portaudio19-dev espeak ffmpeg docker.io
  elif [ "$(id -u)" -eq 0 ]; then
    apt update
    apt install -y python3 python3-pip redis-server portaudio19-dev espeak ffmpeg docker.io
  else
    echo "apt packages skipped: sudo/root is not available."
  fi
else
  echo "apt not found; system package installation skipped."
fi

"$PYTHON_BIN" -m pip install --upgrade pip
"$PYTHON_BIN" -m pip install -r requirements.txt

"$PYTHON_BIN" -m nltk.downloader vader_lexicon || echo "NLTK vader_lexicon download skipped."

if command -v ollama >/dev/null 2>&1; then
  ollama pull qwen2.5-coder:14b 2>/dev/null || echo "Ollama model pull skipped; cloud/local fallback remains available."
else
  echo "Ollama not found; model pull skipped."
fi

mkdir -p logs vault sandbox_temp voice_samples lessons dashboard/static
chmod 600 config.yaml 2>/dev/null || true
"$PYTHON_BIN" -m compileall -q .

echo "Installation done. Run: python3 beb_main.py"
