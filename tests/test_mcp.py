import asyncio
import json

import pytest

pytest.importorskip("mcp")
from mcp.client import Client

from helloworld.mcp_server import build_server


def call(name, **arguments):
    async def go():
        async with Client(build_server()) as client:
            return await client.call_tool(name, arguments)

    return asyncio.run(go()).content[0].text


def test_exactly_six_tools():
    async def go():
        async with Client(build_server()) as client:
            return (await client.list_tools()).tools

    tools = asyncio.run(go())
    assert {t.name for t in tools} == {
        "learn_language", "search_knowledge", "get_knowledge",
        "analyze_error", "run_code", "run_tests",
    }  # fmt: skip
    size = sum(len(json.dumps(t.model_dump(mode="json", exclude_none=True))) for t in tools)
    assert size / 4 < 1500, "tool definitions must stay small for small context windows"


def test_learn_and_search():
    assert "step 1 of 6" in call("learn_language", language="rust")
    assert "python/zstd" in call("search_knowledge", query="zstandard compress")
    assert "Source: https://" in call("get_knowledge", card_id="python/zstd")


def test_mistakes_come_back_as_readable_text():
    assert "Available:" in call("learn_language", language="klingon")
    assert "search_knowledge" in call("get_knowledge", card_id="nope")
    assert "missing_key" in call("analyze_error", error_text="KeyError: 'a'", language="python")
