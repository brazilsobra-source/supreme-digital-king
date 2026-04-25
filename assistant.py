#!/usr/bin/env python3
"""
Kali AI Assistant - Super Powerful AI Voice Assistant
Features: Gemini AI, Code Compiler, Kali Tools, Social Media, Browser Control, System Control
"""
import speech_recognition as sr
import pyttsx3
import subprocess
import os
import sys
import json
import time
import requests
from urllib.parse import quote_plus
import webbrowser
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime, timedelta
import threading
import uuid

# Optional APScheduler import (graceful fallback)
try:
    from apscheduler.schedulers.background import BackgroundScheduler
except Exception:
    BackgroundScheduler = None

# ============== CONFIGURATION ==============
VERSION = "2.0.0"
ASSISTANT_NAME = "Kali AI"

# Load configuration (config.json or environment)
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY and os.path.exists(CONFIG_PATH):
    try:
        with open(CONFIG_PATH, 'r') as cf:
            cfg = json.load(cf)
            GEMINI_API_KEY = cfg.get("gemini_api_key") or cfg.get("GEMINI_API_KEY")
    except Exception:
        GEMINI_API_KEY = GEMINI_API_KEY

GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}" if GEMINI_API_KEY else None

# Initialize TTS engine (resilient)
engine = None
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices') or []
    engine.setProperty('voice', voices[0].id if voices else None)
except Exception as e:
    engine = None
    print("TTS init failed:", e)

# ------------------ Logging ------------------
LOG_PATH = os.path.join(os.path.dirname(__file__), 'assistant.log')
logger = logging.getLogger('kali_ai')
if not logger.handlers:
    logger.setLevel(logging.INFO)
    try:
        fh = RotatingFileHandler(LOG_PATH, maxBytes=5 * 1024 * 1024, backupCount=3)
        fmt = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    except Exception as e:
        print('Logger init failed:', e)

# ------------------ Data files ------------------
FLASHCARD_FILE = os.path.join(os.path.dirname(__file__), 'flashcards.json')
SCHEDULES_FILE = os.path.join(os.path.dirname(__file__), 'schedules.json')
PROFILE_FILE = os.path.join(os.path.dirname(__file__), 'user_profile.json')

# Scheduler instance (created in main when available)
scheduler = None

# ============== CORE FUNCTIONS ==============
def speak(text):
    """Text to speech with Gemini-like voice quality."""
    print(f"{ASSISTANT_NAME}: {text}")
    if engine:
        try:
            engine.stop()
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("TTS error:", e)
    else:
        # Fallback: try system TTS tools if available
        try:
            if shutil.which('espeak'):
                subprocess.Popen(['espeak', text])
            elif shutil.which('spd-say'):
                subprocess.Popen(['spd-say', text])
        except Exception:
            pass

def listen(timeout=5):
    """Listen for voice input."""
    r = sr.Recognizer()
    r.pause_threshold = 1
    r.phrase_time_limit = 30
    
    try:
        with sr.Microphone() as source:
            print("🎤 Listening...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=timeout)
        command = r.recognize_google(audio).lower()
        print(f"👤 You said: {command}")
        return command
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print(f"Error: {e}")
        return ""

def ask_ai(prompt):
    """Ask Gemini AI."""
    # Test mode: return a deterministic response when testing
    if os.environ.get("ASSISTANT_TEST_MODE") == "1":
        return "(test-mode) simulated AI response for: " + prompt

    if not GEMINI_URL:
        return "No Gemini API key configured. Set GEMINI_API_KEY env var or config.json"
    try:
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        response = requests.post(GEMINI_URL, json=data, timeout=30)
        if response.status_code == 200:
            result = response.json()
            return result['candidates'][0]['content']['parts'][0]['text']
        elif response.status_code == 429:
            return "AI quota exceeded. Please wait or get a new API key."
        else:
            return f"AI error: {response.status_code}"
    except Exception as e:
        return f"Connection error: {str(e)}"


# ------------------ Flashcards ------------------
def _load_json_file(path):
    try:
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
    except Exception as e:
        logger.warning(f"Failed to load {path}: {e}")
    return []

def _save_json_file(path, data):
    try:
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Failed to save {path}: {e}")
        return False

def add_flashcard(question, answer):
    cards = _load_json_file(FLASHCARD_FILE) or []
    cards.append({"id": str(uuid.uuid4())[:8], "q": question, "a": answer})
    ok = _save_json_file(FLASHCARD_FILE, cards)
    if ok:
        logger.info(f"Added flashcard: {question}")
    return ok

def list_flashcards():
    return _load_json_file(FLASHCARD_FILE) or []

def study_session(n=10):
    cards = list_flashcards()
    if not cards:
        speak("No flashcards found. Add some first.")
        return "no_cards"
    count = min(n, len(cards))
    for i, c in enumerate(cards[:count], 1):
        speak(f"Flashcard {i}: {c['q']}")
        ans = listen(timeout=8)
        speak(f"Answer: {c['a']}")
    return f"studied {count}"


# ------------------ Scheduling ------------------
def _load_schedules():
    return _load_json_file(SCHEDULES_FILE) or []

def _save_schedules(schedules):
    return _save_json_file(SCHEDULES_FILE, schedules)

def schedule_command(time_str, command_text):
    """Schedule a command. time_str examples: 'in 10 seconds', 'in 2 minutes', or ISO datetime."""
    if os.environ.get('ASSISTANT_TEST_MODE') == '1':
        jobs = _load_schedules()
        job_id = str(uuid.uuid4())[:8]
        jobs.append({"id": job_id, "when": time_str, "cmd": command_text})
        _save_schedules(jobs)
        logger.info(f"(test) scheduled {command_text} at {time_str}")
        return f"scheduled (test) {job_id}"

    # Production: try to parse and schedule with APScheduler
    if BackgroundScheduler is None:
        return "Scheduler unavailable (install APScheduler)"

    # parse 'in N seconds/minutes/hours'
    import re
    m = re.match(r'in\s+(\d+)\s+(seconds|minutes|hours)', time_str)
    if m:
        val = int(m.group(1))
        unit = m.group(2)
        secs = val * (1 if unit == 'seconds' else 60 if unit == 'minutes' else 3600)
        run_at = datetime.now() + timedelta(seconds=secs)
    else:
        try:
            run_at = datetime.fromisoformat(time_str)
        except Exception as e:
            return f"Unable to parse time: {e}"

    global scheduler
    if scheduler is None:
        scheduler = BackgroundScheduler()
        scheduler.start()

    job = scheduler.add_job(lambda: process_command(command_text), 'date', run_date=run_at)
    logger.info(f"Scheduled job {job.id} to run {command_text} at {run_at}")
    return job.id

def list_schedules():
    if os.environ.get('ASSISTANT_TEST_MODE') == '1':
        return _load_schedules()
    if scheduler:
        return [j.id for j in scheduler.get_jobs()]
    return []

def cancel_schedule(job_id):
    if os.environ.get('ASSISTANT_TEST_MODE') == '1':
        jobs = _load_schedules()
        jobs = [j for j in jobs if j.get('id') != job_id]
        _save_schedules(jobs)
        return True
    if scheduler:
        try:
            scheduler.remove_job(job_id)
            return True
        except Exception as e:
            logger.error(f"Failed to cancel {job_id}: {e}")
    return False


# ------------------ Profile ------------------
def get_profile():
    data = {}
    try:
        if os.path.exists(PROFILE_FILE):
            with open(PROFILE_FILE, 'r') as f:
                data = json.load(f)
    except Exception as e:
        logger.warning(f"Failed to load profile: {e}")
    return data

def set_profile(key, value):
    profile = get_profile() or {}
    profile[key] = value
    return _save_json_file(PROFILE_FILE, profile)

# ============== COMPILER MODULE ==============
def compile_code(code, language):
    """Compile and run code in any language."""
    import tempfile
    
    lang_config = {
        "python": {"ext": ".py", "run": ["python3"]},
        "c": {"ext": ".c", "compile": ["gcc", "-o", "/tmp/code"], "run": ["/tmp/code"]},
        "cpp": {"ext": ".cpp", "compile": ["g++", "-o", "/tmp/code"], "run": ["/tmp/code"]},
        "java": {"ext": ".java", "compile": ["javac"], "run": ["java"]},
        "javascript": {"ext": ".js", "run": ["node"]},
        "js": {"ext": ".js", "run": ["node"]},
        "go": {"ext": ".go", "run": ["go", "run"]},
        "bash": {"ext": ".sh", "run": ["bash"]},
        "sh": {"ext": ".sh", "run": ["bash"]},
        "ruby": {"ext": ".rb", "run": ["ruby"]},
        "rust": {"ext": ".rs", "compile": ["rustc"], "run": ["./a.out"]},
    }
    
    config = lang_config.get(language.lower())
    if not config:
        return f"Unsupported language: {language}"
    
    # Create temp file
    ext = config.get("ext", ".txt")
    with tempfile.NamedTemporaryFile(mode='w', suffix=ext, delete=False) as f:
        f.write(code)
        temp_file = f.name
    
    try:
        # Compile if needed
        if "compile" in config:
            compile_cmd = config["compile"] + [temp_file]
            subprocess.run(compile_cmd, capture_output=True, timeout=10)
        
        # Run
        run_cmd = config["run"] + [temp_file]
        output = subprocess.run(run_cmd, capture_output=True, text=True, timeout=30)
        return output.stdout + output.stderr
    except subprocess.TimeoutExpired:
        return "Execution timed out"
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)

# ============== KALI TOOLS MODULE ==============
def run_kali_tool(tool_name):
    """Run Kali Linux tools."""
    tools = {
        "nmap": ["nmap", "-sV", "-sC", "192.168.1.1"],
        "metasploit": ["msfconsole"],
        "msfconsole": ["msfconsole"],
        "airmon": ["sudo", "airmon-ng", "start", "wlan0"],
        "monitor mode": ["sudo", "airmon-ng", "start", "wlan0"],
        "wireshark": ["wireshark"],
        "hydra": ["hydra", "-h"],
        "nikto": ["nikto", "-h"],
        "sqlmap": ["sqlmap", "-h"],
        "john": ["john", "--help"],
        "hashcat": ["hashcat", "--help"],
        "ettercap": ["ettercap", "-h"],
        "bettercap": ["bettercap", "-h"],
        "netdiscover": ["netdiscover", "-h"],
        "arp-scan": ["arp-scan", "--help"],
    }
    
    if tool_name.lower() in tools:
        cmd = tools[tool_name.lower()]
        speak(f"Running {tool_name}...")
        subprocess.Popen(cmd)
        return f"Launched {tool_name}"
    return f"Tool {tool_name} not found"

# ============== SYSTEM CONTROL MODULE ==============
def system_control(command):
    """Control system operations."""
    cmds = {
        "shutdown": "sudo shutdown now",
        "restart": "sudo reboot",
        "sleep": "sudo systemctl suspend",
        "lock": "xlock -mode blank",
        "update": "sudo apt update && sudo apt upgrade -y",
        "upgrade": "sudo apt upgrade -y",
    }
    
    if command.lower() in cmds:
        speak(f"Executing {command}...")
        os.system(cmds[command.lower()])
        return f"Executed {command}"
    return f"Unknown system command: {command}"

# ============== SOCIAL MEDIA MODULE ==============
def open_social_media(platform):
    """Open social media platforms."""
    urls = {
        "facebook": "https://facebook.com",
        "twitter": "https://twitter.com",
        "x": "https://twitter.com",
        "instagram": "https://instagram.com",
        "youtube": "https://youtube.com",
        "tiktok": "https://tiktok.com",
        "reddit": "https://reddit.com",
        "linkedin": "https://linkedin.com",
        "whatsapp": "https://web.whatsapp.com",
        "telegram": "https://web.telegram.org",
        "discord": "https://discord.com",
    }
    
    if platform.lower() in urls:
        webbrowser.open(urls[platform.lower()])
        return f"Opened {platform}"
    return f"Platform {platform} not supported"

# ============== BROWSER CONTROL MODULE ==============
def browser_control(action):
    """Control browser operations."""
    if "search" in action:
        query = action.replace("search", "").strip()
        url = f"https://www.google.com/search?q={quote_plus(query)}"
        webbrowser.open(url)
        return f"Searching for: {query}"
    elif "open" in action:
        site = action.replace("open", "").strip()
        url = f"https://{site}" if not site.startswith("http") else site
        webbrowser.open(url)
        return f"Opening: {site}"
    return "Browser command not understood"

# ============== FILE SYSTEM MODULE ==============
def file_operations(operation):
    """File and directory operations."""
    if "list" in operation or "show" in operation:
        files = os.listdir(".")
        return "Files: " + ", ".join(files[:10])
    elif "create file" in operation:
        return "Use: create file <filename>"
    elif "delete" in operation:
        return "Use: delete <filename>"
    return "File operation not understood"

# ============== MAIN COMMAND PROCESSOR ==============
def process_command(command):
    """Process all voice commands."""
    command = command.lower()
    logger.info(f"Processing command: {command}")
    
    # AI Questions
    if any(word in command for word in ["what is", "how", "why", "who", "explain", "ask"]):
        speak("Thinking...")
        return ask_ai(command)
    
    # Code Compilation
    if any(word in command for word in ["compile", "run code", "execute code", "program"]):
        speak("What code should I compile?")
        code = listen()
        if code:
            # Detect language
            if "def " in code or "print(" in code:
                lang = "python"
            elif "void main" in code or "printf" in code:
                lang = "c"
            elif "class " in code:
                lang = "java"
            else:
                lang = "python"
            return compile_code(code, lang)
        return "No code provided"
    
    # Flashcards
    if command.startswith('add flashcard'):
        # expected format: "add flashcard question | answer"
        parts = command.replace('add flashcard', '').strip()
        if '|' in parts:
            q, a = [p.strip() for p in parts.split('|', 1)]
            ok = add_flashcard(q, a)
            return 'Added flashcard' if ok else 'Failed to add flashcard'
        return 'Usage: add flashcard question | answer'

    if command.startswith('study'):
        # optional: study N
        import re
        m = re.search(r'study\s*(\d+)', command)
        n = int(m.group(1)) if m else 10
        return study_session(n)

    # Scheduling
    if command.startswith('schedule '):
        # schedule <time_str> -> <command>
        try:
            _, rest = command.split(' ', 1)
            if '->' in rest:
                time_str, cmd_txt = [p.strip() for p in rest.split('->', 1)]
                return schedule_command(time_str, cmd_txt)
        except Exception:
            pass
        return "Usage: schedule <time> -> <command>  e.g. schedule in 10 seconds -> say hello"

    if command.startswith('list schedules'):
        return list_schedules()

    if command.startswith('cancel schedule'):
        parts = command.split()
        if len(parts) >= 3:
            return cancel_schedule(parts[2])
        return 'Usage: cancel schedule <job_id>'

    # Profile
    if command.startswith('set name'):
        # set name to <name>
        if 'to' in command:
            name = command.split('to',1)[1].strip()
            ok = set_profile('name', name)
            return 'Name set' if ok else 'Failed to set name'
        return 'Usage: set name to <Your Name>'

    if command.startswith('show profile'):
        return get_profile()

    
    # Kali Tools
    for tool in ["nmap", "metasploit", "msfconsole", "airmon", "wireshark", "hydra", "nikto", "sqlmap"]:
        if tool in command:
            return run_kali_tool(tool)
    
    # Social Media
    socials = ["facebook", "twitter", "x", "instagram", "youtube", "tiktok", "reddit", "linkedin", "whatsapp", "telegram", "discord"]
    for social in socials:
        if social in command:
            return open_social_media(social)
    
    # Browser
    if "search" in command or "open" in command:
        return browser_control(command)
    
    # System Control
    systems = ["shutdown", "restart", "sleep", "lock", "update", "upgrade"]
    for sys_cmd in systems:
        if sys_cmd in command:
            return system_control(sys_cmd)
    
    # File Operations
    if any(word in command for word in ["list", "show files", "directory"]):
        return file_operations(command)
    
    # Exit
    if "exit" in command or "quit" in command or "bye" in command:
        speak("Goodbye! Have a great day!")
        sys.exit(0)
    
    # Default - Ask AI
    return ask_ai(command)

# ============== MAIN LOOP ==============
def main():
    """Main assistant loop."""
    speak(f"{ASSISTANT_NAME} v{VERSION} activated!")
    speak("Say a command or ask me anything.")
    
    print("\n" + "="*50)
    print(f"  {ASSISTANT_NAME} - Super Powerful AI Assistant")
    print("="*50)
    print("Commands:")
    print("  • AI: 'what is', 'how', 'why', 'ask'")
    print("  • Compile: 'compile', 'run code'")
    print("  • Kali: 'nmap', 'metasploit', 'wireshark'")
    print("  • Social: 'open facebook', 'open youtube'")
    print("  • Browser: 'search python', 'open google'")
    print("  • System: 'shutdown', 'restart', 'update'")
    print("  • Exit: 'exit', 'quit'")
    print("="*50 + "\n")
    
    while True:
        command = listen()
        if command:
            result = process_command(command)
            if result:
                speak(str(result)[:500])

if __name__ == "__main__":
    main()