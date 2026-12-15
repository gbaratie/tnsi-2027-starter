# S2 — IA, ports et premier RAG avec Google ADK

Support guidé : [`slides.html`](slides.html). Google ADK est déjà installé et branché dans le starter. Aujourd’hui, nous l’utilisons ; ses concepts seront expliqués en S3.

Les briques d’architecture du RAG sont **fournies** : types, ports, fakes et adaptateur Chroma. Votre travail porte sur l’IA elle-même : découper et indexer votre corpus, retrouver des preuves, citer ou s’abstenir.

## Objectifs

1. Utiliser le même `TextGeneratorPort` en simulation, avec Cohere ou Gemini, et constater les limites d’un LLM nu.
2. Donner à l’assistant une instruction générale versionnée (`prompts/assistant.md`).
3. Indexer un petit corpus TXT/Markdown avec des identifiants stables.
4. Afficher les passages récupérés et leurs sources ; s’abstenir sans preuve.
5. Conserver des tests déterministes sans réseau.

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
- Passer en live, éprouver le LLM nu, puis écrire l’instruction générale dans `prompts/assistant.md`.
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

### 1. Préparer le corpus et le jeu de référence

```bash
uv sync --extra rag --group dev    # ajoute Chroma ; --group dev garde pytest et Ruff
```

Placer 5 à 10 documents publics ou synthétiques dans `data/sources/`, avec identifiant, titre et version pour chacun. `data/` n’est pas versionné : noter les sources et leur licence dans le README. Bloqué ? Copier le corpus de secours (9 documents) :

```bash
mkdir -p data/sources
cp tp/fixtures/music-library/corpus/*.md data/sources/
```

**À créer** : `docs/reference-questions.md`, avec les quatre questions de la vitrine (exacte, sens, lien, hybride) et une question hors corpus. Aujourd’hui, seules la question de sens et la question hors corpus doivent fonctionner ; les autres serviront en S3, S4 et S5.

### 2. Lire la carte du dépôt, puis passer en live

| Dossier | Responsabilité |
|---|---|
| `entrypoints/` | L’écran (Streamlit, API) ; appelle un use case, jamais un SDK |
| `application/use_cases/` | Une action utilisateur ; orchestre domaine et ports |
| `application/ports/` | Des contrats : ce qu’il faut faire, pas comment |
| `domain/` | Types et règles métier, sans framework |
| `adapters/` | Une technologie réelle ou un fake derrière un port |
| `bootstrap.py`, `config.py` | Lisent le `.env` et assemblent les adaptateurs |

Le choix du modèle tient dans une variable : `FILROUGE_LLM_PROVIDER` est lue par `AppConfig`, `bootstrap.py` crée toujours `AdkTextGenerator`, et `build_adk_model()` choisit `LocalAdkModel` (fake), `Gemini` ou `LiteLlm` (Cohere). Une valeur inconnue ou une clé absente produit une erreur explicite, jamais un repli vers le fake. Les séquences « aujourd’hui (fake) » et « attendu (live) » sont dans le deck.

1. Copier `.env.example` en `.env`, décommenter **un** profil et coller la clé du groupe.
2. Relancer Streamlit : `Ctrl+C` dans son terminal, puis `uv run streamlit run app.py`. Le `.env` n’est lu qu’au démarrage.
3. Observer dans ADK Web : `uv run adk web . --host 127.0.0.1 --port 8001`, ouvrir `http://127.0.0.1:8001`, choisir **adk_agent**, écrire un message, puis cliquer sur un évènement pour voir ce qui part vers le modèle. Si un bandeau de télémétrie apparaît, choisir « No Thanks ».

Le chat ne doit plus afficher « Simulation ». Les concepts internes d’ADK seront étudiés en S3.

#### Éprouver le LLM nu

Poser, en profil live : une question de sens de votre vitrine, « Quelle est la date d’aujourd’hui ? », « Que t’ai-je demandé juste avant ? » et « Présente-toi en une phrase ». Noter les réponses dans le README : le modèle n’a ni instruction métier, ni vos documents, ni accès à Internet, ni mémoire (le starter ouvre une session neuve à chaque question).

### 3. Écrire l’instruction générale

Éditer `prompts/assistant.md` : rôle adapté à votre sujet, ton, longueur maximale, conduite à tenir quand l’assistant ne sait pas. Relancer Streamlit, puis reposer les mêmes questions : le ton change, pas les connaissances. En profil fake, la réponse affiche « Instruction générale reçue » avec la première ligne du fichier. Le fichier est versionné : aucune donnée sensible.

### 4. Construire l’ingestion par un test

**À créer** : `IngestDocuments` dans `application/use_cases/`, recevant un `EmbeddingPort` et un `VectorStorePort` fournis. Commencer avec un seul document, `DeterministicEmbedding` et `InMemoryVectorStore`.

Le test appelle deux fois l’ingestion : découpage borné, IDs stables dérivés du document/version/position, pas de doublon pour la même version. Un changement de modèle d’embedding impose une réindexation ; l’index mémoire le signale déjà. Brancher ensuite `ChromaVectorStore` au bootstrap et ingérer le reste du corpus.

### 5. Construire la réponse en commençant par l’abstention

**À créer** : `AskWithRag`, recevant embedding, vector store et le port de génération fourni. Premier test : le store ne retourne rien ; attendre une abstention, zéro source et **zéro appel** au générateur espion. Second test : un passage dépasse le seuil ; vérifier que le prompt contient question et passage numéroté, et que la source retournée provient exactement de ce résultat.

Puis limiter à trois passages, ajouter les citations au prompt et afficher les extraits réellement récupérés dans l’UI : créer `src/filrouge/entrypoints/pages/5_rag.py`, qui apparaît automatiquement dans le menu sous « Questions sourcées ». Les captures du deck montrent le résultat attendu (réponse avec sources, puis abstention). Si une question connue échoue, examiner successivement le texte indexé, le modèle d’embedding, les scores et le seuil. Ne masquer aucun échec par une réponse inventée.

### 6. Rejouer et documenter

Rejouer `uv run pytest` et `uv run ruff check .`, puis les questions de sens et hors corpus dans l’UI. Noter fournisseur, modèle d’embedding, seuil et limites dans le README.

**Démonstration** : quatre questions — la question de sens avec son extrait, une réponse à deux sources, une question ambiguë et la question hors corpus refusée — puis une seconde ingestion sans doublon.
