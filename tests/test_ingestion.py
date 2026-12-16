from filrouge.adapters.deterministic_embedding import DeterministicEmbedding
from filrouge.adapters.in_memory_vector_store import InMemoryVectorStore
from filrouge.application.use_cases.ingest_documents import IngestDocuments
from filrouge.domain.retrieval import Document


def test_ingestion_is_idempotent() -> None:
    store = InMemoryVectorStore()
    ingest = IngestDocuments(DeterministicEmbedding(), store)
    doc = Document(id="guide", title="Guide", version="v1",
                   text="Premier paragraphe.\n\nDeuxième paragraphe.")

    assert ingest.execute([doc]) == 2   # deux paragraphes, deux passages
    ingest.execute([doc])              # on réindexe la même version
    assert store.size == 2             # … sans doublon