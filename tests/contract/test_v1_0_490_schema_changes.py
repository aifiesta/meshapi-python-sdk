"""Contract checks for API spec v1.0.490.

Covers:
- ``KeyIntrospection.expires_at`` (new, optional).
- ``SpeechRequest.reference_audio`` / ``reference_image`` / ``reference_video`` (new, optional).
- Removal of the rerank schemas (``RerankResponse``, ``RerankResult``,
  ``RerankSpan``, ``RerankUsage``) and of ``POST /v1/rerank``.
"""

from __future__ import annotations

import pytest

import meshapi
from meshapi import _types


def _model(name: str):
    model = getattr(_types, name, None)
    if model is None:
        pytest.skip(f"{name} is not modelled in this SDK")
    return model


@pytest.mark.parametrize(
    "field", ["reference_audio", "reference_image", "reference_video"]
)
def test_speech_request_reference_fields_are_optional(field: str) -> None:
    model = _model("SpeechRequest")
    assert field in model.model_fields, f"SpeechRequest.{field} is missing"
    assert not model.model_fields[field].is_required()


def test_speech_request_omits_unset_reference_fields() -> None:
    model = _model("SpeechRequest")
    required = {
        name for name, info in model.model_fields.items() if info.is_required()
    }
    sample = {name: "x" for name in required}
    try:
        req = model(**sample)
    except Exception:  # pragma: no cover - required fields are not all strings
        pytest.skip("cannot build a minimal SpeechRequest generically")
    dumped = req.model_dump(exclude_none=True)
    for field in ("reference_audio", "reference_image", "reference_video"):
        assert field not in dumped


def test_key_introspection_expires_at_is_optional() -> None:
    model = _model("KeyIntrospection")
    assert "expires_at" in model.model_fields
    assert not model.model_fields["expires_at"].is_required()


@pytest.mark.parametrize(
    "name", ["RerankResponse", "RerankResult", "RerankSpan", "RerankUsage"]
)
def test_rerank_schemas_are_removed(name: str) -> None:
    assert not hasattr(_types, name), f"{name} was removed from the API"
    assert name not in getattr(meshapi, "__all__", [])


def test_rerank_resource_is_removed() -> None:
    client = meshapi.MeshAPI(api_key="rsk_test", base_url="https://api.meshapi.ai")
    assert not hasattr(client, "rerank")
