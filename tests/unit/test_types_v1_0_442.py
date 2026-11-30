from typing import get_args

from meshapi._types_v1_0_442 import (
    MCP_SERVER_PERMISSIONS,
    ImageGenerationRequest,
    ImageOptions,
    McpTool,
    OrgPermissionV1_0_442,
    ResponsesFunctionTool,
    ResponsesRequest,
    SearchRequest,
    VideoEditRequest,
    VideoGenerateRequest,
    VideoGenerationRequest,
    WebSearchRequest,
    WebSearchResponse,
)


def test_image_frame_fields_serialise():
    req = ImageGenerationRequest(prompt="a cat", frame_count=4, frame_duration_ms=250)
    body = req.model_dump(exclude_none=True)
    assert body["frame_count"] == 4
    assert body["frame_duration_ms"] == 250


def test_image_options_frame_fields_default_to_none():
    opts = ImageOptions()
    assert opts.model_dump(exclude_none=True) == {}
    assert ImageOptions(frame_count=2).frame_count == 2


def test_org_permission_mcp_values():
    assert set(get_args(OrgPermissionV1_0_442)) == set(MCP_SERVER_PERMISSIONS)


def test_mcp_tool_in_responses_tools():
    req = ResponsesRequest(
        input="hi",
        tools=[McpTool(server_label="docs"), ResponsesFunctionTool(name="f")],
    )
    body = req.model_dump(exclude_none=True)
    assert body["tools"][0] == {
        "type": "mcp",
        "server_label": "docs",
        "require_approval": "never",
    }
    assert body["tools"][1]["type"] == "function"


def test_search_mode():
    assert SearchRequest(query="q", mode="fast").model_dump(exclude_none=True)["mode"] == "fast"


def test_video_width_height():
    for cls in (VideoGenerateRequest, VideoGenerationRequest, VideoEditRequest):
        body = cls(prompt="p", width=1280, height=720).model_dump(exclude_none=True)
        assert body["width"] == 1280
        assert body["height"] == 720


def test_web_search_image_flags():
    body = WebSearchRequest(
        query="q", include_images=True, include_image_descriptions=True
    ).model_dump(exclude_none=True)
    assert body["include_images"] is True
    assert body["include_image_descriptions"] is True


def test_web_search_response_images():
    resp = WebSearchResponse.model_validate(
        {
            "results": [],
            "images": [{"url": "https://example.com/a.png", "title": "A", "description": None}],
        }
    )
    assert resp.images is not None
    assert resp.images[0].url == "https://example.com/a.png"
    assert resp.images[0].title == "A"


def test_web_search_response_images_absent_is_none():
    assert WebSearchResponse.model_validate({"results": []}).images is None
    assert WebSearchResponse.model_validate({"results": [], "images": []}).images == []
