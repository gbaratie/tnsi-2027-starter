"""Contrats des briques RAG fournies : types, embedding fake et index mémoire.

Ces tests protègent ce qui est livré dans le starter. Vos propres tests
d'ingestion et de question-réponse viennent s'ajouter à côté.
"""

import pytest

from app.adapters.deterministic_embedding import DeterministicEmbedding
from app.adapters.in_memory_vector_store import InMemoryVectorStore
from app.domain.exceptions import ConfigurationError
from app.domain.retrieval import Chunk, Document


def make_chunk(chunk_id: str, text: str) -> Chunk:
    return Chunk(id=chunk_id, document_id="doc-1", source_name="Doc 1", text=text, position=0, version="v1")


def test_document_requires_id_text_and_version() -> None:
    with pytest.raises(ValueError):
        Document(id="doc-1", title="Doc", text="   ", version="v1")


def test_deterministic_embedding_is_stable_and_named() -> None:
    embedding = DeterministicEmbedding(dimensions=16)

    first, second = embedding.embed(["Amina joue de la trompette."] * 2)

    assert first == second
    assert len(first) == 16
    assert embedding.model_name == "fake-hash-v2-16d"


def test_upsert_replaces_a_chunk_with_the_same_id() -> None:
    embedding = DeterministicEmbedding()
    store = InMemoryVectorStore()
    chunk = make_chunk("doc-1:v1:0", "Amina joue de la trompette.")

    for _ in range(2):
        store.upsert([chunk], embedding.embed([chunk.text]), embedding.model_name)

    assert store.size == 1


def test_search_respects_limit_and_threshold() -> None:
    embedding = DeterministicEmbedding()
    store = InMemoryVectorStore()
    chunks = [make_chunk(f"doc-1:v1:{index}", f"passage numéro {index}") for index in range(5)]
    store.upsert(chunks, embedding.embed([chunk.text for chunk in chunks]), embedding.model_name)
    query = embedding.embed(["passage numéro 2"])[0]

    assert len(store.search(query, limit=3, min_score=-1.0, embedding_model=embedding.model_name)) == 3
    assert store.search(query, limit=3, min_score=1.01, embedding_model=embedding.model_name) == []


def test_search_refuses_an_index_built_with_another_model() -> None:
    store = InMemoryVectorStore()
    indexed_with = DeterministicEmbedding(dimensions=32)
    chunk = make_chunk("doc-1:v1:0", "Amina joue de la trompette.")
    store.upsert([chunk], indexed_with.embed([chunk.text]), indexed_with.model_name)
    asked_with = DeterministicEmbedding(dimensions=64)

    with pytest.raises(ConfigurationError, match="réindexation"):
        store.search(asked_with.embed(["trompette"])[0], limit=3, min_score=0.0, embedding_model=asked_with.model_name)


def test_list_and_clear_the_index() -> None:
    embedding = DeterministicEmbedding()
    store = InMemoryVectorStore()
    chunks = [make_chunk(f"doc-1:v1:{index}", f"passage {index}") for index in (1, 0)]
    store.upsert(chunks, embedding.embed([chunk.text for chunk in chunks]), embedding.model_name)

    assert len(store.list_chunks()) == 2
    store.clear()
    assert store.list_chunks() == []


def test_chroma_store_honours_the_same_contract(tmp_path) -> None:
    pytest.importorskip("chromadb")
    from app.adapters.chroma_vector_store import ChromaVectorStore

    embedding = DeterministicEmbedding()
    store = ChromaVectorStore(str(tmp_path / "chroma"))
    chunk = make_chunk("doc-1:v1:0", "Amina joue de la trompette.")
    for _ in range(2):
        store.upsert([chunk], embedding.embed([chunk.text]), embedding.model_name)

    assert store.list_chunks() == [chunk]
    found = store.search(embedding.embed(["trompette"])[0], limit=3, min_score=0.0,
                         embedding_model=embedding.model_name)
    assert [result.chunk.id for result in found] == ["doc-1:v1:0"]
    store.clear()
    assert store.list_chunks() == []
