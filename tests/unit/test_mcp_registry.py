import asyncio

from meshapi.resources.mcp_registry import (
    ApprovedMcpServersResponse,
    AsyncMcpRegistryResource,
    McpRegistryResource,
)

PAYLOAD = {
    "object": "list",
    "data": [
        {"label": "github", "tools": ["search_issues", "get_file"]},
        {"label": "docs", "tools": None},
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


def test_approved_calls_endpoint_and_parses():
    http = FakeSync(PAYLOAD)
    resp = McpRegistryResource(http).approved()
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert isinstance(resp, ApprovedMcpServersResponse)
    assert resp.labels == ["github", "docs"]
    assert resp.data[0].tools == ["search_issues", "get_file"]
    assert resp.data[1].tools is None


def test_approved_accepts_bare_list():
    resp = McpRegistryResource(FakeSync(PAYLOAD["data"])).approved()
    assert resp.labels == ["github", "docs"]


def test_approved_keeps_unknown_fields_and_has_no_url():
    resp = McpRegistryResource(
        FakeSync({"data": [{"label": "x", "kind": "connector"}]})
    ).approved()
    assert resp.data[0].model_extra == {"kind": "connector"}
    assert not hasattr(resp.data[0], "url")


def test_async_approved():
    http = FakeAsync(PAYLOAD)
    resp = asyncio.run(AsyncMcpRegistryResource(http).approved())
    assert http.calls == ["/v1/mcp-registry/approved"]
    assert resp.labels == ["github", "docs"]


def test_empty_list():
    resp = McpRegistryResource(FakeSync({"object": "list", "data": []})).approved()
    assert resp.data == []
    assert resp.labels == []
