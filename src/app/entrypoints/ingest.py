"""Reconstruit l'index vectoriel à partir des documents sources (TP S2).

    uv run ingest

Utilisable dès l'étape 5 du RAG, quand ``bootstrap.py`` fournit ``build_vector_store``,
``load_corpus`` et ``create_ingestion``. L'index est vidé puis reconstruit : un document
retiré de ``data/sources/`` disparaît aussi de l'index.
"""

from pathlib import Path

from app.config import AppConfig
from app.domain.exceptions import ConfigurationError, DomainError


def rebuild_index() -> tuple[Path, int, int]:
    """Vide l'index, réindexe tout le corpus ; retourne (dossier, documents, passages)."""
    try:
        from app.bootstrap import build_vector_store, create_ingestion, load_corpus
    except ImportError as error:
        raise ConfigurationError(
            "Terminez l'étape 5 du RAG : bootstrap.py doit fournir build_vector_store, load_corpus et create_ingestion."
        ) from error
    directory, documents = load_corpus()
    build_vector_store().clear()
    chunk_count = create_ingestion().execute(documents)
    return directory, len(documents), chunk_count


def main() -> None:
    try:
        directory, document_count, chunk_count = rebuild_index()
    except DomainError as error:
        raise SystemExit(f"❌ {getattr(error, 'message', error)}") from error
    print(f"✅ {document_count} documents lus dans {directory}")
    print(f"✅ {chunk_count} passages indexés dans « {AppConfig.VECTOR_STORE} »")
    if AppConfig.VECTOR_STORE == "chroma":
        print(f"   Index persistant : {AppConfig.CHROMA_DIR}/ · à visualiser dans la page « Corpus et index »")
    else:
        print("   Index en mémoire : il disparaît à la fin de cette commande (APP_VECTOR_STORE=chroma pour le garder).")


if __name__ == "__main__":
    main()
