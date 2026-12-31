"""Unit tests for the MCP registry resource (no network)."""

from __future__ import annotations

import asyncio
from typing import Any, List

import pytest

from meshapi.resources.mcp_registry import (
    ApprovedMcpRegistry,
    ApprovedMcpServer,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)


class _FakeSyncHttp:
    def __init__(self, payload: Any) -> None:
        self.payload = payload
        self.calls: List[str] = []

    def get(self, path: str, **_: Any) -> Any:
        self.calls.append(path)
        return self.payload


class _FakeAsyncHttp:
    def __init__(self, payload: Any) -> None:
        self.payload = payload
        self.calls: List[str] = []

    async def get(self, path: str, **_: Any) -> Any:
        self.calls.append(path)
        return self.payload


_PAYLOAD = {
    "data": [
        {"label": "github", "tools": ["search_issues", "get_issue"]},
        {"label": "docs-search", "tools": None},
    ]
}


def test_list_approved_calls_endpoint_and_parses() -> None:
    http = _FakeSyncHttp(_PAYLOAD)
    result = McpRegistryResource(http).list_approved()

    assert http.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(result, ApprovedMcpRegistry)
    assert result.labels == ["github", "docs-search"]
    assert result.data[0].tools == ["search_issues", "get_issue"]
    assert result.data[1].tools is None


def test_list_approved_async() -> None:
    http = _FakeAsyncHttp(_PAYLOAD)
    result = asyncio.run(AsyncMcpRegistryResource(http).list_approved())

    assert http.calls == ["/v1/mcp-registry/approved"]
    assert result.labels == ["github", "docs-search"]


def test_accepts_bare_list_payload() -> None:
    result = ApprovedMcpRegistry.from_payload([{"label": "github"}])
    assert result.labels == ["github"]
    assert result.data[0].tools is None


@pytest.mark.parametrize("key", ["servers", "approved"])
def test_accepts_named_list_payload(key: str) -> None:
    result = ApprovedMcpRegistry.from_payload({key: [{"label": "github"}]})
    assert result.labels == ["github"]


def test_empty_registry() -> None:
    result = ApprovedMcpRegistry.from_payload({"data": []})
    assert result.data == []
    assert result.labels == []


def test_unknown_fields_are_kept() -> None:
    server = ApprovedMcpServer.model_validate({"label": "github", "kind": "connector"})
    assert server.label == "github"
    assert server.model_extra == {"kind": "connector"}


def test_rejects_unexpected_payload_type() -> None:
    with pytest.raises(TypeError):
        ApprovedMcpRegistry.from_payload("nope")
