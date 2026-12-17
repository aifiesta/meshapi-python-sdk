"""`SpeechRequest` accepts optional reference media (v1.0.487).

The API adds three optional fields to the speech request body:

- `reference_audio`: one to six reference audio clips.
- `reference_image`: a single reference image.
- `reference_video`: a single reference video.

Providers that do not support reference media drop these fields and report
them in the `X-Mesh-Dropped-Parameters` response header.
"""

import pytest

from meshapi import _types

SpeechRequest = getattr(_types, "SpeechRequest", None)

pytestmark = pytest.mark.skipif(
    SpeechRequest is None, reason="SpeechRequest is not defined in meshapi._types"
)


@pytest.mark.parametrize("field", ["reference_audio", "reference_image", "reference_video"])
def test_speech_request_declares_reference_field(field):
    assert field in SpeechRequest.model_fields


@pytest.mark.parametrize("field", ["reference_audio", "reference_image", "reference_video"])
def test_reference_fields_are_optional(field):
    info = SpeechRequest.model_fields[field]
    assert not info.is_required()
    assert info.default is None
