"""MCP registry resource: ``GET /v1/mcp-registry/approved``.

Lists the MCP servers and connectors the calling API key may name in a
request, with the tools each one allows. Server URLs are never returned.

A request that names a server or connector outside this list is refused
with a ``403`` and the error code ``mcp_server_not_approved``.
"""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ApprovedMcpServer",
    "ApprovedMcpServerList",
    "McpRegistryResource",
    "AsyncMcpRegistryResource",
]

_APPROVED_PATH = "/v1/mcp-registry/approved"


# ---------------------------------------------------------------------------
# MCP registry types
# ---------------------------------------------------------------------------


class ApprovedMcpServer(BaseModel):
    """One MCP server or connector the key may use.

    Attributes:
        label: The label to pass when naming this server in a request.
        type: The kind of entry, for example a registered server or a
            Mesh connector, when the API reports it.
        tools: Tool names the key may call on this server. ``None`` means
            the org approved the server without a tool list.
    """

    model_config = ConfigDict(extra="allow")

    label: str
    type: Optional[str] = None
    tools: Optional[List[str]] = None


class ApprovedMcpServerList(BaseModel):
    """Response of ``GET /v1/mcp-registry/approved``."""

    model_config = ConfigDict(extra="allow")

    data: List[ApprovedMcpServer] = Field(default_factory=list)

    @property
    def labels(self) -> List[str]:
        """The labels of every approved server, in response order."""
        return [item.label for item in self.data]


def _parse_approved(payload: Any) -> ApprovedMcpServerList:
    if isinstance(payload, list):
        return ApprovedMcpServerList.model_validate({"data": payload})
    if isinstance(payload, dict):
        if "data" in payload:
            return ApprovedMcpServerList.model_validate(payload)
        for key in ("servers", "approved"):
            if key in payload:
                body = dict(payload)
                body["data"] = body.pop(key)
                return ApprovedMcpServerList.model_validate(body)
    return ApprovedMcpServerList.model_validate(payload or {})


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list_approved(self) -> ApprovedMcpServerList:
        """List the MCP servers and tools this API key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            An :class:`ApprovedMcpServerList` with one entry per approved
            server or connector.

        Raises:
            MeshAPIError: If the request fails.
        """
        return _parse_approved(self._http.get(_APPROVED_PATH))


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list_approved(self) -> ApprovedMcpServerList:
        """List the MCP servers and tools this API key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            An :class:`ApprovedMcpServerList` with one entry per approved
            server or connector.

        Raises:
            MeshAPIError: If the request fails.
        """
        return _parse_approved(await self._http.get(_APPROVED_PATH))
