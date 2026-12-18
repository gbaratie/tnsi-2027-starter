---
name: suivre-l-architecture
description: Placer chaque modification dans la bonne couche de l'architecture hexagonale du projet (domaine, ports, use cases, adaptateurs, entrées, bootstrap), puis vérifier le diagramme généré. À utiliser avant d'ajouter, de déplacer ou de renommer du code Python dans src/app.
---

# Suivre l'architecture du projet

## Avant d'écrire

1. Lire `docs/architecture.md` : les composants existants et leur couche.
2. Lire `docs/glossaire.md` s'il existe : nommer le code avec les mots du métier.
3. Partir d'un test qui décrit le comportement attendu, dans `tests/`. Ne jamais modifier un test pour le faire passer.

## Où placer le code

| Ce que vous ajoutez | Où |
|---|---|
| Une règle métier, un invariant, une entité, un Value Object | `src/app/domain/` |
| Une capacité dont l'application a besoin (stocker, chercher, générer) | un port dans `src/app/application/ports/` |
| Une action métier qui orchestre le domaine et des ports | `src/app/application/use_cases/` |
| Une technologie (SDK, base, API, fichier) qui réalise un port, et son fake | `src/app/adapters/` |
| Une page, une route HTTP, une commande | `src/app/entrypoints/` |
| Le choix des adaptateurs | `src/app/bootstrap.py` |

## Interdits

- `domain/` n'importe que la bibliothèque standard et `domain/`.
- Les ports et les use cases n'importent ni framework ni adaptateur.
- Une page ou une route traduit et délègue : aucune règle métier dedans.
- Un port exprime une capacité, jamais un produit (`VectorStorePort`, pas `ChromaPort`).

## Après la modification

1. Lancer `uv run architecture`. Vérifier que les nouveaux modules sont dans la bonne couche et que la section « Dépendances interdites » est vide.
2. Lancer `uv run pytest` et `uv run ruff check .`.
3. Résumer, pour chaque fichier créé ou modifié, la couche choisie et pourquoi.

## Spécifique à notre projet (à compléter par le groupe en S4)

- Nos termes métier principaux : …
- Nos entités et Value Objects : …
- Nos ports et leurs adaptateurs : …
- Ce que l'assistant ne doit jamais modifier sans nous demander : …
