# S2 — IA, ports et premier RAG avec Google ADK

Support guidé : [`slides.html`](slides.html). Google ADK est déjà installé et branché dans le starter. Aujourd’hui, nous l’utilisons ; ses concepts seront expliqués en S3.

Les briques d’architecture du RAG sont **fournies** : types, ports, fakes et adaptateur Chroma. Votre travail porte sur l’IA elle-même : découper et indexer votre corpus, retrouver des preuves, citer ou s’abstenir.

## Objectifs

1. Utiliser le même `TextGeneratorPort` en simulation, avec Cohere ou Gemini.
2. Indexer un petit corpus TXT/Markdown avec des identifiants stables.
3. Afficher les passages récupérés et leurs sources ; s’abstenir sans preuve.
4. Conserver des tests déterministes sans réseau.

## Mise en route guidée

Depuis la racine du starter :

```bash
uv sync --extra rag --group dev
uv run streamlit run app.py
```

Le profil par défaut `fake` exécute ADK avec un modèle local simulé. Copier `.env.example` vers `.env`, puis choisir **un** profil réel et redémarrer Streamlit :

| Profil | Variables locales |
|---|---|
| Cohere | `FILROUGE_LLM_PROVIDER=cohere`, `COHERE_API_KEY`, `COHERE_MODEL=command-a-03-2025` |
| Gemini | `FILROUGE_LLM_PROVIDER=gemini`, `GOOGLE_API_KEY`, `GEMINI_MODEL=gemini-2.5-flash` |

Chaque groupe utilise sa propre clé, créée avant la séance. Une clé absente, un quota épuisé ou une panne produit une erreur explicite. Les valeurs réelles restent dans `.env`, jamais dans Git. Ollama reste facultatif.

Pour observer le parcours fourni : `uv run adk web . --host 127.0.0.1 --port 8001`, puis choisir **adk_agent**. Cette interface est un outil de développement local ; le produit reste dans Streamlit. Ne pas détailler Agent/Runner/Session aujourd’hui.

## Ce qui est fourni

| Fichier | Rôle |
|---|---|
| `domain/retrieval.py` | `Document`, `Chunk`, `RetrievedChunk`, `RagSource`, `RagReply` |
| `application/ports/embedding.py` | `EmbeddingPort` : un vecteur par texte, avec le nom du modèle |
| `application/ports/vector_store.py` | `VectorStorePort` : `upsert` par ID, `search` avec limite et seuil |
| `adapters/deterministic_embedding.py` | Embedding lexical stable pour les tests ; ce n’est pas un modèle sémantique |
| `adapters/in_memory_vector_store.py` | Index mémoire idempotent, refuse un index construit avec un autre modèle |
| `adapters/chroma_vector_store.py` | Même contrat avec Chroma persistant (extra `rag`) |

Les tests `tests/test_rag_building_blocks.py` montrent comment les utiliser. Il n’est pas nécessaire de les modifier.

## Travail demandé

- Constituer le corpus et le jeu de référence : les quatre questions de la vitrine plus une question hors corpus.
- Écrire `IngestDocuments` : découpage borné, IDs stables dérivés du document, de la version et de la position, réindexation sans doublon.
- Écrire `AskWithRag` : au plus trois passages au-dessus d’un seuil, citations dans le prompt, abstention **avant** tout appel au LLM.
- Afficher la réponse, les sources et les extraits réellement récupérés dans l’UI.

ADK orchestre la génération ; il ne fabrique ni les embeddings ni les preuves. L’embedding fake valide l’orchestration, pas la qualité sémantique. Un backend d’embedding réel se choisit et se mesure séparément.

## Corpus et validation

Utiliser son propre corpus public ou synthétique ; secours : [`../fixtures/music-library/corpus/`](../fixtures/music-library/corpus/).

- fake et live respectent le même contrat ; aucun test automatique n’appelle un fournisseur ;
- chaque réponse RAG affiche l’identifiant et le passage réellement récupéré ;
- une question hors corpus provoque une abstention, avant l’appel LLM ;
- le profil réel n’est jamais étiqueté « simulation » ;
- documenter le fournisseur, le modèle, les sources et les limites observées.

```bash
uv run pytest
uv run ruff check .
```

## Bonus — capsule SRP

La capsule C4 est montrée par l’enseignant pendant l’apport. Si le RAG est terminé : extraire la génération de salutation de Streamlit dans une fonction pure `build_greeting(name, language)`, puis tester langues et entrées invalides.

## Pas à pas

Les chemins et commandes ci-dessous partent de la racine du starter. **Fourni** désigne un fichier existant ; **à créer** désigne votre travail. Les noms métier sont des exemples à adapter à votre sujet. Commencer avec des fakes, puis raccorder les services réels.

Le bouton **Consignes** et la touche **T** affichent la dernière slide : elle reste projetable pendant le travail, sans étape cachée. La slide qui la précède liste **ce qu’il faut préparer pour S3**. **Début/Home** revient à la couverture. Le [PDF](slides.pdf) conserve la même vue de travail.

### 1. Faire fonctionner ce qui est fourni

Installer `uv sync --extra rag --group dev`, puis lancer `uv run streamlit run app.py`. Avec `FILROUGE_LLM_PROVIDER=fake`, envoyer une question et constater la simulation. Lire `src/filrouge/application/ports/text_generator.py`, puis `bootstrap.py` pour voir où le fournisseur est choisi.

Activer ensuite **un** profil live déjà décrit dans `.env.example` et redémarrer. Si la clé manque, l’erreur doit être visible. Ne modifier ni le port ni le domaine pour changer de fournisseur. Les concepts internes d’ADK seront étudiés en S3.

### 2. Préparer le corpus et le jeu de référence

Placer 5 à 10 documents publics ou synthétiques dans `data/sources/`, avec identifiant, titre et version pour chacun. `data/` n’est pas versionné : noter les sources et leur licence dans le README. Secours : `tp/fixtures/music-library/corpus/`.

**À créer** : `docs/reference-questions.md`, avec les quatre questions de la vitrine (exacte, sens, lien, hybride) et une question hors corpus. Aujourd’hui, seules la question de sens et la question hors corpus doivent fonctionner ; les autres serviront en S3, S4 et S5.

### 3. Construire l’ingestion par un test

**À créer** : `IngestDocuments` dans `application/use_cases/`, recevant un `EmbeddingPort` et un `VectorStorePort` fournis. Commencer avec un seul document, `DeterministicEmbedding` et `InMemoryVectorStore`.

Le test appelle deux fois l’ingestion : découpage borné, IDs stables dérivés du document/version/position, pas de doublon pour la même version. Un changement de modèle d’embedding impose une réindexation ; l’index mémoire le signale déjà. Brancher ensuite `ChromaVectorStore` au bootstrap et ingérer le reste du corpus.

### 4. Construire la réponse en commençant par l’abstention

**À créer** : `AskWithRag`, recevant embedding, vector store et le port de génération fourni. Premier test : le store ne retourne rien ; attendre une abstention, zéro source et **zéro appel** au générateur espion. Second test : un passage dépasse le seuil ; vérifier que le prompt contient question et passage numéroté, et que la source retournée provient exactement de ce résultat.

Puis limiter à trois passages, ajouter les citations au prompt et afficher les extraits réellement récupérés dans l’UI : créer `src/filrouge/entrypoints/pages/5_rag.py`, qui apparaît automatiquement dans le menu sous « Questions sourcées ». Les captures du deck montrent le résultat attendu (réponse avec sources, puis abstention). Si une question connue échoue, examiner successivement le texte indexé, le modèle d’embedding, les scores et le seuil. Ne masquer aucun échec par une réponse inventée.

### 5. Rejouer et documenter

Rejouer `uv run pytest` et `uv run ruff check .`, puis les questions de sens et hors corpus dans l’UI. Noter fournisseur, modèle d’embedding, seuil et limites dans le README.

**Démonstration** : quatre questions — la question de sens avec son extrait, une réponse à deux sources, une question ambiguë et la question hors corpus refusée — puis une seconde ingestion sans doublon.
