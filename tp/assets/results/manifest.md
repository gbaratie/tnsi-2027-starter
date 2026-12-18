# Captures des résultats attendus

Captures réelles du parcours de démonstration « Ma Musicothèque », produites en profil `fake` (aucun modèle ni service distant), régénérées le 16 décembre 2026 (S3 et S5 le 18 décembre), sauf la capture live signalée. Elles montrent la forme du résultat attendu ; votre domaine, vos textes et vos chiffres seront différents.

| Fichier | Deck | Ce qu'il montre |
|---|---|---|
| `s1-terminal.png` | S1 | Installation, tests verts et lancement de Streamlit |
| `s1-accueil.png` | S1 | Vitrine du starter à personnaliser |
| `s2-chat-fake.png` | S1, S2 | Chat en simulation signalée, instruction générale reçue |
| `s2-adk-web.png` | S2 | ADK Web : un échange et ses évènements |
| `s2-chat-live-instruction.png` | S2 | Chat en live (Cohere) : l’instruction générale change le ton. **Capture manuelle**, non régénérée par le script |
| `s2-corpus.png` | S2 | Page « Corpus et index » : documents, passages indexés dans Chroma et leurs IDs |
| `s2-rag-sources.png` | S2 | Réponse avec sources et extraits récupérés |
| `s2-rag-abstention.png` | S2 | Abstention sur une question hors corpus |
| `s3-agent-completed.png` | S3 | Agent `completed` : skill chargée, catalogue data.gouv interrogé (faux serveur local), trace des tools |
| `s3-agent-failed.png` | S3 | Agent `failed` : limite de 6 appels au modèle atteinte, échec expliqué |
| `s3-adk-web-skill.png` | S3 | ADK Web : `load_skill`, puis les appels MCP et la réponse (décisions scénarisées) |
| `s3-terminal-tests.png` | S3 | Tests de l'agent sans réseau |
| `s4-terminal-api.png` | S4 | Route HTTP : réponse 200 et entrée refusée 422 |
| `s5-agent-graph.png` | S5 | Agent qui interroge le graphe par le tool `find_connections` |
| `s5-terminal-compare.png` | S5 | Bonus : comparaison RAG / GraphRAG sur quatre questions |
| `s6-terminal-red-green.png` | S6 | Test rouge, puis suite verte après l'amélioration |
| `s7-terminal-fresh.png` | S7 | Installation fraîche depuis Git |

Les fenêtres de terminal reproduisent des sorties réellement observées, légèrement abrégées (`…`). Licence : mêmes conditions que le dépôt.
