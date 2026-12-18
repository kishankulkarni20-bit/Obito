# Obito

Obito is a desktop audio prototype with a FastAPI scaffold. Piper provides local
speech output, and `sounddevice`/NumPy capture and play microphone audio.
Speech recognition, AI responses, MCP tools, and RAG are not connected yet.

## Project layout

```text
app/
  api/routes/       HTTP endpoints
  core/             Application configuration
  mcp/              MCP server and tool integrations
  rag/              Retrieval and vector-store integration
  services/         Assistant orchestration
  voice/            Local desktop audio and Piper speech output
  main.py           FastAPI application
tests/              Automated tests
```

## Run the desktop audio test

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m piper_tts.download_voices en_US-lessac-medium --data-dir models\voices
python -m app.voice.desktop
```

The first command downloads the Piper voice model. The desktop test speaks a
prompt, records from the default microphone for five seconds, saves a WAV file
under `data\recordings`, and plays it back. Use `--seconds 8` to change the
recording length.

The FastAPI scaffold can still be started with `uvicorn app.main:app --reload`.
Its voice endpoint returns `503` until speech recognition and an assistant
response engine are added.
