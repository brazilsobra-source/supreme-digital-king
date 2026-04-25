#!/bin/bash
# Kali AI Assistant Launcher
# Run this to start the voice assistant

echo "🦁 Starting Kali AI Assistant..."
echo "================================"

# Check if virtual environment exists
if [ -f "/home/love/venv/bin/activate" ]; then
    source /home/love/venv/bin/activate
    echo "✓ Virtual environment activated"
fi

# Check for microphone
if command -v arecord &> /dev/null; then
    echo "✓ Audio recording available"
else
    echo "⚠ Warning: No microphone detected"
fi

# Run the assistant
cd /home/love/Desktop/kali_ai_assistant
python assistant.py

# Keep terminal open
echo ""
echo "Press Enter to exit..."
read