"""Modèle ADK simulé : rejoue des décisions écrites d'avance (tests, profil fake).

Les tools sont réellement exécutés ; seules les décisions du modèle sont simulées.
"""

from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types
from pydantic import PrivateAttr

# Le parcours de référence : charger la méthode, chercher, lire les métadonnées, répondre.
DATA_SCENARIO = [
    [{"name": "load_skill", "args": {"skill_name": "trouver-des-donnees-publiques"}}],
    [{"name": "search_datasets", "args": {"query": "musique streaming", "page_size": 5}}],
    [{"name": "get_dataset_info", "args": {"dataset_id": "5fc7b23a3cff318e666994e0"}},
     {"name": "list_dataset_resources", "args": {"dataset_id": "5fc7b23a3cff318e666994e0"}}],
    [{"text": "Simulation — **Verdict : Partiellement.** « Pratiques d’écoute de musique en ligne - 2020 » "
              "(Arcom), mise à jour 2021-06-15, licence fr-lo, format ods. Limites : enquête de 2019, "
              "échantillon de 2 200 internautes, pas de chiffre d'affaires du marché."}],
]


class ScenarioModel(BaseLlm):
    """Chaque tour rejoue une liste de parts : appels de tools (en parallèle) ou texte."""

    model: str = "simulation-s3"
    turns: list[list[dict]]
    _index: int = PrivateAttr(default=0)

    async def generate_content_async(self, llm_request, stream=False):
        turn = self.turns[min(self._index, len(self.turns) - 1)]
        self._index += 1
        parts = [types.Part(function_call=types.FunctionCall(**p)) if "name" in p else types.Part(**p) for p in turn]
        yield LlmResponse(content=types.Content(role="model", parts=parts))
