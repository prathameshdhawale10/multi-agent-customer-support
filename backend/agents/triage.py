"""Triage Agent — classifies incoming messages into billing / technical / general."""

from __future__ import annotations

import logging

from langchain_core.messages import HumanMessage, SystemMessage

from backend.config import get_llm

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a customer support triage agent. Your ONLY job is to classify
the customer's message into exactly one of these categories:

- billing   — invoices, payments, subscriptions, pricing, refunds, plan changes
- technical — bugs, errors, setup issues, how-to questions, integrations, performance
- general   — account management, feedback, feature requests, general inquiries

Respond with ONLY the category name in lowercase. No explanation."""

VALID_CATEGORIES = {"billing", "technical", "general"}


def classify(user_message: str) -> str:
    """Return one of 'billing', 'technical', or 'general'."""
    try:
        llm = get_llm()
        response = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_message),
        ])
        category = response.content.strip().lower().rstrip(".")

        if category not in VALID_CATEGORIES:
            for v in VALID_CATEGORIES:
                if v in category:
                    category = v
                    break
            else:
                logger.warning("Triage returned unexpected category '%s', defaulting to general", category)
                category = "general"

    except Exception:
        logger.exception("Triage agent failed, defaulting to general")
        category = "general"

    logger.info("Triage classified message as: %s", category)
    return category
