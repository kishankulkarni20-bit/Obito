from fastapi import FastAPI  # type: ignore[reportMissingImports]

from app.api.routes.health import router as health_router

app = FastAPI(title="Obito", description="Agentic voice assistant API")
app.include_router(health_router)
