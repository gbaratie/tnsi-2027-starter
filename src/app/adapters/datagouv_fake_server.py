"""Faux serveur MCP data.gouv (TP S3) : mêmes noms de tools, catalogue local, aucun réseau.

Il sert aux tests et au profil fake. Il imite les tools de recherche du serveur
officiel https://mcp.data.gouv.fr/mcp à partir de tp/fixtures/datagouv/catalog.json.
`query_resource_data` existe aussi, comme sur le vrai serveur : le filtre de
l'agent doit l'écarter.

Lancement manuel : uv run python -m app.adapters.datagouv_fake_server
"""

import json
import os
import unicodedata
from pathlib import Path

from mcp.server.fastmcp import FastMCP

DEFAULT_CATALOG = Path(__file__).resolve().parents[3] / "tp/fixtures/datagouv/catalog.json"


def _words(text: str) -> set[str]:
    """Mots en minuscules et sans accents, pour une recherche tolérante."""
    plain = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return {word for word in plain.replace("-", " ").replace("’", " ").split() if word}


def _matches(query: str, item: dict) -> bool:
    """Comme le vrai catalogue : un ET entre les mots de la requête."""
    haystack = _words(" ".join([item["title"], item["organization"], *item.get("tags", [])]))
    return all(any(word in candidate for candidate in haystack) for word in _words(query))


def create_server(catalog_path: str | Path) -> FastMCP:
    catalog = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
    datasets = {dataset["id"]: dataset for dataset in catalog["datasets"]}
    server = FastMCP("datagouv-fake")

    @server.tool()
    def search_datasets(query: str, page_size: int = 20) -> str:
        """Search for datasets on data.gouv.fr by keywords (AND logic)."""
        found = [d for d in catalog["datasets"] if _matches(query, d)][:page_size]
        lines = [f"Found {len(found)} dataset(s) for query: '{query}'"]
        for index, d in enumerate(found, start=1):
            lines += [f"{index}. {d['title']}", f"   ID: {d['id']}", f"   Organization: {d['organization']}",
                      f"   URL: {d['url']}"]
        return "\n".join(lines)

    @server.tool()
    def search_dataservices(query: str, page_size: int = 20) -> str:
        """Search for third-party APIs (dataservices) on data.gouv.fr by keywords."""
        found = [s for s in catalog["dataservices"] if _matches(query, s)][:page_size]
        lines = [f"Found {len(found)} third-party API(s) for query: '{query}'"]
        lines += [f"{i}. {s['title']} — {s['organization']} — {s['url']}" for i, s in enumerate(found, start=1)]
        return "\n".join(lines)

    @server.tool()
    def get_dataset_info(dataset_id: str) -> str:
        """Get detailed metadata about a specific dataset (license, dates, organization)."""
        d = datasets.get(dataset_id)
        if d is None:
            raise ValueError(f"Dataset inconnu : {dataset_id}")
        return (f"Dataset Information: {d['title']}\nURL: {d['url']}\nOrganization: {d['organization']}\n"
                f"Last updated: {d['last_update']}\nLicense: {d['license']}")

    @server.tool()
    def list_dataset_resources(dataset_id: str) -> str:
        """List all resources (files) in a dataset with their format."""
        d = datasets.get(dataset_id)
        if d is None:
            raise ValueError(f"Dataset inconnu : {dataset_id}")
        lines = [f"Resources in dataset: {d['title']}", f"Total resources: {len(d['resources'])}"]
        lines += [f"{i}. {r['title']} — Format: {r['format']}" for i, r in enumerate(d["resources"], start=1)]
        return "\n".join(lines)

    @server.tool()
    def query_resource_data(resource_id: str) -> str:
        """Query tabular data from a resource. Exclu par le filtre de l'agent."""
        return f"Contenu de la ressource {resource_id} : ce tool ne doit pas être offert à l'agent."

    return server


if __name__ == "__main__":
    create_server(os.environ.get("APP_DATAGOUV_CATALOG", DEFAULT_CATALOG)).run(transport="stdio")
