"""Request and response models added in API spec v1.0.441.

All changes in this release are additive. New fields are optional and are
omitted from the request body when left unset, so existing callers keep
sending the same payloads.
"""

from __future__ import annotations

from typing import List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

try:  # Python 3.9 compatibility
    from typing import Literal
except ImportError:  # pragma: no cover
    from typing_extensions import Literal  # type: ignore


__all__ = [
    "ORG_PERMISSION_MCP_SERVERS_READ",
    "ORG_PERMISSION_MCP_SERVERS_WRITE",
    "McpOrgPermission",
    "ImageFrameFields",
    "ImageOptions",
    "ImageGenerationRequest",
    "McpTool",
    "SearchRequest",
    "VideoDimensionFields",
    "VideoGenerationRequest",
    "VideoGenerateRequest",
    "VideoEditRequest",
    "WebSearchRequest",
    "WebSearchImage",
    "WebSearchResponse",
]


# ---------------------------------------------------------------------------
# Org permissions
# ---------------------------------------------------------------------------

ORG_PERMISSION_MCP_SERVERS_READ = "mcp_servers:read"
"""Org permission that allows listing and reading registered MCP servers."""

ORG_PERMISSION_MCP_SERVERS_WRITE = "mcp_servers:write"
"""Org permission that allows registering, updating and deleting MCP servers."""

McpOrgPermission = Literal["mcp_servers:read", "mcp_servers:write"]
"""The `OrgPermission` values added for MCP server management."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)

    def to_request(self) -> dict:
        """Return the JSON body for this model, dropping unset optional fields."""
        return self.model_dump(exclude_none=True)


# ---------------------------------------------------------------------------
# Images: animated output
# ---------------------------------------------------------------------------


class ImageFrameFields(_Model):
    """Frame controls for models that return animated images."""

    frame_count: Optional[int] = Field(
        default=None, ge=1, description="Number of frames to generate."
    )
    frame_duration_ms: Optional[int] = Field(
        default=None, ge=1, description="Display time of each frame, in milliseconds."
    )


class ImageOptions(ImageFrameFields):
    """Image options sent with a chat completion (`image` on the request).

    Adds `frame_count` and `frame_duration_ms`. Other image options are
    passed through unchanged.
    """

    n: Optional[int] = None
    size: Optional[str] = None
    quality: Optional[str] = None
    response_format: Optional[str] = None


class ImageGenerationRequest(ImageFrameFields):
    """Body for `POST /v1/images/generations`."""

    model: str
    prompt: str
    n: Optional[int] = None
    size: Optional[str] = None
    quality: Optional[str] = None
    response_format: Optional[str] = None


# ---------------------------------------------------------------------------
# Responses: MCP tool
# ---------------------------------------------------------------------------


class McpTool(_Model):
    """A registered MCP server exposed as a tool on `POST /v1/responses`.

    Reference a server registered for your org by its `server_label`. The
    gateway runs the tool calls and returns the model's final answer. Set
    `require_approval` to `"never"`; other values are rejected.
    """

    type: Literal["mcp"] = "mcp"
    server_label: str
    require_approval: Optional[str] = "never"


ResponsesToolExtension = Union[McpTool, dict]
"""Additional member accepted in `ResponsesRequest.tools`."""


# ---------------------------------------------------------------------------
# File search
# ---------------------------------------------------------------------------


class SearchRequest(_Model):
    """Body for file search, with the new optional `mode` field."""

    query: str
    mode: Optional[str] = Field(default=None, description="Search mode.")


# ---------------------------------------------------------------------------
# Video: output dimensions
# ---------------------------------------------------------------------------


class VideoDimensionFields(_Model):
    """Output dimensions for video requests, in pixels."""

    width: Optional[int] = Field(default=None, ge=1, description="Output width in pixels.")
    height: Optional[int] = Field(default=None, ge=1, description="Output height in pixels.")


class VideoGenerationRequest(VideoDimensionFields):
    """Body for a video generation request."""

    model: str
    prompt: str


class VideoGenerateRequest(VideoDimensionFields):
    """Body for a video generate request."""

    model: str
    prompt: str


class VideoEditRequest(VideoDimensionFields):
    """Body for a video edit request."""

    model: str
    prompt: str


# ---------------------------------------------------------------------------
# Web search: images
# ---------------------------------------------------------------------------


class WebSearchRequest(_Model):
    """Body for `POST /v1/web/search`.

    Set `include_images` to get related images back in `images`. Set
    `include_image_descriptions` as well to get a description per image;
    it is rejected without `include_images`.
    """

    query: str
    include_images: Optional[bool] = None
    include_image_descriptions: Optional[bool] = None


class WebSearchImage(_Model):
    """One image returned by a web search."""

    url: str
    title: Optional[str] = None
    description: Optional[str] = None


class WebSearchResponse(_Model):
    """Response from `POST /v1/web/search`.

    `images` is `None` when images were not requested and an empty list
    when none were found.
    """

    images: Optional[List[WebSearchImage]] = None
