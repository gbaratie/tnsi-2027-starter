"""Point d'entrée applicatif commun aux moteurs d'agent."""

from filrouge.application.ports.agent_runner import AgentRunnerPort
from filrouge.domain.agent import AgentResult
from filrouge.domain.exceptions import ValidationError


class RunAgent:
    def __init__(self, runner: AgentRunnerPort) -> None:
        self._runner = runner

    def execute(self, question: str) -> AgentResult:
        if not question.strip() or len(question) > 4000:
            raise ValidationError("Question obligatoire, limitée à 4 000 caractères.")
        return self._runner.execute(question.strip())
