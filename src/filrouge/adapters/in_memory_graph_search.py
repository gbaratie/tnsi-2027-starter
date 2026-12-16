"""Graphe en mémoire (fourni en S5) : même contrat que l'adaptateur Neo4j, sans serveur.

Sert de repli quand Neo4j n'est pas joignable et de fake dans les tests.
Les relations se parcourent dans les deux sens, comme dans la requête Neo4j.
"""

from collections import defaultdict

from filrouge.domain.knowledge_graph import GraphPath, GraphRelation


class InMemoryGraphSearch:
    def __init__(self, relations: list[GraphRelation]) -> None:
        self._edges: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
        for relation in relations:
            self._edges[relation.subject_id].append((relation.predicate, relation.object_id, relation.source_id))
            self._edges[relation.object_id].append((relation.predicate, relation.subject_id, relation.source_id))

    def find_paths(self, entity_id: str, *, max_hops: int, limit: int) -> list[GraphPath]:
        if max_hops not in (1, 2):
            raise ValueError("max_hops doit valoir 1 ou 2.")
        if not 1 <= limit <= 20:
            raise ValueError("limit doit être compris entre 1 et 20.")
        paths: list[GraphPath] = []
        frontier = [((entity_id,), (), ())]
        for _ in range(max_hops):
            next_frontier = []
            for ids, predicates, sources in frontier:
                for predicate, target, source in self._edges[ids[-1]]:
                    if target in ids:
                        continue
                    path = (ids + (target,), predicates + (predicate,), sources + (source,))
                    paths.append(GraphPath(*path))
                    next_frontier.append(path)
            frontier = next_frontier
        return paths[:limit]
