"""Types indépendants de Neo4j pour le graphe de connaissances."""

from dataclasses import dataclass

from filrouge.domain.exceptions import ValidationError


@dataclass(frozen=True)
class GraphRelation:
    subject_id: str
    predicate: str
    object_id: str
    source_id: str
    evidence: str


@dataclass(frozen=True)
class GraphPath:
    entity_ids: tuple[str, ...]
    predicates: tuple[str, ...]
    sources: tuple[str, ...]

    def __post_init__(self) -> None:
        if len(self.entity_ids) != len(self.predicates) + 1:
            raise ValidationError("Un chemin contient une entité de plus que de relations.")


@dataclass(frozen=True)
class GraphEntity:
    """Un nœud du graphe : une entité du domaine (artiste, album, morceau…)."""

    id: str
    label: str
    name: str
