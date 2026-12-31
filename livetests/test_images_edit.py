"""Live tests: image editing — POST /v1/images/edits.

Requires an edit-capable model. Set MESHAPI_IMAGE_EDIT_MODEL (and optionally
MESHAPI_IMAGE_EDIT_INPUT, a base64/data-URL source image) to run; otherwise
skipped. Image editing costs real inference, so this is opt-in.
"""

from __future__ import annotations

import pytest
from config import get_env
from meshapi import ImageEditParams, MeshAPI, MeshAPIError

# Solid red 256x256 PNG, used when MESHAPI_IMAGE_EDIT_INPUT is not provided.
_RED_PNG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAIAAADTED8xAAACAElEQVR42u3TQQ0AAAgDsSmZfynI4o0GmlTBJZdp"
    "4a1IgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAHA"
    "AGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAHAAGAADKACBgADgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwA"
    "BgADgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAHAAGAAMAAYAAwABgADgAEw"
    "ABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAwABgADAAG"
    "AAOAAcAAYAAwABgADAAGAAOAAcAAYAAwABgADIABVMAAYAAwABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAw"
    "ABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAwABgADAAGAAOAAcAAYAAwAAYAA4AB"
    "wABgADAAGAAMAAYAA4ABwABgADAAGAAMAAYAA4ABwABgADAAGAAMAAYAA4ABwABgADAAGAAMAAYAA4ABwABgADAA"
    "GAAMAAYAA4ABwABgADAAGAAMANcCAHAPPcJ02HMAAAAASUVORK5CYII="
)


def test_image_edit_basic(client: MeshAPI) -> None:
    model = get_env("MESHAPI_IMAGE_EDIT_MODEL")
    if not model:
        pytest.skip("set MESHAPI_IMAGE_EDIT_MODEL to run the image-edit live test")
    source = get_env("MESHAPI_IMAGE_EDIT_INPUT") or _RED_PNG

    try:
        resp = client.images.edit(
            ImageEditParams(
                model=model,
                image=source,
                prompt="Make the background a solid blue.",
                operation="edit",
            )
        )
    except MeshAPIError as exc:
        if exc.status in (400, 501) and exc.error_code in (
            "model_capability_not_supported",
            "not_implemented",
        ):
            pytest.skip(f"model does not support image edits: {exc.error_code}")
        raise

    assert resp.data, "expected at least one edited image"
    first = resp.data[0]
    assert first.url or first.b64_json, "edited image should have a url or b64_json"
