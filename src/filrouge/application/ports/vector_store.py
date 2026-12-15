"""Port de recherche vectorielle."""

from typing import Protocol

from filrouge.domain.retrieval import Chunk, RetrievedChunk


class VectorStorePort(Protocol):
    """Indexe et recherche des chunks sans exposer le SDK du fournisseur."""

    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]], embedding_model: str) -> None:
        """Insère ou remplace les chunks par identifiant stable."""
        ...

    def search(
        self,
        query_embedding: list[float],
        *,
        limit: int,
        min_score: float,
        embedding_model: str,
    ) -> list[RetrievedChunk]:
        """Retourne les passages les plus proches dans le même espace vectoriel."""
        ...
