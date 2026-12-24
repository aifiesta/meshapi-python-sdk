import asyncio

from meshapi.resources.mcp_registry import (
    ApprovedMcpServerList,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)

PAYLOAD = {
    "data": [
        {"label": "github", "type": "connector", "tools": ["search_issues"]},
        {"label": "docs-search", "tools": None},
    ]
}


class FakeSyncHttp:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def get(self, path, **kwargs):
        self.calls.append(path)
        return self.payload


class FakeAsyncHttp:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    async def get(self, path, **kwargs):
        self.calls.append(path)
        return self.payload


def test_list_approved_calls_endpoint_and_parses():
    http = FakeSyncHttp(PAYLOAD)
    result = McpRegistryResource(http).list_approved()
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(result, ApprovedMcpServerList)
    assert result.labels == ["github", "docs-search"]
    assert result.data[0].tools == ["search_issues"]
    assert result.data[0].type == "connector"
    assert result.data[1].tools is None


def test_list_approved_accepts_bare_list():
    http = FakeSyncHttp(PAYLOAD["data"])
    result = McpRegistryResource(http).list_approved()
    assert result.labels == ["github", "docs-search"]


def test_list_approved_keeps_unknown_fields():
    http = FakeSyncHttp({"data": [{"label": "x", "extra_field": 1}], "object": "list"})
    result = McpRegistryResource(http).list_approved()
    assert result.data[0].model_extra == {"extra_field": 1}


def test_list_approved_empty():
    result = McpRegistryResource(FakeSyncHttp({"data": []})).list_approved()
    assert result.data == []


def test_async_list_approved():
    http = FakeAsyncHttp(PAYLOAD)
    result = asyncio.run(AsyncMcpRegistryResource(http).list_approved())
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert result.labels == ["github", "docs-search"]
