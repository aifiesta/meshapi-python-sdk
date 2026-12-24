import asyncio

from meshapi.resources.mcp_registry import (
    ApprovedMcpServersResponse,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)

PAYLOAD = {
    "object": "list",
    "data": [
        {"label": "github", "tools": ["search_issues"]},
        {"label": "docs"},
    ],
}


class FakeSync:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def get(self, path, **kwargs):
        self.calls.append(path)
        return self.payload


class FakeAsync(FakeSync):
    async def get(self, path, **kwargs):
        self.calls.append(path)
        return self.payload


def test_list_approved_calls_endpoint_and_parses():
    http = FakeSync(PAYLOAD)
    result = McpRegistryResource(http).list_approved()
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(result, ApprovedMcpServersResponse)
    assert [s.label for s in result.data] == ["github", "docs"]
    assert result.data[0].tools == ["search_issues"]
    assert result.data[1].tools is None


def test_list_approved_accepts_bare_list():
    result = McpRegistryResource(FakeSync(PAYLOAD["data"])).list_approved()
    assert len(result.data) == 2


def test_unknown_fields_are_kept():
    result = McpRegistryResource(
        FakeSync({"data": [{"label": "x", "kind": "connector"}]})
    ).list_approved()
    assert result.data[0].model_extra == {"kind": "connector"}


def test_async_list_approved():
    http = FakeAsync(PAYLOAD)
    result = asyncio.run(AsyncMcpRegistryResource(http).list_approved())
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert result.data[0].label == "github"
