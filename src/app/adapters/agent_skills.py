"""Skills de l'agent ADK (fourni, TP S3) : charge les méthodes écrites dans `skills/*/SKILL.md`.

Une skill d'agent est lue par votre agent pendant qu'il répond à l'utilisateur.
À ne pas confondre avec `.github/skills/`, lu par votre assistant de codage pendant que vous codez.
"""

from pathlib import Path

from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillDiscoveryMode, SkillToolset

SKILLS_DIR = Path(__file__).resolve().parent / "skills"


def create_skill_toolset() -> SkillToolset:
    """Skills au format Agent Skills (API ADK expérimentale) : instructions, aucun script."""
    skills = [load_skill_from_dir(p.parent) for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))]
    # EAGER : le catalogue des skills va dans l'instruction ; le modèle appelle load_skill directement.
    return SkillToolset(skills=skills, discovery_mode=SkillDiscoveryMode.EAGER)
