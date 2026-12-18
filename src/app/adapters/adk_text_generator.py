"""Adaptateur ADK du port de génération ; les types ADK restent à la frontière."""

import asyncio

from google.adk.agents import Agent
from google.adk.agents.run_config import RunConfig
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.adapters.adk_models import build_adk_model
from app.config import AppConfig
from app.domain.chat import ChatReply
from app.domain.exceptions import GenerationError

DEFAULT_INSTRUCTION = "Réponds en français. Respecte les sources et les consignes du message. Signale tes limites."


def load_instruction() -> str:
    """Instruction générale de l'assistant, éditable dans adapters/prompts/assistant.md (S2)."""
    path = AppConfig.ASSISTANT_INSTRUCTION_FILE
    text = path.read_text(encoding="utf-8").strip() if path.is_file() else ""
    return text or DEFAULT_INSTRUCTION


def create_chat_agent(provider: str | None = None) -> Agent:
    """Agent sans tool utilisé en S1 et S2 ; ses concepts sont étudiés en S3."""
    return Agent(
        name="course_assistant",
        model=build_adk_model(provider),
        instruction=load_instruction(),
    )


class AdkTextGenerator:
    """Génère une réponse via un Runner ADK.

    keep_history=True : une même session ADK sert à tous les messages, donc le modèle
    reçoit la conversation précédente (chat). False : chaque appel part d'une session
    vide (RAG, où le prompt contient déjà tout le contexte utile).
    La session vit en mémoire : elle disparaît avec l'objet, rien n'est écrit sur disque.
    """

    def __init__(self, provider: str | None = None, timeout_seconds: float = 30, *,
                 keep_history: bool = False) -> None:
        self.provider = AppConfig.LLM_PROVIDER if provider is None else provider
        self.agent = create_chat_agent(self.provider)
        self.timeout_seconds = timeout_seconds
        self.keep_history = keep_history
        self._sessions = InMemorySessionService()
        self._session_id: str | None = None

    def generate_reply(self, message: str) -> ChatReply:
        try:
            return asyncio.run(self._generate(message))
        except Exception as error:
            # Les exceptions SDK peuvent contenir requêtes, données et clés.
            # L'UI affiche une erreur bornée sans réessayer avec un fake.
            raise GenerationError(
                f"Échec ADK ({self.provider}, {type(error).__name__}). Vérifiez la configuration et le quota."
            ) from error

    async def _session_id_for_this_call(self) -> str:
        if self.keep_history and self._session_id:
            return self._session_id  # même session : historique renvoyé
        session = await self._sessions.create_session(
            app_name="app", user_id="local")
        if self.keep_history:
            self._session_id = session.id
        return session.id

    async def _generate(self, message: str) -> ChatReply:
        runner = Runner(app_name="app", agent=self.agent, session_service=self._sessions)
        try:
            async with asyncio.timeout(self.timeout_seconds):
                session_id = await self._session_id_for_this_call()
                answer = ""
                async for event in runner.run_async(
                    user_id="local", session_id=session_id,
                    new_message=types.Content(role="user", parts=[types.Part(text=message)]),
                    run_config=RunConfig(max_llm_calls=1),
                ):
                    if event.error_code:
                        raise RuntimeError("Erreur modèle ADK")
                    if event.is_final_response() and event.content:
                        answer = "".join(part.text or "" for part in event.content.parts or [] if not part.thought)
                if not answer.strip():
                    raise RuntimeError("Aucune réponse finale ADK")
                return ChatReply(text=answer, is_simulation=self.provider == "fake", model_name=self.agent.model.model)
        finally:
            await runner.close()
