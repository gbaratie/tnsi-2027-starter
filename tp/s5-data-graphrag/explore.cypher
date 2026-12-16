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
