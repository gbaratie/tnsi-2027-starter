"""Adaptateur Chroma optionnel pour le parcours live du lot 2."""

from filrouge.domain.exceptions import ConfigurationError
from filrouge.domain.retrieval import Chunk, RetrievedChunk


class ChromaVectorStore:
    """Isole Chroma derrière le port de recherche vectorielle."""

    def __init__(self, persist_directory: str, collection_name: str = "filrouge") -> None:
        try:
            import chromadb
        except ImportError as error:
            raise ConfigurationError("Installez l'extra RAG pour utiliser Chroma.") from error
        client = chromadb.PersistentClient(path=persist_directory)
        self._collection = client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})

    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]], embedding_model: str) -> None:
        self._collection.upsert(
            ids=[chunk.id for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk.text for chunk in chunks],
            metadatas=[
                {
                    "document_id": chunk.document_id,
                    "source_name": chunk.source_name,
                    "position": chunk.position,
                    "version": chunk.version,
                    "embedding_model": embedding_model,
                }
                for chunk in chunks
            ],
        )

    def search(
        self,
        query_embedding: list[float],
        *,
        limit: int,
        min_score: float,
        embedding_model: str,
    ) -> list[RetrievedChunk]:
        result = self._collection.query(query_embeddings=[query_embedding], n_results=limit)
        chunks: list[RetrievedChunk] = []
        for chunk_id, text, metadata, distance in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
            strict=True,
        ):
            if metadata["embedding_model"] != embedding_model:
                raise ConfigurationError("L'index Chroma doit être reconstruit avec le modèle configuré.")
            score = 1.0 - float(distance)
            if score >= min_score:
                chunks.append(
                    RetrievedChunk(
                        chunk=Chunk(
                            id=chunk_id,
                            document_id=metadata["document_id"],
                            source_name=metadata["source_name"],
                            text=text,
                            position=int(metadata["position"]),
                            version=metadata["version"],
                        ),
                        score=score,
                    )
                )
        return chunks
