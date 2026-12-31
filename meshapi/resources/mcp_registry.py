"""MCP registry resource: ``GET /v1/mcp-registry/approved``.

Lists the MCP servers and connectors your organization has approved for the
calling API key. Each entry carries the label you can name in a request and,
when the approval restricts them, the tools the key may call. Server URLs are
not returned.

A request that names an MCP server or connector outside this list is refused
with ``403`` and the error code ``mcp_server_not_approved``.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ApprovedMcpServer",
    "ApprovedMcpRegistry",
    "McpRegistryResource",
    "AsyncMcpRegistryResource",
]

_APPROVED_PATH = "/v1/mcp-registry/approved"


# ---------------------------------------------------------------------------
# MCP registry types
# ---------------------------------------------------------------------------


class ApprovedMcpServer(BaseModel):
    """One MCP server or connector the calling key may use.

    Attributes:
        label: The name to use for this server in a request.
        tools: The tools the key may call on this server. ``None`` means the
            approval does not restrict tools.
    """

    model_config = ConfigDict(extra="allow")

    label: str
    tools: Optional[List[str]] = None


class ApprovedMcpRegistry(BaseModel):
    """Response of ``GET /v1/mcp-registry/approved``.

    Attributes:
        data: The approved MCP servers and connectors for the calling key.
    """

    model_config = ConfigDict(extra="allow")

    data: List[ApprovedMcpServer] = Field(default_factory=list)

    @property
    def labels(self) -> List[str]:
        """Return the labels of every approved server, in response order."""
        return [server.label for server in self.data]

    @classmethod
    def from_payload(cls, payload: Any) -> "ApprovedMcpRegistry":
        """Build the model from a raw JSON payload.

        Accepts a bare list of servers or an object holding them under
        ``data``, ``servers`` or ``approved``.
        """
        if isinstance(payload, list):
            return cls(data=payload)
        if isinstance(payload, dict):
            if "data" in payload:
                return cls.model_validate(payload)
            for key in ("servers", "approved"):
                if key in payload and isinstance(payload[key], list):
                    rest: Dict[str, Any] = {k: v for k, v in payload.items() if k != key}
                    return cls.model_validate({**rest, "data": payload[key]})
            return cls.model_validate(payload)
        raise TypeError("Unexpected MCP registry payload type: %s" % type(payload).__name__)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


class McpRegistryResource:
    """Synchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list_approved(self) -> ApprovedMcpRegistry:
        """List the MCP servers and connectors the calling key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            ApprovedMcpRegistry: the approved labels and, where restricted,
            their allowed tools.

        Raises:
            MeshAPIError: if the request fails.

        Example::

            approved = client.mcp_registry.list_approved()
            for server in approved.data:
                print(server.label, server.tools)
        """
        payload = self._http.get(_APPROVED_PATH)
        return ApprovedMcpRegistry.from_payload(payload)


class AsyncMcpRegistryResource:
    """Asynchronous access to the MCP registry."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list_approved(self) -> ApprovedMcpRegistry:
        """List the MCP servers and connectors the calling key may use.

        Calls ``GET /v1/mcp-registry/approved``.

        Returns:
            ApprovedMcpRegistry: the approved labels and, where restricted,
            their allowed tools.

        Raises:
            MeshAPIError: if the request fails.

        Example::

            approved = await client.mcp_registry.list_approved()
            print(approved.labels)
        """
        payload = await self._http.get(_APPROVED_PATH)
        return ApprovedMcpRegistry.from_payload(payload)
