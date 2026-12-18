import argparse
from pathlib import Path

from app.services.assistant import respond
from app.voice.service import (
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
    parser.add_argument("--seconds", type=float, default=5.0)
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
    speak(voice, "Obito is ready. Say help to hear available commands.")

    while True:
        try:
            input("Press Enter, then speak...")
        except EOFError:
            return

        recording = record_microphone(args.seconds)
        message = transcribe_recording(transcriber, recording)
        if not message:
            reply = "I did not catch that. Please try again."
            print(f"Obito: {reply}")
            speak(voice, reply)
            continue

        print(f"You: {message}")
        response = respond(message)
        print(f"Obito: {response.text}")
        speak(voice, response.text)
        if response.should_exit:
            return


if __name__ == "__main__":
    main()
