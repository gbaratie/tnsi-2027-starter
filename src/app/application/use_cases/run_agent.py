"""Point d'entrée applicatif commun aux moteurs d'agent."""

from app.application.ports.agent_runner import AgentRunnerPort
from app.domain.agent import AgentResult
from app.domain.exceptions import ValidationError


class RunAgent:
    def __init__(self, runner: AgentRunnerPort) -> None:
        self._runner = runner

    def execute(self, question: str) -> AgentResult:
        if not question.strip() or len(question) > 4000:
            raise ValidationError("Question obligatoire, limitée à 4 000 caractères.")
        return self._runner.execute(question.strip())
