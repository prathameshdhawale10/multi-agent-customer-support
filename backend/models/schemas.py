from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional, List
from datetime import datetime
import uuid


class TicketCategory(str, Enum):
    BILLING = "billing"
    TECHNICAL = "technical"
    GENERAL = "general"


class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# ── Chat Models ──────────────────────────────────────────────────────────────


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    category: TicketCategory
    confidence: float
    confidence_level: ConfidenceLevel
    escalated: bool
    session_id: str
    sources: List[str] = []


class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ── Knowledge Base Models ────────────────────────────────────────────────────


class KnowledgeDocument(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    title: str
    content: str
    category: TicketCategory
    source_path: str
    content_hash: str
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class DocumentChunk(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    document_id: str
    content: str
    category: TicketCategory
    source_path: str
    chunk_index: int


# ── HITL / Drift Detection Models ───────────────────────────────────────────


class ChangeType(str, Enum):
    MODIFIED = "modified"
    NEW = "new"
    DELETED = "deleted"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class DriftDetection(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    document_title: str
    source_path: str
    category: TicketCategory
    change_type: ChangeType
    old_hash: Optional[str] = None
    new_hash: str
    diff_summary: str = ""
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    status: ReviewStatus = ReviewStatus.PENDING
    reviewer_notes: Optional[str] = None
    reviewed_at: Optional[datetime] = None


class ReviewAction(BaseModel):
    action: ReviewStatus
    reviewer_notes: Optional[str] = None


# ── LangGraph State ─────────────────────────────────────────────────────────


class SupportState(dict):
    """TypedDict-compatible state for the LangGraph workflow."""

    user_message: str
    session_id: str
    chat_history: List[dict]
    category: Optional[str]
    specialist_response: Optional[str]
    rag_sources: List[str]
    rag_scores: List[float]
    confidence: Optional[float]
    confidence_level: Optional[str]
    escalated: bool
    final_response: Optional[str]
