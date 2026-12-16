import streamlit as st

from filrouge.bootstrap import create_rag, load_corpus

st.header("📚 Question-réponse sourcée")
if "rag" not in st.session_state:                   # indexer une seule fois
    rag = create_rag()
    rag.ingest_documents.execute(load_corpus()[1])
    st.session_state["rag"] = rag
rag = st.session_state["rag"]

question = st.text_input("Question")
if question:
    reply = rag.ask_with_rag.execute(question)
    (st.warning if reply.is_abstention else st.success)(reply.answer)
    for source in reply.sources:
        with st.expander(f"{source.source_name} · {source.chunk_id} · {source.score:.2f}"):
            st.write(source.passage)