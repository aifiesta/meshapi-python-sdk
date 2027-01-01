"""Contract tests for ``VideoSubmitResponse.adjusted_parameters``.

The video submit response can list parameters that the gateway served at a
different value than requested, for example a resolution tier that the
selected provider does not offer. Each entry carries ``name``, ``requested``
and ``served``.
"""

from __future__ import annotations

from meshapi import AdjustedParameter, VideoSubmitResponse


def _base_payload() -> dict:
    return {
        "id": "vid_123",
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
    entry = resp.adjusted_parameters[0]
    assert isinstance(entry, AdjustedParameter)
    assert entry.name == "resolution"
    assert entry.requested == "360p"
    assert entry.served == "720p"


def test_adjusted_parameters_is_optional() -> None:
    resp = VideoSubmitResponse.model_validate(_base_payload())

    assert resp.adjusted_parameters is None


def test_adjusted_parameters_accepts_empty_list() -> None:
    payload = _base_payload()
    payload["adjusted_parameters"] = []

    resp = VideoSubmitResponse.model_validate(payload)

    assert resp.adjusted_parameters == []


def test_adjusted_parameters_round_trips() -> None:
    payload = _base_payload()
    payload["adjusted_parameters"] = [
        {"name": "resolution", "requested": "360p", "served": "720p"}
    ]

    dumped = VideoSubmitResponse.model_validate(payload).model_dump(exclude_none=True)

    assert dumped["adjusted_parameters"] == [
        {"name": "resolution", "requested": "360p", "served": "720p"}
    ]
