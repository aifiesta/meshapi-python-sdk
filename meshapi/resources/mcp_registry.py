"""MCP registry resource: ``GET /v1/mcp-registry/approved``.

Lists the MCP servers and connectors your API key is approved to name in a
request, together with the tools each one exposes. Server URLs are never
returned.

Example::

    from meshapi import MeshAPI
    from meshapi.resources.mcp_registry import McpRegistryResource

    client = MeshAPI(api_key="rsk_...")
    registry = McpRegistryResource(client._http)
    approved = registry.list_approved()
    for server in approved.data:
        print(server.label, server.tools)

A request that names a server outside this list is refused with HTTP 403 and
the error code ``mcp_server_not_approved``; the refused labels are listed in
``details.labels``.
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
    """An MCP server or connector the calling key may name.

    Attributes:
        label: The label to use when referencing the server in a request.
        type: The kind of entry (for example a registered server or a
            connector), when the API reports it.
        tools: The tool names the key may call on this server. ``None``
            means no tool list restricts it.
    """

    model_config = ConfigDict(extra="allow")

    label: str
    type: Optional[str] = None
    tools: Optional[List[str]] = None


class ApprovedMcpServerList(BaseModel):
    """Response of ``GET /v1/mcp-registry/approved``."""

    model_config = ConfigDict(extra="allow")

    object: Optional[str] = None
    data: List[ApprovedMcpServer] = Field(default_factory=list)


def _parse_approved(raw: Any) -> ApprovedMcpServerList:
    """Parse the approved-servers payload into :class:`ApprovedMcpServerList`.

    Accepts a bare list or an object holding the list under ``data``.
    """
    if isinstance(raw, ApprovedMcpServerList):
        return raw
    if isinstance(raw, list):
        return ApprovedMcpServerList(object="list", data=raw)
    if isinstance(raw, dict):
        if "data" in raw:
            return ApprovedMcpServerList.model_validate(raw)
        if "servers" in raw:
            payload = {k: v for k, v in raw.items() if k != "servers"}
            payload["data"] = raw["servers"]
            return ApprovedMcpServerList.model_validate(payload)
    return ApprovedMcpServerList.model_validate(raw)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list_approved(self) -> ApprovedMcpServerList:
        """List the MCP servers and tools the calling key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            ApprovedMcpServerList: The approved labels and their tools.

        Raises:
            MeshAPIError: If the API returns an error status.
        """
        raw = self._http.get(_APPROVED_PATH)
        return _parse_approved(raw)


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list_approved(self) -> ApprovedMcpServerList:
        """List the MCP servers and tools the calling key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            ApprovedMcpServerList: The approved labels and their tools.

        Raises:
            MeshAPIError: If the API returns an error status.
        """
        raw = await self._http.get(_APPROVED_PATH)
        return _parse_approved(raw)
