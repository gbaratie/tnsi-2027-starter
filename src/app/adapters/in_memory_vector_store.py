"""Vector store en mémoire pour les tests de contrat."""

import math

from app.domain.exceptions import ConfigurationError
from app.domain.retrieval import Chunk, RetrievedChunk


class InMemoryVectorStore:
    """Index minimal idempotent, sans persistance ni réseau."""

    def __init__(self) -> None:
        self._entries: dict[str, tuple[Chunk, list[float], str]] = {}

    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]], embedding_model: str) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Un embedding est attendu pour chaque chunk.")
        for chunk, embedding in zip(chunks, embeddings, strict=True):
            self._entries[chunk.id] = (chunk, embedding, embedding_model)

    def search(
        self,
        query_embedding: list[float],
        *,
        limit: int,
        min_score: float,
        embedding_model: str,
    ) -> list[RetrievedChunk]:
        incompatible = {model for _, _, model in self._entries.values() if model != embedding_model}
        if incompatible:
            raise ConfigurationError("L'index utilise un autre modèle d'embedding : réindexation nécessaire.")
        results = [
            RetrievedChunk(chunk=chunk, score=self._cosine(query_embedding, embedding))
            for chunk, embedding, _ in self._entries.values()
        ]
        return [result for result in sorted(results, key=lambda item: item.score, reverse=True) if result.score >= min_score][
            :limit
        ]

    def list_chunks(self) -> list[Chunk]:
        return sorted((chunk for chunk, _, _ in self._entries.values()), key=lambda c: (c.document_id, c.position))

    def clear(self) -> None:
        self._entries.clear()

    @staticmethod
    def _cosine(left: list[float], right: list[float]) -> float:
        if len(left) != len(right):
            raise ValueError("Les vecteurs doivent avoir la même dimension.")
        denominator = math.sqrt(sum(v * v for v in left)) * math.sqrt(sum(v * v for v in right))
        return sum(a * b for a, b in zip(left, right, strict=True)) / denominator if denominator else 0.0

    @property
    def size(self) -> int:
        return len(self._entries)
