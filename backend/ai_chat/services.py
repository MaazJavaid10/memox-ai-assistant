from __future__ import annotations

from typing import Any

import numpy as np
import ollama
from django.conf import settings

from ai_chat.models import ConversationTurn, Lead
from documents.models import Chunk
from documents.services import generate_embedding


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
    return (
        "You are a helpful B2B shipping container sales assistant. "
        "Use only grounded context, cite sources like [Doc#Chunk], and guide toward conversion.\n\n"
        f"Context:\n{context_text}\n\nUser question:\n{query}"
    )


def classify_intent(message: str) -> str:
    lower = message.lower()
    if any(k in lower for k in ["price", "cost", "$", "how much"]):
        return "pricing"
    if any(k in lower for k in ["deliver", "availability", "in stock", "ship to"]):
        return "availability"
    if any(k in lower for k in ["order", "buy", "purchase", "place an order"]):
        return "conversion"
    return "general"


def generate_answer(prompt: str) -> str:
    try:
        response = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
        return response["message"]["content"]
    except Exception:
        return "I can help with container specs, pricing, and delivery options. Share your target quantity and location for a quote."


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
