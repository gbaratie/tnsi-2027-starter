"""Page « Corpus et index » (fournie, TP S2) : ce qui est dans les sources et ce qui est indexé.

Deux espaces à comparer :
- les sources : un fichier de ``data/sources/`` (ou du corpus de secours) = un document ;
- l'index : les passages (chunks) rangés dans le vector store, avec leur identifiant.
La page passe par le bootstrap, comme les autres écrans : elle ne crée aucun adaptateur.
"""

from collections import defaultdict

import streamlit as st

from app.config import AppConfig
from app.domain.exceptions import DomainError
from app.entrypoints.ingest import rebuild_index

st.header("🗂️ Corpus et index")
st.caption("À gauche ce que vous avez déposé, à droite ce que le RAG peut retrouver. Les deux doivent correspondre.")

try:
    from app.bootstrap import build_vector_store, load_corpus

    directory, documents = load_corpus()
    chunks = build_vector_store().list_chunks()
except (ImportError, DomainError) as error:
    st.error(getattr(error, "message", "Terminez l'étape 5 du RAG : bootstrap.py doit fournir load_corpus."))
    st.stop()

chunks_by_document = defaultdict(list)
for chunk in chunks:
    chunks_by_document[chunk.document_id].append(chunk)
source_ids = {document.id for document in documents}
not_indexed = [document for document in documents if document.id not in chunks_by_document]
orphans = sorted(set(chunks_by_document) - source_ids)

c1, c2, c3 = st.columns(3)
c1.metric("Documents sources", len(documents))
c2.metric("Passages indexés", len(chunks))
c3.metric("Index", AppConfig.VECTOR_STORE)

left, right = st.columns([3, 2])
left.caption(f"Sources : `{directory}`")
if AppConfig.VECTOR_STORE == "chroma":
    left.caption(f"Index persistant : `{AppConfig.CHROMA_DIR}` · même résultat que `uv run ingest` dans le terminal")
else:
    st.info("Index en mémoire : propre à chaque page, donc vide ici. Passez `APP_VECTOR_STORE=chroma` pour le partager.")
if right.button("🔄 Reconstruire l'index", use_container_width=True):
    try:
        _, document_count, chunk_count = rebuild_index()
    except DomainError as error:
        st.error(getattr(error, "message", str(error)))
        st.stop()
    st.session_state.pop("rag", None)  # la page « Questions sourcées » relira l'index
    st.toast(f"{chunk_count} passages indexés pour {document_count} documents.")
    st.rerun()

if not_indexed:
    st.warning("Pas encore indexés : " + ", ".join(f"`{document.id}`" for document in not_indexed))
if orphans:
    st.warning("Dans l'index mais plus dans les sources (reconstruisez) : " + ", ".join(f"`{o}`" for o in orphans))

st.subheader("Documents et passages")
for document in documents:
    document_chunks = chunks_by_document.get(document.id, [])
    status = f"{len(document_chunks)} passages" if document_chunks else "non indexé"
    with st.expander(f"📄 {document.title} · `{document.id}` · {document.version} · {status}"):
        if not document_chunks:
            st.caption(f"{len(document.text)} caractères, aucun passage dans l'index.")
        for chunk in document_chunks:
            st.markdown(f"**`{chunk.id}`** · {len(chunk.text)} caractères")
            st.text(chunk.text)
