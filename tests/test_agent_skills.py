"""La skill fournie de l'agent se charge : son nom et sa description sont ce que le modèle voit."""

from app.adapters.agent_skills import create_skill_toolset


def test_provided_skill_is_loaded() -> None:
    skill = create_skill_toolset()._skills["trouver-des-donnees-publiques"]

    assert "data.gouv" in skill.frontmatter.description
