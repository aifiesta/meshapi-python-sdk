"""Contract checks for the v1.0.502 public API surface.

Covers the fields added to connection, key introspection and speech
schemas, and the removal of the rerank schemas and ``POST /v1/rerank``.
"""

from __future__ import annotations

import pytest

import meshapi
import meshapi._types as types


def _model(name: str):
    model = getattr(types, name, None)
    if model is None:
        pytest.skip(f"{name} is not modelled in this SDK")
    return model


@pytest.mark.parametrize(
    "model_name,field",
    [
        ("ConnectionCreated", "label"),
        ("ConnectionCreated", "name"),
        ("ConnectionOut", "label"),
        ("ConnectionOut", "name"),
        ("KeyIntrospection", "expires_at"),
        ("SpeechRequest", "reference_audio"),
        ("SpeechRequest", "reference_image"),
        ("SpeechRequest", "reference_video"),
    ],
)
def test_added_field_is_declared(model_name: str, field: str) -> None:
    model = _model(model_name)
    assert field in model.model_fields


@pytest.mark.parametrize(
    "model_name,field",
    [
        ("ConnectionCreated", "label"),
        ("ConnectionCreated", "name"),
        ("ConnectionOut", "label"),
        ("ConnectionOut", "name"),
        ("KeyIntrospection", "expires_at"),
        ("SpeechRequest", "reference_audio"),
        ("SpeechRequest", "reference_image"),
        ("SpeechRequest", "reference_video"),
    ],
)
def test_added_field_is_optional(model_name: str, field: str) -> None:
    model = _model(model_name)
    assert not model.model_fields[field].is_required()


@pytest.mark.parametrize(
    "name", ["RerankResponse", "RerankResult", "RerankSpan", "RerankUsage"]
)
def test_rerank_schemas_are_removed(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", [])


def test_rerank_resource_is_removed() -> None:
    client = meshapi.MeshAPI(api_key="rsk_test")
    assert not hasattr(client, "rerank")
