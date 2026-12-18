# S4 — Domaine métier et API

> Support guidé : ouvrir [`slides.html`](slides.html) dans un navigateur. Navigation avec les flèches ou la barre d'espace ; touche `E` pour modifier les textes localement.

## Objectifs

1. Construire un domaine qui parle le langage des utilisateurs.
2. Distinguer Entity, Value Object et invariant.
3. Garder le domaine indépendant de Streamlit, SQLite et FastAPI.
4. Exposer un même use case depuis l'UI et une route HTTP.

## Travail demandé

- Écrire un glossaire de 8 à 12 termes métier.
- Modéliser 2 à 4 entités et 1 à 3 Value Objects.
- Implémenter au moins deux invariants avec tests.
- Choisir un use case utile et stable.
- Créer des DTO HTTP à la frontière ; ne jamais retourner directement un objet SDK ou une exception technique.
- Ajouter une route FastAPI qui traduit la requête, appelle le use case, puis traduit la réponse.

Dans l'exemple de correction « Ma Musicothèque », le domaine contient notamment `Track`, `Artist`, `Album`, `Playlist` et `Rating`. Les groupes créent leurs propres concepts.

## Critères de réussite

- aucun import de framework ou de base de données dans `domain/` ;
- le même use case est appelé depuis l'UI et l'API ;
- les erreurs de validation deviennent des réponses HTTP explicites ;
- les tests du domaine et de l'API fonctionnent sans réseau.

## Exercice « imaginer » IoT (10 min, après le cours)

Ouvrir la page **Et si… ?** de l’application (`src/app/entrypoints/pages/7_et_si.py`, fournie) et remplacer les textes entre crochets de la section IoT : ce que l’IoT apporterait à votre cas d’usage, comment il serait utilisé, quelles données, quelles limites. Rien à brancher au reste du code : on imagine, on argumente. La section blockchain se complète en S6.

## Votre assistant de codage cette séance

**Skill et configuration.** Complétez la section « Spécifique à notre projet » d’`AGENTS.md` et la skill `.github/skills/suivre-l-architecture/SKILL.md` (termes, entités, ports). L’assistant s’en sert ensuite pour placer chaque fichier dans la bonne couche. `uv run architecture` montre votre domaine, votre port relié à son fake par « réalise », et votre route. Usage libre de l’outil ; progression complète dans le [TP S1](../s1-installation/README.md#6-configurer-son-assistant-de-codage-10-min).

## Pas à pas

Les chemins et commandes ci-dessous partent de la racine du starter. **Fourni** désigne un fichier existant ; **à créer** désigne votre travail. Les noms métier sont des exemples à adapter à votre sujet. Commencer avec des fakes, puis raccorder les services réels.

Le bouton **Consignes** et la touche **T** affichent la dernière slide : elle reste projetable pendant le travail, sans étape cachée. La slide qui la précède liste **ce qu’il faut préparer pour S5**. **Début/Home** revient à la couverture. Le [PDF](slides.pdf) conserve la même vue de travail.

### Construire le domaine et l’API en dix étapes

Chaque étape crée ou complète **un** fichier. Le deck rappelle, pour chacune, le lien avec le métier et la couche de l’architecture hexagonale concernée. Le domaine est au centre : il n’importe ni FastAPI, ni Pydantic, ni Streamlit. Les identifiants sont ceux des données (`track-blue-transit`, `artist-amina-sol`) : ce sont eux que le graphe de S5 réutilisera.

| # | Étape | Fichier | Couche |
|---|---|---|---|
| 1 | Écrire le glossaire | `docs/glossaire.md` | domaine (langage) |
| 2 | Créer un Value Object | `domain/music.py` (`Rating`) | domaine |
| 3 | Créer les entités | `domain/music.py` (`Artist`, `Album`, `Track`, `Playlist`) | domaine |
| 4 | Tester les invariants | `tests/test_music_domain.py` | test |
| 5 | Décrire le port et son fake | `application/ports/music_catalog.py`, `adapters/in_memory_music_catalog.py` | port, adaptateur |
| 6 | Écrire l’action métier | `application/use_cases/search_tracks.py` | use case |
| 7 | Tester l’action sans interface | `tests/test_search_tracks.py` | test |
| 8 | Ajouter la route HTTP | `entrypoints/api.py` | entrée |
| 9 | Lancer et tester l’API | `music_api_demo.py`, `tests/test_music_api.py` | assemblage, test |
| 10 | Garder le gabarit de service simulé | `tp/s4-domain-api/mock_api/` (fourni) | service externe simulé |

Le code ci-dessous est celui du secours musical : vos noms, vos règles et vos tests viennent de votre glossaire.

#### Étape 1 — Écrire le glossaire (`docs/glossaire.md`)

8 à 12 termes. Pour chacun : une définition, une règle, un exemple et un contre-exemple, et le type visé (Value Object si la valeur n’a pas d’identité, entité si l’objet est suivi dans le temps).

```markdown
| Terme    | Définition                | Règle                         | Type          |
|----------|---------------------------|-------------------------------|---------------|
| Note     | appréciation d’un morceau | entier de 1 à 5               | Value Object  |
| Artiste  | personne ou groupe        | identifiant et nom            | Entité        |
| Album    | ensemble de morceaux      | année plausible               | Entité        |
| Morceau  | titre écoutable           | ≥ 1 artiste, durée > 0        | Entité        |
| Playlist | suite de morceaux choisis | pas deux fois le même morceau | Entité        |
| Ambiance | étiquette d’écoute        | non vide, en minuscules       | valeur simple |
```

#### Étapes 2 et 3 — Value Object et entités (`src/app/domain/music.py`)

Des `dataclass(frozen=True)` qui valident à la construction et lèvent la `ValidationError` du domaine. `Track` référence ses artistes et son album par leurs identifiants : en S5, ces références deviennent les relations du graphe.

```python
"""Domaine de référence : une musicothèque personnelle."""

from dataclasses import dataclass

from app.domain.exceptions import ValidationError


@dataclass(frozen=True)
class Rating:
    value: int

    def __post_init__(self) -> None:
        if not 1 <= self.value <= 5:
            raise ValidationError("Une note doit être comprise entre 1 et 5.")


@dataclass(frozen=True)
class Artist:
    id: str
    name: str

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.name.strip():
            raise ValidationError("Un artiste exige un identifiant et un nom.")


@dataclass(frozen=True)
class Album:
    id: str
    title: str
    year: int

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.title.strip():
            raise ValidationError("Un album exige un identifiant et un titre.")
        if not 1900 <= self.year <= 2100:
            raise ValidationError("L'année d'un album doit être plausible.")


@dataclass(frozen=True)
class Track:
    id: str
    title: str
    artist_ids: tuple[str, ...]
    album_id: str
    duration_seconds: int
    moods: tuple[str, ...]
    rating: Rating | None = None

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.title.strip():
            raise ValidationError("Un morceau exige un identifiant et un titre.")
        if not self.artist_ids:
            raise ValidationError("Un morceau exige au moins un artiste.")
        if self.duration_seconds <= 0:
            raise ValidationError("La durée d'un morceau doit être positive.")


@dataclass(frozen=True)
class Playlist:
    id: str
    name: str
    track_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if len(set(self.track_ids)) != len(self.track_ids):
            raise ValidationError("Une playlist ne contient pas deux fois le même morceau.")
```

#### Étape 4 — Tester les invariants (`tests/test_music_domain.py`)

```python
"""Tests du domaine musical."""

import pytest

from app.domain.exceptions import ValidationError
from app.domain.music import Album, Playlist, Rating, Track


def test_rating_accepts_bounds() -> None:
    assert Rating(1).value == 1
    assert Rating(5).value == 5


def test_rating_rejects_out_of_range() -> None:
    with pytest.raises(ValidationError):
        Rating(6)


def test_track_requires_artist_and_positive_duration() -> None:
    with pytest.raises(ValidationError):
        Track("track-blue-transit", "Blue Transit", (), "album-signals-at-dawn", 286, ("focus",))


def test_playlist_refuses_duplicates() -> None:
    with pytest.raises(ValidationError):
        Playlist("playlist-focus", "Focus", ("track-blue-transit", "track-blue-transit"))


def test_album_year_is_plausible() -> None:
    assert Album("album-low-orbit", "Low Orbit", 2025).year == 2025
    with pytest.raises(ValidationError):
        Album("album-low-orbit", "Low Orbit", 25)
```

`uv run pytest -k domain` : si un test exige Streamlit, FastAPI ou une base, la dépendance est au mauvais endroit.

#### Étape 5 — Le port et son fake (`src/app/application/ports/music_catalog.py`, `src/app/adapters/in_memory_music_catalog.py`)

Le port exprime une capacité (`list_tracks`), jamais un produit. Le fake en mémoire le réalise.

```python
"""Port d'accès au catalogue musical."""

from typing import Protocol

from app.domain.music import Track


class MusicCatalogPort(Protocol):
    def list_tracks(self) -> list[Track]:
        """Retourne les morceaux visibles dans la bibliothèque personnelle."""
        ...
```

```python
"""Adaptateur en mémoire du catalogue musical."""

from app.domain.music import Track


class InMemoryMusicCatalog:
    def __init__(self, tracks: list[Track]) -> None:
        self._tracks = list(tracks)

    def list_tracks(self) -> list[Track]:
        return list(self._tracks)
```

#### Étape 6 — L’action métier (`src/app/application/use_cases/search_tracks.py`)

```python
"""Use case de recherche dans la musicothèque."""

from app.application.ports.music_catalog import MusicCatalogPort
from app.domain.exceptions import ValidationError
from app.domain.music import Track


class SearchTracks:
    def __init__(self, catalog: MusicCatalogPort) -> None:
        self._catalog = catalog

    def execute(self, mood: str, max_duration_seconds: int | None = None) -> list[Track]:
        mood = mood.strip().lower()
        if not mood:
            raise ValidationError("L'ambiance est obligatoire.", {"mood": "Champ obligatoire."})
        if max_duration_seconds is not None and max_duration_seconds <= 0:
            raise ValidationError("La durée maximale doit être positive.",
                                  {"max_duration_seconds": "Valeur invalide."})
        return [
            track
            for track in self._catalog.list_tracks()
            if mood in {item.lower() for item in track.moods}
            and (max_duration_seconds is None or track.duration_seconds <= max_duration_seconds)
        ]
```

Le use case retourne des objets métier ; il ne connaît pas les codes HTTP. Brancher ensuite la même action sur une page Streamlit, avec les mêmes paramètres que dans le test.

#### Étape 7 — Tester l’action sans interface (`tests/test_search_tracks.py`)

```python
"""Étape 7 du TP S4 : le use case se teste avec le catalogue mémoire."""

import pytest

from app.adapters.in_memory_music_catalog import InMemoryMusicCatalog
from app.application.use_cases.search_tracks import SearchTracks
from app.domain.exceptions import ValidationError
from app.domain.music import Track

CATALOG = InMemoryMusicCatalog([
    Track("track-blue-transit", "Blue Transit", ("artist-neon-harbor",),
          "album-signals-at-dawn", 286, ("focus",)),
    Track("track-night-maps", "Night Maps", ("artist-neon-harbor",),
          "album-night-maps", 391, ("focus",)),
    Track("track-quiet-module", "Quiet Module", ("artist-kaito-vale",),
          "album-low-orbit", 352, ("calm",)),
])


def test_filters_by_mood_and_duration() -> None:
    tracks = SearchTracks(CATALOG).execute("Focus", max_duration_seconds=300)

    assert [track.id for track in tracks] == ["track-blue-transit"]


def test_rejects_empty_mood() -> None:
    with pytest.raises(ValidationError):
        SearchTracks(CATALOG).execute("  ")
```

#### Étape 8 — La route HTTP (`src/app/entrypoints/api.py`)

Installer l’extra `api` en conservant les extras déjà utiles. Les DTO Pydantic restent dans l’entrée ; la route lit les paramètres, appelle `execute` une fois, convertit chaque objet et traduit l’erreur métier en 422.

```python
"""Entrypoint FastAPI : traduction HTTP autour des use cases."""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from app.application.use_cases.search_tracks import SearchTracks
from app.domain.exceptions import ValidationError
from app.domain.music import Track


class TrackResponse(BaseModel):
    id: str
    title: str
    duration_seconds: int
    moods: list[str]


def _to_response(track: Track) -> TrackResponse:
    return TrackResponse(
        id=track.id,
        title=track.title,
        duration_seconds=track.duration_seconds,
        moods=list(track.moods),
    )


def create_api(search_tracks: SearchTracks) -> FastAPI:
    app = FastAPI(title="Ma Musicothèque — API pédagogique")

    @app.get("/tracks/search", response_model=list[TrackResponse])
    async def search(
        mood: str = Query(min_length=1, max_length=50),
        max_duration_seconds: int | None = Query(default=None, gt=0, le=3600),
    ) -> list[TrackResponse]:
        try:
            tracks = search_tracks.execute(mood, max_duration_seconds)
        except ValidationError as error:
            raise HTTPException(status_code=422, detail=error.fields or error.message) from error
        return [_to_response(track) for track in tracks]

    return app
```

#### Étape 9 — Lancer et tester l’API (`src/app/music_api_demo.py`, `tests/test_music_api.py`)

`music_api_demo.py` est la racine d’assemblage de l’API : le seul fichier qui connaît à la fois le catalogue, le use case et FastAPI.

```python
"""Assemblage local de l'API de démonstration « Ma Musicothèque »."""

from app.adapters.in_memory_music_catalog import InMemoryMusicCatalog
from app.application.use_cases.search_tracks import SearchTracks
from app.domain.music import Track
from app.entrypoints.api import create_api


def build_demo_api():
    """Construit une API autonome avec un petit catalogue synthétique."""
    catalog = InMemoryMusicCatalog(
        [
            Track(
                "track-blue-transit",
                "Blue Transit",
                ("artist-neon-harbor", "artist-amina-sol"),
                "album-signals-at-dawn",
                286,
                ("focus", "energetic"),
            ),
            Track(
                "track-quiet-module",
                "Quiet Module",
                ("artist-kaito-vale",),
                "album-low-orbit",
                352,
                ("calm", "instrumental"),
            ),
        ]
    )
    return create_api(SearchTracks(catalog))


app = build_demo_api()
```

Le test appelle l’application en mémoire avec `httpx`, sans démarrer de serveur :

```python
"""Test de la frontière API sur le vrai use case, sans serveur ni réseau."""

import asyncio

from httpx import ASGITransport, AsyncClient

from app.adapters.in_memory_music_catalog import InMemoryMusicCatalog
from app.application.use_cases.search_tracks import SearchTracks
from app.domain.music import Track
from app.entrypoints.api import create_api


def test_api_exposes_same_search_use_case() -> None:
    catalog = InMemoryMusicCatalog(
        [Track("track-blue", "Blue Transit", ("artist-neon",), "album-signals", 286, ("focus", "energetic"))]
    )
    app = create_api(SearchTracks(catalog))

    async def request_search():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get(
                "/tracks/search",
                params={"mood": "focus", "max_duration_seconds": 300},
            )

    response = asyncio.run(request_search())

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Blue Transit"


def test_api_translates_invalid_input_to_422() -> None:
    app = create_api(SearchTracks(InMemoryMusicCatalog([])))

    async def request_search():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get("/tracks/search", params={"mood": "focus", "max_duration_seconds": -5})

    response = asyncio.run(request_search())

    assert response.status_code == 422
```

Lancer pour de vrai : `uv run uvicorn app.music_api_demo:app --reload`, puis ouvrir `http://127.0.0.1:8000/docs`. Si l’UI et l’API divergent, comparer d’abord les conversions d’entrée et la composition du use case : les filtres métier ne doivent pas être recopiés dans les routes.

#### Étape 10 — Garder le gabarit de service simulé (`tp/s4-domain-api/mock_api/`, fourni)

Une API Concerts fictive, hors de l’application : un fichier JSON, un modèle Pydantic, une route et un 404. C’est le modèle à copier chaque fois que votre cas d’usage a besoin d’un service externe absent, payant ou instable (météo, agenda, CRM fictif…). `MOCK_LATENCY_SECONDS` simule un service lent.

```python
"""Gabarit : simuler un service externe avec FastAPI (ici, une API Concerts fictive).

Lancer depuis la racine du dépôt (extra ``api``) :

    uv run python tp/s4-domain-api/mock_api/app.py

puis ouvrir http://127.0.0.1:8001/docs. Pour votre projet : copier ce dossier,
remplacer le JSON et les routes par le service dont votre cas d'usage a besoin.
"""

import json
import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA = json.loads(Path(__file__).with_name("concerts.json").read_text(encoding="utf-8"))
LATENCY_SECONDS = float(os.environ.get("MOCK_LATENCY_SECONDS", "0"))  # simuler un service lent

app = FastAPI(title="API Concerts (simulée)")


class Concert(BaseModel):
    artist_id: str
    city: str
    date: str
    venue: str


@app.get("/artists/{artist_id}/concerts", response_model=list[Concert])
def list_concerts(artist_id: str, city: str | None = None) -> list[Concert]:
    """Prochains concerts d'un artiste, éventuellement filtrés par ville."""
    time.sleep(LATENCY_SECONDS)
    concerts = [concert for concert in DATA if concert["artist_id"] == artist_id]
    if not concerts:
        raise HTTPException(status_code=404, detail="Artiste inconnu du service de concerts.")
    return [concert for concert in concerts if city is None or concert["city"].lower() == city.lower()]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, port=8001)
```

Lancer : `uv run python tp/s4-domain-api/mock_api/app.py`, puis `http://127.0.0.1:8001/docs`. Vue de l’application, ce service est externe : on le consommera par un port et un adaptateur HTTP, ou en MCP, et on passera au vrai service au bootstrap. En S5, l’agent apprend à appeler un service par un tool.

**Démonstration** : invariant accepté/refusé, même action UI/API et requête invalide. Documenter le chemin, les paramètres et les réponses de la route dans votre README.
