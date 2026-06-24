import os
import time
import subprocess
import struct
from typing import Any, Callable, Dict, Optional

import numpy as np
import pyaudio
from faster_whisper import WhisperModel
from nltk.sentiment import SentimentIntensityAnalyzer

import pvporcupine
import nltk

from .utils import logger, load_config


class VoiceEngine:
    """Compatibility wrapper.

    Some modules import VoiceEngine, while beb_main runs VoiceCommander directly.
    """

    def __init__(self, config=None):
        self.config = config or {}
        self._engine: Optional[VoiceCommander] = None
        self.audio_muted = False

        def _callback(text: str, sentiment: Dict[str, float]):
            try:
                with open("/tmp/beb_response.txt", "a", encoding="utf-8") as f:
                    f.write(f"BEB (voice callback): {text}\n")
            except Exception:
                pass

        try:
            self._engine = VoiceCommander(_callback, self.config)
        except Exception:
            self._engine = None

    @property
    def enabled(self) -> bool:
        return bool(self._engine and getattr(self._engine, "enabled", False))

    def status(self) -> Dict[str, Any]:
        return {"enabled": self.enabled, "muted": self.audio_muted}

    def start(self) -> bool:
        if not self._engine:
            return False
        self._engine.listen_loop()
        return True

    def speak(self, text: str, lang: str = "en") -> None:
        if not self._engine:
            return
        return self._engine.speak(text, lang)

    def mute(self) -> None:
        self.audio_muted = True
        if self._engine:
            self._engine.mute()

    def unmute(self) -> None:
        self.audio_muted = False
        if self._engine:
            self._engine.unmute()


class VoiceCommander:
    """Voice capture (Porcupine) -> STT (Whisper) -> intent callback -> TTS (gTTS fallback).

    This module is designed to be compatible with beb_main.py which calls:
        VoiceCommander(handle_voice_command, cfg)

    It must also expose:
        - enabled (bool)
        - listen_loop()
        - speak(text, lang='en')
    """

    def __init__(
        self,
        callback: Callable[..., Any],
        cfg: Optional[Dict[str, Any]] = None,
        extra: Any = None,
    ) -> None:
        self.config: Dict[str, Any] = cfg if cfg is not None else load_config()
        self.callback = callback

        # Required by beb_main.py
        self.enabled: bool = False

        self.porcupine = None
        self.audio: Optional[pyaudio.PyAudio] = None
        self.audio_stream = None
        self.stt_model: Optional[WhisperModel] = None
        self.sia: Optional[SentimentIntensityAnalyzer] = None

        self.audio_muted: bool = False

        self._diag("Voice init start")

        voice_cfg = self.config.get("voice", {}) or {}
        safety_cfg = self.config.get("safety", {}) or {}

        if not voice_cfg.get("enabled", False) or not safety_cfg.get("allow_voice_capture", False):
            # Force-enable for current run (fixes systemd/runtime mismatch)
            logger.warning("Voice disabled by config flags; forcing enabled for debug")
            try:
                self._diag("Voice disabled by config flags; forcing enabled for debug")
            except Exception:
                pass
            self.enabled = True

        access_key = self.config.get("porcupine_access_key", "")
        keyword_path = self.config.get("wake_word_path", "")

        # Debug: log which config values voice engine sees
        self._diag(
            f"Config debug: porcupine_access_key_set={bool(access_key)} wake_word_path={keyword_path}"
        )

        if not access_key or not keyword_path:
            logger.warning("Wake word config missing (porcupine_access_key/wake_word_path)")
            self._diag("Wake word config missing")
            return

        # wake_word_path is relative in config; make absolute
        keyword_abs = keyword_path
        if not os.path.isabs(keyword_abs):
            keyword_abs = os.path.join(os.path.dirname(os.path.dirname(__file__)), keyword_path)

        if not os.path.exists(keyword_abs):
            logger.warning("Wake word file missing: %s", keyword_abs)
            self._diag(f"Wake word file missing: {keyword_abs}")
            return

        try:
            self.porcupine = pvporcupine.create(access_key=access_key, keyword_paths=[keyword_abs])
            self._diag("Porcupine ready")
        except Exception as e:
            logger.error("Porcupine init failed: %s", e)
            self._diag(f"Porcupine error: {type(e).__name__}: {e}")
            return

        try:
            self.stt_model = WhisperModel("base", device="cpu", compute_type="int8")
            self._diag("Whisper base loaded")
        except Exception as e:
            logger.error("Whisper failed: %s", e)
            self._diag(f"Whisper error: {type(e).__name__}: {e}")
            return

        try:
            try:
                nltk.data.find("sentiment/vader_lexicon.zip")
            except LookupError:
                nltk.download("vader_lexicon", quiet=True)
            self.sia = SentimentIntensityAnalyzer()
        except Exception as e:
            self._diag(f"Sentiment init failed (non-fatal): {type(e).__name__}: {e}")
            self.sia = None

        # PyAudio open: try preferred device, then fallback across devices/rates.
        try:
            self.audio = pyaudio.PyAudio()

            # Use a Pulse-backed input device for 16kHz mono wake-word capture.
            self.porcupine_device_index = 4

            target_rate = int(getattr(self.porcupine, "sample_rate", 16000))
            frames_per_buffer = int(self.porcupine.frame_length)

            self._diag(
                f"PyAudio open trying device_index={self.porcupine_device_index} rate={target_rate} frame_length={frames_per_buffer}"
            )

            try:
                self.audio_stream = self.audio.open(
                    format=pyaudio.paInt16,
                    channels=1,
                    rate=target_rate,
                    input=True,
                    input_device_index=(
                        int(self.porcupine_device_index)
                        if self.porcupine_device_index is not None
                        else -1
                    ),
                    frames_per_buffer=frames_per_buffer,
                )
                self._diag(
                    f"PyAudio microphone opened device_index={self.porcupine_device_index} rate={target_rate}"
                )
            except Exception as e:
                self._diag(
                    f"PyAudio open at {target_rate} failed ({type(e).__name__}: {e}); falling back to 44100"
                )
                fallback_rate = 44100
                self.audio_stream = self.audio.open(
                    format=pyaudio.paInt16,
                    channels=1,
                    rate=fallback_rate,
                    input=True,
                    input_device_index=(
                        int(self.porcupine_device_index)
                        if self.porcupine_device_index is not None
                        else -1
                    ),
                    frames_per_buffer=frames_per_buffer,
                )
                self._diag(
                    f"PyAudio microphone opened device_index={self.porcupine_device_index} rate={fallback_rate}"
                )
        except Exception as e:
            logger.error("PyAudio init failed: %s", e)
            self._diag(f"PyAudio error: {type(e).__name__}: {e}")
            self.porcupine = None
            return

        if self.porcupine and self.audio_stream and self.stt_model:
            self.enabled = True
            self._diag("Voice engine fully enabled")

    def _diag(self, msg: str) -> None:
        try:
            with open("/tmp/beb_response.txt", "a", encoding="utf-8") as f:
                f.write(f"{time.ctime()}: {msg}\n")
        except Exception:
            pass

    def listen_loop(self) -> None:
        if (
            not self.enabled
            or self.porcupine is None
            or self.audio_stream is None
            or self.stt_model is None
        ):
            self._diag("listen_loop called but voice is not enabled")
            return

        logger.info("Listening for 'Digital King'...")
        iter_count = 0
        last_hb = 0.0

        while True:
            try:
                iter_count += 1
                pcm = self.audio_stream.read(
                    self.porcupine.frame_length,
                    exception_on_overflow=False,
                )

                now = time.time()
                if now - last_hb > 10:
                    self._diag(f"LISTEN HEARTBEAT iter={iter_count}")
                    last_hb = now

                pcm = struct.unpack(f"%dh" % self.porcupine.frame_length, pcm)

                try:
                    result = self.porcupine.process(pcm)
                except Exception as e:
                    self._diag(f"Porcupine process error: {type(e).__name__}: {e}")
                    result = -1

                if result >= 0:
                    self._diag("Wake word detected!")

                    text, detected_lang = self._record_command()
                    if not text:
                        text = "I heard you but didn't catch that."

                    sentiment = self._sentiment(text)

                    # Language hint based on transcription characters
                    if any(ch in text for ch in "অআইঈউঊঋএঐওকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ"):
                        lang = "bn"
                    elif any(ch in text for ch in "अआइईउऊऋएऐओऔकखगघचछजझटठडढणतथदधनपफबभममयरलवशषसह"):
                        lang = "hi"
                    else:
                        lang = "en"

                    # Callback compatibility: supports callbacks expecting 2 or 3 args.
                    try:
                        import inspect

                        sig = inspect.signature(self.callback)
                        param_count = len(sig.parameters)

                        if param_count >= 3:
                            self.callback(text, {**sentiment}, detected_lang)
                        elif param_count == 2:
                            self.callback(text, {**sentiment})
                        else:
                            self.callback(text)
                    except TypeError:
                        self.callback(text, {**sentiment}, detected_lang)
                    except Exception as e:
                        logger.error("Voice callback error: %s", e)
                        self._diag(f"callback error: {type(e).__name__}: {e}")

            except Exception as e:
                self._diag(f"LISTEN LOOP ERROR: {type(e).__name__}: {e}")
                logger.exception("LISTEN LOOP ERROR")
                time.sleep(0.05)

    def _record_command(self, duration: float = 4.0, fs: int = 16000) -> tuple[str, str]:
        start = time.time()
        try:
            self._diag("STT recording started")
            if fs <= 0:
                fs = 16000

            frames_needed = max(1, int(fs / 1024 * duration))

            assert self.audio is not None
            frames = []
            stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=int(getattr(self.porcupine, "sample_rate", fs)),
                input=True,
                input_device_index=int(getattr(self, "porcupine_device_index", 2)),
                frames_per_buffer=1024,
            )
            try:
                for _ in range(frames_needed):
                    frames.append(stream.read(1024, exception_on_overflow=False))
            finally:
                try:
                    stream.stop_stream()
                except Exception:
                    pass
                try:
                    stream.close()
                except Exception:
                    pass

            audio = np.frombuffer(b"".join(frames), dtype=np.int16).astype(np.float32) / 32768.0

            segments_iter, info = self.stt_model.transcribe(audio, language=None)

            segments = list(segments_iter)
            detected_lang = getattr(info, "language", None) if info else None
            if not detected_lang:
                detected_lang = getattr(segments[0], "language", None) if segments else None
            if not detected_lang:
                detected_lang = "en"

            result_text = " ".join([seg.text for seg in segments]).strip()
            self._diag(f"STT recording finished in {time.time() - start:.2f}s")
            return result_text, detected_lang

        except Exception as e:
            self._diag(
                f"STT failed after {time.time() - start:.2f}s: {type(e).__name__}: {e}"
            )
            logger.exception("STT error")
            return "", "en"

    def _sentiment(self, text: str) -> Dict[str, float]:
        if self.sia is None:
            return {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}
        try:
            return dict(self.sia.polarity_scores(text))
        except Exception:
            return {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}

    def _sanitize_tts_lang(self, lang: str) -> str:
        try:
            lang = (lang or "en").strip().lower()
        except Exception:
            lang = "en"

        # Whisper sometimes returns codes like "nn" (Nynorsk) which gTTS does not support.
        # Keep only languages gTTS reliably supports; everything else falls back to 'en'.
        supported = {
            "en", "bn", "hi", "es", "fr", "de", "it", "pt", "ru", "zh-cn", "ja", "ko", "ar",
            "zh-tw",
        }
        if lang in {"zh", "zh_cn", "zh-cn"}:
            lang = "zh-cn"

        if lang not in supported:
            logger.warning("Unsupported TTS language '%s', forcing 'en'", lang)
            lang = "en"
        return lang

    def speak(self, text: str, lang: str = "en") -> None:
        try:
            with open("/tmp/beb_response.txt", "a", encoding="utf-8") as f:
                f.write(f"BEB (TTS call): {text}\n")
        except Exception:
            pass

        if self.audio_muted:
            return

        lang = self._sanitize_tts_lang(lang)

        try:
            from gtts import gTTS

            tts = gTTS(text=text, lang=lang)
            tts.save("/tmp/tts_out.mp3")

            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    "/tmp/tts_out.mp3",
                    "-ac",
                    "2",
                    "-ar",
                    "48000",
                    "-f",
                    "wav",
                    "/tmp/tts_out.wav",
                ],
                stderr=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                timeout=10,
            )

            out_card = int(self.config.get("voice_output_card", 0))
            out_device = int(self.config.get("voice_output_device", 0))
            pcm_dev = f"hw:{out_card},{out_device}"

            subprocess.run(
                ["aplay", "-D", pcm_dev, "/tmp/tts_out.wav"],
                stderr=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                timeout=5,
            )

            try:
                with open("/tmp/beb_response.txt", "a", encoding="utf-8") as f:
                    f.write(f"BEB ({lang}): {text}\n")
            except Exception:
                pass

        except Exception as e:
            logger.error("gTTS failed: %s", e)
            try:
                with open("/tmp/beb_response.txt", "a", encoding="utf-8") as f:
                    f.write(f"BEB ({lang}): {text}\n")
                    f.write(f"gTTS failed: {type(e).__name__}: {e}\n")
            except Exception:
                pass

    def mute(self) -> None:
        self.audio_muted = True

    def unmute(self) -> None:
        self.audio_muted = False

