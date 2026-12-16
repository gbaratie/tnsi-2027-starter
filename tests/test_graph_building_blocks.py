"""Briques fournies du TP S5 : chargement validé, graphe en mémoire (sans serveur Neo4j)."""

import json
from pathlib import Path

import pytest

from filrouge.adapters.in_memory_graph_search import InMemoryGraphSearch
from filrouge.adapters.neo4j_graph_loader import load_entities, load_relations, rebuild_graph
from filrouge.domain.exceptions import ValidationError

FIXTURES = Path(__file__).resolve().parents[1] / "tp/fixtures/music-library"


def write_assertions(tmp_path, **changes) -> Path:
    item = {"subjectId": "artist-amina-sol", "predicate": "PERFORMED_ON", "objectId": "track-blue-transit",
            "sourceId": "neon-harbor.md", "evidence": "Blue Transit accueille Amina Sol."} | changes
    path = tmp_path / "assertions.json"
    path.write_text(json.dumps([item]), encoding="utf-8")
    return path


class FakeDriver:
    """Faux driver Neo4j : garde les requêtes, répond aux comptes."""

    def __init__(self) -> None:
        self.queries: list[str] = []

    def execute_query(self, query: str, **params):
        self.queries.append(query)
        return [{"nodes": 12, "relations": 1}], None, None


def test_entities_take_their_label_from_the_domain() -> None:
    entities = {entity.id: entity for entity in load_entities(FIXTURES / "library.json")}

    assert entities["artist-amina-sol"].label == "Artist"
    assert entities["album-low-orbit"].name == "Low Orbit"
    assert entities["track-blue-transit"].label == "Track"


def test_relation_needs_evidence_and_known_entities(tmp_path) -> None:
    entities = load_entities(FIXTURES / "library.json")

    assert len(load_relations(write_assertions(tmp_path), entities)) == 1
    with pytest.raises(ValidationError, match="provenance"):
        load_relations(write_assertions(tmp_path, evidence=""), entities)
    with pytest.raises(ValidationError, match="inconnue"):
        load_relations(write_assertions(tmp_path, objectId="track-inventee"), entities)


def test_rebuild_sets_constraint_then_nodes_then_relations(tmp_path) -> None:
    entities = load_entities(FIXTURES / "library.json")
    driver = FakeDriver()

    assert rebuild_graph(driver, entities, load_relations(write_assertions(tmp_path), entities)) == (12, 1)
    assert "CONSTRAINT" in driver.queries[0]
    assert "SET n:Artist" in driver.queries[1]
    assert "MERGE (subject)-[r:RELATED_TO" in driver.queries[4]


def test_fallback_graph_is_navigable_both_ways() -> None:
    entities = load_entities(FIXTURES / "library.json")
    graph = InMemoryGraphSearch(load_relations(FIXTURES / "assertions.json", entities))

    from_artist = graph.find_paths("artist-amina-sol", max_hops=2, limit=20)
    from_track = graph.find_paths("track-blue-transit", max_hops=1, limit=20)

    assert ("artist-amina-sol", "track-blue-transit", "album-signals-at-dawn") in {p.entity_ids for p in from_artist}
    assert {p.entity_ids[-1] for p in from_track} == {"artist-amina-sol", "album-signals-at-dawn"}
