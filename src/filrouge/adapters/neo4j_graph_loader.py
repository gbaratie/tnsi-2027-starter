"""Construction rejouable du graphe Neo4j (fourni en S5).

Les nœuds viennent des données du domaine (``library.json``) ; les relations
viennent des assertions sourcées. Usage, depuis la racine du dépôt :

    uv run python -m filrouge.adapters.neo4j_graph_loader

Variables lues dans ``.env`` : NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD,
FILROUGE_MUSIC_LIBRARY et FILROUGE_ASSERTIONS (facultatives).
"""

import json
import os
from dataclasses import asdict
from pathlib import Path

from filrouge.domain.exceptions import ValidationError
from filrouge.domain.knowledge_graph import GraphEntity, GraphRelation

# Une collection de library.json = un type du domaine = une étiquette du graphe.
LABELS = {"artists": "Artist", "albums": "Album", "tracks": "Track"}

CONSTRAINT = "CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE"
# L'étiquette vient de LABELS, jamais d'une donnée : on peut l'insérer sans risque.
MERGE_NODES = "UNWIND $entities AS e MERGE (n:Entity {{id: e.id}}) SET n:{label}, n.name = e.name"
MERGE_RELATIONS = """
UNWIND $relations AS a
MATCH (subject:Entity {id: a.subject_id}), (object:Entity {id: a.object_id})
MERGE (subject)-[r:RELATED_TO {kind: a.predicate, sourceId: a.source_id}]->(object)
SET r.evidence = a.evidence
"""
COUNT = "MATCH (n:Entity) OPTIONAL MATCH (n)-[r:RELATED_TO]->() RETURN count(DISTINCT n) AS nodes, count(r) AS relations"


def load_entities(library_path: Path) -> list[GraphEntity]:
    """Lit les entités du domaine ; le nom affiché est ``name`` ou ``title``."""
    library = json.loads(Path(library_path).read_text(encoding="utf-8"))
    return [
        GraphEntity(item["id"], label, item.get("name") or item.get("title") or item["id"])
        for collection, label in LABELS.items()
        for item in library.get(collection, [])
    ]


def load_relations(assertions_path: Path, entities: list[GraphEntity]) -> list[GraphRelation]:
    """Lit les assertions ; refuse une relation sans preuve ou vers une entité inconnue du domaine."""
    known_ids = {entity.id for entity in entities}
    relations = [
        GraphRelation(item["subjectId"], item["predicate"], item["objectId"],
                      item["sourceId"], item["evidence"])
        for item in json.loads(Path(assertions_path).read_text(encoding="utf-8"))
    ]
    for relation in relations:
        if not relation.source_id.strip() or not relation.evidence.strip():
            raise ValidationError(f"Relation sans provenance : {relation.subject_id}.")
        for entity_id in (relation.subject_id, relation.object_id):
            if entity_id not in known_ids:
                raise ValidationError(f"Entité inconnue du domaine : {entity_id}.")
    return relations


def rebuild_graph(driver, entities: list[GraphEntity], relations: list[GraphRelation]) -> tuple[int, int]:
    """Contrainte, nœuds par étiquette, puis relations : rejouer ne crée aucun doublon."""
    driver.execute_query(CONSTRAINT, database_="neo4j")
    for label in LABELS.values():
        batch = [asdict(entity) for entity in entities if entity.label == label]
        driver.execute_query(MERGE_NODES.format(label=label), entities=batch, database_="neo4j")
    driver.execute_query(MERGE_RELATIONS, relations=[asdict(r) for r in relations], database_="neo4j")
    records, _, _ = driver.execute_query(COUNT, database_="neo4j")
    return records[0]["nodes"], records[0]["relations"]


def default_paths() -> tuple[Path, Path]:
    library = Path(os.environ.get("FILROUGE_MUSIC_LIBRARY", "tp/fixtures/music-library/library.json"))
    mine = Path("data/sources/assertions.json")
    fallback = Path("tp/fixtures/music-library/assertions.json")
    return library, Path(os.environ.get("FILROUGE_ASSERTIONS", mine if mine.exists() else fallback))


if __name__ == "__main__":
    from dotenv import load_dotenv
    from neo4j import GraphDatabase

    load_dotenv()
    library_path, assertions_path = default_paths()
    entities = load_entities(library_path)
    relations = load_relations(assertions_path, entities)
    auth = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])
    with GraphDatabase.driver(os.environ["NEO4J_URI"], auth=auth) as driver:
        nodes, links = rebuild_graph(driver, entities, relations)
    print(f"{assertions_path} : {nodes} nœuds, {links} relations")
