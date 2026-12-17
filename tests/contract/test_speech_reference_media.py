"""Contract tests for the optional reference media fields on ``SpeechRequest``.

Spec v1.0.485 adds three optional fields to the speech request body:
``reference_audio``, ``reference_image`` and ``reference_video``.
"""

from __future__ import annotations

import pytest

from meshapi._types import SpeechRequest

REFERENCE_FIELDS = ("reference_audio", "reference_image", "reference_video")


@pytest.mark.parametrize("field", REFERENCE_FIELDS)
def test_reference_field_is_declared(field: str) -> None:
    assert field in SpeechRequest.model_fields


@pytest.mark.parametrize("field", REFERENCE_FIELDS)
def test_reference_field_is_optional(field: str) -> None:
    assert SpeechRequest.model_fields[field].is_required() is False


def test_reference_fields_default_to_none_and_are_omitted() -> None:
    req = SpeechRequest.model_validate(
        {"model": "openai/gpt-4o-mini-tts", "input": "Hello", "voice": "alloy"}
    )
    for field in REFERENCE_FIELDS:
        assert getattr(req, field) is None
    dumped = req.model_dump(exclude_none=True)
    for field in REFERENCE_FIELDS:
        assert field not in dumped


@pytest.mark.parametrize("field", REFERENCE_FIELDS)
def test_reference_field_round_trips(field: str) -> None:
    value = "https://example.com/reference-sample"
    req = SpeechRequest.model_validate(
        {
            "model": "openai/gpt-4o-mini-tts",
            "input": "Hello",
            "voice": "alloy",
            field: value,
        }
    )
    assert getattr(req, field) == value
    assert req.model_dump(exclude_none=True)[field] == value
