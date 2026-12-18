import argparse
from pathlib import Path

from app.voice.service import (
    load_voice,
    play_recording,
    record_microphone,
    save_recording,
    speak,
)

DEFAULT_MODEL = Path("models") / "voices" / "en_US-lessac-medium.onnx"
DEFAULT_RECORDING = Path("data") / "recordings" / "microphone-test.wav"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Test Obito's local microphone and Piper speech output."
    )
    parser.add_argument("--seconds", type=float, default=5.0)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    args = parser.parse_args()

    voice = load_voice(args.model)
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
    speak(
        voice,
        "Audio test complete. Speech recognition and AI responses "
        "are not configured yet.",
    )


if __name__ == "__main__":
    main()
