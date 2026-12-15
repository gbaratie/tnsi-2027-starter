"""Types du domaine pour l'ingestion et le RAG."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    """Document source versionné."""

    id: str
    title: str
    text: str
    version: str

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.text.strip() or not self.version.strip():
            raise ValueError("Un document exige un id, un texte et une version.")


@dataclass(frozen=True)
class Chunk:
    """Passage reconstructible d'un document."""

    id: str
    document_id: str
    source_name: str
    text: str
    position: int
    version: str


@dataclass(frozen=True)
class RetrievedChunk:
    """Passage retourné par la recherche."""

    chunk: Chunk
    score: float


@dataclass(frozen=True)
class RagSource:
    """Source effectivement fournie au générateur."""

    chunk_id: str
    source_name: str
    passage: str
    score: float


@dataclass(frozen=True)
class RagReply:
    """Réponse RAG et preuves associées."""

    answer: str
    sources: tuple[RagSource, ...]
    is_abstention: bool
