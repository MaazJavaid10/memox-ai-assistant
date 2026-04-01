import hashlib
from typing import List

import numpy as np
from django.conf import settings

from documents.models import Chunk, Document


def chunk_text(content: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    """Use overlap to preserve cross-chunk context around sentence boundaries."""
    if not content:
        return []
    chunks: List[str] = []
    start = 0
    while start < len(content):
        end = min(start + chunk_size, len(content))
        candidate = content[start:end]
        if end < len(content):
            split_at = max(candidate.rfind("\n"), candidate.rfind(". "))
            if split_at > 120:
                candidate = candidate[: split_at + 1]
                end = start + len(candidate)
        cleaned = candidate.strip()
        if cleaned:
            chunks.append(cleaned)
        if end >= len(content):
            break
        start = max(0, end - overlap)
    return chunks


def generate_embedding(text: str, dim: int | None = None) -> list[float]:
    dim = dim or settings.EMBEDDING_DIMENSION
    vector = np.zeros(dim, dtype=np.float32)
    for token in text.lower().split():
        idx = int(hashlib.sha256(token.encode("utf-8")).hexdigest(), 16) % dim
        vector[idx] += 1.0
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector /= norm
    return vector.tolist()


def ingest_document(document_id: int) -> int:
    document = Document.objects.get(id=document_id)
    Chunk.objects.filter(document=document).delete()
    chunk_count = 0
    for i, piece in enumerate(chunk_text(document.content)):
        Chunk.objects.create(
            document=document,
            content=piece,
            embedding=generate_embedding(piece),
            chunk_index=i,
            metadata={"char_count": len(piece)},
        )
        chunk_count += 1
    document.processed = True
    document.save(update_fields=["processed"])
    return chunk_count
