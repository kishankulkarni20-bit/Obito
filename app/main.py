from fastapi import FastAPI  # type: ignore[reportMissingImports]

from app.api.routes.health import router as health_router
from app.api.routes.voice import router as voice_router
from app.api.routes.web import router as web_router

app = FastAPI(title="Obito", description="Agentic voice assistant API")
app.include_router(health_router)
app.include_router(voice_router)
app.include_router(web_router)
