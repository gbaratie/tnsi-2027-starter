"""Contrat fourni pour S3 : le use case valide la question puis délègue au runner."""

import pytest

from filrouge.application.use_cases.run_agent import RunAgent
from filrouge.domain.agent import AgentResult, AgentStatus, AgentStep
from filrouge.domain.exceptions import ValidationError


class RecordingRunner:
    """Fake du port : il garde les questions reçues et renvoie un résultat fixe."""

    def __init__(self) -> None:
        self.questions: list[str] = []

    def execute(self, question: str) -> AgentResult:
        self.questions.append(question)
        step = AgentStep(tool_name="search", arguments={"query": question}, output={"items": []})
        return AgentResult(status=AgentStatus.COMPLETED, answer="Aucun résultat.", steps=(step,))


def test_run_agent_delegates_a_trimmed_question() -> None:
    runner = RecordingRunner()

    result = RunAgent(runner).execute("  Quels albums ?  ")

    assert runner.questions == ["Quels albums ?"]
    assert result.status is AgentStatus.COMPLETED
    assert result.steps[0].tool_name == "search"


@pytest.mark.parametrize("question", ["", "   ", "x" * 4001])
def test_run_agent_rejects_invalid_questions_before_the_runner(question: str) -> None:
    runner = RecordingRunner()

    with pytest.raises(ValidationError):
        RunAgent(runner).execute(question)

    assert runner.questions == []
