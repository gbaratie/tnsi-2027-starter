# S1 — Installation, fork et vitrine

Support guidé : [`slides.html`](slides.html) ([PDF](slides.pdf)). Le bouton **Consignes** et la touche **T** affichent la dernière slide, à laisser projetée pendant le travail ; la slide qui la précède liste **ce qu’il faut préparer pour S2**.

Aujourd’hui, aucune clé API, aucun modèle local ni service distant : l’application tourne en local avec un modèle simulé, clairement signalé.

## Objectifs

1. Installer `uv` et le starter sur **chaque** poste.
2. Créer **un fork par groupe**, cloné par chaque membre.
3. Lancer l’application et les tests.
4. Personnaliser la vitrine : problème, utilisateurs, valeur, données et **quatre questions types**.
5. Configurer un assistant de codage (GitHub Copilot pour tous) et lui faire retoucher la vitrine.

## Prérequis

- Un ordinateur macOS, Linux ou Windows, environ 2 Go libres.
- Git et un compte GitHub par personne.
- VS Code, avec l’extension GitHub Copilot (installée pendant la séance).
- Un réseau qui laisse passer GitHub et PyPI : éviter le VPN de l’entreprise.

## Pas à pas

Les commandes partent de la racine de votre fork.

Le deck suit sept étapes ; chacune se termine par une vérification et deux encarts : **pourquoi** cette étape, et **où** elle se trouve dans le dépôt.

| # | Étape | Commande ou fichier | Vérifier |
|---|---|---|---|
| 1 | Installer uv | `uv --version` | un numéro de version s’affiche |
| 2 | Forker et cloner | `git clone …` puis `git remote -v` | `origin` pointe vers le fork du groupe |
| 3 | Installer et tester | `uv sync --group dev` puis `uv run pytest` | « passed », sans « failed » |
| 4 | Lancer l’application | `uv run streamlit run main.py` | la vitrine s’ouvre sur `http://localhost:8501` |
| 5 | Personnaliser la vitrine | `src/app/entrypoints/pages/1_projet.py` | la vitrine s’affiche chez un autre membre après `git pull` |
| 6 | Prendre les réflexes VS Code | ⌘P · ⇧⌘V · Ctrl+` | le README du TP s’affiche mis en forme |
| 7 | Configurer son assistant de codage | chat Copilot, `#file:AGENTS.md` | une réponse sur le dépôt, une retouche de la vitrine relue |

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

### 4. Découvrir le dépôt, lancer et personnaliser (20 min)

| Élément | Rôle aujourd’hui |
|---|---|
| `README.md`, `tp/s1-installation/README.md` | À lire |
| `src/app/entrypoints/pages/1_projet.py` | **La vitrine à modifier** |
| `main.py` | Lance Streamlit |
| `tests/` | `uv run pytest` |
| `AGENTS.md` | Règles lues par Copilot et les autres agents de codage |
| `docs/architecture.md` | Diagramme des composants et de leur couche, généré par `uv run architecture` ; il grandit avec votre code |
| `src/app/adapters/prompts/`, `.env.example` | Serviront en S2 |
| `.env`, `data/` | Jamais versionnés |

```bash
uv run streamlit run main.py
```

Ouvrir `http://localhost:8501` : le navigateur ne s’ouvre pas tout seul, et `.streamlit/config.toml` évite la question « Email » de Streamlit (si elle apparaît quand même, appuyer sur Entrée). La page **Projet** est la vitrine.

Ouvrir la vitrine dans VS Code avec **⌘P** (Ctrl+P) puis « 1_projet », et réécrire : titre, problème, utilisateurs, valeur attendue, sources de données envisagées et **une question par type** :

| Type | Ce que la question teste | Exemple (musicothèque) |
|---|---|---|
| Exacte | Un filtre sur des données structurées | Quels morceaux « focus » durent moins de cinq minutes ? |
| Sens | Une réponse présente dans un texte | Quel album d’Amina Sol convient à une écoute nocturne ? |
| Lien | Une relation entre deux entités | Avec quels artistes Amina Sol a-t-elle collaboré ? |
| Hybride | Plusieurs sources combinées | Quels morceaux calmes relient Amina Sol et Kaito Vale ? |

Enregistrer : la page se met à jour. Puis :

```bash
git add -A
git commit -m "Personnalise la vitrine"
git push
```

Les autres membres font `git pull` et vérifient la page.

**Aperçu de S2.** Ouvrir la page **Chat** et poser une de vos questions : la réponse est simulée et rappelle l’instruction générale reçue. En S2 : un vrai modèle, une instruction écrite par le groupe, puis vos documents comme preuves.

### 5. Prendre les réflexes VS Code (5 min)

| Raccourci VS Code | macOS | Windows / Linux |
|---|---|---|
| Ouvrir un fichier | ⌘P | Ctrl+P |
| Aperçu Markdown | ⇧⌘V | Ctrl+Shift+V |
| Aperçu à côté | ⌘K puis V | Ctrl+K puis V |
| Terminal intégré | ⌃` | Ctrl+` |
| Chat Copilot | ⌃⌘I | Ctrl+Alt+I |
| Palette de commandes | ⇧⌘P | Ctrl+Shift+P |

Essayer l’aperçu Markdown sur ce README : titres et tableaux s’affichent mis en forme.

### 6. Configurer son assistant de codage (10 min)

GitHub Copilot est configuré pour tout le monde. Vous êtes **libres** d’utiliser un autre assistant (Claude Code, Codex, Cursor, Gemini CLI…) : tous lisent `AGENTS.md`, et les mêmes règles s’appliquent.

1. Installer l’extension **GitHub Copilot**, puis se connecter avec GitHub. Copilot Free suffit pour démarrer ; les étudiants vérifiés obtiennent Copilot Student via GitHub Education.
2. Ouvrir le chat (**⌃⌘I** / Ctrl+Alt+I) et choisir le mode en bas : **Ask** pour poser des questions (aucune modification), **Agent** pour faire modifier des fichiers et lancer des commandes.
3. Donner du contexte avec `#` : `#file:README.md`, `#codebase`, ou glisser un fichier dans le chat. Rappeler les règles avec `#file:AGENTS.md`.

Essais : en Ask, `#file:README.md Résume ce dépôt en 5 points.` ; en Agent, `#file:AGENTS.md #file:1_projet.py Rends nos 4 questions plus précises. Ne modifie rien d’autre.` Relire chaque modification, puis `uv run pytest` avant de commiter. Jamais de clé, de `.env` ni de donnée d’entreprise dans le chat.

Aujourd’hui, l’assistant ne touche qu’à l’**interface** : la vitrine. Son usage s’élargit séance après séance :

| Séance | Usage de l’assistant | Exemple |
|---|---|---|
| S1 | Installation et interface | Retoucher la vitrine `1_projet.py`, relire le diff |
| S2 | Questions en mode Ask | « Explique ce port » : aucune modification |
| S3 | Un seul fichier | Écrire `search_corpus` à partir de votre test |
| S4 | Skill et configuration | Compléter `AGENTS.md` ; skill « suivre l’architecture » |
| S5–S7 | Utilisation encadrée | Issue, test rouge, branche, pull request relue |

## Dépannage

| Symptôme | Remède |
|---|---|
| `uv` introuvable | Rouvrir le terminal ; sinon relancer l’installeur |
| Port 8501 occupé | `uv run streamlit run main.py --server.port 8502` |
| Clone du dépôt modèle | `git remote set-url origin https://github.com/<votre-compte>/tnsi-2027-starter.git` |
| Proxy d’entreprise | Poste personnel ou réseau de l’université |
| Push refusé | Être invité sur le fork, puis `git pull --rebase` |
| Streamlit demande un e-mail | Entrée (champ vide) ; vérifier que `.streamlit/config.toml` est présent |

## Preuves de réussite

- chaque poste : tests verts et application lancée ;
- la vitrine du groupe visible sur le fork en ligne ;
- quatre questions, une par type ;
- l’assistant répond à une question sur le dépôt et a retouché la vitrine, relue ;
- aucune clé, aucun `.env` ni donnée d’entreprise dans Git.

## À prévoir pour S2

Voir l’avant-dernière slide : une clé Cohere ou Gemini dans `.env`, 5 à 10 documents dans `data/sources/`, les quatre questions finalisées, `uv sync --extra rag --group dev`.
