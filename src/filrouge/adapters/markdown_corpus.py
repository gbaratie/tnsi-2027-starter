from pathlib import Path

from filrouge.domain.retrieval import Document


def load_markdown_documents(directory: Path, version: str = "v1") -> list[Document]:
    """Un fichier = un Document ; le nom du fichier sert d'identifiant."""
    files = sorted([*directory.glob("*.md"), *directory.glob("*.txt")])
    return [
        Document(
            id=path.stem,
            title=path.stem.replace("-", " ").title(),
            text=path.read_text(encoding="utf-8"),
            version=version,
        )
        for path in files
    ]