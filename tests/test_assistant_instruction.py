"""L'instruction générale est lue dans un fichier et parvient au modèle."""

from filrouge.adapters import adk_text_generator
from filrouge.adapters.adk_text_generator import DEFAULT_INSTRUCTION, AdkTextGenerator, load_instruction
from filrouge.config import AppConfig


def test_instruction_comes_from_the_prompt_file(tmp_path, monkeypatch) -> None:
    prompt = tmp_path / "assistant.md"
    prompt.write_text("Tu es un disquaire passionné.\nTutoie l'utilisateur.\n", encoding="utf-8")
    monkeypatch.setattr(AppConfig, "ASSISTANT_INSTRUCTION_FILE", prompt)

    assert load_instruction().startswith("Tu es un disquaire passionné.")
    reply = AdkTextGenerator("fake").generate_reply("Bonjour")

    assert "Instruction générale reçue : « Tu es un disquaire passionné. »" in reply.text


def test_missing_prompt_file_falls_back_to_the_default(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(AppConfig, "ASSISTANT_INSTRUCTION_FILE", tmp_path / "absent.md")

    assert adk_text_generator.load_instruction() == DEFAULT_INSTRUCTION
