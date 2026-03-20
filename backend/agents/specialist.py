"""Specialist Agent — generates RAG-powered responses for a given category."""

from __future__ import annotations

import logging
from typing import List, Tuple

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend.config import get_llm
from backend.knowledge.rag import retrieve

logger = logging.getLogger(__name__)

SYSTEM_PROMPT_TEMPLATE = """You are a {category} support specialist. Use the knowledge
base context below to answer the customer's question accurately and helpfully.

RULES:
1. Base your answer on the provided context.
2. If the context is insufficient, say what you can answer and clearly state
   what needs further investigation.
3. Be concise but thorough.
4. Use a friendly, professional tone.

KNOWLEDGE BASE CONTEXT:
{context}"""

FALLBACK_RESPONSE = (
    "I'm sorry, I'm having trouble generating a response right now. "
    "Your question has been logged and a human agent will follow up shortly."
)


def generate_response(
    user_message: str,
    category: str,
    chat_history: List[dict] | None = None,
) -> Tuple[str, List[str], List[float]]:
    """Return (response_text, source_labels, similarity_scores)."""
    context, sources, scores = retrieve(user_message, category=category, k=4)

    if not context:
        context = "(No relevant documents found in the knowledge base.)"

    try:
        system = SYSTEM_PROMPT_TEMPLATE.format(category=category, context=context)

        messages = [SystemMessage(content=system)]
        for msg in (chat_history or []):
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=user_message))

        llm = get_llm()
        response = llm.invoke(messages)
        answer = response.content

    except Exception:
        logger.exception("Specialist agent (%s) failed", category)
        answer = FALLBACK_RESPONSE
        scores = []

    logger.info(
        "Specialist (%s) generated response with %d sources", category, len(sources)
    )
    return answer, sources, scores
