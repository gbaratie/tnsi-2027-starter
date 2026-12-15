# S1 — Installation, fork et vitrine

Support guidé : [`slides.html`](slides.html) ([PDF](slides.pdf)). Le bouton **Consignes** et la touche **T** affichent la dernière slide, à laisser projetée pendant le travail ; la slide qui la précède liste **ce qu’il faut préparer pour S2**.

Aujourd’hui, aucune clé API, aucun modèle local ni service distant : l’application tourne en local avec un modèle simulé, clairement signalé.

## Objectifs

1. Installer `uv` et le starter sur **chaque** poste.
2. Créer **un fork par groupe**, cloné par chaque membre.
3. Lancer l’application et les tests.
4. Personnaliser la vitrine : problème, utilisateurs, valeur, données et **quatre questions types**.

## Prérequis

- Un ordinateur macOS, Linux ou Windows, environ 2 Go libres.
- Git et un compte GitHub par personne.
- Un éditeur de code (VS Code ou autre).
- Un réseau qui laisse passer GitHub et PyPI : éviter le VPN de l’entreprise.

## Pas à pas

Les commandes partent de la racine de votre fork.

### 1. Installer uv (10 min)

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Fermer puis rouvrir le terminal : `uv --version` affiche une version. `uv` installe lui-même Python 3.12 et les dépendances, identiques sur tous les postes (`pyproject.toml` + `uv.lock`).

### 2. Forker et cloner (10 min)

Un membre clique sur **Fork**, puis invite les autres (Settings → Collaborators). Chaque membre clone **le fork** :

```bash
git clone https://github.com/<votre-compte>/tnsi-2027-starter.git
cd tnsi-2027-starter
git remote -v      # origin = le fork du groupe
```

### 3. Installer et tester (10 min)

```bash
uv sync --group dev
uv run pytest
uv run ruff check .
```

Résultat attendu : la dernière ligne de pytest indique `passed`, sans `failed` (capture dans le deck).

### 4. Lancer et explorer (10 min)

```bash
uv run streamlit run app.py
```

Ouvrir `http://localhost:8501`, parcourir les pages et poser une question au chat : la réponse porte la mention « Réponse simulée ». Modifier un texte de la vitrine et enregistrer : la page se met à jour.

### 5. Personnaliser la vitrine et pousser (20 min)

Éditer `src/filrouge/entrypoints/pages/1_projet.py` : titre, problème, utilisateurs, valeur attendue, sources de données envisagées et **une question par type** :

| Type | Ce que la question teste | Exemple (fil rouge) |
|---|---|---|
| Exacte | Un filtre sur des données structurées | Quels morceaux « focus » durent moins de cinq minutes ? |
| Sens | Une réponse présente dans un texte | Quel album d’Amina Sol convient à une écoute nocturne ? |
| Lien | Une relation entre deux entités | Avec quels artistes Amina Sol a-t-elle collaboré ? |
| Hybride | Plusieurs sources combinées | Quels morceaux calmes relient Amina Sol et Kaito Vale ? |

```bash
git add -A
git commit -m "Personnalise la vitrine"
git push
```

Les autres membres font `git pull` et vérifient la page.

## Dépannage

| Symptôme | Remède |
|---|---|
| `uv` introuvable | Rouvrir le terminal ; sinon relancer l’installeur |
| Port 8501 occupé | `uv run streamlit run app.py --server.port 8502` |
| Clone du dépôt modèle | `git remote set-url origin https://github.com/<votre-compte>/tnsi-2027-starter.git` |
| Proxy d’entreprise | Poste personnel ou réseau de l’université |
| Push refusé | Être invité sur le fork, puis `git pull --rebase` |

## Preuves de réussite

- chaque poste : tests verts et application lancée ;
- la vitrine du groupe visible sur le fork en ligne ;
- quatre questions, une par type ;
- aucune clé, aucun `.env` ni donnée d’entreprise dans Git.

## À prévoir pour S2

Voir l’avant-dernière slide : une clé Cohere ou Gemini dans `.env`, 5 à 10 documents dans `data/sources/`, les quatre questions finalisées, `uv sync --extra rag --group dev`.
