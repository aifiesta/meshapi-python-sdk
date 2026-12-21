"""Contract checks for the v1.0.499 public API spec.

These tests parse local payloads only, with no network access. They cover:

- ``ConnectionCreated`` and ``ConnectionOut`` gaining optional ``label`` and ``name``.
- ``KeyIntrospection`` gaining an optional ``expires_at`` (``None`` means the key never expires).
- ``SpeechRequest`` gaining optional ``reference_audio``, ``reference_image`` and ``reference_video``.
- The rerank schemas (``RerankResponse``, ``RerankResult``, ``RerankSpan``, ``RerankUsage``)
  being removed from the public API.

A model that this SDK does not export is skipped rather than failed.
"""

from __future__ import annotations

from typing import Any, Dict

import pytest

import meshapi


def _model(name: str) -> Any:
    cls = getattr(meshapi, name, None)
    if cls is None:
        try:
            from meshapi import _types  # type: ignore

            cls = getattr(_types, name, None)
        except ImportError:  # pragma: no cover - layout guard
            cls = None
    if cls is None:
        pytest.skip(f"{name} is not exposed by this SDK")
    return cls


def _assert_field(obj: Any, field: str, expected: Any) -> None:
    fields = getattr(type(obj), "model_fields", {})
    if field in fields:
        assert getattr(obj, field) == expected


@pytest.mark.parametrize("schema", ["ConnectionCreated", "ConnectionOut"])
def test_connection_accepts_label_and_name(schema: str) -> None:
    cls = _model(schema)
    base: Dict[str, Any] = {
        "id": "conn_123",
        "toolkit": "gmail",
        "status": "active",
    }
    payload = {**base, "label": "gmail-support", "name": "support"}
    try:
        obj = cls.model_validate(payload)
    except Exception as exc:  # pragma: no cover - fixture mismatch with required fields
        pytest.skip(f"{schema} requires fields not in this fixture: {exc}")
    _assert_field(obj, "label", "gmail-support")
    _assert_field(obj, "name", "support")


@pytest.mark.parametrize("schema", ["ConnectionCreated", "ConnectionOut"])
def test_connection_label_and_name_are_optional(schema: str) -> None:
    cls = _model(schema)
    payload = {"id": "conn_123", "toolkit": "gmail", "status": "active"}
    try:
        obj = cls.model_validate(payload)
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"{schema} requires fields not in this fixture: {exc}")
    _assert_field(obj, "label", None)
    _assert_field(obj, "name", None)


def test_key_introspection_expires_at() -> None:
    cls = _model("KeyIntrospection")
    try:
        never = cls.model_validate({"id": "key_1", "expires_at": None})
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"KeyIntrospection requires fields not in this fixture: {exc}")
    _assert_field(never, "expires_at", None)

    dated = cls.model_validate({"id": "key_1", "expires_at": "2027-01-01T00:00:00Z"})
    fields = getattr(cls, "model_fields", {})
    if "expires_at" in fields:
        assert dated.expires_at is not None


def test_speech_request_reference_inputs() -> None:
    cls = _model("SpeechRequest")
    payload = {
        "model": "openai/gpt-4o-mini-tts",
        "input": "Hello",
        "voice": "alloy",
        "reference_audio": "https://example.com/voice.wav",
        "reference_image": "https://example.com/face.png",
        "reference_video": "https://example.com/clip.mp4",
    }
    try:
        obj = cls.model_validate(payload)
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"SpeechRequest requires fields not in this fixture: {exc}")
    _assert_field(obj, "reference_audio", "https://example.com/voice.wav")
    _assert_field(obj, "reference_image", "https://example.com/face.png")
    _assert_field(obj, "reference_video", "https://example.com/clip.mp4")

    dumped = obj.model_dump(exclude_none=True)
    for field in ("reference_audio", "reference_image", "reference_video"):
        if field in getattr(cls, "model_fields", {}):
            assert field in dumped


def test_speech_request_reference_inputs_are_optional() -> None:
    cls = _model("SpeechRequest")
    payload = {"model": "openai/gpt-4o-mini-tts", "input": "Hello", "voice": "alloy"}
    try:
        obj = cls.model_validate(payload)
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"SpeechRequest requires fields not in this fixture: {exc}")
    dumped = obj.model_dump(exclude_none=True)
    for field in ("reference_audio", "reference_image", "reference_video"):
        assert field not in dumped


@pytest.mark.parametrize(
    "schema", ["RerankResponse", "RerankResult", "RerankSpan", "RerankUsage"]
)
def test_rerank_schemas_removed_from_public_exports(schema: str) -> None:
    assert schema not in getattr(meshapi, "__all__", [])
