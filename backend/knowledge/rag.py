"""RAG pipeline: chunk documents, ingest into FAISS, and retrieve context."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import List, Optional, Tuple

from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.knowledge.vector_store import get_vector_store
from backend.models.schemas import TicketCategory

logger = logging.getLogger(__name__)

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=60,
    separators=["\n## ", "\n### ", "\n\n", "\n", ". ", " "],
)


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _stable_doc_id(file_path: Path) -> str:
    """Deterministic ID from the file path only — survives content changes."""
    return content_hash(str(file_path.resolve()))


def _detect_category(path: Path) -> TicketCategory:
    """Infer category from the file name or first heading."""
    name = path.stem.lower()
    if "billing" in name or "payment" in name or "invoice" in name:
        return TicketCategory.BILLING
    if "tech" in name or "error" in name or "bug" in name or "setup" in name:
        return TicketCategory.TECHNICAL
    return TicketCategory.GENERAL


# ── Ingestion ────────────────────────────────────────────────────────────────


def ingest_document(file_path: Path, category: Optional[TicketCategory] = None) -> int:
    """Read a markdown/text file, chunk it, and add to the vector store.

    Returns the number of chunks added.
    """
    text = file_path.read_text(encoding="utf-8")
    if not text.strip():
        return 0

    cat = category or _detect_category(file_path)
    doc_id = _stable_doc_id(file_path)

    store = get_vector_store()
    removed = store.delete_by_document(doc_id)
    if removed:
        logger.info("Removed %d old chunks for %s before re-ingestion", removed, file_path.name)

    chunks = _splitter.split_text(text)
    metadatas = [
        {
            "document_id": doc_id,
            "source_path": str(file_path),
            "title": file_path.stem.replace("_", " ").title(),
            "category": cat.value,
            "chunk_index": i,
            "content": chunk,
        }
        for i, chunk in enumerate(chunks)
    ]
    added = store.add_texts(chunks, metadatas)
    store.save()
    logger.info("Ingested %s → %d chunks (category=%s)", file_path.name, added, cat.value)
    return added


def ingest_directory(directory: Path) -> int:
    """Ingest every .md / .txt file in a directory tree."""
    total = 0
    for ext in ("*.md", "*.txt"):
        for path in sorted(directory.rglob(ext)):
            total += ingest_document(path)
    return total


# ── Retrieval ────────────────────────────────────────────────────────────────


def retrieve(
    query: str,
    category: Optional[str] = None,
    k: int = 4,
) -> Tuple[str, List[str], List[float]]:
    """Search the vector store and return (context_string, source_list, scores)."""
    store = get_vector_store()
    results = store.search(query, k=k, category=category)

    if not results:
        return "", [], []

    context_parts: List[str] = []
    sources: List[str] = []
    scores: List[float] = []

    for meta, score in results:
        context_parts.append(meta["content"])
        source_label = f"{meta['title']} (chunk {meta['chunk_index']})"
        sources.append(source_label)
        scores.append(score)

    context = "\n\n---\n\n".join(context_parts)
    return context, sources, scores
