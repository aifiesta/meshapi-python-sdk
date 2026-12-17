"""Unit tests for the reference media fields on ``SpeechRequest``.

``SpeechRequest`` accepts three optional fields that steer the generated voice:

- ``reference_audio``: one to six audio references.
- ``reference_image``: a single image reference.
- ``reference_video``: a single video reference.

Only some providers honour these fields. Other providers drop them and list
them in the ``X-Mesh-Dropped-Parameters`` response header.
"""

from __future__ import annotations

import pytest

from meshapi import _types

REFERENCE_FIELDS = ("reference_audio", "reference_image", "reference_video")


def _speech_request_cls():
    cls = getattr(_types, "SpeechRequest", None)
    if cls is None:
        pytest.skip("SpeechRequest is not modelled in this SDK build")
    return cls


@pytest.mark.parametrize("field", REFERENCE_FIELDS)
def test_speech_request_declares_reference_field(field: str) -> None:
    cls = _speech_request_cls()
    assert field in cls.model_fields, f"SpeechRequest is missing `{field}`"


@pytest.mark.parametrize("field", REFERENCE_FIELDS)
def test_reference_field_is_optional(field: str) -> None:
    cls = _speech_request_cls()
    info = cls.model_fields.get(field)
    if info is None:
        pytest.fail(f"SpeechRequest is missing `{field}`")
    assert not info.is_required(), f"`{field}` must be optional"


@pytest.mark.parametrize("field", REFERENCE_FIELDS)
def test_unset_reference_field_is_not_serialised(field: str) -> None:
    cls = _speech_request_cls()
    required = {
        name: "x" for name, info in cls.model_fields.items() if info.is_required()
    }
    try:
        request = cls(**required)
    except Exception:  # pragma: no cover - depends on required field types
        pytest.skip("cannot build a minimal SpeechRequest with string placeholders")
    payload = request.model_dump(exclude_none=True)
    assert field not in payload
