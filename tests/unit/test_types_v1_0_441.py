"""Serialisation tests for the models added in spec v1.0.441."""

import pytest
from pydantic import ValidationError

from meshapi._types_v1_0_441 import (
    ORG_PERMISSION_MCP_SERVERS_READ,
    ORG_PERMISSION_MCP_SERVERS_WRITE,
    ImageGenerationRequest,
    ImageOptions,
    McpTool,
    SearchRequest,
    VideoEditRequest,
    VideoGenerateRequest,
    VideoGenerationRequest,
    WebSearchRequest,
    WebSearchResponse,
)

# Serialisation only; no request is sent.
MODEL = "openai/gpt-4o-mini"


def test_image_frame_fields_serialise():
    body = ImageGenerationRequest(
        model=MODEL, prompt="a cat", frame_count=4, frame_duration_ms=120
    ).to_request()
    assert body["frame_count"] == 4
    assert body["frame_duration_ms"] == 120


def test_image_frame_fields_omitted_when_unset():
    body = ImageGenerationRequest(model=MODEL, prompt="a cat").to_request()
    assert "frame_count" not in body
    assert "frame_duration_ms" not in body


def test_image_options_frame_fields():
    assert ImageOptions(frame_count=2).to_request() == {"frame_count": 2}


def test_image_frame_count_must_be_positive():
    with pytest.raises(ValidationError):
        ImageOptions(frame_count=0)


def test_mcp_permissions():
    assert ORG_PERMISSION_MCP_SERVERS_READ == "mcp_servers:read"
    assert ORG_PERMISSION_MCP_SERVERS_WRITE == "mcp_servers:write"


def test_mcp_tool_defaults():
    assert McpTool(server_label="docs").to_request() == {
        "type": "mcp",
        "server_label": "docs",
        "require_approval": "never",
    }


def test_search_mode():
    assert SearchRequest(query="q", mode="hybrid").to_request()["mode"] == "hybrid"
    assert "mode" not in SearchRequest(query="q").to_request()


@pytest.mark.parametrize(
    "cls", [VideoGenerationRequest, VideoGenerateRequest, VideoEditRequest]
)
def test_video_dimensions(cls):
    body = cls(model=MODEL, prompt="waves", width=1280, height=720).to_request()
    assert body["width"] == 1280
    assert body["height"] == 720
    assert "width" not in cls(model=MODEL, prompt="waves").to_request()


def test_web_search_image_flags():
    body = WebSearchRequest(
        query="q", include_images=True, include_image_descriptions=True
    ).to_request()
    assert body["include_images"] is True
    assert body["include_image_descriptions"] is True


def test_web_search_response_images_parse():
    resp = WebSearchResponse.model_validate(
        {"images": [{"url": "https://example.com/a.png", "title": "A", "description": None}]}
    )
    assert resp.images[0].url == "https://example.com/a.png"
    assert resp.images[0].title == "A"


def test_web_search_response_images_null_and_empty():
    assert WebSearchResponse.model_validate({"images": None}).images is None
    assert WebSearchResponse.model_validate({"images": []}).images == []
    assert WebSearchResponse.model_validate({}).images is None
