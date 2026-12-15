# S3 — Agent Google ADK, tools et MCP

Support guidé : [`slides.html`](slides.html). Le runtime utilisé en S2 devient explicite. Une capacité locale et une recherche MCP constituent nos deux tools de référence ; chaque groupe les adapte à son domaine.

Le contrat applicatif de l’agent est **fourni** : types de résultat, port et use case. Le travail porte sur l’agent lui-même : tools, garde-fous, budgets et frontière MCP.

## Concepts à expliquer

| Concept | Responsabilité |
|---|---|
| `Agent` | Instructions, modèle et outils autorisés |
| `Runner` | Exécution et circulation des événements |
| `Session` / state | Contexte d’une session ; distinct du domaine et des données métier |
| `Event` | Message, proposition d’appel, résultat de tool ou réponse finale ; aucun accès au raisonnement caché |
| `FunctionTool` | Adaptation d’une fonction Python typée en outil |
| `McpToolset` | Découverte et appel d’outils via MCP, avec filtre explicite |
| Callbacks / `RunConfig` | Validation et budgets d’exécution ; la consigne seule ne les garantit pas |

## Repartir de S2

```bash
uv sync --extra rag --extra agent --group dev
uv run pytest
uv run python tp/s3-agents-mcp/adk_demo/run.py
uv run adk web tp/s3-agents-mcp/adk_demo --host 127.0.0.1 --port 8001
```

L’exemple fourni permet d’observer un tool Python et un vrai serveur MCP stdio local. En profil `fake`, les décisions sont préprogrammées et signalées : ce n’est pas une démonstration de la qualité d’un LLM. Cohere et Gemini utilisent les variables déjà préparées en S2 ; vérifier avant la séance que le modèle choisi accepte le tool calling.

## Ce qui est fourni

| Fichier | Rôle |
|---|---|
| `domain/agent.py` | `AgentStatus` (`completed`, `limited`, `failed`), `AgentStep`, `AgentResult` |
| `application/ports/agent_runner.py` | `AgentRunnerPort.execute(question) -> AgentResult` |
| `application/use_cases/run_agent.py` | `RunAgent` : valide la question puis délègue au runner |
| `tp/s3-agents-mcp/adk_demo/` | Agent ADK, tool Python et serveur MCP stdio à lire et adapter |

`tests/test_agent_contract.py` montre le contrat avec un faux runner.

## Travail demandé

1. Lire l’exemple `adk_demo/`, identifier Agent, modèle, tools et serveur MCP. Observer un échange complet dans ADK Web.
2. Écrire deux tools de son domaine : nom, description, entrées typées et validées, sortie structurée et erreurs. Le premier peut répondre à la **question exacte** de la vitrine à partir d’un petit jeu de données structuré. Le secours musical utilise `search_library` via MCP et `get_listening_history` en Python.
3. Écrire l’adaptateur ADK qui réalise le port fourni et retourne un `AgentResult`. ADK gère la boucle : ne pas ajouter une seconde boucle maison.
4. Ajouter la validation **avant** chaque effet et un budget de **5 appels de tools**. Un appel modèle peut proposer plusieurs tools : compter chaque appel autorisé. Le budget modèle passe par `RunConfig(max_llm_calls=...)`.
5. Produire `completed`, `limited` ou `failed` et la trace des tools réellement exécutés. Un tool inconnu, des arguments invalides ou un MCP indisponible arrêtent explicitement l’exécution.
6. Filtrer les tools MCP, n’envoyer aucune clé au serveur, valider ses réponses et les traiter comme des données non fiables. Aucun shell, SQL, Cypher ou code librement généré.

L’exemple public est un point de départ pour observer ADK. ADK Web gère ses propres sessions locales ; le chat du starter utilise une session mémoire éphémère par question.

## Preuves de réussite

- réponse avec trace sur un scénario nominal ;
- sixième appel de tool empêché avant son exécution ;
- tool inconnu, argument invalide et MCP indisponible couverts ;
- tests déterministes sans API distante et vérification du vrai protocole MCP local ;
- explication individuelle de la différence entre ADK, fournisseur LLM, tool et MCP ;
- second tool produit par un agent de codage à partir de vos tests, relu et expliqué.

Bonus : délai global de trente secondes testé avec un faux appel lent, sortie MCP mal formée.

```bash
uv run pytest
uv run ruff check .
```

Pour le rattrapage, les données publiques sont dans [`../fixtures/music-library/`](../fixtures/music-library/). Les modules de correction sont remis séparément par l’enseignant.

## Pas à pas

Les chemins et commandes ci-dessous partent de la racine du starter. **Fourni** désigne un fichier existant ; **à créer** désigne votre travail. Les noms métier sont des exemples à adapter à votre sujet. Commencer avec des fakes, puis raccorder les services réels.

Le bouton **Consignes** et la touche **T** affichent la dernière slide : elle reste projetable pendant le travail, sans étape cachée. La slide qui la précède liste **ce qu’il faut préparer pour S4**. **Début/Home** revient à la couverture. Le [PDF](slides.pdf) conserve la même vue de travail.

### 1. Suivre un échange fourni

Lancer les commandes de la section « Repartir de S2 ». Dans `tp/s3-agents-mcp/adk_demo/`, lire `agent.py`, `run.py`, puis `server.py`. Dans ADK Web, retrouver une proposition d’appel, le résultat du tool et la réponse finale. Rejouer d’abord en fake : ses choix préprogrammés permettent d’observer le protocole, pas d’évaluer un modèle.

### 2. Tester une fonction avant FunctionTool

Choisir une action de votre domaine en lecture seule. **À créer/adapter** : une fonction Python avec paramètres typés, description courte, validation des tailles et sortie sérialisable. Tester directement un cas valide, une entrée vide et une borne dépassée. Envelopper ensuite la fonction dans `FunctionTool` et l’ajouter à la liste d’outils autorisés.

Pour la question exacte, partir d’un petit fichier JSON synthétique de 10 à 20 enregistrements versionné avec le code. La démonstration propose un historique local et `search_library` par MCP. Adapter les données et les noms à votre sujet.

### 3. Brancher l’agent sur le port fourni

**À créer** dans `adapters/` : un runner ADK avec une méthode `execute(question) -> AgentResult`. Il construit l’agent comme dans la démo, le lance, puis convertit la réponse finale et les tools exécutés en `AgentResult`. Le bootstrap injecte ce runner dans `RunAgent`. Ne pas ajouter une autre boucle d’agent autour du Runner. Pour la démonstration, créer `src/filrouge/entrypoints/pages/6_agent.py` (menu « Agent ») : statut, réponse et tableau des tools exécutés, comme sur les captures du deck.

### 4. Contrôler avant chaque effet

Dans le callback `before_tool_callback`, vérifier le nom du tool et ses arguments, puis réserver le budget **avant** d’appeler la capacité métier. Une invocation du modèle peut proposer plusieurs tools : compter chacun des appels effectivement autorisés.

**À créer** : un modèle de test qui propose six tools. Le résultat doit être `limited`, avec au plus cinq effets métier. La limite `max_llm_calls` seule ne garantit pas le budget par tool.

### 5. Éprouver la frontière MCP

Le serveur stdio fourni se lance depuis la démo ; lire sa commande avant d’en créer un autre. Conserver un `tool_filter` explicite, transmettre seulement les données nécessaires et valider la forme et la taille des résultats reçus. Ne transmettre aucune clé de fournisseur au serveur.

Tester un serveur absent : l’adaptateur produit `failed` avec une erreur publique, sans relancer silencieusement en fake. Si le nominal ne fonctionne pas, examiner la découverte des tools, le nom autorisé et le schéma reçu avant de changer le prompt.

### 6. Déléguer le second tool à un agent de codage

Premier contact avec l’**Agentic SDLC** : l’agent écrit le code, le groupe garde la spécification, la revue et la décision. Compléter `AGENTS.md` avec votre sujet et votre vocabulaire. Écrire vous-mêmes le contrat du second tool et ses tests (valide, vide, borne dépassée), puis demander à l’agent de codage autorisé de l’implémenter sur une branche.

Relire le diff ligne à ligne, rejouer `uv run pytest` et `uv run ruff check .`, puis fusionner seulement si chaque membre sait l’expliquer. Noter dans le README ce qui a été délégué, ce qui a été corrigé à la relecture et ce que l’agent a mal compris. Aucune clé ni donnée d’entreprise dans le prompt.

**Démonstration** : nominal `completed`, argument refusé, budget `limited` et erreur MCP `failed`. Montrer les échanges exécutés ; une trace n’est pas un accès au raisonnement caché du modèle.
