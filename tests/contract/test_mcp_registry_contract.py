"""Contract tests: parse MCP registry responses into Pydantic models."""

from meshapi.resources.mcp_registry import ApprovedMcpServer, ApprovedMcpServers

FIXTURE = {
    "object": "list",
    "data": [
        {"label": "github", "tools": ["search_issues"], "kind": "connector"},
        {"label": "internal-wiki"},
    ],
}


def test_approved_servers_parse() -> None:
    parsed = ApprovedMcpServers.model_validate(FIXTURE)

    assert parsed.object == "list"
    assert len(parsed.data) == 2
    assert isinstance(parsed.data[0], ApprovedMcpServer)
    assert parsed.data[0].tools == ["search_issues"]
    assert parsed.data[1].tools is None


def test_unknown_fields_are_kept() -> None:
    parsed = ApprovedMcpServers.model_validate(FIXTURE)

    assert parsed.data[0].model_extra == {"kind": "connector"}


def test_no_url_is_required() -> None:
    server = ApprovedMcpServer.model_validate({"label": "github"})

    assert server.label == "github"
    assert not hasattr(server, "url") or server.model_extra.get("url") is None
