# S2 — IA, ports et premier RAG avec Google ADK

Support guidé : [`slides.html`](slides.html). Google ADK est déjà installé et branché dans le starter. Aujourd’hui, nous l’utilisons ; ses concepts seront expliqués en S3.

Les briques d’architecture du RAG sont **fournies** : types, ports, fakes et adaptateur Chroma. Votre travail porte sur l’IA elle-même : découper et indexer votre corpus, retrouver des preuves, citer ou s’abstenir.

## Objectifs

1. Utiliser le même `TextGeneratorPort` en simulation, avec Cohere ou Gemini, et constater les limites d’un LLM nu.
2. Donner à l’assistant une instruction générale versionnée (`src/app/adapters/prompts/assistant.md`).
3. Indexer un petit corpus TXT/Markdown avec des identifiants stables.
4. Afficher les passages récupérés et leurs sources ; s’abstenir sans preuve.
5. Conserver des tests déterministes sans réseau.

## Mise en route guidée

Depuis la racine du starter :

```bash
uv sync --extra rag --group dev
uv run streamlit run main.py
```

Le profil par défaut `fake` exécute ADK avec un modèle local simulé. Copier `.env.example` vers `.env`, puis choisir **un** profil réel et redémarrer Streamlit :

| Profil | Variables locales |
|---|---|
| Cohere | `APP_LLM_PROVIDER=cohere`, `COHERE_API_KEY`, `COHERE_MODEL=command-a-03-2025` |
| Gemini | `APP_LLM_PROVIDER=gemini`, `GOOGLE_API_KEY`, `GEMINI_MODEL=gemini-2.5-flash` |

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
| `adapters/chroma_vector_store.py` | Même contrat avec Chroma persistant (extra `rag`), index par défaut |
| `entrypoints/ingest.py` | Commande `uv run ingest` : vide l’index puis réindexe `data/sources/` (utilisable dès l’étape 5) |
| `entrypoints/pages/5_corpus.py` | Page « Corpus et index » : documents sources, passages indexés et leurs IDs (visible dès que `ingest_documents.py` existe) |
| `entrypoints/use_case.py` | Questions suggérées du chat et du RAG, à adapter à votre domaine |

Les tests `tests/test_rag_building_blocks.py` montrent comment les utiliser. Il n’est pas nécessaire de les modifier.

## Travail demandé

- Constituer le corpus et le jeu de référence : les quatre questions de la vitrine plus une question hors corpus.
- Passer en live, éprouver le LLM nu, puis écrire l’instruction générale dans `src/app/adapters/prompts/assistant.md`.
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

## Votre assistant de codage cette séance

**Mode Ask uniquement.** L’assistant explique le code fourni, par exemple `#file:src/app/application/ports/text_generator.py Explique ce port.` ; il ne modifie rien, c’est vous qui écrivez le code. En fin de séance, `uv run architecture` : `IngestDocuments` et `AskWithRag` apparaissent dans les use cases de `docs/architecture.md`. Usage libre de l’outil ; progression complète dans le [TP S1](../s1-installation/README.md#6-configurer-son-assistant-de-codage-10-min).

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

**Ce qui est propre à votre cas d’usage** (badge « À adapter » dans le deck) : `data/sources/` (documents), `src/app/adapters/prompts/assistant.md` (rôle et ton), `src/app/entrypoints/use_case.py` (questions suggérées), `src/app/entrypoints/pages/1_projet.py` (vitrine), `ABSTENTION_MESSAGE` et `min_score` dans `ask_with_rag.py`, et les questions de vos tests. Le reste du code est générique : les exemples fournis parlent de musique, remplacez-les sans toucher aux ports ni aux adaptateurs.

### 2. Lire la carte du dépôt, puis passer en live

| Dossier | Responsabilité |
|---|---|
| `entrypoints/` | L’écran (Streamlit, API) ; appelle un use case, jamais un SDK |
| `application/use_cases/` | Une action utilisateur ; orchestre domaine et ports |
| `application/ports/` | Des contrats : ce qu’il faut faire, pas comment |
| `domain/` | Types et règles métier, sans framework |
| `adapters/` | Une technologie réelle ou un fake derrière un port |
| `bootstrap.py`, `config.py` | Lisent le `.env` et assemblent les adaptateurs |

Le choix du modèle tient dans une variable : `APP_LLM_PROVIDER` est lue par `AppConfig`, `bootstrap.py` crée toujours `AdkTextGenerator`, et `build_adk_model()` choisit `LocalAdkModel` (fake), `Gemini` ou `LiteLlm` (Cohere). Une valeur inconnue ou une clé absente produit une erreur explicite, jamais un repli vers le fake. Les séquences « aujourd’hui (fake) » et « attendu (live) » sont dans le deck.

1. Copier `.env.example` en `.env`, décommenter **un** profil et coller la clé du groupe.
2. Relancer Streamlit : `Ctrl+C` dans son terminal, puis `uv run streamlit run main.py`. Le `.env` n’est lu qu’au démarrage.
3. Observer dans ADK Web : `uv run adk web . --host 127.0.0.1 --port 8001`, ouvrir `http://127.0.0.1:8001`, choisir **adk_agent**, écrire un message, puis cliquer sur un évènement pour voir ce qui part vers le modèle. Si un bandeau de télémétrie apparaît, choisir « No Thanks ».

Le chat ne doit plus afficher « Simulation ». Les concepts internes d’ADK seront étudiés en S3.

**Mémoire du chat.** Le modèle ne retient rien entre deux appels. Le chat garde pourtant le fil : `AdkTextGenerator(keep_history=True)` réutilise la même session ADK, qui renvoie les échanges précédents à chaque message (c’est aussi ce que fait ADK Web). La session vit en mémoire, le temps de l’onglet : **🧹 Nouvelle conversation** en ouvre une neuve, rien n’est écrit sur disque. Le RAG utilise `keep_history=False` : chaque question part d’une session vide, son prompt contient déjà les sources.

#### Éprouver le LLM nu

Poser, en profil live : une question de sens de votre vitrine, « Quelle est la date d’aujourd’hui ? », « Que t’ai-je demandé juste avant ? » et « Présente-toi en une phrase ». Noter les réponses dans le README : le modèle n’a ni instruction métier, ni vos documents, ni accès à Internet. Il répond à la question de suivi grâce à la session du chat, pas grâce au modèle : après **🧹 Nouvelle conversation**, il ne s’en souvient plus.

### 3. Écrire l’instruction générale

Éditer `src/app/adapters/prompts/assistant.md` : rôle adapté à votre sujet, ton, longueur maximale, conduite à tenir quand l’assistant ne sait pas. Relancer Streamlit, puis reposer les mêmes questions : le ton change, pas les connaissances. En profil fake, la réponse affiche « Instruction générale reçue » avec la première ligne du fichier. Le fichier est versionné : aucune donnée sensible.

**Pourquoi dans `adapters/` et pas dans `domain/` ?** Un prompt est écrit pour un LLM : sans modèle de langage, il n’a plus de sens. C’est donc un détail de la technologie, rangé à côté de l’adaptateur qui le lit (`adk_text_generator.py`). Le domaine ne lit aucun fichier et ne connaît aucun modèle. Le prompt oriente le ton ; il ne garantit rien. Une règle qui doit toujours tenir, comme « ne pas répondre sans preuve », est codée dans un use case (étape RAG 7). `APP_ASSISTANT_INSTRUCTION` permet de pointer vers un autre fichier.

### 4. Construire le RAG en neuf étapes

Chaque étape crée ou complète **un** fichier. Le deck rappelle, pour chacune, le lien avec le RAG et la couche de l’architecture hexagonale concernée.

| # | Étape | Fichier | Couche |
|---|---|---|---|
| 1 | Lire les types et les ports | `domain/retrieval.py`, `application/ports/` | domaine, ports (fournis) |
| 2 | Charger le corpus | `adapters/markdown_corpus.py` | adaptateur |
| 3 | Écrire le test d’ingestion | `tests/test_ingestion.py` | test |
| 4 | Découper et identifier | `application/use_cases/ingest_documents.py` | use case |
| 5 | Vectoriser et indexer, choisir l’index | idem, puis `bootstrap.py` | use case, bootstrap |
| + | Indexer tout, visualiser l’index | `uv run ingest`, page « Corpus et index » | écran (fourni) |
| 6 | Tester l’abstention | `tests/test_ask_with_rag.py` | test |
| 7 | Rechercher puis générer | `application/use_cases/ask_with_rag.py` | use case |
| 8 | Assembler le RAG | `bootstrap.py` | bootstrap |
| 9 | Afficher réponse et preuves | `entrypoints/pages/5_rag.py` | écran |

En séance : étapes 1 à 5 (jalon 3), puis 6 à 9 (jalon 4). À terminer avant S3 si besoin.

#### Étape 1 — Lire les types et les ports (fournis)

`Document` est un fichier source (id, titre, texte, version). `Chunk` est un passage citable qui garde son document, sa position et sa version. `EmbeddingPort.embed` transforme des textes en vecteurs ; `VectorStorePort` range (`upsert`) et cherche (`search`). Lancer `uv run pytest tests/test_rag_building_blocks.py` pour voir comment ils s’utilisent.

Exemple de ce que produira l’étape 4 :

```text
Document(id="guide", version="v1", text="Premier paragraphe.\n\nDeuxième paragraphe.")
→ Chunk(id="guide:v1:0", position=0, text="Premier paragraphe.")
→ Chunk(id="guide:v1:1", position=1, text="Deuxième paragraphe.")
```

#### Étape 2 — Charger le corpus (`src/app/adapters/markdown_corpus.py`)

Lire le disque est une entrée/sortie : c’est un adaptateur.

```python
from pathlib import Path

from app.domain.retrieval import Document


def load_markdown_documents(directory: Path, version: str = "v1") -> list[Document]:
    """Un fichier = un Document ; le nom du fichier sert d'identifiant."""
    files = sorted([*directory.glob("*.md"), *directory.glob("*.txt")])
    return [
        Document(
            id=path.stem,
            title=path.stem.replace("-", " ").title(),
            text=path.read_text(encoding="utf-8"),
            version=version,
        )
        for path in files
    ]
```

#### Étape 3 — Écrire le test d’ingestion (`tests/test_ingestion.py`)

```python
from app.adapters.deterministic_embedding import DeterministicEmbedding
from app.adapters.in_memory_vector_store import InMemoryVectorStore
from app.application.use_cases.ingest_documents import IngestDocuments
from app.domain.retrieval import Document


def test_ingestion_is_idempotent() -> None:
    store = InMemoryVectorStore()
    ingest = IngestDocuments(DeterministicEmbedding(), store)
    doc = Document(id="guide", title="Guide", version="v1",
                   text="Premier paragraphe.\n\nDeuxième paragraphe.")

    assert ingest.execute([doc]) == 2   # deux paragraphes, deux passages
    ingest.execute([doc])              # on réindexe la même version
    assert store.size == 2             # … sans doublon
```

`uv run pytest tests/test_ingestion.py` échoue sur l’import : c’est attendu tant que le use case n’existe pas.

#### Étapes 4 et 5 — Découper, vectoriser, indexer (`src/app/application/use_cases/ingest_documents.py`)

```python
from app.application.ports.embedding import EmbeddingPort
from app.application.ports.vector_store import VectorStorePort
from app.domain.retrieval import Chunk, Document


class IngestDocuments:
    def __init__(self, embedding: EmbeddingPort, vector_store: VectorStorePort,
                 max_chars: int = 800) -> None:
        self._embedding = embedding
        self._vector_store = vector_store
        self._max_chars = max_chars

    def execute(self, documents: list[Document]) -> int:           # étape 5
        chunks = [chunk for document in documents
                  for chunk in self._split(document)]
        embeddings = self._embedding.embed([chunk.text for chunk in chunks])
        self._vector_store.upsert(chunks, embeddings,
                                  self._embedding.model_name)
        return len(chunks)

    def _split(self, document: Document) -> list[Chunk]:             # étape 4
        paragraphs = [p.strip() for p in document.text.split("\n\n") if p.strip()]
        pieces = [p[i : i + self._max_chars]
                  for p in paragraphs for i in range(0, len(p), self._max_chars)]
        return [
            Chunk(id=f"{document.id}:{document.version}:{position}",
                  document_id=document.id, source_name=document.title,
                  text=text, position=position, version=document.version)
            for position, text in enumerate(pieces)
        ]
```

L’identifiant `document:version:position` rend l’ingestion idempotente : même entrée, même ID, donc `upsert` remplace au lieu d’ajouter. Une nouvelle version produit de nouveaux IDs (`guide:v2:0`). Si le compte augmente à la seconde ingestion, afficher les IDs des deux passages. Un changement de modèle d’embedding impose une réindexation ; l’index mémoire le signale déjà.

> **En production, on n’écrit pas son découpeur.** Les frameworks RAG les plus répandus en fournissent : LangChain (`RecursiveCharacterTextSplitter`, paquet `langchain-text-splitters`) et LlamaIndex (`SentenceSplitter`, `MarkdownNodeParser`). Ils découpent par paragraphe, phrase ou titre, avec deux réglages communs : la taille du passage (`chunk_size`) et le chevauchement entre passages (`chunk_overlap`), mesurés en caractères ou en tokens. Notre `_split` est une version simplifiée du découpage récursif, sans chevauchement, écrite pour voir ce qui se passe. Pour brancher un framework sans le faire entrer dans le use case : un port `TextSplitterPort.split(text) -> list[str]` et un adaptateur ; les identifiants `document:version:position` et l’idempotence restent dans `IngestDocuments`.

#### Fin de l’étape 5 — Brancher l’ingestion au bootstrap (`src/app/bootstrap.py`)

`AppConfig` lit déjà `APP_VECTOR_STORE` (`chroma` par défaut, `memory` pour les tests), `APP_CHROMA_DIR` et `APP_SOURCES_DIR`. Ajouter au bootstrap existant :

```python
from pathlib import Path

from app.adapters.chroma_vector_store import ChromaVectorStore
from app.adapters.deterministic_embedding import DeterministicEmbedding
from app.adapters.in_memory_vector_store import InMemoryVectorStore
from app.adapters.markdown_corpus import load_markdown_documents
from app.application.ports.embedding import EmbeddingPort
from app.application.ports.vector_store import VectorStorePort
from app.application.use_cases.ingest_documents import IngestDocuments
from app.config import AppConfig
from app.domain.exceptions import ConfigurationError
from app.domain.retrieval import Document

FALLBACK_CORPUS = Path("tp/fixtures/music-library/corpus")


def build_vector_store(kind: str | None = None) -> VectorStorePort:
    kind = kind or AppConfig.VECTOR_STORE            # lu dans le .env
    if kind == "memory":
        return InMemoryVectorStore()
    if kind == "chroma":
        return ChromaVectorStore(str(AppConfig.CHROMA_DIR))
    raise ConfigurationError(f"APP_VECTOR_STORE inconnu : {kind!r}")


def load_corpus() -> tuple[Path, list[Document]]:
    for directory in (AppConfig.SOURCES_DIR, FALLBACK_CORPUS):
        documents = load_markdown_documents(directory) if directory.is_dir() else []
        if documents:
            return directory, documents
    raise ConfigurationError("Aucun document dans data/sources/ ni dans le corpus de secours.")


def build_embedding() -> EmbeddingPort:
    return DeterministicEmbedding()                 # même modèle partout


def create_ingestion() -> IngestDocuments:
    return IngestDocuments(build_embedding(), build_vector_store())
```

Chroma est l’index par défaut (extra `rag` installé) : il persiste dans `data/chroma/`, non versionné. `APP_VECTOR_STORE=memory` dans `.env` revient à l’index en mémoire, sans disque. Le use case ne change pas.

#### Fin de l’étape 5 — Indexer tout le corpus et le visualiser

```bash
uv run ingest
```

La commande vide l’index puis réindexe tous les documents de `data/sources/` (ou le corpus de secours) : un fichier retiré disparaît aussi de l’index. Sortie attendue avec le corpus de secours :

```text
✅ 9 documents lus dans data/sources
✅ 53 passages indexés dans « chroma »
   Index persistant : data/chroma/ · à visualiser dans la page « Corpus et index »
```

Ouvrir ensuite la page **Corpus et index** : à gauche le nombre de documents sources, puis le nombre de passages indexés et l’index utilisé ; chaque document se déplie sur ses passages et leurs identifiants (`amina-sol:v1:2`). Un document « non indexé » ou un passage orphelin signale un index à reconstruire : bouton **Reconstruire l’index** ou `uv run ingest`. Relancer la commande doit redonner le même nombre de passages : aucun doublon.

#### Étape 6 — Tester l’abstention d’abord (`tests/test_ask_with_rag.py`)

Mêmes imports qu’à l’étape 3, plus `AskWithRag` et `ChatReply` (`app.domain.chat`).

```python
class SpyGenerator:  # faux TextGeneratorPort : compte les appels
    calls = 0

    def generate_reply(self, message: str) -> ChatReply:
        self.calls += 1
        return ChatReply(text=message)


def test_abstains_without_calling_the_model() -> None:
    embedding, store, spy = DeterministicEmbedding(), InMemoryVectorStore(), SpyGenerator()
    doc = Document("amina", "Amina Sol", "Amina Sol joue de la trompette.", "v1")
    IngestDocuments(embedding, store).execute([doc])

    reply = AskWithRag(embedding, store, spy).execute("Combien coûte un abonnement ?")

    assert reply.is_abstention and reply.sources == ()
    assert spy.calls == 0


def test_answers_with_the_retrieved_source() -> None:
    embedding, store, spy = DeterministicEmbedding(), InMemoryVectorStore(), SpyGenerator()
    doc = Document("amina", "Amina Sol", "Amina Sol joue de la trompette.", "v1")
    IngestDocuments(embedding, store).execute([doc])

    reply = AskWithRag(embedding, store, spy).execute("Qui joue de la trompette ?")

    assert not reply.is_abstention and spy.calls == 1
    assert reply.sources[0].chunk_id == "amina:v1:0"
    assert "[SOURCE 1 — Amina Sol]" in reply.answer   # l'espion renvoie le prompt reçu
```

#### Étape 7 — Rechercher, s’abstenir, générer (`src/app/application/use_cases/ask_with_rag.py`)

```python
from app.application.ports.embedding import EmbeddingPort
from app.application.ports.text_generator import TextGeneratorPort
from app.application.ports.vector_store import VectorStorePort
from app.domain.retrieval import RagReply, RagSource

ABSTENTION_MESSAGE = "Je ne dispose pas de preuve suffisante dans le corpus pour répondre."


class AskWithRag:
    def __init__(self, embedding: EmbeddingPort, vector_store: VectorStorePort,
                 text_generator: TextGeneratorPort, *,
                 min_score: float = 0.15, max_sources: int = 3) -> None:
        self._embedding = embedding
        self._vector_store = vector_store
        self._text_generator = text_generator
        self._min_score = min_score
        self._max_sources = max_sources

    def execute(self, question: str) -> RagReply:
        vector = self._embedding.embed([question])[0]               # R : chercher
        retrieved = self._vector_store.search(
            vector, limit=self._max_sources, min_score=self._min_score,
            embedding_model=self._embedding.model_name)
        if not retrieved:                                           # abstention
            return RagReply(answer=ABSTENTION_MESSAGE, sources=(), is_abstention=True)
        sources = tuple(RagSource(r.chunk.id, r.chunk.source_name, r.chunk.text, r.score)
                        for r in retrieved)
        context = "\n\n".join(f"[SOURCE {i} — {s.source_name}]\n{s.passage}"
                              for i, s in enumerate(sources, start=1))     # A : augmenter
        prompt = ("Réponds uniquement à partir des sources ci-dessous. "
                  "Cite-les sous la forme [SOURCE n].\n\n"
                  f"Question : {question}\n\n{context}")
        reply = self._text_generator.generate_reply(prompt)          # G : générer
        return RagReply(answer=reply.text, sources=sources, is_abstention=False)
```

`uv run pytest tests/test_ask_with_rag.py` → 2 passed. Si une question connue échoue, examiner successivement le texte indexé, le modèle d’embedding, les scores et le seuil. Ne masquer aucun échec par une réponse inventée.

#### Étape 8 — Assembler le RAG au bootstrap (`src/app/bootstrap.py`)

`build_vector_store`, `load_corpus` et `build_embedding` existent depuis l’étape 5. Ajouter l’import de `AskWithRag`, le conteneur et sa fabrique :

```python
from app.application.use_cases.ask_with_rag import AskWithRag


@dataclass
class RagContainer:
    ingest_documents: IngestDocuments
    ask_with_rag: AskWithRag


def create_rag() -> RagContainer:
    embedding = build_embedding()                   # même modèle partout
    store = build_vector_store()                    # un seul index pour les deux
    return RagContainer(
        ingest_documents=IngestDocuments(embedding, store),
        ask_with_rag=AskWithRag(embedding, store, build_text_generator()),
    )
```

Les deux use cases partagent le même index : en mémoire, deux instances distinctes laisseraient la question chercher dans un index vide. Use cases et écran ne changent pas entre mémoire et Chroma.

#### Étape 9 — Afficher réponse et preuves (`src/app/entrypoints/pages/5_rag.py`)

La page apparaît automatiquement dans le menu sous « Questions sourcées », avec la page fournie « Corpus et index ». Elle reprend les codes de la page de chat : `st.chat_input` pour la question, `st.chat_message` pour les bulles, puis un volet par source sous la réponse.

```python
import streamlit as st

from app.bootstrap import create_rag, load_corpus

st.header("📚 Questions sourcées")
if "rag" not in st.session_state:                   # indexer une seule fois
    rag = create_rag()
    rag.ingest_documents.execute(load_corpus()[1])
    st.session_state["rag"] = rag
rag = st.session_state["rag"]

if question := st.chat_input("Posez une question sur votre corpus..."):
    st.chat_message("user").markdown(question)
    reply = rag.ask_with_rag.execute(question)
    with st.chat_message("assistant"):
        (st.warning if reply.is_abstention else st.markdown)(reply.answer)
        for source in reply.sources:
            with st.expander(f"{source.source_name} · {source.chunk_id} · {source.score:.2f}"):
                st.write(source.passage)
```

Pour aller plus loin, comme la page de chat : garder l’historique dans `st.session_state`, ajouter les questions suggérées de `entrypoints/use_case.py` (`RAG_SUGGESTIONS`), une légende « Réponse simulée » ou « Modèle : … » et des erreurs affichées avec `st.error`. Les captures du deck montrent le résultat attendu (réponse avec sources, puis abstention).

### 5. Rejouer et documenter

Rejouer `uv run pytest` et `uv run ruff check .`, puis les questions de sens et hors corpus dans l’UI. Noter fournisseur, modèle d’embedding, seuil et limites dans le README.

**Démonstration** : quatre questions — la question de sens avec son extrait, une réponse à deux sources, une question ambiguë et la question hors corpus refusée — puis une seconde ingestion sans doublon (`uv run ingest`, page « Corpus et index »).
