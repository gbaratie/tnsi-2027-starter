"""Embedding déterministe réservé aux tests et démonstrations hors réseau."""

import hashlib
import math
import re


class DeterministicEmbedding:
    """Construit un vecteur lexical stable ; ce n'est pas un modèle sémantique.

    Les mots outils (« le », « quel », « pour »…) sont ignorés pour qu'une
    question hors corpus ne ressemble pas au corpus par sa seule grammaire.
    """

    MIN_TOKEN_LENGTH = 4
    STOP_WORDS = frozenset(
        {
            "quel", "quelle", "quels", "quelles", "avec", "pour", "dans", "sans", "sont",
            "elle", "elles", "leur", "leurs", "cette", "comment", "combien", "quand",
            "plus", "moins", "tout", "tous", "toute", "très", "aussi", "mais", "donc",
            "alors", "fait", "faire", "peut", "être", "avoir", "nous", "vous",
        }
    )

    def __init__(self, dimensions: int = 1024) -> None:
        if dimensions < 4:
            raise ValueError("La dimension doit être supérieure ou égale à 4.")
        self.dimensions = dimensions

    @property
    def model_name(self) -> str:
        return f"fake-hash-v2-{self.dimensions}d"

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]

    def _embed_one(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        for token in re.findall(r"[\wÀ-ÿ]+", text.lower()):
            if len(token) < self.MIN_TOKEN_LENGTH or token in self.STOP_WORDS:
                continue
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            vector[index] += 1.0 if digest[4] % 2 == 0 else -1.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
