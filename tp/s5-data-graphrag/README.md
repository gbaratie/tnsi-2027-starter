# S5 — Data Graph : le domaine en graphe, interrogé par l’agent

> Support guidé : ouvrir [`slides.html`](slides.html) dans un navigateur. Navigation avec les flèches ou la barre d'espace ; touche `E` pour modifier les textes localement.

## Objectifs

1. Comprendre ce qu’est une base graphe : nœuds, relations typées, requêtes par motif.
2. Voir le graphe comme une projection du domaine S4 : mêmes types, mêmes identifiants.
3. Interroger le graphe derrière un port, avec un repli en mémoire.
4. Donner le graphe à l’agent du S3 sous forme de tool.

## Travail demandé

- Charger le graphe avec le chargeur fourni, deux fois, et l’explorer dans Neo4j Browser.
- Ajouter au moins une relation de votre domaine, avec `sourceId` et `evidence`.
- Écrire `GraphSearchPort` et l’adaptateur Neo4j : deux requêtes paramétrées, 1–2 sauts, 20 chemins au plus.
- Ajouter le tool `find_connections` à l’agent et le montrer dans une trace.

Le fichier [`../fixtures/music-library/assertions.json`](../fixtures/music-library/assertions.json) est un jeu de secours. Il reste la source reconstructible ; Neo4j n'est qu'une projection. Sans accès à Neo4j, `FILROUGE_GRAPH_STORE=memory` (valeur par défaut) suffit pour toutes les étapes sauf l’exploration dans Neo4j Browser.

**Bonus** : le GraphRAG complet (documents + chemins) et la comparaison RAG / graphe sur quatre questions (sens, lien, hybride, hors corpus), décrits en fin de section.

## Pas à pas

Les chemins et commandes ci-dessous partent de la racine du starter. **Fourni** désigne un fichier existant ; **à créer** désigne votre travail. Les noms métier sont des exemples à adapter à votre sujet. Commencer avec des fakes, puis raccorder les services réels.

Le bouton **Consignes** et la touche **T** affichent la dernière slide : elle reste projetable pendant le travail, sans étape cachée. La slide qui la précède liste **ce qu’il faut préparer pour S6**. **Début/Home** revient à la couverture. Le [PDF](slides.pdf) conserve la même vue de travail.

### Construire le graphe et l’utiliser dans l’agent en quatre étapes

| # | Étape | Fichier | Couche |
|---|---|---|---|
| 1 | Charger le graphe et l’explorer | `adapters/neo4j_graph_loader.py`, `tp/s5-data-graphrag/explore.cypher` | adaptateur (fourni) |
| 2 | Ajouter un fait de votre domaine | `data/sources/assertions.json` | données du domaine |
| 3 | Écrire le port et l’adaptateur Neo4j | `application/ports/graph_search.py`, `adapters/neo4j_graph_search.py` | port, adaptateur |
| 4 | Donner le graphe à l’agent | `adapters/graph_tools.py`, `bootstrap.py` | tool |
| ★ | Bonus : GraphRAG et comparaison | `application/use_cases/ask_with_graphrag.py`, `compare_rag_graphrag.py` | use case |

Fournis par le starter : `domain/knowledge_graph.py` (`GraphEntity`, `GraphRelation`, `GraphPath`), le chargeur, le graphe en mémoire `adapters/in_memory_graph_search.py` et leurs tests (`tests/test_graph_building_blocks.py`).

#### Du domaine au graphe

| Domaine (S4) | Graphe (S5) | Exemple |
|---|---|---|
| Type du domaine | Étiquette de nœud | `Artist`, `Album`, `Track` |
| Identifiant métier | Clé du nœud (`MERGE`) | `track-blue-transit` |
| Référence entre objets | Relation | `Album CONTAINS Track` |
| Fait du corpus + preuve | Relation + `sourceId` + `evidence` | `Amina Sol PERFORMED_ON Blue Transit`, `neon-harbor.md` |
| Invariant du domaine | Contrôle avant import | ID inconnu ⇒ « Entité inconnue du domaine » |

Pour votre sujet : remplacer `LABELS` du chargeur par les collections de vos données, et garder vos identifiants S4.

#### Étape 1 — Charger le graphe et l’explorer (fourni)

Préparer Neo4j/Aura, installer `uv sync --extra all --group dev` et renseigner `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD` dans `.env`. Puis :

```bash
uv run python -m filrouge.adapters.neo4j_graph_loader
uv run python -m filrouge.adapters.neo4j_graph_loader   # seconde fois : mêmes comptes
```

Avec le jeu de secours, on attend **12 nœuds** (3 artistes, 3 albums, 6 morceaux) **et 6 relations** (comptes calculés depuis les données ; le chargeur est testé avec un faux driver). Le chargeur lit d’abord `data/sources/assertions.json`, sinon le jeu de secours.

```python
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
```

Explorer ensuite dans Neo4j Browser avec les trois requêtes fournies :

```cypher
// Trois requêtes pour explorer le graphe dans Neo4j Browser (étape 1 du TP S5).

// 1. Que contient le graphe ? Nombre de nœuds par type du domaine.
MATCH (n:Entity)
RETURN labels(n) AS types, count(*) AS total;

// 2. Les voisins directs d'une entité, avec la preuve de chaque lien.
MATCH (a:Artist {id: "artist-amina-sol"})-[r:RELATED_TO]-(other)
RETURN a.name, r.kind, other.name, r.sourceId, r.evidence;

// 3. Ce qui relie deux entités, à deux sauts au plus.
MATCH path = (a:Artist {id: "artist-amina-sol"})-[:RELATED_TO*1..2]-(b:Album)
RETURN path;
```

#### Étape 2 — Ajouter un fait de votre domaine (`data/sources/assertions.json`)

Copier le jeu de secours dans `data/sources/`, puis ajouter une relation. Le sujet et l’objet sont des identifiants du domaine ; `evidence` reprend la phrase du corpus qui prouve le lien.

```json
{
  "subjectId": "artist-kaito-vale",
  "predicate": "PERFORMED_ON",
  "objectId": "track-quiet-module",
  "sourceId": "guide-ecoute-par-moment.md",
  "evidence": "Glass Platform (Neon Harbor) et Quiet Module (Kaito Vale) sont lents et peu chargés."
}
```

Recharger : 7 relations. Remplacer ensuite l’objet par `track-inventee` et recharger : le chargeur refuse avec « Entité inconnue du domaine », avant tout import. Le graphe ne peut pas contenir ce que le domaine ignore.

#### Étape 3 — Le port et l’adaptateur Neo4j (`src/filrouge/application/ports/graph_search.py`, `src/filrouge/adapters/neo4j_graph_search.py`)

Deux requêtes écrites à l’avance (un et deux sauts), paramétrées, bornées à vingt chemins. Les relations se parcourent dans les deux sens, comme dans le graphe en mémoire fourni. Le driver est créé par le bootstrap et injecté.

```python
"""Port de recherche relationnelle bornée."""

from typing import Protocol

from filrouge.domain.knowledge_graph import GraphPath


class GraphSearchPort(Protocol):
    def find_paths(self, entity_id: str, *, max_hops: int, limit: int) -> list[GraphPath]:
        """Retourne des chemins sourcés sans exposer Cypher au use case."""
        ...
```

```python
"""Adaptateur Neo4j : deux requêtes écrites à l'avance, paramétrées et bornées."""

from typing import ClassVar

from filrouge.domain.exceptions import StorageError
from filrouge.domain.knowledge_graph import GraphPath


class Neo4jGraphSearch:
    # Une requête par profondeur : la borne est dans le texte, jamais fournie par le modèle.
    QUERY_BY_HOPS: ClassVar[dict[int, str]] = {
        1: """
            MATCH path = (start:Entity {id: $entity_id})-[:RELATED_TO*1..1]-(end:Entity)
            RETURN [n IN nodes(path) | n.id] AS ids,
                   [r IN relationships(path) | r.kind] AS predicates,
                   [r IN relationships(path) | r.sourceId] AS sources
            LIMIT $limit
        """,
        2: """
            MATCH path = (start:Entity {id: $entity_id})-[:RELATED_TO*1..2]-(end:Entity)
            WHERE end <> start
            RETURN [n IN nodes(path) | n.id] AS ids,
                   [r IN relationships(path) | r.kind] AS predicates,
                   [r IN relationships(path) | r.sourceId] AS sources
            LIMIT $limit
        """,
    }

    def __init__(self, driver) -> None:
        self._driver = driver  # driver Neo4j créé par le bootstrap

    def find_paths(self, entity_id: str, *, max_hops: int, limit: int) -> list[GraphPath]:
        if max_hops not in self.QUERY_BY_HOPS:
            raise ValueError("max_hops doit valoir 1 ou 2.")
        if not 1 <= limit <= 20:
            raise ValueError("limit doit être compris entre 1 et 20.")
        try:
            records, _, _ = self._driver.execute_query(
                self.QUERY_BY_HOPS[max_hops], entity_id=entity_id, limit=limit, database_="neo4j"
            )
        except Exception as error:
            raise StorageError("Échec de la recherche Neo4j.", str(error)) from error
        return [
            GraphPath(tuple(record["ids"]), tuple(record["predicates"]), tuple(record["sources"]))
            for record in records
        ]
```

Tests sans serveur, avec un faux driver :

```python
"""Étape 3 du TP S5 : l'adaptateur Neo4j respecte le contrat, testé sans serveur."""

import pytest

from filrouge.adapters.neo4j_graph_search import Neo4jGraphSearch
from filrouge.domain.exceptions import StorageError, ValidationError
from filrouge.domain.knowledge_graph import GraphPath


class FakeDriver:
    """Faux driver : rend un enregistrement préparé et garde les paramètres reçus."""

    def __init__(self, records=None, error: Exception | None = None) -> None:
        self.records = records or []
        self.error = error
        self.params: dict = {}

    def execute_query(self, query: str, **params):
        if self.error:
            raise self.error
        self.params = params
        return self.records, None, None


def test_graph_path_requires_consistent_shape() -> None:
    with pytest.raises(ValidationError):
        GraphPath(("a", "b"), (), ())


def test_records_become_domain_paths_with_parameters() -> None:
    driver = FakeDriver([{"ids": ["artist-amina-sol", "track-blue-transit"],
                          "predicates": ["PERFORMED_ON"], "sources": ["neon-harbor.md"]}])

    [path] = Neo4jGraphSearch(driver).find_paths("artist-amina-sol", max_hops=1, limit=5)

    assert path.entity_ids == ("artist-amina-sol", "track-blue-transit")
    assert driver.params["entity_id"] == "artist-amina-sol" and driver.params["limit"] == 5


def test_bounds_are_checked_before_any_query() -> None:
    graph = Neo4jGraphSearch(FakeDriver())
    with pytest.raises(ValueError):
        graph.find_paths("artist-amina-sol", max_hops=3, limit=5)
    with pytest.raises(ValueError):
        graph.find_paths("artist-amina-sol", max_hops=1, limit=500)


def test_driver_failure_becomes_storage_error() -> None:
    with pytest.raises(StorageError):
        Neo4jGraphSearch(FakeDriver(error=RuntimeError("down"))).find_paths("x", max_hops=1, limit=1)
```

`FILROUGE_GRAPH_STORE=neo4j` ou `memory` choisit l’adaptateur au bootstrap (étape 4).

#### Étape 4 — Donner le graphe à l’agent (`src/filrouge/adapters/graph_tools.py`, `src/filrouge/bootstrap.py`)

Le tool traduit un nom en identifiant du domaine, puis demande des chemins au port. Un nom inconnu est refusé : l’agent ne peut pas inventer d’entité.

```python
"""Tool de l'agent pour interroger le graphe (étape 4 du TP S5)."""

from typing import Any

from filrouge.application.ports.graph_search import GraphSearchPort
from filrouge.domain.knowledge_graph import GraphEntity


class FindConnectionsTool:
    name = "find_connections"
    description = "Retourne les liens sourcés d'un artiste, d'un album ou d'un morceau, à deux sauts au plus."

    def __init__(self, graph: GraphSearchPort, entities: list[GraphEntity]) -> None:
        self._graph = graph
        # Le modèle donne un nom ; le tool le traduit en ID du domaine, sans rien inventer.
        self._ids = {key.lower(): entity.id for entity in entities for key in (entity.name, entity.id)}
        self._names = {entity.id: entity.name for entity in entities}

    def execute(self, arguments: dict[str, Any]) -> dict[str, Any]:
        entity_id = self._ids.get(str(arguments.get("entity", "")).strip().lower())
        if entity_id is None:
            raise ValueError("Entité inconnue : donner le nom exact d'un artiste, album ou morceau.")
        paths = self._graph.find_paths(entity_id, max_hops=2, limit=10)
        items = [
            {"chemin": " → ".join(self._names.get(i, i) for i in path.entity_ids),
             "relations": list(path.predicates), "sources": list(path.sources)}
            for path in paths
        ]
        return {"items": items, "count": len(items)}


def as_agent_function(tool: FindConnectionsTool):
    """Fonction typée et documentée : ADK en déduit le schéma du tool."""

    def find_connections(entity: str) -> dict:
        """Liens sourcés d'un artiste, album ou morceau (nom exact), à deux sauts au plus."""
        return tool.execute({"entity": entity})

    return find_connections
```

Dans le bootstrap, choisir l’adaptateur du graphe puis donner le tool à l’agent du S3. Le runner ADK accepte des fonctions supplémentaires (`extra_functions`) et les valide dans `before_tool` comme les autres tools.

```python
def build_graph_search(kind: str | None = None) -> GraphSearchPort:
    """Même principe que FILROUGE_VECTOR_STORE : une variable choisit l'adaptateur."""
    kind = (kind or AppConfig.GRAPH_STORE).strip().lower()
    if kind == "memory":
        library_path, assertions_path = default_paths()
        return InMemoryGraphSearch(load_relations(assertions_path, load_entities(library_path)))
    if kind == "neo4j":
        from neo4j import GraphDatabase

        auth = (os.environ.get("NEO4J_USERNAME", ""), os.environ.get("NEO4J_PASSWORD", ""))
        return Neo4jGraphSearch(GraphDatabase.driver(os.environ.get("NEO4J_URI", ""), auth=auth))
    raise ConfigurationError(f"FILROUGE_GRAPH_STORE inconnu : {kind!r} (memory ou neo4j).")


def create_agent(model=None) -> RunAgent:
    """Assemble l'agent : ADK derrière AgentRunnerPort, plus le tool du graphe (S5).

    ``model`` permet d'injecter un modèle ADK simulé (tests, scénarios fake).
    L'import est local : l'extra ``agent`` (MCP) n'est requis que pour l'agent.
    """
    from filrouge.adapters.adk_agent_runner import AdkAgentRunner

    graph_tool = FindConnectionsTool(build_graph_search(), load_entities(MUSIC_LIBRARY))
    runner = AdkAgentRunner(MUSIC_LIBRARY, model=model,
                            extra_functions=(as_agent_function(graph_tool),))
    return RunAgent(runner)
```

Sur la page Agent, en profil fake, le scénario « Graphe » rejoue une décision : l’agent appelle `find_connections`, et la trace affiche les chemins et leurs sources. Test de bout en bout avec un modèle simulé :

```python
"""Étape 4 du TP S5 : l'agent interroge le graphe par un tool."""

from pathlib import Path

import pytest
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types
from pydantic import PrivateAttr

from filrouge.adapters.adk_agent_runner import AdkAgentRunner
from filrouge.adapters.graph_tools import FindConnectionsTool, as_agent_function
from filrouge.adapters.in_memory_graph_search import InMemoryGraphSearch
from filrouge.domain.agent import AgentStatus
from filrouge.domain.knowledge_graph import GraphEntity, GraphRelation

ENTITIES = [GraphEntity("artist-amina-sol", "Artist", "Amina Sol"),
            GraphEntity("track-blue-transit", "Track", "Blue Transit"),
            GraphEntity("album-signals-at-dawn", "Album", "Signals at Dawn")]
RELATIONS = [GraphRelation("artist-amina-sol", "PERFORMED_ON", "track-blue-transit", "neon-harbor.md", "…"),
             GraphRelation("album-signals-at-dawn", "CONTAINS", "track-blue-transit", "library.json", "…")]
LIBRARY = Path(__file__).resolve().parents[1] / "tp/fixtures/music-library/library.json"


class ScenarioModel(BaseLlm):
    model: str = "simulation-s5"
    actions: list[dict]
    _index: int = PrivateAttr(default=0)

    async def generate_content_async(self, llm_request, stream=False):
        action = self.actions[min(self._index, len(self.actions) - 1)]
        self._index += 1
        part = types.Part(function_call=types.FunctionCall(**action)) if "name" in action else types.Part(**action)
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


def tool() -> FindConnectionsTool:
    return FindConnectionsTool(InMemoryGraphSearch(RELATIONS), ENTITIES)


def test_tool_turns_a_name_into_sourced_paths() -> None:
    result = tool().execute({"entity": "amina sol"})

    assert "Amina Sol → Blue Transit → Signals at Dawn" in {item["chemin"] for item in result["items"]}
    assert result["items"][0]["sources"] == ["neon-harbor.md"]


def test_tool_refuses_an_unknown_name() -> None:
    with pytest.raises(ValueError, match="inconnue"):
        tool().execute({"entity": "Artiste inventée"})


@pytest.mark.skipif(not LIBRARY.exists(), reason="bibliothèque de secours absente")
def test_agent_calls_the_graph_tool() -> None:
    model = ScenarioModel(actions=[{"name": "find_connections", "args": {"entity": "Amina Sol"}},
                                   {"text": "Amina Sol joue sur Blue Transit."}])
    runner = AdkAgentRunner(LIBRARY, model=model, extra_functions=(as_agent_function(tool()),))

    result = runner.execute("Avec quoi Amina Sol est-elle liée ?")

    assert result.status == AgentStatus.COMPLETED, result
    assert [step.tool_name for step in result.steps] == ["find_connections"]
```

Variante : exposer `find_paths` par MCP, comme `search_library` en S3, ou derrière une API simulée construite avec le gabarit du S4.

#### Bonus — GraphRAG et comparaison

Le GraphRAG compose le RAG du S2 et le graphe : documents d’abord, chemins ensuite, repli visible sur le RAG seul sans chemin, abstention sans passage documentaire. Code : `application/use_cases/ask_with_graphrag.py`, `adapters/alias_entity_resolver.py` et `compare_rag_graphrag.py`, qui rejoue les quatre questions (sens, lien, hybride, hors corpus) avec le graphe en mémoire. Une absence de gain est recevable si elle est expliquée.

```python
"""Pipeline GraphRAG borné avec fallback RAG explicite."""

from filrouge.application.ports.embedding import EmbeddingPort
from filrouge.application.ports.entity_resolver import EntityResolverPort
from filrouge.application.ports.graph_search import GraphSearchPort
from filrouge.application.ports.text_generator import TextGeneratorPort
from filrouge.application.ports.vector_store import VectorStorePort
from filrouge.application.use_cases.ask_with_rag import AskWithRag
from filrouge.domain.exceptions import ValidationError
from filrouge.domain.graphrag import GraphRagReply
from filrouge.domain.retrieval import RagSource


class AskWithGraphRag:
    """Enrichit les sources documentaires avec au plus deux sauts de graphe."""

    def __init__(
        self,
        embedding: EmbeddingPort,
        vector_store: VectorStorePort,
        graph_search: GraphSearchPort,
        entity_resolver: EntityResolverPort,
        text_generator: TextGeneratorPort,
        *,
        min_score: float = 0.15,
    ) -> None:
        self._embedding = embedding
        self._vector_store = vector_store
        self._graph_search = graph_search
        self._entity_resolver = entity_resolver
        self._text_generator = text_generator
        self._min_score = min_score

    def execute(self, question: str) -> GraphRagReply:
        question = question.strip()
        if not question:
            raise ValidationError("La question ne peut pas être vide.", {"question": "Champ obligatoire."})
        rag = AskWithRag(
            self._embedding,
            self._vector_store,
            self._text_generator,
            min_score=self._min_score,
        )
        query_embedding = self._embedding.embed([question])[0]
        retrieved = self._vector_store.search(
            query_embedding,
            limit=3,
            min_score=self._min_score,
            embedding_model=self._embedding.model_name,
        )
        evidence_text = " ".join([question, *(result.chunk.text for result in retrieved)])
        entity_ids = self._entity_resolver.resolve(evidence_text)
        paths = tuple(
            path
            for entity_id in entity_ids[:3]
            for path in self._graph_search.find_paths(entity_id, max_hops=2, limit=20)
        )
        if not paths:
            fallback = rag.execute(question)
            return GraphRagReply(
                fallback.answer,
                fallback.sources,
                (),
                used_graph=False,
                is_abstention=fallback.is_abstention,
            )
        sources = tuple(
            RagSource(
                chunk_id=result.chunk.id,
                source_name=result.chunk.source_name,
                passage=result.chunk.text,
                score=result.score,
            )
            for result in retrieved
        )
        if not sources:
            return GraphRagReply(
                "Le graphe contient un chemin, mais aucune preuve documentaire ne permet de répondre.",
                (),
                paths,
                used_graph=True,
                is_abstention=True,
            )
        graph_context = "\n".join(
            f"CHEMIN: {' -> '.join(path.entity_ids)} | relations: {', '.join(path.predicates)} | sources: {', '.join(path.sources)}"
            for path in paths[:20]
        )
        document_context = "\n\n".join(
            f"[SOURCE {index} — {source.source_name}]\n{source.passage}"
            for index, source in enumerate(sources, start=1)
        )
        prompt = (
            "Réponds à partir des documents et des chemins sourcés. Cite [SOURCE n]. "
            "Le graphe ne remplace jamais la preuve documentaire.\n\n"
            f"Question : {question}\n\n{document_context}\n\n{graph_context}"
        )
        reply = self._text_generator.generate_reply(prompt)
        return GraphRagReply(reply.text, sources, paths, used_graph=True, is_abstention=False)
```

**Démonstration** : seconde reconstruction sans doublon, relation de votre domaine avec sa preuve, ID inventé refusé, trace de l’agent qui appelle `find_connections`. Livrer assertions, port, adaptateur, tool et tests.
