"""Request and response models added or extended in API v1.0.442.

These models cover the fields introduced in v1.0.442:

- ``ImageGenerationRequest`` / ``ImageOptions``: ``frame_count`` and
  ``frame_duration_ms`` for animated (multi-frame) image output.
- ``OrgPermission``: ``mcp_servers:read`` and ``mcp_servers:write``.
- ``ResponsesRequest.tools``: now accepts ``McpTool`` entries.
- ``SearchRequest.mode``.
- ``VideoGenerateRequest`` / ``VideoGenerationRequest`` / ``VideoEditRequest``:
  ``width`` and ``height``.
- ``WebSearchRequest``: ``include_images`` and ``include_image_descriptions``.
- ``WebSearchResponse.images``: a list of ``WebSearchImage`` objects.

All models allow extra fields so that existing request fields keep
round-tripping unchanged.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "OrgPermissionV1_0_442",
    "MCP_SERVER_PERMISSIONS",
    "ImageOptions",
    "ImageGenerationRequest",
    "McpTool",
    "ResponsesFunctionTool",
    "ResponsesTool",
    "ResponsesRequest",
    "SearchRequest",
    "VideoGenerateRequest",
    "VideoGenerationRequest",
    "VideoEditRequest",
    "WebSearchRequest",
    "WebSearchImage",
    "WebSearchResponse",
]


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


# ---------------------------------------------------------------------------
# Organization permissions
# ---------------------------------------------------------------------------

#: Permission values added in v1.0.442 for managing MCP server registrations.
OrgPermissionV1_0_442 = Literal["mcp_servers:read", "mcp_servers:write"]

#: The MCP server permissions as a tuple, for membership checks.
MCP_SERVER_PERMISSIONS = ("mcp_servers:read", "mcp_servers:write")


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------


class ImageOptions(_Model):
    """Image options attached to a chat request.

    Attributes:
        frame_count: Number of frames to generate for animated output.
        frame_duration_ms: Display time of each frame, in milliseconds.
    """

    frame_count: Optional[int] = None
    frame_duration_ms: Optional[int] = None


class ImageGenerationRequest(_Model):
    """Body for ``POST /v1/images/generations``.

    Attributes:
        model: Model id from ``GET /v1/models``.
        prompt: Text prompt.
        n: Number of images.
        size: Output size, for example ``"1024x1024"``.
        frame_count: Number of frames to generate for animated output.
        frame_duration_ms: Display time of each frame, in milliseconds.
    """

    model: Optional[str] = None
    prompt: Optional[str] = None
    n: Optional[int] = None
    size: Optional[str] = None
    frame_count: Optional[int] = None
    frame_duration_ms: Optional[int] = None


# ---------------------------------------------------------------------------
# Responses tools
# ---------------------------------------------------------------------------


class McpTool(_Model):
    """A registered MCP server exposed to ``/v1/responses`` as a tool.

    MeshAPI lists the server's tools, runs the calls and returns the final
    answer. ``require_approval`` must be ``"never"``.

    Attributes:
        type: Always ``"mcp"``.
        server_label: Label of a server registered for your organization.
        require_approval: Must be ``"never"``.
    """

    type: Literal["mcp"] = "mcp"
    server_label: str
    require_approval: Literal["never"] = "never"


class ResponsesFunctionTool(_Model):
    """A function tool for ``/v1/responses``."""

    type: Literal["function"] = "function"
    name: str
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None


#: One entry of ``ResponsesRequest.tools``. Built-in tools are passed as dicts.
ResponsesTool = Union[McpTool, ResponsesFunctionTool, Dict[str, Any]]


class ResponsesRequest(_Model):
    """Body for ``POST /v1/responses``.

    Attributes:
        model: Model id from ``GET /v1/models``.
        input: Prompt text or input items.
        tools: Built-in, function or MCP tools.
    """

    model: Optional[str] = None
    input: Optional[Any] = None
    tools: Optional[List[ResponsesTool]] = None


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------


class SearchRequest(_Model):
    """Search request.

    Attributes:
        query: Search query.
        mode: Search mode.
    """

    query: Optional[str] = None
    mode: Optional[str] = None


class WebSearchRequest(_Model):
    """Web search request.

    Attributes:
        query: Search query.
        include_images: Return related images in ``images``.
        include_image_descriptions: Add a description to each image.
            Requires ``include_images``.
    """

    query: Optional[str] = None
    include_images: Optional[bool] = None
    include_image_descriptions: Optional[bool] = None


class WebSearchImage(_Model):
    """An image returned by a web search."""

    url: str
    title: Optional[str] = None
    description: Optional[str] = None


class WebSearchResponse(_Model):
    """Web search response.

    Attributes:
        results: Search results.
        images: ``None`` when images were not requested, ``[]`` when none
            were found.
    """

    results: List[Dict[str, Any]] = Field(default_factory=list)
    images: Optional[List[WebSearchImage]] = None


# ---------------------------------------------------------------------------
# Video
# ---------------------------------------------------------------------------


class _VideoSize(_Model):
    model: Optional[str] = None
    prompt: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


class VideoGenerateRequest(_VideoSize):
    """Video generate request with optional ``width`` and ``height`` in pixels."""


class VideoGenerationRequest(_VideoSize):
    """Video generation request with optional ``width`` and ``height`` in pixels."""


class VideoEditRequest(_VideoSize):
    """Video edit request with optional ``width`` and ``height`` in pixels."""
