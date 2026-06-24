import asyncio
import os
import subprocess
from typing import Any, Dict

from core.redis_bus import MessageBus
from core.utils import logger

try:
    from pyxtts import XTTS  # type: ignore
except Exception:  # pragma: no cover
    XTTS = None  # type: ignore


class VoiceCloner:
    def __init__(self) -> None:
        self.bus = MessageBus()
        self.model = None

        if XTTS is not None:
            try:
                self.model = XTTS("tts_models/multilingual/multi-dataset/xtts_v2")
            except Exception as exc:  # pragma: no cover
                logger.warning("U23: XTTS init failed; voice cloning disabled: %s", exc)
                self.model = None

        self.speaker_wav = "voice_samples/reference.wav"

    async def clone_and_speak(self, text: str, output_path: str = "output.wav") -> str:
        if self.model is None:
            return "Voice cloning unavailable (XTTS not installed/ready)."

        if not os.path.exists(self.speaker_wav):
            return f"Speaker wav not found: {self.speaker_wav}"

        # pyxtts is synchronous; run in thread to keep loop responsive
        def _synthesize() -> None:
            self.model.tts_to_file(
                text=text,
                speaker_wav=self.speaker_wav,
                language="en",
                file_path=output_path,
            )

        import asyncio

        await asyncio.to_thread(_synthesize)

        player = "aplay"
        try:
            subprocess.run([player, output_path], check=False)
        except Exception:
            pass

        return f"Spoken with cloned voice: {text[:30]}..."

    async def handle(self, action: str, params: Dict[str, Any]) -> str:
        action = (action or "").strip()

        if action == "speak_cloned":
            text = str(params.get("text", "Hello!"))
            return await self.clone_and_speak(text)

        if action == "set_speaker":
            wav = str(params.get("wav", self.speaker_wav))
            if os.path.exists(wav):
                self.speaker_wav = wav
                return "Speaker reference updated."
            return "Wav file not found."

        return "Unknown voice cloning command."


async def run_forever() -> None:
    vc = VoiceCloner()

    async def handler(data: Dict[str, Any]) -> None:
        action = data.get("action")
        params = data.get("params") or {}
        result = await vc.handle(action, params)
        await vc.bus.publish("speak", {"text": result})

    await vc.bus.subscribe("voiceclone_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = VoiceCloner
