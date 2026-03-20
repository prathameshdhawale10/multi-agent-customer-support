"""LangGraph workflow wiring the three agents into a stateful pipeline:

    User message → Triage → Specialist (RAG) → Escalation → Response / Human Review
"""

from __future__ import annotations

import logging
import uuid
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, StateGraph

from backend.agents import escalation, specialist, triage

logger = logging.getLogger(__name__)


# ── State schema ─────────────────────────────────────────────────────────────

class SupportState(TypedDict, total=False):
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


# ── Node functions ───────────────────────────────────────────────────────────


def triage_node(state: SupportState) -> Dict[str, Any]:
    category = triage.classify(state["user_message"])
    return {"category": category}


def specialist_node(state: SupportState) -> Dict[str, Any]:
    response, sources, scores = specialist.generate_response(
        user_message=state["user_message"],
        category=state["category"],
        chat_history=state.get("chat_history", []),
    )
    return {
        "specialist_response": response,
        "rag_sources": sources,
        "rag_scores": scores,
    }


def escalation_node(state: SupportState) -> Dict[str, Any]:
    result = escalation.evaluate(
        user_message=state["user_message"],
        category=state["category"],
        specialist_response=state["specialist_response"],
        rag_sources=state.get("rag_sources", []),
        rag_scores=state.get("rag_scores", []),
    )
    escalated = result["escalated"]

    if escalated:
        final = (
            "I want to make sure you get the best possible answer, so I've "
            "escalated your question to a human specialist who will review it "
            "shortly. In the meantime, here's what I found:\n\n"
            f"{state['specialist_response']}"
        )
    else:
        final = state["specialist_response"]

    return {
        "confidence": result["confidence"],
        "confidence_level": result["level"],
        "escalated": escalated,
        "final_response": final,
    }


# ── Routing ──────────────────────────────────────────────────────────────────

def should_end(state: SupportState) -> str:
    return END


# ── Graph construction ───────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(SupportState)

    graph.add_node("triage", triage_node)
    graph.add_node("specialist", specialist_node)
    graph.add_node("escalation", escalation_node)

    graph.set_entry_point("triage")
    graph.add_edge("triage", "specialist")
    graph.add_edge("specialist", "escalation")
    graph.add_edge("escalation", END)

    return graph


_compiled = None


def get_compiled_graph():
    global _compiled
    if _compiled is None:
        _compiled = build_graph().compile()
    return _compiled


# ── Public entry point ───────────────────────────────────────────────────────

def run_support_pipeline(
    user_message: str,
    session_id: str | None = None,
    chat_history: list[dict] | None = None,
) -> SupportState:
    """Execute the full triage → specialist → escalation pipeline."""
    app = get_compiled_graph()
    initial_state: SupportState = {
        "user_message": user_message,
        "session_id": session_id or uuid.uuid4().hex[:12],
        "chat_history": chat_history or [],
        "category": None,
        "specialist_response": None,
        "rag_sources": [],
        "rag_scores": [],
        "confidence": None,
        "confidence_level": None,
        "escalated": False,
        "final_response": None,
    }
    result = app.invoke(initial_state)
    logger.info(
        "Pipeline complete: category=%s confidence=%.2f escalated=%s",
        result.get("category"),
        result.get("confidence", 0),
        result.get("escalated"),
    )
    return result
