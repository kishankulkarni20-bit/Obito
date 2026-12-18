# Obito

Obito is a desktop voice assistant prototype with a FastAPI scaffold. Piper
provides local speech output, and Faster-Whisper transcribes speech locally.
Obito's reply logic is implemented as explicit commands; no hosted AI service
or third-party language model is used. MCP tools and RAG are not connected yet.

## Project layout

```text
app/
  api/routes/       HTTP endpoints
  core/             Application configuration
  mcp/              MCP server and tool integrations
  rag/              Retrieval and vector-store integration
  services/         Assistant orchestration
  voice/            Microphone, local speech recognition, and Piper output
  main.py           FastAPI application
tests/              Automated tests
```

## Run the local voice assistant

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m piper_tts.download_voices en_US-lessac-medium --data-dir models\voices
python -m app.voice.desktop
```

The first launch downloads the Faster-Whisper `base` model for local speech
recognition. The Piper command downloads the local speech output voice. Press
Enter to record a five-second turn; say `help`, `hello`, `what time is it`,
`what is today's date`, `repeat after me ...`, or `stop`. Use `--seconds 8` to
change recording duration or `--speech-model tiny` for a smaller transcription
model. Speech is processed locally after its model is downloaded. Model files
and microphone recordings are excluded from Git.

Run `python -m app.voice.desktop --audio-test` to test microphone recording and
playback without speech recognition.

The FastAPI scaffold can still be started with `uvicorn app.main:app --reload`;
currently it exposes only `/health`. Assistant commands are intentionally
hand-written in [app/services/assistant.py](app/services/assistant.py); add new
explicit skills there.
