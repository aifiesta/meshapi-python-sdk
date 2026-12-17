"""`SpeechRequest` gains optional reference media fields in v1.0.486.

`reference_audio`, `reference_image` and `reference_video` let a caller
condition speech generation on reference media. All three are optional, so
existing requests serialise exactly as before.
"""

import pytest

from meshapi import _types

SpeechRequest = getattr(_types, "SpeechRequest", None)

pytestmark = pytest.mark.skipif(
    SpeechRequest is None, reason="SpeechRequest is not defined in meshapi._types"
)

NEW_FIELDS = ("reference_audio", "reference_image", "reference_video")


@pytest.mark.parametrize("field", NEW_FIELDS)
def test_reference_field_is_declared(field: str) -> None:
    assert field in SpeechRequest.model_fields


@pytest.mark.parametrize("field", NEW_FIELDS)
def test_reference_field_is_optional(field: str) -> None:
    info = SpeechRequest.model_fields[field]
    assert info.is_required() is False
    assert info.default is None


def test_unset_reference_fields_are_omitted_from_payload() -> None:
    request = SpeechRequest.model_construct()
    payload = request.model_dump(exclude_none=True)
    for field in NEW_FIELDS:
        assert field not in payload
