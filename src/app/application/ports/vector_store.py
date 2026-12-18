"""Port de recherche vectorielle."""

from typing import Protocol

from app.domain.retrieval import Chunk, RetrievedChunk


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

    def list_chunks(self) -> list[Chunk]:
        """Retourne tous les chunks indexés, pour les afficher ou les vérifier."""
        ...

    def clear(self) -> None:
        """Vide l'index avant une reconstruction complète."""
        ...
