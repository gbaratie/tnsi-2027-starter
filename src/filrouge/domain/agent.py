"""Types du domaine pour exécuter un agent borné, quel que soit le framework."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class AgentStatus(StrEnum):
    """Fin observable d'une exécution."""

    COMPLETED = "completed"
    LIMITED = "limited"
    FAILED = "failed"


@dataclass(frozen=True)
class AgentStep:
    """Appel de tool réellement exécuté, conservé pour la trace."""

    tool_name: str
    arguments: dict[str, Any]
    output: dict[str, Any]


@dataclass(frozen=True)
class AgentResult:
    """Réponse, statut et trace, sans objet du framework d'agent."""

    status: AgentStatus
    answer: str
    steps: tuple[AgentStep, ...]
