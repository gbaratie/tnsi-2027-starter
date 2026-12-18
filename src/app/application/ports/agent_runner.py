"""Exécuter un agent sans transporter les objets d'un framework."""

from typing import Protocol

from app.domain.agent import AgentResult


class AgentRunnerPort(Protocol):
    def execute(self, question: str) -> AgentResult: ...
