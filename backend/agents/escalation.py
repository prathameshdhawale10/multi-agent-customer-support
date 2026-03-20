"""Escalation Agent — evaluates response confidence and routes low-confidence
answers to human review."""

from __future__ import annotations

import json
import logging
from typing import List

from langchain_core.messages import HumanMessage, SystemMessage

from backend.config import get_llm, get_settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a quality assurance agent for a customer support system.
Evaluate the specialist's response for accuracy and completeness.

SCORING GUIDE (0.0 – 1.0):
  1.0       — Highly confident: accurate, complete, well-sourced
  0.7 – 0.9 — Moderately confident: mostly accurate, minor gaps
  0.4 – 0.6 — Low confidence: possibly inaccurate or incomplete
  0.0 – 0.3 — Very low confidence: likely wrong or unhelpful

Respond with ONLY a JSON object (no markdown fences):
{{"confidence": <float>, "reasoning": "<one sentence>"}}"""


def evaluate(
    user_message: str,
    category: str,
    specialist_response: str,
    rag_sources: List[str],
    rag_scores: List[float],
) -> dict:
    """Return {"confidence": float, "reasoning": str, "escalated": bool, "level": str}."""
    settings = get_settings()

    avg_rag_score = sum(rag_scores) / len(rag_scores) if rag_scores else 0.0

    try:
        evaluation_input = (
            f"Customer question: {user_message}\n"
            f"Category: {category}\n"
            f"Sources used: {', '.join(rag_sources) if rag_sources else 'none'}\n"
            f"Average RAG similarity: {avg_rag_score:.2f}\n\n"
            f"Specialist response:\n{specialist_response}"
        )

        llm = get_llm()
        response = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=evaluation_input),
        ])

        raw = response.content.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
        result = json.loads(raw)
        llm_confidence = float(result.get("confidence", 0.5))
        reasoning = result.get("reasoning", "")

    except (json.JSONDecodeError, ValueError) as exc:
        logger.warning("Could not parse escalation JSON: %s", exc)
        llm_confidence = 0.5
        reasoning = "Unable to parse confidence evaluation"
    except Exception:
        logger.exception("Escalation agent failed, auto-escalating")
        llm_confidence = 0.3
        reasoning = "Escalation evaluation failed — auto-escalating for safety"

    combined_confidence = 0.6 * llm_confidence + 0.4 * min(avg_rag_score, 1.0)

    if combined_confidence >= 0.8:
        level = "high"
    elif combined_confidence >= settings.confidence_threshold:
        level = "medium"
    else:
        level = "low"

    escalated = combined_confidence < settings.confidence_threshold

    logger.info(
        "Escalation eval: llm=%.2f, rag=%.2f, combined=%.2f, level=%s, escalated=%s",
        llm_confidence, avg_rag_score, combined_confidence, level, escalated,
    )

    return {
        "confidence": round(combined_confidence, 3),
        "reasoning": reasoning,
        "escalated": escalated,
        "level": level,
    }
