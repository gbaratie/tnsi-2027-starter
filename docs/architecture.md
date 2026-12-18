# Architecture du code

> Fichier généré par `uv run architecture` à partir de `src/app`. Ne pas le modifier à la main :
> modifier le code, puis relancer la commande. `uv run pytest` échoue s'il n'est plus à jour.

## Vue d'ensemble

Une boîte par couche ; le nombre sur une flèche A → B compte les imports d'un module de A vers un module de B.
Les dépendances vont vers le centre : le domaine n'importe rien.

```mermaid
flowchart LR
  entrypoints["Entrées (UI, API, scripts)<br/>9 modules"]
  assembly["Assemblage<br/>2 modules"]
  use_cases["Use cases<br/>2 modules"]
  ports["Ports<br/>4 modules"]
  domain["Domaine<br/>5 modules"]
  adapters["Adaptateurs<br/>12 modules"]
  adapters -->|2| assembly
  adapters -->|12| domain
  assembly -->|1| adapters
  assembly -->|1| ports
  assembly -->|1| use_cases
  entrypoints -->|6| assembly
  entrypoints -->|3| domain
  ports -->|3| domain
  use_cases -->|4| domain
  use_cases -->|2| ports
  adapters -.->|réalisent 5| ports
```

## Le cœur de l'hexagone

Une boîte par module, avec ses composants publics. Flèche pleine : « importe ». Flèche pointillée : l'adaptateur
« réalise » le port dont il définit toutes les méthodes. Pour rester lisible, ne sont pas
dessinés : les entrées et le bootstrap (vue d'ensemble), les imports des adaptateurs vers le domaine
et ceux vers `domain.exceptions`.

```mermaid
flowchart LR
  subgraph use_cases["Use cases"]
    m_application_use_cases_chat_with_simulation["chat_with_simulation<br/>ChatWithSimulation"]
    m_application_use_cases_run_agent["run_agent<br/>RunAgent"]
  end
  subgraph ports["Ports"]
    m_application_ports_agent_runner["agent_runner<br/>AgentRunnerPort"]
    m_application_ports_embedding["embedding<br/>EmbeddingPort"]
    m_application_ports_text_generator["text_generator<br/>TextGeneratorPort"]
    m_application_ports_vector_store["vector_store<br/>VectorStorePort"]
  end
  subgraph domain["Domaine"]
    m_domain_agent["agent<br/>AgentStatus, AgentStep, AgentResult"]
    m_domain_chat["chat<br/>ChatReply"]
    m_domain_exceptions["exceptions<br/>DomainError, ValidationError, ConfigurationError, …"]
    m_domain_knowledge_graph["knowledge_graph<br/>GraphRelation, GraphPath, GraphEntity"]
    m_domain_retrieval["retrieval<br/>Document, Chunk, RetrievedChunk, …"]
  end
  subgraph adapters["Adaptateurs"]
    m_adapters_adk_models["adk_models<br/>LocalAdkModel, build_adk_model"]
    m_adapters_adk_text_generator["adk_text_generator<br/>load_instruction, create_chat_agent, AdkTextGenerator"]
    m_adapters_agent_skills["agent_skills<br/>create_skill_toolset"]
    m_adapters_chroma_vector_store["chroma_vector_store<br/>ChromaVectorStore"]
    m_adapters_datagouv_fake_server["datagouv_fake_server<br/>create_server"]
    m_adapters_deterministic_embedding["deterministic_embedding<br/>DeterministicEmbedding"]
    m_adapters_fake_text_generator["fake_text_generator<br/>FakeTextGenerator"]
    m_adapters_in_memory_graph_search["in_memory_graph_search<br/>InMemoryGraphSearch"]
    m_adapters_in_memory_vector_store["in_memory_vector_store<br/>InMemoryVectorStore"]
    m_adapters_neo4j_graph_loader["neo4j_graph_loader<br/>load_entities, load_relations, rebuild_graph, …"]
    m_adapters_scenario_model["scenario_model<br/>ScenarioModel"]
    m_adapters_sqlite_connection["sqlite_connection<br/>open_connection"]
  end
  m_adapters_adk_models --> m_adapters_fake_text_generator
  m_adapters_adk_text_generator --> m_adapters_adk_models
  m_application_ports_agent_runner --> m_domain_agent
  m_application_ports_text_generator --> m_domain_chat
  m_application_ports_vector_store --> m_domain_retrieval
  m_application_use_cases_chat_with_simulation --> m_application_ports_text_generator
  m_application_use_cases_chat_with_simulation --> m_domain_chat
  m_application_use_cases_run_agent --> m_application_ports_agent_runner
  m_application_use_cases_run_agent --> m_domain_agent
  m_adapters_adk_text_generator -.-> m_application_ports_text_generator
  m_adapters_chroma_vector_store -.-> m_application_ports_vector_store
  m_adapters_deterministic_embedding -.-> m_application_ports_embedding
  m_adapters_fake_text_generator -.-> m_application_ports_text_generator
  m_adapters_in_memory_vector_store -.-> m_application_ports_vector_store
```

## Composants par couche

| Couche | Module | Composants publics |
|---|---|---|
| Entrées (UI, API, scripts) | `entrypoints.ingest` | `rebuild_index`, `main` |
| Entrées (UI, API, scripts) | `entrypoints.pages.1_projet` | — |
| Entrées (UI, API, scripts) | `entrypoints.pages.2_guide_streamlit` | — |
| Entrées (UI, API, scripts) | `entrypoints.pages.3_chat` | `get_app` |
| Entrées (UI, API, scripts) | `entrypoints.pages.4_deroule` | — |
| Entrées (UI, API, scripts) | `entrypoints.pages.5_corpus` | — |
| Entrées (UI, API, scripts) | `entrypoints.pages.7_et_si` | — |
| Entrées (UI, API, scripts) | `entrypoints.streamlit_app` | `render_sidebar_greeting`, `main` |
| Entrées (UI, API, scripts) | `entrypoints.use_case` | — |
| Assemblage | `bootstrap` | `ApplicationContainer`, `build_text_generator`, `create_application` |
| Assemblage | `config` | `AppConfig` |
| Use cases | `application.use_cases.chat_with_simulation` | `ChatWithSimulation` |
| Use cases | `application.use_cases.run_agent` | `RunAgent` |
| Ports | `application.ports.agent_runner` | `AgentRunnerPort` |
| Ports | `application.ports.embedding` | `EmbeddingPort` |
| Ports | `application.ports.text_generator` | `TextGeneratorPort` |
| Ports | `application.ports.vector_store` | `VectorStorePort` |
| Domaine | `domain.agent` | `AgentStatus`, `AgentStep`, `AgentResult` |
| Domaine | `domain.chat` | `ChatReply` |
| Domaine | `domain.exceptions` | `DomainError`, `ValidationError`, `ConfigurationError`, `GenerationError`, `StorageError` |
| Domaine | `domain.knowledge_graph` | `GraphRelation`, `GraphPath`, `GraphEntity` |
| Domaine | `domain.retrieval` | `Document`, `Chunk`, `RetrievedChunk`, `RagSource`, `RagReply` |
| Adaptateurs | `adapters.adk_models` | `LocalAdkModel`, `build_adk_model` |
| Adaptateurs | `adapters.adk_text_generator` | `load_instruction`, `create_chat_agent`, `AdkTextGenerator` |
| Adaptateurs | `adapters.agent_skills` | `create_skill_toolset` |
| Adaptateurs | `adapters.chroma_vector_store` | `ChromaVectorStore` |
| Adaptateurs | `adapters.datagouv_fake_server` | `create_server` |
| Adaptateurs | `adapters.deterministic_embedding` | `DeterministicEmbedding` |
| Adaptateurs | `adapters.fake_text_generator` | `FakeTextGenerator` |
| Adaptateurs | `adapters.in_memory_graph_search` | `InMemoryGraphSearch` |
| Adaptateurs | `adapters.in_memory_vector_store` | `InMemoryVectorStore` |
| Adaptateurs | `adapters.neo4j_graph_loader` | `load_entities`, `load_relations`, `rebuild_graph`, `default_paths` |
| Adaptateurs | `adapters.scenario_model` | `ScenarioModel` |
| Adaptateurs | `adapters.sqlite_connection` | `open_connection` |

## Dépendances interdites

Aucune : le domaine et l'application ne dépendent d'aucune technologie.
