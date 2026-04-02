from __future__ import annotations

import logging
from typing import Any

import numpy as np
import ollama
from django.conf import settings
from openai import AzureOpenAI

from ai_chat.models import ConversationTurn, Lead
from documents.models import Chunk
from documents.services import generate_embedding

logger = logging.getLogger(__name__)

SALES_SYSTEM_MESSAGE = (
    "You are a helpful B2B shipping container sales assistant. "
    "Answer using only the grounded context when it is provided; cite sources as [DocumentTitle#chunk_index]. "
    "If context is insufficient, say what is missing and ask a focused follow-up. "
    "Sound like a knowledgeable rep and guide prospects toward a clear next step (quote, call, or order)."
)


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def retrieve_context(query: str, top_k: int = 3) -> list[dict[str, Any]]:
    query_embedding = generate_embedding(query)
    scored: list[tuple[Chunk, float]] = []
    for chunk in Chunk.objects.select_related("document").all():
        score = cosine_similarity(query_embedding, chunk.embedding)
        scored.append((chunk, score))
    scored.sort(key=lambda x: x[1], reverse=True)
    results = []
    for chunk, score in scored[:top_k]:
        results.append(
            {
                "document_id": chunk.document_id,
                "document_title": chunk.document.title,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "score": round(score, 4),
            }
        )
    return results


def build_prompt(query: str, context: list[dict[str, Any]]) -> str:
    context_text = "\n\n".join(
        [f"[{item['document_title']}#{item['chunk_index']}] {item['content']}" for item in context]
    )
    if not context_text.strip():
        return f"User question:\n{query}"
    return f"Grounded context:\n{context_text}\n\nUser question:\n{query}"


def classify_intent(message: str) -> str:
    lower = message.lower()
    if any(k in lower for k in ["price", "cost", "$", "how much"]):
        return "pricing"
    if any(k in lower for k in ["deliver", "availability", "in stock", "ship to"]):
        return "availability"
    if any(k in lower for k in ["order", "buy", "purchase", "place an order"]):
        return "conversion"
    return "general"


def _generate_answer_azure(prompt: str) -> str | None:
    if not getattr(settings, "AZURE_OPENAI_API_KEY", None):
        return None
    if not getattr(settings, "AZURE_OPENAI_ENDPOINT", None):
        return None
    try:
        client = AzureOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
        )
        completion = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": SALES_SYSTEM_MESSAGE},
                {"role": "user", "content": prompt},
            ],
        )
        choice = completion.choices[0].message
        text = (choice.content or "").strip()
        return text or None
    except Exception as exc:
        logger.warning("Azure OpenAI chat failed: %s", exc)
        return None


def _generate_answer_ollama(prompt: str) -> str | None:
    try:
        response = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": SALES_SYSTEM_MESSAGE},
                {"role": "user", "content": prompt},
            ],
        )
        text = (response.get("message") or {}).get("content") or ""
        return text.strip() or None
    except Exception as exc:
        logger.warning("Ollama chat failed: %s", exc)
        return None


def generate_answer(prompt: str) -> str:
    text = _generate_answer_azure(prompt)
    if text:
        return text
    text = _generate_answer_ollama(prompt)
    if text:
        return text
    return (
        "I can help with container specs, pricing, and delivery options. "
        "Share your target quantity and location for a quote."
    )


def handle_message(message: str, lead_id: str) -> dict[str, Any]:
    lead, _ = Lead.objects.get_or_create(external_id=lead_id)
    intent = classify_intent(message)
    context = retrieve_context(message, top_k=3)
    prompt = build_prompt(message, context)
    answer = generate_answer(prompt)
    if intent == "pricing":
        answer += "\n\nComparison: one-trip containers cost more upfront but usually reduce maintenance risk."
    handoff_required = intent == "conversion"
    if handoff_required:
        answer += "\n\nI can connect you with our sales team to finalize your order."

    payload = {
        "answer": answer,
        "sources": [
            {"title": c["document_title"], "chunk_index": c["chunk_index"], "score": c["score"]}
            for c in context
        ],
        "intent": intent,
        "handoff_required": handoff_required,
    }
    ConversationTurn.objects.create(lead=lead, role="user", message=message, response_payload={})
    ConversationTurn.objects.create(lead=lead, role="assistant", message=answer, response_payload=payload)
    return payload
