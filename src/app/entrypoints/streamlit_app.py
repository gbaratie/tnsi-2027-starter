"""Point d'entrée de l'interface Streamlit (Couche Entrypoints).

Configure la navigation multipage native vers les vues situées dans `entrypoints/pages/`.
"""

from pathlib import Path

import streamlit as st

OPTIONAL_PAGES = (
    ("5_rag.py", "Questions sourcées", "📚"),
    ("6_agent.py", "Agent", "🤖"),
    ("7_et_si.py", "Et si… ?", "🔭"),  # fournie : à compléter en S4 (IoT) et S6 (blockchain)
)
# Page fournie du TP S2 : visible dès que le use case d'ingestion existe (étape 4).
INGESTION_USE_CASE = Path(__file__).resolve().parent.parent / "application" / "use_cases" / "ingest_documents.py"


def render_sidebar_greeting():
    """Composant de salutation logé discrètement en bas de la barre latérale (Capsule C4 SRP)."""
    st.sidebar.markdown("---")
    with st.sidebar.expander("👋 Salutation rapide (Capsule C4)", expanded=False):
        name = st.text_input("Prénom", value=st.session_state.get("greeting_name", ""), key="sb_greet_name")
        lang = st.selectbox("Langue", ["fr", "en", "es"], key="sb_greet_lang")

        if st.button("Dire bonjour", key="sb_greet_btn"):
            if lang == "fr":
                msg = f"Bonjour, {name} !"
            elif lang == "en":
                msg = f"Hello, {name.upper()} !"  # Bug intentionnel de casse
            else:
                msg = f"Hola, {name} !"
            st.session_state["last_greeting"] = msg
            st.success(msg)
            print(f"[GREETING] {msg} — langue={lang}")


def main():
    """Configure et lance la navigation multipage de Streamlit."""
    st.set_page_config(
        page_title="TNSI Dauphine 2027 — Vitrine & Assistant Métier",
        page_icon="🎓",
        layout="wide",
    )

    pages_dir = Path(__file__).resolve().parent / "pages"

    page_project = st.Page(str(pages_dir / "1_projet.py"), title="Projet", icon="🚀", default=True)
    page_guide = st.Page(str(pages_dir / "2_guide_streamlit.py"), title="Guide Streamlit", icon="💡")
    page_chat = st.Page(str(pages_dir / "3_chat.py"), title="Interface de Chat", icon="💬")
    page_roadmap = st.Page(str(pages_dir / "4_deroule.py"), title="Déroulé de votre projet", icon="🗺️")

    pages = [page_project, page_guide, page_chat, page_roadmap]
    # Pages créées pendant les TP : elles apparaissent dès que le fichier existe.
    if INGESTION_USE_CASE.exists():
        pages.append(st.Page(str(pages_dir / "5_corpus.py"), title="Corpus et index", icon="🗂️"))
    for file_name, title, icon in OPTIONAL_PAGES:
        if (pages_dir / file_name).exists():
            pages.append(st.Page(str(pages_dir / file_name), title=title, icon=icon))

    pg = st.navigation(pages, position="sidebar")

    pg.run()
    render_sidebar_greeting()


if __name__ == "__main__":
    main()
