# Diagrammes de séquence des TP

Treize diagrammes Mermaid originaux, scénarios pédagogiques TNSI. Rendus localement avec Mermaid 12.3.0 puis intégration des fontes IBM Plex Sans (OFL, licences dans `../fonts/plex/`). SVG autonomes, sans requête ni moteur de rendu à l’exécution. Libellés français, numéros de messages, appels pleins et retours pointillés. Les ports représentent des contrats applicatifs ; une flèche ne représente pas nécessairement un appel réseau.

| Fichiers | Portée |
|---|---|
| `s2-chat-fake.svg`, `s2-chat-live.svg` | Chat en profil fake (implémenté) et live (attendu), erreur visible sans repli |
| `s2-ingestion.svg`, `s2-question.svg` | Ingestion idempotente, recherche avant génération et abstention |
| `s3-skill-mcp.svg`, `s3-two-ends.svg` | Skill chargée puis catalogue data.gouv ; deux fins (completed, failed) |
| `s4-use-case.svg`, `s4-validation.svg` | Même action pour UI/API, erreur métier traduite au HTTP |
| `s4-architecture.svg` | Extrait de `docs/architecture.md` généré par `uv run architecture` sur la correction S4 (modules musicaux) |
| `s5-rebuild.svg`, `s5-question.svg` | Projection reconstructible et GraphRAG avec repli |
| `s67-regression.svg`, `s67-delivery.svg` | Test rouge/vert et installation fraîche |

Les pictogrammes inline des slides photo + explication reprennent les tracés Lucide ; licence ISC dans `../LICENSE-lucide.txt`.
