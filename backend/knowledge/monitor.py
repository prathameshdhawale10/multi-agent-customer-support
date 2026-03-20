"""Document drift monitor — detects changes in knowledge base files and queues
them for human review before re-ingestion (HITL pattern)."""

from __future__ import annotations

import asyncio
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from backend.config import get_settings
from backend.models.schemas import (
    ChangeType,
    DriftDetection,
    ReviewStatus,
    TicketCategory,
)

logger = logging.getLogger(__name__)


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _detect_category(path: Path) -> TicketCategory:
    name = path.stem.lower()
    if "billing" in name or "payment" in name:
        return TicketCategory.BILLING
    if "tech" in name or "error" in name or "setup" in name:
        return TicketCategory.TECHNICAL
    return TicketCategory.GENERAL


class DriftMonitor:
    """Periodically scans the knowledge directory and compares file hashes
    with the last-known state.  Changes are placed in a review queue."""

    def __init__(self) -> None:
        self._known_hashes: Dict[str, str] = {}
        self._review_queue: Dict[str, DriftDetection] = {}
        self._running = False

    # ── review queue accessors ───────────────────────────────────────────

    @property
    def pending_reviews(self) -> List[DriftDetection]:
        return [
            d for d in self._review_queue.values() if d.status == ReviewStatus.PENDING
        ]

    @property
    def all_reviews(self) -> List[DriftDetection]:
        return list(self._review_queue.values())

    def get_review(self, review_id: str) -> Optional[DriftDetection]:
        return self._review_queue.get(review_id)

    def set_review_status(
        self,
        review_id: str,
        status: ReviewStatus,
        notes: Optional[str] = None,
    ) -> Optional[DriftDetection]:
        item = self._review_queue.get(review_id)
        if item is None:
            return None
        item.status = status
        item.reviewer_notes = notes
        item.reviewed_at = datetime.utcnow()
        return item

    # ── scanning logic ───────────────────────────────────────────────────

    def scan(self) -> List[DriftDetection]:
        """One-shot scan.  Returns newly detected drifts."""
        settings = get_settings()
        kb_path = Path(settings.knowledge_base_path)
        if not kb_path.exists():
            return []

        current_files: Dict[str, Path] = {}
        for ext in ("*.md", "*.txt"):
            for p in kb_path.rglob(ext):
                current_files[str(p)] = p

        new_detections: List[DriftDetection] = []

        for fpath_str, fpath in current_files.items():
            new_hash = _file_hash(fpath)
            old_hash = self._known_hashes.get(fpath_str)

            if old_hash is None:
                change = ChangeType.NEW
            elif old_hash != new_hash:
                change = ChangeType.MODIFIED
            else:
                continue

            detection = DriftDetection(
                document_title=fpath.stem.replace("_", " ").title(),
                source_path=fpath_str,
                category=_detect_category(fpath),
                change_type=change,
                old_hash=old_hash,
                new_hash=new_hash,
                diff_summary=f"File {'added' if change == ChangeType.NEW else 'modified'}: {fpath.name}",
            )
            self._review_queue[detection.id] = detection
            new_detections.append(detection)
            self._known_hashes[fpath_str] = new_hash

        deleted_paths = set(self._known_hashes) - set(current_files)
        for dp in deleted_paths:
            detection = DriftDetection(
                document_title=Path(dp).stem.replace("_", " ").title(),
                source_path=dp,
                category=_detect_category(Path(dp)),
                change_type=ChangeType.DELETED,
                old_hash=self._known_hashes[dp],
                new_hash="",
                diff_summary=f"File deleted: {Path(dp).name}",
            )
            self._review_queue[detection.id] = detection
            new_detections.append(detection)
            del self._known_hashes[dp]

        if new_detections:
            logger.info("Drift scan found %d change(s)", len(new_detections))
        return new_detections

    # ── background loop ──────────────────────────────────────────────────

    async def start_background(self) -> None:
        """Run periodic scans in the background."""
        settings = get_settings()
        self._running = True
        logger.info(
            "Drift monitor started (interval=%ds)", settings.drift_check_interval_seconds
        )
        while self._running:
            try:
                self.scan()
            except Exception:
                logger.exception("Error during drift scan")
            await asyncio.sleep(settings.drift_check_interval_seconds)

    def stop(self) -> None:
        self._running = False


# Module-level singleton
_monitor: Optional[DriftMonitor] = None


def get_drift_monitor() -> DriftMonitor:
    global _monitor
    if _monitor is None:
        _monitor = DriftMonitor()
    return _monitor
