# Obito

Obito is a browser-based voice assistant starter built with FastAPI. Its first
voice loop records microphone audio, transcribes it, generates a response, and
returns spoken audio. MCP tools and RAG are planned next integrations.

## Project layout

```text
app/
  api/routes/       HTTP endpoints
  core/             Application configuration
  mcp/              MCP server and tool integrations
  rag/              Retrieval and vector-store integration
  services/         Assistant orchestration
  voice/            Speech-to-text and text-to-speech pipeline
  web/              Browser voice interface
  main.py           FastAPI application
tests/              Automated tests
```

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and replace the placeholder with your OpenAI API key.
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` in your browser and allow microphone access.
The voice endpoint is `POST /api/voice/turn`; API documentation is available at
`http://127.0.0.1:8000/docs`.

The initial speech and response pipeline uses OpenAI transcription, Responses,
and text-to-speech APIs. Add your own API key to the environment; never commit
it to source control. MCP tool calling and RAG/vector-store retrieval are not
connected yet.
