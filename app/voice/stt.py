import numpy as np
from faster_whisper import WhisperModel
from numpy.typing import NDArray


def load_transcriber(model_size: str = "base") -> WhisperModel:
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def transcribe_recording(
    model: WhisperModel,
    recording: NDArray[np.int16],
) -> str:
    audio = recording.reshape(-1).astype(np.float32) / 32768.0
    segments, _ = model.transcribe(audio, beam_size=1)
    return " ".join(segment.text.strip() for segment in segments).strip()
