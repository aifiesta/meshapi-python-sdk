"""Unit tests for the MCP registry resource (no network)."""

import asyncio
from typing import Any, List

from meshapi.resources.mcp_registry import (
    ApprovedMcpServers,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)

PAYLOAD = {
    "object": "list",
    "data": [
        {"label": "github", "tools": ["search_issues", "get_issue"]},
        {"label": "docs-search", "tools": None},
    ],
}


class _StubHttp:
    def __init__(self, payload: Any) -> None:
        self.payload = payload
        self.calls: List[str] = []

    def get(self, path: str) -> Any:
        self.calls.append(path)
        return self.payload


class _AsyncStubHttp(_StubHttp):
    async def get(self, path: str) -> Any:  # type: ignore[override]
        self.calls.append(path)
        return self.payload


def test_list_approved_calls_endpoint_and_parses() -> None:
    http = _StubHttp(PAYLOAD)
    result = McpRegistryResource(http).list_approved()

    assert http.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(result, ApprovedMcpServers)
    assert result.labels == ["github", "docs-search"]
    assert result.data[0].tools == ["search_issues", "get_issue"]
    assert result.data[1].tools is None


def test_list_approved_accepts_bare_list() -> None:
    http = _StubHttp(PAYLOAD["data"])
    result = McpRegistryResource(http).list_approved()

    assert result.labels == ["github", "docs-search"]


def test_list_approved_empty() -> None:
    result = McpRegistryResource(_StubHttp({"object": "list", "data": []})).list_approved()

    assert result.data == []
    assert result.labels == []


def test_async_list_approved() -> None:
    http = _AsyncStubHttp(PAYLOAD)
    result = asyncio.run(AsyncMcpRegistryResource(http).list_approved())

    assert http.calls == ["/v1/mcp-registry/approved"]
    assert result.labels == ["github", "docs-search"]
