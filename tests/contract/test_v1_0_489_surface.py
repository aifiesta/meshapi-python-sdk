"""Contract checks for the v1.0.489 public API surface.

This release:

* removes `POST /v1/rerank` and its schemas (`RerankResponse`, `RerankResult`,
  `RerankSpan`, `RerankUsage`);
* adds `KeyIntrospection.expires_at`;
* adds `SpeechRequest.reference_audio`, `SpeechRequest.reference_image` and
  `SpeechRequest.reference_video`.
"""

from __future__ import annotations

import pytest

import meshapi
from meshapi import _types

REMOVED_RERANK_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_RERANK_TYPES)
def test_rerank_types_are_not_exported(name: str) -> None:
    """The rerank schemas are gone from the API, so the SDK must not export them."""
    assert not hasattr(meshapi, name), f"{name} was removed in v1.0.489"
    assert name not in getattr(meshapi, "__all__", ())


def test_rerank_resource_is_not_wired() -> None:
    """`POST /v1/rerank` no longer exists, so no client exposes a rerank resource."""
    for client_cls in (meshapi.MeshAPI, meshapi.AsyncMeshAPI):
        assert "rerank" not in vars(client_cls)


def _model(name: str):
    model = getattr(_types, name, None)
    if model is None:
        pytest.skip(f"{name} is not modelled in this SDK")
    return model


def test_key_introspection_has_optional_expires_at() -> None:
    model = _model("KeyIntrospection")
    field = model.model_fields.get("expires_at")
    assert field is not None
    assert not field.is_required()


@pytest.mark.parametrize("field_name", ["reference_audio", "reference_image", "reference_video"])
def test_speech_request_has_optional_reference_fields(field_name: str) -> None:
    model = _model("SpeechRequest")
    field = model.model_fields.get(field_name)
    assert field is not None
    assert not field.is_required()
