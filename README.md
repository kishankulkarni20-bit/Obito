# Obito

Obito is a desktop voice assistant prototype with a FastAPI scaffold. Piper
provides local speech output, and Faster-Whisper transcribes speech locally.
Obito uses hand-written commands and local RAG over animal fact files; it does
not use a hosted AI service or third-party language model. MCP tools and a
vector database are not connected yet.

## Project layout

```text
app/
  api/routes/       HTTP endpoints
  core/             Application configuration
  mcp/              MCP server and tool integrations
  rag/              Local TF-IDF vector retrieval
  knowledge/animals/ Local animal information files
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
on first launch. Obito listens continuously and waits for **"Hey Obito"**.
Say the wake phrase, pause, then ask a question; it acknowledges the wake
phrase politely and accepts a follow-up question within ten seconds. Otherwise,
start each question with the wake phrase. Say `stop` after the wake phrase to
exit.
Other commands include `help`, `hello`, `what time is it`, `what is today's
date`, and `repeat after me ...`. You can ask animal questions such as "What do
elephants eat?" or "Where do penguins live?". Obito retrieves relevant fact
sections from `knowledge\animals` using a locally computed TF-IDF vector index
and speaks the source text; it does not invent facts. Add one Markdown file
per animal with `Aliases:`, `## Overview`, and fact sections such as
`## Habitat` and `## Diet`. Options:
`.\run_obito.ps1 -Seconds 20 -SpeechModel tiny`. `Seconds` sets the maximum
length for one utterance. Speech is processed locally after models download;
downloaded models and recordings are excluded from Git. The microphone stays
active while Obito is running.

Run `.\run_obito.ps1 -AudioTest` to test microphone recording and playback
without speech recognition.

The RAG index is rebuilt from the Markdown files in memory; no external
embedding service or persistent vector database is currently used. The FastAPI
scaffold can still be started with `uvicorn app.main:app --reload`; currently it
exposes only `/health`. Assistant commands are hand-written in
[app/services/assistant.py](app/services/assistant.py).
