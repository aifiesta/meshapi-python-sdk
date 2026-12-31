"""MCP registry resource: ``GET /v1/mcp-registry/approved``.

Lists the MCP servers and connectors the calling key may name in a request,
with the tools each one allows. Server URLs are never returned.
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
    """An MCP server or connector the key is allowed to use.

    Attributes:
        label: The label to pass as the MCP server name in a request.
        tools: Tool names the key may call on this server. ``None`` means
            every tool the server exposes is allowed.
    """

    model_config = ConfigDict(extra="allow")

    label: str
    tools: Optional[List[str]] = None


class ApprovedMcpServersResponse(BaseModel):
    """Response of ``GET /v1/mcp-registry/approved``."""

    model_config = ConfigDict(extra="allow")

    object: Optional[str] = None
    data: List[ApprovedMcpServer] = Field(default_factory=list)

    @property
    def labels(self) -> List[str]:
        """Labels of every approved server, in response order."""
        return [server.label for server in self.data]


def _parse_approved(payload: Any) -> ApprovedMcpServersResponse:
    if isinstance(payload, list):
        return ApprovedMcpServersResponse(data=payload)
    if isinstance(payload, dict) and "data" not in payload:
        for key in ("servers", "approved"):
            if key in payload:
                payload = {**payload, "data": payload[key]}
                break
    return ApprovedMcpServersResponse.model_validate(payload)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def approved(self) -> ApprovedMcpServersResponse:
        """List the MCP servers and tools this key may use.

        A request naming any other MCP server is refused with ``403``
        ``mcp_server_not_approved``.

        Returns:
            ApprovedMcpServersResponse: approved labels and their tools.

        Raises:
            MeshAPIError: if the request fails.
        """
        return _parse_approved(self._http.get(_APPROVED_PATH))


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def approved(self) -> ApprovedMcpServersResponse:
        """List the MCP servers and tools this key may use.

        Returns:
            ApprovedMcpServersResponse: approved labels and their tools.

        Raises:
            MeshAPIError: if the request fails.
        """
        return _parse_approved(await self._http.get(_APPROVED_PATH))
