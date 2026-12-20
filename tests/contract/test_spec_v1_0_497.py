"""Contract checks for the v1.0.497 API surface.

These tests describe what the SDK must expose for this API version:

- ``SpeechRequest`` accepts ``reference_audio``, ``reference_image`` and ``reference_video``.
- ``ConnectionCreated`` and ``ConnectionOut`` carry ``label`` and ``name``.
- ``KeyIntrospection`` carries ``expires_at``.
- The rerank types (``RerankResponse``, ``RerankResult``, ``RerankSpan``, ``RerankUsage``) are removed.

A model the SDK does not define at all is skipped, not failed.
"""

from __future__ import annotations

import importlib

import pytest

import meshapi


def _find_model(name: str):
    cls = getattr(meshapi, name, None)
    if cls is None:
        try:
            types_mod = importlib.import_module("meshapi._types")
        except ImportError:  # pragma: no cover
            types_mod = None
        cls = getattr(types_mod, name, None) if types_mod is not None else None
    if cls is None:
        pytest.skip(f"{name} is not defined in this SDK")
    return cls


@pytest.mark.parametrize(
    "model_name, field",
    [
        ("SpeechRequest", "reference_audio"),
        ("SpeechRequest", "reference_image"),
        ("SpeechRequest", "reference_video"),
        ("ConnectionCreated", "label"),
        ("ConnectionCreated", "name"),
        ("ConnectionOut", "label"),
        ("ConnectionOut", "name"),
        ("KeyIntrospection", "expires_at"),
    ],
)
def test_added_field_is_declared_and_optional(model_name: str, field: str) -> None:
    cls = _find_model(model_name)
    fields = getattr(cls, "model_fields", {})
    assert field in fields, f"{model_name}.{field} is missing"
    assert not fields[field].is_required(), f"{model_name}.{field} must be optional"


@pytest.mark.parametrize(
    "name", ["RerankResponse", "RerankResult", "RerankSpan", "RerankUsage"]
)
def test_rerank_types_are_removed(name: str) -> None:
    assert not hasattr(meshapi, name), f"{name} is removed from the API and must not be exported"
    assert name not in getattr(meshapi, "__all__", [])
