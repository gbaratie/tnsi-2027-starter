"""Bootstrap : assemblage et injection des dépendances."""

from dataclasses import dataclass

from app.adapters.adk_text_generator import AdkTextGenerator
from app.application.ports.text_generator import TextGeneratorPort
from app.application.use_cases.chat_with_simulation import ChatWithSimulation


@dataclass
class ApplicationContainer:
    """Conteneur des use cases instanciés."""

    chat_with_simulation: ChatWithSimulation


def build_text_generator(provider: str | None = None, *, keep_history: bool = False) -> TextGeneratorPort:
    """Même runtime ADK pour le mode local et les fournisseurs réels."""
    return AdkTextGenerator(provider, keep_history=keep_history)


def create_application() -> ApplicationContainer:
    """Fabrique et assemble les adaptateurs et use cases du Lot 0."""
    # Le chat garde la conversation de la session Streamlit ; le RAG, non.
    text_generator = build_text_generator(keep_history=True)

    return ApplicationContainer(
        chat_with_simulation=ChatWithSimulation(text_generator=text_generator),
    )
