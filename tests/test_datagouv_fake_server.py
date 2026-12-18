"""Le faux serveur MCP fourni imite les tools de recherche de data.gouv, sans réseau."""

import asyncio
import sys
from pathlib import Path

import pytest

pytest.importorskip("mcp")
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


async def call(tool: str, arguments: dict) -> tuple[list[str], str]:
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "app.adapters.datagouv_fake_server"],
        env={"PYTHONPATH": str(ROOT / "src"), "APP_DATAGOUV_CATALOG": str(ROOT / "tp/fixtures/datagouv/catalog.json")},
    )
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        names = [tool.name for tool in (await session.list_tools()).tools]
        result = await session.call_tool(tool, arguments)
        return names, "".join(block.text for block in result.content if hasattr(block, "text"))


def test_fake_server_exposes_the_same_tool_names_as_data_gouv() -> None:
    names, text = asyncio.run(call("search_datasets", {"query": "musique streaming"}))

    assert {"search_datasets", "get_dataset_info", "list_dataset_resources", "search_dataservices"} <= set(names)
    assert "query_resource_data" in names  # présent, comme sur le vrai serveur : à filtrer côté agent
    assert "Pratiques d’écoute de musique en ligne - 2020" in text


def test_search_uses_and_logic_like_the_real_catalog() -> None:
    _, text = asyncio.run(call("search_datasets", {"query": "musique inexistantmot"}))

    assert text.startswith("Found 0 dataset(s)")
