"""Chat API — runs the multi-agent support pipeline and manages sessions."""

from __future__ import annotations

import asyncio
import logging
import uuid
from typing import Dict, List

from fastapi import APIRouter, HTTPException

from backend.agents.graph import run_support_pipeline
from backend.models.schemas import ChatRequest, ChatResponse, ConfidenceLevel, TicketCategory

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])

# In-memory session store (swap for Redis / DB in production)
_sessions: Dict[str, List[dict]] = {}

PIPELINE_TIMEOUT_SECONDS = 120


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    session_id = request.session_id or uuid.uuid4().hex[:12]
    history = _sessions.setdefault(session_id, [])

    try:
        result = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(
                None,
                run_support_pipeline,
                request.message,
                session_id,
                history,
            ),
            timeout=PIPELINE_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError:
        logger.error("Pipeline timed out after %ds for session %s", PIPELINE_TIMEOUT_SECONDS, session_id)
        raise HTTPException(
            status_code=504,
            detail="The agent pipeline timed out. The LLM may be overloaded — please try again.",
        )
    except ConnectionError as exc:
        logger.error("LLM connection failed: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="Cannot reach the LLM service. Make sure Ollama is running (or check your API key).",
        )
    except Exception as exc:
        logger.exception("Unexpected pipeline error for session %s", session_id)
        raise HTTPException(
            status_code=500,
            detail=f"Agent pipeline error: {exc}",
        )

    history.append({"role": "user", "content": request.message})
    history.append({"role": "assistant", "content": result["final_response"]})

    return ChatResponse(
        response=result["final_response"],
        category=TicketCategory(result["category"]),
        confidence=result["confidence"],
        confidence_level=ConfidenceLevel(result["confidence_level"]),
        escalated=result["escalated"],
        session_id=session_id,
        sources=result.get("rag_sources", []),
    )


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    history = _sessions.get(session_id)
    if history is None:
        raise HTTPException(404, "Session not found")
    return {"session_id": session_id, "messages": history}


@router.delete("/sessions/{session_id}")
async def clear_session(session_id: str):
    _sessions.pop(session_id, None)
    return {"status": "cleared"}
