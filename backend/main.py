"""FastAPI application — wires routers, CORS, startup events, and background tasks."""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import chat, knowledge, review
from backend.config import get_settings
from backend.knowledge.monitor import get_drift_monitor
from backend.knowledge.rag import ingest_directory
from backend.knowledge.vector_store import get_vector_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("Starting up — LLM provider: %s", settings.llm_provider)

    store = get_vector_store()
    if store.total_vectors == 0:
        kb = Path(settings.knowledge_base_path)
        if kb.exists():
            count = ingest_directory(kb)
            logger.info("Initial ingestion: %d chunks from %s", count, kb)
        else:
            logger.warning("Knowledge base path does not exist: %s", kb)

    monitor = get_drift_monitor()
    monitor.scan()
    monitor_task = asyncio.create_task(monitor.start_background())

    yield

    monitor.stop()
    monitor_task.cancel()
    store.save()
    logger.info("Shutdown complete")


app = FastAPI(
    title="Multi-Agent Customer Support",
    description="3-agent pipeline (Triage → Specialist → Escalation) with HITL knowledge-base updates",
    version="0.1.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(knowledge.router)
app.include_router(review.router)


@app.get("/health")
async def health():
    store = get_vector_store()
    return {
        "status": "ok",
        "vectors": store.total_vectors,
        "pending_reviews": len(get_drift_monitor().pending_reviews),
    }
