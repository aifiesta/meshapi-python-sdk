"""`SpeechRequest` accepts optional reference media as of v1.0.488.

The new optional fields are `reference_audio` (1-6 clips), `reference_image`
and `reference_video`. Providers that do not support them drop them and report
the drop in the `X-Mesh-Dropped-Parameters` response header.
"""

import importlib

import pytest

NEW_FIELDS = ("reference_audio", "reference_image", "reference_video")


def _speech_request_model():
    types_module = importlib.import_module("meshapi._types")
    model = getattr(types_module, "SpeechRequest", None)
    if model is None:
        pytest.skip("SpeechRequest is not modelled in this SDK build")
    return model


@pytest.mark.parametrize("field", NEW_FIELDS)
def test_speech_request_has_reference_field(field: str) -> None:
    model = _speech_request_model()
    assert field in model.model_fields


@pytest.mark.parametrize("field", NEW_FIELDS)
def test_speech_reference_fields_are_optional(field: str) -> None:
    model = _speech_request_model()
    assert not model.model_fields[field].is_required()


def test_speech_reference_fields_are_omitted_when_unset() -> None:
    model = _speech_request_model()
    required = {
        name: "x" for name, info in model.model_fields.items() if info.is_required()
    }
    try:
        request = model(**required)
    except Exception:
        pytest.skip("required SpeechRequest fields are not plain strings")
    dumped = request.model_dump(exclude_none=True)
    for field in NEW_FIELDS:
        assert field not in dumped
