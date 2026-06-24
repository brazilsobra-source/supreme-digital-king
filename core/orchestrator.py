from __future__ import annotations

import importlib
import logging
import threading
import time
import uuid
from collections import deque
from typing import Any, Callable, Deque, Dict, List, Optional

from opentelemetry import trace

from core.hybrid_brain import HybridBrain
from core.redis_bus import RedisBus
from core.utils import as_dict, coerce_bool, coerce_float, coerce_int, sanitize_text, utc_now_iso
from core.voice_engine import VoiceEngine
from api_cycler.quota_manager import QuotaManager
from sandbox.evo_environment import EvoEnvironment
from voice_cloning.clone_voice import VoiceCloner

UNIT_MODULES = [
    "god_units.u01_cyberguard",
    "god_units.u02_dev_architect",
    "god_units.u03_vision_weaver",
    "god_units.u04_wealth_engine",
    "god_units.u05_quantum_sim",
    "god_units.u06_edu_portal",
    "god_units.u07_content_storm",
    "god_units.u08_job_hunter",
    "god_units.u09_trend_prophet",
    "god_units.u10_firewall_titan",
    "god_units.u11_vault_keeper",
    "god_units.u12_system_automator",
    "god_units.u13_evo_seed",
    "god_units.u14_blackbox_fixer",
    "god_units.u15_crisis_oracle",
    "god_units.u16_kali_assistant",
    "god_units.u17_youtube_empire",
    # "god_units.u18_stock_trader",  # disabled: optional alpaca dependency not installed
    "god_units.u19_computer_controller",
    "god_units.u20_social_empire",
    "god_units.u21_self_learning",
    "god_units.u22_quantum_vault",
    "god_units.u23_voice_cloning",
    "god_units.u24_distributed_learning",
    "god_units.u25_bug_bounty",
    "god_units.u26_predictive_healer",
    "god_units.u27_digital_twin",
    "god_units.u28_ai_swarm",
    "god_units.u29_advanced_income",
    "god_units.u30_global_translator",
    "god_units.u31_account_creator",
    "god_units.u32_continuous_chat",
    "god_units.u33_daily_companion",
    "god_units.u34_storyteller",
    "god_units.u35_ai_alliance_king",
    "god_units.u36_omniscient_brain",
    "god_units.u37_market_emperor",
    "god_units.u38_cyber_overlord",
    "god_units.u39_ai_hive_queen",
    "god_units.u40_robot_commander",
    "god_units.u41_futurist_engine",
    "god_units.u42_system_health",
    "god_units.u43_income_manager",
    "god_units.u44_cloud_storage",
    "god_units.u45_auto_pentest",
    "god_units.u46_web_automation",
]




def build_orchestrator(config: Dict[str, Any]) -> "Orchestrator":
    return Orchestrator(config)


tracer = trace.get_tracer(__name__)
logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config
        self.orchestrator_cfg = as_dict(config.get("orchestrator"))
        self.safe_mode = coerce_bool(self.orchestrator_cfg.get("safe_mode"), True)
        history_limit = coerce_int(self.orchestrator_cfg.get("cycle_history_limit", 25), 25, minimum=1)
        self.bus = RedisBus(history_limit=max(100, history_limit * 4))
        core_cfg = as_dict(config.get("core"))
        self.brain = HybridBrain(weight=core_cfg.get("hybrid_weight", 0.5), config=config)
        self.quota_manager = QuotaManager(as_dict(config.get("api_cycler")))
        self.environment = EvoEnvironment(as_dict(config.get("sandbox")))
        self.voice_engine = VoiceEngine(as_dict(config.get("voice")))
        self.voice_cloner = VoiceCloner(as_dict(config.get("voice_cloning")))
        self._subscribers: List[Callable[[Dict[str, Any]], Any]] = []
        self._stop_event = threading.Event()
        self._lock = threading.RLock()
        self._thread: Optional[threading.Thread] = None
        self._cycle_history: Deque[Dict[str, Any]] = deque(maxlen=history_limit)
        self._last_errors: Deque[Dict[str, Any]] = deque(maxlen=10)
        self._cycle_count = 0
        self.units = self._load_units()

    def _load_units(self) -> List[Any]:
        units: List[Any] = []
        with tracer.start_as_current_span("orchestrator.load_units") as span:
            span.set_attribute("unit_module_count", len(UNIT_MODULES))
            unit_config = as_dict(self.config.get("units"))
            for module_name in UNIT_MODULES:
                try:
                    module = importlib.import_module(module_name)
                    unit_class = getattr(module, "UNIT_CLASS", None)
                    if unit_class is None:
                        logger.info("orchestrator: skipping %s (UNIT_CLASS=None)", module_name)
                        continue

                    short_name = module_name.rsplit(".", 1)[-1]
                    unit = unit_class(as_dict(unit_config.get(short_name)))
                    units.append(unit)

                except TypeError:
                    unit = unit_class()
                    units.append(unit)
                except Exception as exc:
                    logger.exception("Failed to load unit %s: %s", module_name, exc)
                    self._last_errors.append(
                        {"module": module_name, "error": sanitize_text(exc), "timestamp": utc_now_iso()}
                    )
        return units


    def _emit(self, event_type: str, payload: Dict[str, Any]) -> None:
        event = {
            "id": uuid.uuid4().hex,
            "type": event_type,
            "timestamp": utc_now_iso(),
            "payload": payload,
        }
        self.bus.publish("events", event)
        for subscriber in list(self._subscribers):
            try:
                subscriber(event)
            except Exception as exc:
                logger.debug("Subscriber failed: %s", exc)

    def subscribe(self, callback: Callable[[Dict[str, Any]], Any]) -> Callable[[], None]:
        with self._lock:
            self._subscribers.append(callback)

        def unsubscribe() -> None:
            with self._lock:
                if callback in self._subscribers:
                    self._subscribers.remove(callback)

        return unsubscribe

    def _build_context(self) -> Dict[str, Any]:
        return {
            "safe_mode": self.safe_mode,
            "timestamp": time.time(),
            "timestamp_iso": utc_now_iso(),
            "quota": self.quota_manager.status(),
            "environment": self.environment.status(),
        }

    def _run_cycle(self) -> None:
        interval = coerce_float(self.orchestrator_cfg.get("interval_seconds", 3), 3.0, minimum=0.25)
        while not self._stop_event.is_set():
            with tracer.start_as_current_span("orchestrator.cycle") as span:
                span.set_attribute("unit_count", len(self.units))
                context = self._build_context()
                cycle_result = {
                    "cycle": self._cycle_count + 1,
                    "timestamp": context["timestamp_iso"],
                    "units": [],
                    "brain": self.brain.analyze("system health check", context),
                }
                for unit in self.units:
                    try:
                        result = unit.execute(context)
                    except Exception as exc:
                        result = {
                            "unit": getattr(unit, "name", "unknown"),
                            "status": "error",
                            "error": sanitize_text(exc),
                            "timestamp": utc_now_iso(),
                        }
                        self._last_errors.append(result)
                    cycle_result["units"].append(result)
                with self._lock:
                    self._cycle_count += 1
                    self._cycle_history.append(cycle_result)
                self._emit("cycle", cycle_result)
            self._stop_event.wait(interval)

    def start(self) -> None:
        with tracer.start_as_current_span("orchestrator.start"):
            if self._thread is not None and self._thread.is_alive():
                return
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._run_cycle, daemon=True)
            self._thread.start()
            self._emit("orchestrator_started", {"unit_count": len(self.units)})

    def stop(self) -> None:
        with tracer.start_as_current_span("orchestrator.stop"):
            self._stop_event.set()
            if self._thread is not None:
                self._thread.join(timeout=5.0)
            self._emit("orchestrator_stopped", {"unit_count": len(self.units)})

    def command(self, prompt: str) -> Dict[str, Any]:
        clean_prompt = sanitize_text(prompt, limit=1000)
        if not clean_prompt:
            result = {"status": "rejected", "reason": "empty prompt"}
            self._emit("command_rejected", result)
            return result
        if not self.quota_manager.allow():
            result = {"status": "rate_limited", "quota": self.quota_manager.status()}
            self._emit("command_rejected", result)
            return result
        with tracer.start_as_current_span("orchestrator.command") as span:
            span.set_attribute("prompt_length", len(clean_prompt))
            analysis = self.brain.analyze(clean_prompt, self._build_context())
            result = {"status": "accepted", "analysis": analysis}
            self._emit("command", result)
            return result

    def status(self) -> Dict[str, Any]:
        with self._lock:
            last_cycle = self._cycle_history[-1] if self._cycle_history else None
            return {
                "running": self._thread is not None and self._thread.is_alive(),
                "safe_mode": self.safe_mode,
                "unit_count": len(self.units),
                "units": [
                    {
                        "name": getattr(unit, "name", "unknown"),
                        "domain": getattr(unit, "domain", "general"),
                        "enabled": getattr(unit, "enabled", True),
                    }
                    for unit in self.units
                ],
                "cycle_count": self._cycle_count,
                "last_cycle": last_cycle,
                "last_errors": list(self._last_errors),
                "quota": self.quota_manager.status(),
                "environment": self.environment.status(),
                "voice": self.voice_engine.status(),
                "voice_cloning": self.voice_cloner.status(),
            }
