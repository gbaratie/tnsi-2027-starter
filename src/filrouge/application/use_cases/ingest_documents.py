from filrouge.application.ports.embedding import EmbeddingPort
from filrouge.application.ports.vector_store import VectorStorePort
from filrouge.domain.retrieval import Chunk, Document


class IngestDocuments:
    def __init__(self, embedding: EmbeddingPort, vector_store: VectorStorePort,
                 max_chars: int = 800) -> None:
        self._embedding = embedding
        self._vector_store = vector_store
        self._max_chars = max_chars

    def _split(self, document: Document) -> list[Chunk]:
        paragraphs = [p.strip() for p in document.text.split("\n\n") if p.strip()]
        pieces = [p[i : i + self._max_chars]
                  for p in paragraphs for i in range(0, len(p), self._max_chars)]
        return [
            Chunk(id=f"{document.id}:{document.version}:{position}",
                  document_id=document.id, source_name=document.title,
                  text=text, position=position, version=document.version)
            for position, text in enumerate(pieces)
        ]

    def execute(self, documents: list[Document]) -> int:
        chunks = [chunk for document in documents
                  for chunk in self._split(document)]
        embeddings = self._embedding.embed([chunk.text for chunk in chunks])
        self._vector_store.upsert(chunks, embeddings,
                                  self._embedding.model_name)
        return len(chunks)