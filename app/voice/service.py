import os

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv() -> bool:
        return False
from importlib import import_module

load_dotenv()


class VoiceConfigurationError(RuntimeError):
    pass


def process_voice_turn(
    audio_data: bytes,
    filename: str,
    content_type: str,
) -> tuple[str, str, bytes]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "replace_with_your_api_key":
        raise VoiceConfigurationError(
            "Set OPENAI_API_KEY in your environment before using voice features."
        )

    OpenAI = import_module("openai").OpenAI
    client = OpenAI(api_key=api_key)
    transcription = client.audio.transcriptions.create(
        model="gpt-4o-mini-transcribe",
        file=(filename, audio_data, content_type),
    )
    transcript = transcription.text.strip()
    if not transcript:
        return "", "", b""

    response = client.responses.create(
        model="gpt-4.1-mini",
        instructions=(
            "You are Obito, a helpful voice assistant. Answer clearly and "
            "concisely, using language that sounds natural when spoken aloud."
        ),
        input=transcript,
    )
    reply = response.output_text.strip()
    if not reply:
        return transcript, "", b""

    speech = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="alloy",
        input=reply,
        response_format="mp3",
    )
    return transcript, reply, speech.content
