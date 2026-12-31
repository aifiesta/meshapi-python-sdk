import asyncio

from meshapi.resources.mcp_registry import (
    ApprovedMcpServerList,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)

PAYLOAD = {
    "object": "list",
    "data": [
        {"label": "github", "type": "connector", "tools": ["search_issues"]},
        {"label": "docs", "type": "server", "tools": None},
    ],
}


class FakeSyncClient:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def get(self, path, **kwargs):
        self.calls.append(path)
        return self.payload


class FakeAsyncClient:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    async def get(self, path, **kwargs):
        self.calls.append(path)
        return self.payload


def test_approved_calls_endpoint_and_parses():
    client = FakeSyncClient(PAYLOAD)
    result = McpRegistryResource(client).approved()
    assert client.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(result, ApprovedMcpServerList)
    assert result.labels == ["github", "docs"]
    assert result.data[0].tools == ["search_issues"]
    assert result.data[1].tools is None


def test_approved_has_no_url_field_required():
    result = McpRegistryResource(FakeSyncClient({"data": [{"label": "x"}]})).approved()
    assert result.data[0].label == "x"
    assert result.data[0].type is None


def test_approved_accepts_bare_list_and_empty():
    result = McpRegistryResource(FakeSyncClient([{"label": "a"}])).approved()
    assert result.labels == ["a"]
    empty = McpRegistryResource(FakeSyncClient({})).approved()
    assert empty.data == []


def test_approved_keeps_unknown_fields():
    payload = {"data": [{"label": "a", "description": "d"}]}
    result = McpRegistryResource(FakeSyncClient(payload)).approved()
    assert result.data[0].model_extra == {"description": "d"}


def test_async_approved():
    client = FakeAsyncClient(PAYLOAD)
    result = asyncio.run(AsyncMcpRegistryResource(client).approved())
    assert client.calls == ["/v1/mcp-registry/approved"]
    assert result.labels == ["github", "docs"]
