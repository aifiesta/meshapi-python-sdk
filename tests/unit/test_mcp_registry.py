"""Unit tests for the MCP registry resource (no network)."""

from __future__ import annotations

import asyncio
from typing import Any, List

from meshapi.resources.mcp_registry import (
    ApprovedMcpServer,
    ApprovedMcpServerList,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)

PAYLOAD = {
    "object": "list",
    "data": [
        {"label": "github", "type": "connector", "tools": ["search_issues"]},
        {"label": "docs", "tools": None},
    ],
}


class FakeSyncHttp:
    def __init__(self, payload: Any) -> None:
        self.payload = payload
        self.calls: List[str] = []

    def get(self, path: str) -> Any:
        self.calls.append(path)
        return self.payload


class FakeAsyncHttp:
    def __init__(self, payload: Any) -> None:
        self.payload = payload
        self.calls: List[str] = []

    async def get(self, path: str) -> Any:
        self.calls.append(path)
        return self.payload


def test_list_approved_calls_endpoint_and_parses() -> None:
    http = FakeSyncHttp(PAYLOAD)
    result = McpRegistryResource(http).list_approved()

    assert http.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(result, ApprovedMcpServerList)
    assert [s.label for s in result.data] == ["github", "docs"]
    assert result.data[0].tools == ["search_issues"]
    assert result.data[0].type == "connector"
    assert result.data[1].tools is None


def test_list_approved_accepts_bare_list() -> None:
    http = FakeSyncHttp([{"label": "github"}])
    result = McpRegistryResource(http).list_approved()
    assert len(result.data) == 1
    assert result.data[0].label == "github"


def test_list_approved_empty() -> None:
    result = McpRegistryResource(FakeSyncHttp({"object": "list", "data": []})).list_approved()
    assert result.data == []


def test_unknown_fields_are_kept() -> None:
    server = ApprovedMcpServer.model_validate({"label": "x", "description": "d"})
    assert server.label == "x"
    assert server.model_extra == {"description": "d"}


def test_no_url_is_required() -> None:
    server = ApprovedMcpServer.model_validate({"label": "x"})
    assert not hasattr(server, "url") or getattr(server, "url", None) is None


def test_async_list_approved() -> None:
    http = FakeAsyncHttp(PAYLOAD)
    result = asyncio.run(AsyncMcpRegistryResource(http).list_approved())
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert [s.label for s in result.data] == ["github", "docs"]
