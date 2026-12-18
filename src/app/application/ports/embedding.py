"""Port de projection vectorielle."""

from typing import Protocol


class EmbeddingPort(Protocol):
    """Projette des textes dans un même espace vectoriel."""

    @property
    def model_name(self) -> str:
        """Identifiant versionné du modèle."""
        ...

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Retourne un vecteur par texte."""
        ...
