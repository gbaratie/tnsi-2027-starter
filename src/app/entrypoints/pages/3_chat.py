"""Page 3 : 💬 Interface de Chat (Assistant Métier)."""

import streamlit as st

from app.bootstrap import create_application
from app.config import AppConfig
from app.domain.exceptions import DomainError
from app.entrypoints.use_case import CHAT_SUGGESTIONS


def get_app():
    if "app_container" not in st.session_state:
        st.session_state["app_container"] = create_application()
    return st.session_state["app_container"]


try:
    app = get_app()
except DomainError as error:
    st.error(error.message)
    st.stop()

st.header("💬 Interface de Chat — Assistant Métier")
st.caption("L'assistant garde la conversation tant que la page reste ouverte : rien n'est enregistré sur disque.")

if AppConfig.LLM_PROVIDER == "fake":
    st.info("🏷️ **Simulation locale — aucun modèle externe appelé.** Google ADK utilise un modèle déterministe local.")
else:
    st.info(f"Google ADK · fournisseur réel : **{AppConfig.LLM_PROVIDER}**. Les erreurs restent visibles.")

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

if st.button("🧹 Nouvelle conversation", disabled=not st.session_state["chat_history"]):
    # Un nouveau conteneur crée une nouvelle session ADK : l'assistant oublie l'échange.
    st.session_state["chat_history"] = []
    st.session_state.pop("app_container", None)
    st.rerun()

# Questions d'exemple : elles vivent dans entrypoints/use_case.py, à adapter à votre domaine.
st.caption("💡 **Questions suggérées :**")
cols = st.columns(len(CHAT_SUGGESTIONS))
for i, q in enumerate(CHAT_SUGGESTIONS):
    if cols[i].button(f"🗨️ {q}", key=f"quick_q_{i}", use_container_width=True):
        st.session_state["suggested_prompt"] = q

# Affichage de l'historique : (rôle, texte, légende affichée au-dessus du texte)
for sender, message, caption in st.session_state["chat_history"]:
    with st.chat_message(sender):
        if caption:
            st.caption(caption)
        st.markdown(message)

default_prompt = st.session_state.pop("suggested_prompt", None)
user_input = st.chat_input("Posez une question sur votre domaine métier...") or default_prompt

if user_input:
    st.session_state["chat_history"].append(("user", user_input, ""))
    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        reply = app.chat_with_simulation.execute(user_input)
        caption = "⚙️ Réponse simulée" if reply.is_simulation else f"Modèle : {reply.model_name}"
        st.session_state["chat_history"].append(("assistant", reply.text, caption))
        with st.chat_message("assistant"):
            st.caption(caption)
            st.markdown(reply.text)
    except DomainError as e:
        st.error(f"❌ {e.message}")
