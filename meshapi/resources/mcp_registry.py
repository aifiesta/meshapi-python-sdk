"""Resource for ``/v1/mcp-registry`` endpoints.

The MCP registry lists the MCP servers and connectors an organisation has
approved. A request that names an MCP server or connector outside that list
is refused with ``403 mcp_server_not_approved``.

This module exposes ``GET /v1/mcp-registry/approved``. It returns the labels
and tools the calling key may use. Server URLs are never returned.
"""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ApprovedMcpServer",
    "ApprovedMcpServers",
    "McpRegistryResource",
    "AsyncMcpRegistryResource",
]

_APPROVED_PATH = "/v1/mcp-registry/approved"


# ---------------------------------------------------------------------------
# MCP registry types
# ---------------------------------------------------------------------------


class ApprovedMcpServer(BaseModel):
    """An MCP server or connector the calling key may name.

    Attributes:
        label: The label to use as ``server_label`` in an MCP tool.
        tools: The tool names the key may call on this server. ``None`` means
            every tool the server offers is allowed.
    """

    model_config = ConfigDict(extra="allow")

    label: str
    tools: Optional[List[str]] = None


class ApprovedMcpServers(BaseModel):
    """Response of ``GET /v1/mcp-registry/approved``.

    Attributes:
        object: Always ``"list"``.
        data: The approved MCP servers and connectors.
    """

    model_config = ConfigDict(extra="allow")

    object: str = "list"
    data: List[ApprovedMcpServer] = Field(default_factory=list)

    @property
    def labels(self) -> List[str]:
        """The labels of every approved server, in response order."""
        return [server.label for server in self.data]


def _parse_approved(payload: Any) -> ApprovedMcpServers:
    if isinstance(payload, list):
        return ApprovedMcpServers(data=payload)
    return ApprovedMcpServers.model_validate(payload)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list_approved(self) -> ApprovedMcpServers:
        """List the MCP servers and connectors the calling key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            ApprovedMcpServers: The approved labels and their allowed tools.

        Raises:
            MeshAPIError: If the request fails.
        """
        return _parse_approved(self._http.get(_APPROVED_PATH))


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list_approved(self) -> ApprovedMcpServers:
        """List the MCP servers and connectors the calling key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            ApprovedMcpServers: The approved labels and their allowed tools.

        Raises:
            MeshAPIError: If the request fails.
        """
        return _parse_approved(await self._http.get(_APPROVED_PATH))
