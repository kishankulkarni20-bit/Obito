import wave
import importlib
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from piper_tts import PiperVoice


def _sounddevice():
    try:
        return importlib.import_module("sounddevice")
    except ModuleNotFoundError as exc:
        if exc.name != "sounddevice":
            raise
        raise RuntimeError(
            "Audio recording and playback require the 'sounddevice' package."
        ) from exc


def load_voice(model_path: Path) -> PiperVoice:
    if not model_path.is_file():
        raise FileNotFoundError(
            f"Piper voice model not found: {model_path}. "
            "Download en_US-lessac-medium into models\\voices."
        )
    return PiperVoice.load(str(model_path))


def speak(voice: PiperVoice, text: str) -> None:
    chunks = list(voice.synthesize(text))
    if not chunks:
        return

    audio = np.concatenate(
        [
            np.frombuffer(chunk.audio_int16_bytes, dtype=np.int16)
            for chunk in chunks
        ]
    )
    sounddevice = _sounddevice()
    sounddevice.play(audio, samplerate=chunks[0].sample_rate)
    sounddevice.wait()


def record_microphone(
    seconds: float,
    sample_rate: int = 16000,
) -> NDArray[np.int16]:
    if seconds <= 0:
        raise ValueError("Recording duration must be greater than zero.")

    sounddevice = _sounddevice()
    recording = sounddevice.rec(
        int(seconds * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
    )
    sounddevice.wait()
    return recording


def save_recording(
    recording: NDArray[np.int16],
    destination: Path,
    sample_rate: int = 16000,
) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(destination), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(np.dtype(np.int16).itemsize)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(recording.tobytes())


def play_recording(
    recording: NDArray[np.int16],
    sample_rate: int = 16000,
) -> None:
    sounddevice = _sounddevice()
    sounddevice.play(recording, samplerate=sample_rate)
    sounddevice.wait()
