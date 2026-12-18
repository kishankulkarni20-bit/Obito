import wave
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from app.voice import service


def test_speak_sends_piper_audio_to_default_speakers(monkeypatch) -> None:
    samples = np.array([10, -10], dtype=np.int16)
    voice = SimpleNamespace(
        synthesize=lambda text: [
            SimpleNamespace(
                audio_int16_bytes=samples.tobytes(),
                sample_rate=22050,
            )
        ]
    )
    playback = {}
    fake_sounddevice = SimpleNamespace(
        play=lambda audio, samplerate: playback.update(
            audio=audio.copy(), samplerate=samplerate
        ),
        wait=lambda: None,
    )
    monkeypatch.setattr(service, "_sounddevice", lambda: fake_sounddevice)

    service.speak(voice, "Testing local speech.")

    assert np.array_equal(playback["audio"], samples)
    assert playback["samplerate"] == 22050


def test_recording_is_saved_as_mono_pcm_wav(tmp_path: Path) -> None:
    samples = np.array([[10], [-10]], dtype=np.int16)
    destination = tmp_path / "recording.wav"

    service.save_recording(samples, destination, sample_rate=16000)

    with wave.open(str(destination), "rb") as wav_file:
        assert wav_file.getnchannels() == 1
        assert wav_file.getsampwidth() == 2
        assert wav_file.getframerate() == 16000
        assert wav_file.readframes(2) == samples.tobytes()


def test_listen_for_utterance_stops_after_silence(monkeypatch) -> None:
    block_size = 480
    levels = [0, 1000, 1200, 1200, 0, 0]

    class FakeStream:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def read(self, frames):
            assert frames == block_size
            level = levels.pop(0)
            return np.full((frames, 1), level, dtype=np.int16), False

    fake_sounddevice = SimpleNamespace(InputStream=lambda **kwargs: FakeStream())
    monkeypatch.setattr(service, "_sounddevice", lambda: fake_sounddevice)

    recording = service.listen_for_utterance(
        silence_seconds=0.06,
        max_utterance_seconds=0.3,
        threshold=500,
    )

    assert recording.shape == (len([0, 1000, 1200, 1200, 0, 0]) * block_size, 1)
