"""Human-in-the-Loop review API — surfaces drift detections for approval."""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.knowledge.monitor import get_drift_monitor
from backend.knowledge.rag import ingest_document
from backend.models.schemas import DriftDetection, ReviewAction, ReviewStatus

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/review", tags=["review"])


@router.get("/pending", response_model=list[DriftDetection])
async def pending_reviews():
    return get_drift_monitor().pending_reviews


@router.get("/all", response_model=list[DriftDetection])
async def all_reviews():
    return get_drift_monitor().all_reviews


@router.get("/{review_id}", response_model=DriftDetection)
async def get_review(review_id: str):
    item = get_drift_monitor().get_review(review_id)
    if item is None:
        raise HTTPException(404, "Review not found")
    return item


@router.post("/{review_id}/action", response_model=DriftDetection)
async def act_on_review(review_id: str, body: ReviewAction):
    monitor = get_drift_monitor()
    item = monitor.set_review_status(review_id, body.action, body.reviewer_notes)

    if item is None:
        raise HTTPException(404, "Review not found")

    if body.action == ReviewStatus.APPROVED:
        path = Path(item.source_path)
        if path.exists():
            chunks = ingest_document(path)
            logger.info("Approved & re-ingested %s (%d chunks)", path.name, chunks)
            return item
        else:
            logger.warning("Approved but file missing: %s", path)

    return item


@router.post("/scan")
async def trigger_scan():
    """Manually trigger a drift scan."""
    detections = get_drift_monitor().scan()
    return {
        "new_detections": len(detections),
        "items": [d.model_dump() for d in detections],
    }
