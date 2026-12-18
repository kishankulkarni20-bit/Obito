import argparse
import time
from pathlib import Path

from app.services.assistant import (
    WAKE_ACKNOWLEDGEMENT,
    extract_wake_phrase,
    respond,
)
from app.voice.service import (
    listen_for_utterance,
    load_voice,
    play_recording,
    record_microphone,
    save_recording,
    speak,
)
from app.voice.stt import load_transcriber, transcribe_recording

DEFAULT_MODEL = Path("models") / "voices" / "en_US-lessac-medium.onnx"
DEFAULT_RECORDING = Path("data") / "recordings" / "microphone-test.wav"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Obito's local, command-based voice assistant."
    )
    parser.add_argument(
        "--seconds",
        type=float,
        default=15.0,
        help="Maximum length of one spoken turn before it is processed.",
    )
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--speech-model", default="base")
    parser.add_argument("--audio-test", action="store_true")
    args = parser.parse_args()

    voice = load_voice(args.model)

    if args.audio_test:
        speak(
            voice,
            "Obito local audio is ready. I will record your microphone, "
            "then play the recording back.",
        )
        input("Press Enter to record...")
        recording = record_microphone(args.seconds)
        save_recording(recording, DEFAULT_RECORDING)
        print(f"Recording saved to {DEFAULT_RECORDING}")
        speak(voice, "Recording finished. Playing it back now.")
        play_recording(recording)
        return

    transcriber = load_transcriber(args.speech_model)
    speak(
        voice,
        "Obito is listening. Say Hey Obito to begin, then ask your question. "
        "Say stop after the wake phrase to exit.",
    )

    awake_until = 0.0
    while True:
        print("Listening for Hey Obito...")
        recording = listen_for_utterance(max_utterance_seconds=args.seconds)
        transcription = transcribe_recording(transcriber, recording)
        if not transcription:
            continue

        has_wake_phrase, message = extract_wake_phrase(transcription)
        if has_wake_phrase and not message:
            print(f"Obito: {WAKE_ACKNOWLEDGEMENT}")
            speak(voice, WAKE_ACKNOWLEDGEMENT)
            time.sleep(0.75)
            awake_until = time.monotonic() + 10.0
            continue
        if not has_wake_phrase and time.monotonic() >= awake_until:
            continue

        print(f"You: {message or transcription}")
        response = respond(message)
        print(f"Obito: {response.text}")
        speak(voice, response.text)
        if response.should_exit:
            return
        awake_until = 0.0
        time.sleep(0.75)


if __name__ == "__main__":
    main()
