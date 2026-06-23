#!/usr/bin/env python3
# ============================================================
# SUPREME DIGITAL KING – MASTER LAUNCHER (U1–U46)
# ============================================================
import asyncio, threading, importlib, os, sys, time, webbrowser
from core.utils import load_config, logger
from core.voice_engine import VoiceCommander
from core.redis_bus import MessageBus
from core.intent_router import IntentRouter
from dashboard.server import start as start_dashboard

voice = None
router = None
main_loop = None

def handle_voice_command(text, sentiment, lang='en'):
    asyncio.run_coroutine_threadsafe(router.route(text, lang=lang), main_loop)

async def start_units():
    bus = MessageBus(use_redis=True)   # Redis বাস – speak ইভেন্ট পৌঁছাবে
    # speak listener
    async def speak_handler(data):
        txt = data.get('text', '')
        lang = data.get('lang', 'en')
        logger.info(f"SPEAK DEBUG: received text='{txt[:80]}'")
        if voice:
            voice.speak(txt, lang)
        else:
            logger.warning("Voice engine not available for speak")
    await bus.subscribe('speak', speak_handler)

    # ================================================================
    # ALL 46 GOD UNITS – fully integrated
    # ================================================================
    unit_modules = [
        # ---------- Phase 1 : Core Specialists (U01‑U15) ----------
        'god_units.u01_cyberguard',
        'god_units.u02_dev_architect',
        'god_units.u03_vision_weaver',
        'god_units.u04_wealth_engine',
        'god_units.u05_quantum_sim',
        'god_units.u06_edu_portal',
        'god_units.u07_content_storm',
        'god_units.u08_job_hunter',
        'god_units.u09_trend_prophet',
        'god_units.u10_firewall_titan',
        'god_units.u11_vault_keeper',
        'god_units.u12_system_automator',
        'god_units.u13_evo_seed',
        'god_units.u14_blackbox_fixer',
        'god_units.u15_crisis_oracle',

        # ---------- Phase 2 : Advanced Capabilities (U16‑U30) ----------
        'god_units.u16_kali_assistant',
        'god_units.u17_youtube_empire',
        'god_units.u18_stock_trader',
        'god_units.u19_computer_controller',
        'god_units.u20_social_empire',
        'god_units.u21_self_learning',
        'god_units.u22_quantum_vault',
        'god_units.u23_voice_cloning',
        'god_units.u24_distributed_learning',
        'god_units.u25_bug_bounty',
        'god_units.u26_predictive_healer',
        'god_units.u27_digital_twin',
        'god_units.u28_ai_swarm',
        'god_units.u29_advanced_income',
        'god_units.u30_global_translator',

        # ---------- Phase 3 : Supreme Overlord (U31‑U42) ----------
        'god_units.u31_account_creator',
        'god_units.u32_continuous_chat',
        'god_units.u33_daily_companion',
        'god_units.u34_storyteller',
        'god_units.u35_ai_alliance_king',
        'god_units.u36_omniscient_brain',
        'god_units.u37_market_emperor',
        'god_units.u38_cyber_overlord',
        'god_units.u39_ai_hive_queen',
        'god_units.u40_robot_commander',
        'god_units.u41_futurist_engine',
        'god_units.u42_system_health',

        # ---------- Phase 4 : Ultimate Power (U43‑U46) ----------
        'god_units.u43_income_manager',
        'god_units.u44_cloud_storage',
        'god_units.u45_auto_pentest',
        'god_units.u46_web_automation'
    ]

    tasks = []
    for mod_name in unit_modules:
        try:
            mod = importlib.import_module(mod_name)
            if hasattr(mod, 'run_forever'):
                tasks.append(asyncio.create_task(mod.run_forever()))
        except Exception as e:
            logger.error(f"Failed to load {mod_name}: {e}")

    await asyncio.gather(*tasks)

def main():
    global voice, router, main_loop
    main_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(main_loop)

    # Redis নিশ্চিত
    os.system('redis-server --daemonize yes 2>/dev/null')
    time.sleep(0.5)

    # Dashboard থ্রেড
    threading.Thread(target=start_dashboard, daemon=True).start()

    # ব্রাউজার অটো-ওপেন
    cfg = load_config()
    if cfg.get('dashboard', {}).get('auto_open_browser', True) and sys.stdout.isatty():
        threading.Timer(2.5, lambda: webbrowser.open(f'http://127.0.0.1:{cfg.get("dashboard_port",8765)}')).start()

    router = IntentRouter()
    voice = VoiceCommander(handle_voice_command, cfg)
    threading.Thread(target=voice.listen_loop, daemon=True).start()

    logger.info("👑 Supreme Digital King – Booting all 46 units...")
    main_loop.run_until_complete(start_units())

if __name__ == '__main__':
    main()
