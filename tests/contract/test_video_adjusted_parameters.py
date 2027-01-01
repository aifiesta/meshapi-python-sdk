"""Contract tests for ``VideoSubmitResponse.adjusted_parameters``.

From spec v1.0.532, a video submit response may include ``adjusted_parameters``.
It lists each named parameter the gateway served at a different value than the
one requested, for example a resolution tier the model does not offer. It is
absent or empty when every parameter was served as requested.
"""

from __future__ import annotations

from typing import Any, Dict

from meshapi._types import VideoSubmitResponse


def _base_payload() -> Dict[str, Any]:
    return {
        "id": "video_123",
        "object": "video",
        "status": "queued",
        "model": "pixverse/pixverse-v6",
    }


def test_adjusted_parameters_parses_entries() -> None:
    payload = _base_payload()
    payload["adjusted_parameters"] = [
        {"name": "resolution", "requested": "360p", "served": "720p"}
    ]

    resp = VideoSubmitResponse.model_validate(payload)

    assert resp.adjusted_parameters is not None
    assert len(resp.adjusted_parameters) == 1
    adjusted = resp.adjusted_parameters[0]
    assert adjusted.name == "resolution"
    assert adjusted.requested == "360p"
    assert adjusted.served == "720p"


def test_adjusted_parameters_is_optional() -> None:
    resp = VideoSubmitResponse.model_validate(_base_payload())

    assert not resp.adjusted_parameters


def test_adjusted_parameters_empty_list() -> None:
    payload = _base_payload()
    payload["adjusted_parameters"] = []

    resp = VideoSubmitResponse.model_validate(payload)

    assert resp.adjusted_parameters == []
