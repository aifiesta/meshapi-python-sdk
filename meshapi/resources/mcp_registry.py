"""MCP registry resource: ``GET /v1/mcp-registry/approved``.

Lists the MCP servers and connectors that the calling API key may name in a
request, with the tools allowed on each. Server URLs are never returned.
"""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ApprovedMcpServer",
    "ApprovedMcpServersResponse",
    "McpRegistryResource",
    "AsyncMcpRegistryResource",
]

_APPROVED_PATH = "/v1/mcp-registry/approved"


# ---------------------------------------------------------------------------
# MCP registry types
# ---------------------------------------------------------------------------


class ApprovedMcpServer(BaseModel):
    """An MCP server or connector the key may use.

    Attributes:
        label: The label to send as the MCP server name in a request.
        tools: Tool names allowed on this server. ``None`` means every tool
            the server exposes is allowed.
    """

    model_config = ConfigDict(extra="allow")

    label: str
    tools: Optional[List[str]] = None


class ApprovedMcpServersResponse(BaseModel):
    """Response of ``GET /v1/mcp-registry/approved``."""

    model_config = ConfigDict(extra="allow")

    object: Optional[str] = None
    data: List[ApprovedMcpServer] = Field(default_factory=list)


def _parse_approved(raw: Any) -> ApprovedMcpServersResponse:
    if isinstance(raw, list):
        raw = {"data": raw}
    return ApprovedMcpServersResponse.model_validate(raw)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, client: Any) -> None:
        self._client = client

    def list_approved(self) -> ApprovedMcpServersResponse:
        """List the MCP servers and tools this API key may use.

        Naming any other MCP server in a request returns a ``403`` with the
        error code ``mcp_server_not_approved``.

        Example:
            >>> approved = client.mcp_registry.list_approved()
            >>> [s.label for s in approved.data]
        """
        return _parse_approved(self._client.get(_APPROVED_PATH))


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, client: Any) -> None:
        self._client = client

    async def list_approved(self) -> ApprovedMcpServersResponse:
        """List the MCP servers and tools this API key may use.

        Example:
            >>> approved = await client.mcp_registry.list_approved()
        """
        return _parse_approved(await self._client.get(_APPROVED_PATH))
