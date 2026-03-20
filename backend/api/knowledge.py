"""Knowledge base API — ingest documents, check status, trigger re-ingestion."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, UploadFile, File

from backend.config import get_settings
from backend.knowledge.rag import ingest_directory, ingest_document
from backend.knowledge.vector_store import get_vector_store

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.get("/status")
async def status():
    store = get_vector_store()
    settings = get_settings()
    kb_path = Path(settings.knowledge_base_path)
    files = list(kb_path.rglob("*.md")) + list(kb_path.rglob("*.txt")) if kb_path.exists() else []
    return {
        "total_vectors": store.total_vectors,
        "knowledge_base_path": settings.knowledge_base_path,
        "document_files": [str(f) for f in files],
        "document_count": len(files),
    }


@router.post("/ingest")
async def ingest_all():
    """Re-ingest the entire knowledge base directory."""
    settings = get_settings()
    kb_path = Path(settings.knowledge_base_path)
    if not kb_path.exists():
        return {"error": f"Knowledge base path not found: {kb_path}"}
    total = ingest_directory(kb_path)
    return {"status": "ok", "chunks_ingested": total}


@router.post("/ingest/{filename}")
async def ingest_single(filename: str):
    """Re-ingest a specific file from the knowledge base."""
    settings = get_settings()
    file_path = Path(settings.knowledge_base_path) / filename
    if not file_path.exists():
        return {"error": f"File not found: {file_path}"}
    chunks = ingest_document(file_path)
    return {"status": "ok", "file": filename, "chunks_ingested": chunks}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a new document into the knowledge base and ingest it."""
    settings = get_settings()
    kb_path = Path(settings.knowledge_base_path)
    kb_path.mkdir(parents=True, exist_ok=True)

    dest = kb_path / file.filename
    content = await file.read()
    dest.write_bytes(content)

    chunks = ingest_document(dest)
    return {"status": "ok", "file": file.filename, "chunks_ingested": chunks}
