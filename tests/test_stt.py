from types import SimpleNamespace

import numpy as np

from app.voice.stt import transcribe_recording


def test_transcribe_recording_normalizes_audio_and_joins_segments() -> None:
    received = {}

    class FakeModel:
        def transcribe(self, audio, beam_size):
            received["audio"] = audio
            received["beam_size"] = beam_size
            return iter(
                [
                    SimpleNamespace(text=" hello"),
                    SimpleNamespace(text=" Obito "),
                ]
            ), object()

    recording = np.array([[16384], [-16384]], dtype=np.int16)

    transcript = transcribe_recording(FakeModel(), recording)

    assert transcript == "hello Obito"
    assert np.allclose(received["audio"], np.array([0.5, -0.5], dtype=np.float32))
    assert received["beam_size"] == 1
