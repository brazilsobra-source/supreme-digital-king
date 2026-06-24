from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from core.utils import coerce_bool, ensure_directory, logger, sanitize_text


class VoiceCloner:
    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        config = config or {}
        self.enabled = coerce_bool(config.get("enabled"), False)
        self.model = sanitize_text(config.get("model", "consent-only-simulation"), limit=80)

    def clone(self, source: str, target: str, *, consent: bool = False) -> Dict[str, Any]:
        if not self.enabled or not consent:
            return {
                "source": sanitize_text(source, limit=180),
                "target": sanitize_text(target, limit=180),
                "status": "blocked",
                "message": "Voice cloning requires explicit enablement and consent.",
            }
        return {
            "source": sanitize_text(source, limit=180),
            "target": sanitize_text(target, limit=180),
            "status": "simulated",
            "message": "Simulation completed; no biometric model was created.",
        }

    def status(self) -> Dict[str, Any]:
        return {"enabled": self.enabled, "model": self.model, "status": "idle"}


def extract_features(audio_path: str | Path) -> Dict[str, float]:
    try:
        import librosa
        import numpy as np
    except ModuleNotFoundError as exc:
        raise RuntimeError("librosa and numpy are required for voice feature extraction") from exc

    y, sr = librosa.load(str(audio_path), sr=None)
    pitches, _magnitudes = librosa.piptrack(y=y, sr=sr)
    pitch_mean = float(np.mean(pitches[pitches > 0])) if np.any(pitches > 0) else 0.0
    return {"pitch_mean": pitch_mean}


def adapt_tts_model(audio_path: str | Path, output_path: str | Path = "voice_cloning/voice_profile.txt") -> Dict[str, Any]:
    features = extract_features(audio_path)
    logger.info("Voice profile extracted: pitch mean %s", features["pitch_mean"])
    output = Path(output_path)
    ensure_directory(output.parent)
    output.write_text(str(features), encoding="utf-8")
    return {"status": "profile_saved", "path": str(output), "features": features}
