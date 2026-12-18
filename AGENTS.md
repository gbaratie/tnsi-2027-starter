# Règles pour les agents de codage

Ce fichier est lu par les agents de codage (Claude Code, Codex, Copilot, Cursor, Gemini CLI…). Il fixe les règles du projet. Le groupe le complète au fil des séances : c’est votre contrat avec l’agent.

## Usage progressif

L’usage de l’assistant s’élargit au fil des séances : S1 l’interface (la vitrine), S2 des questions en mode Ask, S3 un seul fichier à la fois, S4 la skill d’architecture et ce fichier, S5–S7 un usage encadré (branche, test rouge, relecture). Respecter la limite de la séance en cours.

## Avant de modifier

- Lire le README et la consigne du TP en cours dans `tp/`.
- Travailler sur une branche, par petites modifications relues par un membre du groupe.
- Commencer par un test qui décrit le comportement attendu. Ne pas modifier un test pour le faire passer.

## Architecture

- `domain/` n’importe aucun framework, SDK, base de données ni interface.
- Les use cases orchestrent le domaine via des ports ; les adaptateurs réalisent les ports ; `bootstrap.py` les assemble.
- Un port exprime une capacité, jamais un produit.
- Fournir un fake pour toute dépendance distante importante.
- Ne jamais basculer silencieusement d’un mode live vers le fake.
- Avant d’ajouter du code dans `src/app`, suivre la skill `.github/skills/suivre-l-architecture/` ; après, lancer `uv run architecture` et relire `docs/architecture.md`.

## Sécurité et données

- Ne jamais lire, afficher ou versionner `.env`, une clé ou un secret.
- N’utiliser que des données publiques ou synthétiques. Aucune donnée de l’entreprise d’apprentissage, ni dans le code ni dans un prompt.
- Ne pas ajouter de dépendance sans expliquer pourquoi.

## Vérifier avant de rendre la main

```bash
uv run architecture
uv run pytest
uv run ruff check .
```

Résumer ce qui a changé, les hypothèses prises et ce qui reste à vérifier. Le code doit rester explicable par chaque membre du groupe : en soutenance, c’est vous qui le défendez.

## Spécifique à notre projet

<!-- À compléter : sujet, vocabulaire métier, commandes d’ingestion et de reconstruction, décisions prises. -->
