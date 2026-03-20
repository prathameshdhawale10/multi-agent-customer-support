"""FAISS vector store with metadata tracking for category-filtered retrieval."""

from __future__ import annotations

import json
import os
import logging
from pathlib import Path
from typing import List, Optional, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from backend.config import get_settings

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self):
        settings = get_settings()
        self._encoder = SentenceTransformer(settings.embedding_model)
        self._dim = self._encoder.get_sentence_embedding_dimension()
        self._index: faiss.IndexFlatIP = faiss.IndexFlatIP(self._dim)
        self._metadata: List[dict] = []
        self._index_path = Path(settings.faiss_index_path)

    # ── persistence ──────────────────────────────────────────────────────

    def save(self) -> None:
        self._index_path.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(self._index_path / "index.faiss"))
        with open(self._index_path / "metadata.json", "w") as f:
            json.dump(self._metadata, f)
        logger.info("Vector store saved (%d vectors)", self._index.ntotal)

    def load(self) -> bool:
        idx_file = self._index_path / "index.faiss"
        meta_file = self._index_path / "metadata.json"
        if idx_file.exists() and meta_file.exists():
            self._index = faiss.read_index(str(idx_file))
            with open(meta_file) as f:
                self._metadata = json.load(f)
            logger.info("Vector store loaded (%d vectors)", self._index.ntotal)
            return True
        return False

    # ── core operations ──────────────────────────────────────────────────

    def add_texts(
        self,
        texts: List[str],
        metadatas: List[dict],
    ) -> int:
        embeddings = self._encoder.encode(texts, normalize_embeddings=True)
        embeddings = np.array(embeddings, dtype=np.float32)
        self._index.add(embeddings)
        self._metadata.extend(metadatas)
        return len(texts)

    def search(
        self,
        query: str,
        k: int = 5,
        category: Optional[str] = None,
    ) -> List[Tuple[dict, float]]:
        """Return top-k results, optionally filtered by category.

        Each result is (metadata_dict, similarity_score).
        """
        if self._index.ntotal == 0:
            return []

        embedding = self._encoder.encode([query], normalize_embeddings=True)
        embedding = np.array(embedding, dtype=np.float32)

        fetch_k = min(k * 3, self._index.ntotal) if category else k
        scores, indices = self._index.search(embedding, fetch_k)

        results: List[Tuple[dict, float]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            meta = self._metadata[idx]
            if category and meta.get("category") != category:
                continue
            results.append((meta, float(score)))
            if len(results) >= k:
                break
        return results

    def delete_by_document(self, document_id: str) -> int:
        """Remove all chunks belonging to a document and rebuild the index."""
        keep = [
            (i, m)
            for i, m in enumerate(self._metadata)
            if m.get("document_id") != document_id
        ]
        if len(keep) == len(self._metadata):
            return 0

        removed = len(self._metadata) - len(keep)

        if not keep:
            self._index = faiss.IndexFlatIP(self._dim)
            self._metadata = []
            return removed

        keep_indices = [i for i, _ in keep]
        vectors = np.array(
            [self._index.reconstruct(i) for i in keep_indices], dtype=np.float32
        )
        self._index = faiss.IndexFlatIP(self._dim)
        self._index.add(vectors)
        self._metadata = [m for _, m in keep]
        return removed

    @property
    def total_vectors(self) -> int:
        return self._index.ntotal


# Module-level singleton
_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
        _store.load()
    return _store
