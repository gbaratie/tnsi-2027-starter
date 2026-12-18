"""Le diagramme docs/architecture.md suit le code, et le domaine reste pur."""

from pathlib import Path

from app.architecture import OUTPUT, realizations, render, scan, violations


def test_diagram_is_up_to_date() -> None:
    assert OUTPUT.exists(), "docs/architecture.md absent : lancez `uv run architecture`."
    assert OUTPUT.read_text(encoding="utf-8") == render(scan()), (
        "Le diagramme n'est plus à jour : lancez `uv run architecture`, puis relisez-le."
    )


def test_domain_and_application_depend_on_no_technology() -> None:
    assert violations(scan()) == []


def write(root: Path, relative: str, code: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8")


def test_spots_a_domain_that_imports_a_framework(tmp_path: Path) -> None:
    write(tmp_path, "domain/song.py", "import streamlit\n\nclass Song:\n    pass\n")

    assert violations(scan(tmp_path)) == ["`domain.song` (Domaine) importe `streamlit`."]


def test_spots_a_use_case_that_depends_on_an_adapter(tmp_path: Path) -> None:
    write(tmp_path, "adapters/memory.py", "class Memory:\n    pass\n")
    write(tmp_path, "application/use_cases/play.py", "from app.adapters.memory import Memory\n")

    assert violations(scan(tmp_path)) == [
        "`application.use_cases.play` (Use cases) dépend de `adapters.memory` (Adaptateurs)."
    ]


def test_links_an_adapter_to_the_port_it_realizes(tmp_path: Path) -> None:
    write(tmp_path, "application/ports/player.py",
          "from typing import Protocol\n\nclass PlayerPort(Protocol):\n    def play(self, title: str) -> str: ...\n")
    write(tmp_path, "adapters/fake_player.py",
          "class FakePlayer:\n    def play(self, title: str) -> str:\n        return title\n")

    assert realizations(scan(tmp_path)) == {("adapters.fake_player", "application.ports.player")}
