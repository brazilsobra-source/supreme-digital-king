#!/bin/bash
# Advanced setup helper for Kali AI Assistant
# Installs common optional packages for improved audio and TTS support.

set -e

echo "Running advanced setup..."

# Update and install system packages (user must run as root or sudo will prompt)
sudo apt update
sudo apt install -y portaudio19-dev libsndfile1 ffmpeg espeak pulseaudio-utils

# Advise about Python virtualenv
if [ -f "/home/love/venv/bin/activate" ]; then
  echo "Using existing virtualenv at /home/love/venv"
else
  echo "Consider creating a virtualenv: python3 -m venv /home/love/venv"
fi

# Install Python dependencies
source /home/love/venv/bin/activate || true
pip install -r /home/love/Desktop/kali_ai_assistant/requirements.txt

# Create data files if missing
mkdir -p /home/love/Desktop/kali_ai_assistant
python - <<'PY'
from pathlib import Path
p = Path('/home/love/Desktop/kali_ai_assistant')
(p / 'flashcards.json').write_text('[]') if not (p / 'flashcards.json').exists() else None
(p / 'schedules.json').write_text('[]') if not (p / 'schedules.json').exists() else None
(p / 'user_profile.json').write_text('{}') if not (p / 'user_profile.json').exists() else None
print('Data files ensured')
PY

echo "Advanced setup complete."
