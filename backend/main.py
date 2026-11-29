"""
DAKSH 2.0 Backend — Production FastAPI Application
Features:
- Lifespan-managed DB initialization & background agent lifecycle
- Structured logging
- Rate limiting (slowapi)
- Restricted CORS origins from config
- Real /healthz & /readyz endpoints
"""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from agents import get_recent_agent_logs, start_agents
from config import get_settings
from db import check_db_health, init_db
from routes.auth import router as auth_router
from routes.chat import router as chat_router
from routes.contractors import router as contractors_router
from routes.contracts import router as contracts_router
from routes.jobs import router as jobs_router
from routes.safety import router as safety_router
from routes.voice import router as voice_router
from routes.workers import router as workers_router
from security import get_current_user, limiter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("daksh.main")

settings = get_settings()
IS_VERCEL = bool(os.environ.get("VERCEL"))
UPLOADS_DIR = (
    Path("/tmp/daksh_uploads")
    if IS_VERCEL
    else Path(__file__).resolve().parent / "uploads"
)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database and manage background agent lifecycle cleanly."""
    init_db()
    logger.info("Database initialized (sqlite=%s)", settings.is_sqlite)

    stop_event = asyncio.Event()
    agent_task = None
    if settings.ENABLE_BACKGROUND_AGENTS and not IS_VERCEL:
        agent_task = asyncio.create_task(start_agents(stop_event))
        logger.info("Background agents launched")

    yield

    if agent_task:
        stop_event.set()
        agent_task.cancel()
        try:
            await agent_task
        except asyncio.CancelledError:
            pass
    logger.info("DAKSH backend shut down cleanly")


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered platform for Indian construction workers — job matching, safety, voice & verified digital IDs",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Static uploads (local dev fallback)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# Routers
app.include_router(auth_router)
app.include_router(workers_router)
app.include_router(contractors_router)
app.include_router(jobs_router)
app.include_router(contracts_router)
app.include_router(safety_router)
app.include_router(voice_router)
app.include_router(chat_router)


@app.get("/")
def root():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


@app.get("/healthz")
def liveness():
    """Liveness probe."""
    return {"status": "alive"}


@app.get("/readyz")
def readiness():
    """Readiness probe — verifies actual database connectivity."""
    db_ok = check_db_health()
    return {
        "status": "ready" if db_ok else "degraded",
        "database": "connected" if db_ok else "unreachable",
    }


@app.get("/api/health")
def health_alias():
    """Backward-compatible health endpoint."""
    return readiness()


@app.get("/api/agents/logs")
def read_agent_logs(_auth=Depends(get_current_user)):
    """Authenticated endpoint for viewing recent autonomous agent activity."""
    return {"logs": get_recent_agent_logs(limit=50)}
