from collections import deque
import math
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


def listen_for_utterance(
    sample_rate: int = 16000,
    silence_seconds: float = 1.0,
    max_utterance_seconds: float = 15.0,
    threshold: float = 500.0,
) -> NDArray[np.int16]:
    if sample_rate <= 0 or silence_seconds <= 0 or max_utterance_seconds <= 0:
        raise ValueError("Audio timing values must be greater than zero.")
    if threshold < 0:
        raise ValueError("Audio threshold cannot be negative.")

    block_seconds = 0.03
    block_size = int(sample_rate * block_seconds)
    silence_block_limit = math.ceil(silence_seconds / block_seconds)
    utterance_block_limit = math.ceil(max_utterance_seconds / block_seconds)
    pre_roll = deque(maxlen=math.ceil(0.25 / block_seconds))
    audio_blocks: list[NDArray[np.int16]] = []
    speech_blocks = 0

    sounddevice = _sounddevice()
    with sounddevice.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        blocksize=block_size,
    ) as stream:
        while speech_blocks < 2:
            data, _ = stream.read(block_size)
            block = data.reshape(-1).copy()
            pre_roll.append(block)
            level = float(np.sqrt(np.mean(block.astype(np.float32) ** 2)))
            speech_blocks = speech_blocks + 1 if level >= threshold else 0

        audio_blocks.extend(pre_roll)
        silence_blocks = 0
        for _ in range(utterance_block_limit):
            data, _ = stream.read(block_size)
            block = data.reshape(-1).copy()
            audio_blocks.append(block)
            level = float(np.sqrt(np.mean(block.astype(np.float32) ** 2)))
            silence_blocks = silence_blocks + 1 if level < threshold else 0
            if silence_blocks >= silence_block_limit:
                break

    return np.concatenate(audio_blocks).reshape(-1, 1)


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
