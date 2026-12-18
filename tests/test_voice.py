from starlette.testclient import TestClient

import app.api.routes.voice as voice_route
from app.main import app

client = TestClient(app)


def test_voice_turn_returns_transcript_reply_and_audio(monkeypatch) -> None:
    def fake_process_voice_turn(
        audio_data: bytes,
        filename: str,
        content_type: str,
    ) -> tuple[str, str, bytes]:
        assert audio_data == b"sample audio"
        assert filename == "recording.webm"
        assert content_type == "audio/webm"
        return "Hello Obito", "Hello! How can I help?", b"mp3 bytes"

    monkeypatch.setattr(voice_route, "process_voice_turn", fake_process_voice_turn)

    response = client.post(
        "/api/voice/turn",
        files={"audio": ("recording.webm", b"sample audio", "audio/webm")},
    )

    assert response.status_code == 200
    assert response.json() == {
        "transcript": "Hello Obito",
        "reply": "Hello! How can I help?",
        "audio_base64": "bXAzIGJ5dGVz",
        "audio_content_type": "audio/mpeg",
    }


def test_voice_turn_rejects_empty_audio() -> None:
    response = client.post(
        "/api/voice/turn",
        files={"audio": ("recording.webm", b"", "audio/webm")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded audio is empty."


def test_voice_turn_reports_unconfigured_provider() -> None:
    response = client.post(
        "/api/voice/turn",
        files={"audio": ("recording.webm", b"sample audio", "audio/webm")},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Voice processing is not configured. Select and connect a voice provider."
    )


