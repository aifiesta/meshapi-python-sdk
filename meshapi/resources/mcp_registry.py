"""MCP registry resource: ``GET /v1/mcp-registry/approved``.

An organization decides which MCP servers and connectors its keys may name.
This resource lets the calling key read the servers it is approved to use,
with their labels and any approved tool list. Server URLs are not returned.

A request that names an MCP server outside this list is refused by the API
with ``403`` and the error code ``mcp_server_not_approved``.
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
        label: The label to use as ``server_label`` in a request.
        type: The kind of entry, for example a registered server or a
            Mesh connector, when the API reports it.
        tools: The tool names the key may call on this server. ``None``
            means no tool list is set and every tool is allowed.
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

    @property
    def labels(self) -> List[str]:
        """The labels of every approved server, in response order."""
        return [server.label for server in self.data]


def _parse_approved(payload: Any) -> ApprovedMcpServerList:
    if isinstance(payload, list):
        return ApprovedMcpServerList(data=payload)
    return ApprovedMcpServerList.model_validate(payload or {})


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, client: Any) -> None:
        self._client = client

    def approved(self) -> ApprovedMcpServerList:
        """List the MCP servers and connectors the calling key may use.

        Returns:
            An :class:`ApprovedMcpServerList` with each server's label and
            approved tools.

        Example::

            approved = client.mcp_registry.approved()
            for server in approved.data:
                print(server.label, server.tools)
        """
        return _parse_approved(self._client.get(_APPROVED_PATH))


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, client: Any) -> None:
        self._client = client

    async def approved(self) -> ApprovedMcpServerList:
        """List the MCP servers and connectors the calling key may use.

        Example::

            approved = await client.mcp_registry.approved()
            print(approved.labels)
        """
        return _parse_approved(await self._client.get(_APPROVED_PATH))
