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
.\run_obito.ps1
```

In VS Code, press `Ctrl+Shift+B` and choose **Obito: setup and run voice assistant**.

The launcher creates `.venv` if needed, installs packages, downloads the Piper
voice if missing, then starts Obito. Faster-Whisper downloads its `base` model
on first launch. Obito then listens continuously: speak, pause for about one
second, and it will respond without pressing Enter. Say `help`, `hello`,
`what time is it`, `what is today's date`, `repeat after me ...`, or `stop`.
Options: `.\run_obito.ps1 -Seconds 20 -SpeechModel tiny`. `Seconds` sets the
maximum length for one utterance. Speech is processed locally after models
download; downloaded models and recordings are excluded from Git. The
microphone stays active while Obito is running.

Run `.\run_obito.ps1 -AudioTest` to test microphone recording and playback
without speech recognition.

The FastAPI scaffold can still be started with `uvicorn app.main:app --reload`;
currently it exposes only `/health`. Assistant commands are intentionally
hand-written in [app/services/assistant.py](app/services/assistant.py); add new
explicit skills there.
