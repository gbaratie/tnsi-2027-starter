"""Bootstrap : assemblage et injection des dépendances."""

from dataclasses import dataclass
from pathlib import Path

from filrouge.adapters.adk_text_generator import AdkTextGenerator
from filrouge.adapters.chroma_vector_store import ChromaVectorStore
from filrouge.adapters.deterministic_embedding import DeterministicEmbedding
from filrouge.adapters.in_memory_vector_store import InMemoryVectorStore
from filrouge.adapters.markdown_corpus import load_markdown_documents
from filrouge.application.ports.text_generator import TextGeneratorPort
from filrouge.application.ports.vector_store import VectorStorePort
from filrouge.application.use_cases.ask_with_rag import AskWithRag
from filrouge.application.use_cases.chat_with_simulation import ChatWithSimulation
from filrouge.application.use_cases.ingest_documents import IngestDocuments
from filrouge.config import AppConfig
from filrouge.domain.exceptions import ConfigurationError
from filrouge.domain.retrieval import Document

FALLBACK_CORPUS = Path("tp/fixtures/music-library/corpus")


@dataclass
class ApplicationContainer:
    """Conteneur des use cases instanciés."""

    chat_with_simulation: ChatWithSimulation


@dataclass
class RagContainer:
    ingest_documents: IngestDocuments
    ask_with_rag: AskWithRag


def build_text_generator(provider: str | None = None) -> TextGeneratorPort:
    """Même runtime ADK pour le mode local et les fournisseurs réels."""
    return AdkTextGenerator(provider)


def build_vector_store(kind: str | None = None) -> VectorStorePort:
    kind = kind or AppConfig.VECTOR_STORE
    if kind == "memory":
        return InMemoryVectorStore()
    if kind == "chroma":
        return ChromaVectorStore(str(AppConfig.CHROMA_DIR))
    raise ConfigurationError(f"FILROUGE_VECTOR_STORE inconnu : {kind!r}")


def load_corpus() -> tuple[Path, list[Document]]:
    for directory in (AppConfig.SOURCES_DIR, FALLBACK_CORPUS):
        documents = load_markdown_documents(directory) if directory.is_dir() else []
        if documents:
            return directory, documents
    raise ConfigurationError("Aucun document dans data/sources/ ni dans le corpus de secours.")


def create_rag() -> RagContainer:
    embedding = DeterministicEmbedding()
    store = build_vector_store()
    return RagContainer(
        ingest_documents=IngestDocuments(embedding, store),
        ask_with_rag=AskWithRag(embedding, store, build_text_generator()),
    )


def create_application() -> ApplicationContainer:
    """Fabrique et assemble les adaptateurs et use cases du Lot 0."""
    text_generator = build_text_generator()

    return ApplicationContainer(
        chat_with_simulation=ChatWithSimulation(text_generator=text_generator),
    )
