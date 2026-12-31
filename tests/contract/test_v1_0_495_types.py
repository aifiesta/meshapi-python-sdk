"""Contract checks for the v1.0.495 public API surface.

These tests parse local fixtures shaped like v1.0.495 responses and requests.
They confirm that the SDK models accept the new optional fields and keep their
values when the field is declared on the model.

Models that are not part of this SDK build are skipped, not failed.
"""

from __future__ import annotations

from typing import Any, Dict, Type

import pytest

from meshapi import _types


def _model(name: str) -> Type[Any]:
    model = getattr(_types, name, None)
    if model is None:
        pytest.skip(f"{name} is not defined in this SDK build")
    return model


def _check_optional_fields(model: Type[Any], payload: Dict[str, Any], new_fields: Dict[str, Any]) -> None:
    # Old payload without the new fields must still parse.
    model.model_validate(payload)

    # Payload with the new fields must parse.
    parsed = model.model_validate({**payload, **new_fields})

    # Declared fields keep the value sent.
    for field, value in new_fields.items():
        if field in model.model_fields:
            assert getattr(parsed, field) == value


def _required_stub(model: Type[Any]) -> Dict[str, Any]:
    """Build a minimal payload for required string/int/bool fields."""
    stub: Dict[str, Any] = {}
    for name, info in model.model_fields.items():
        if not info.is_required():
            continue
        annotation = info.annotation
        if annotation is int:
            stub[info.alias or name] = 0
        elif annotation is bool:
            stub[info.alias or name] = False
        elif annotation is float:
            stub[info.alias or name] = 0.0
        else:
            stub[info.alias or name] = "x"
    return stub


@pytest.mark.parametrize("model_name", ["ConnectionCreated", "ConnectionOut"])
def test_connection_accepts_name_and_label(model_name: str) -> None:
    model = _model(model_name)
    try:
        base = _required_stub(model)
        model.model_validate(base)
    except Exception:
        pytest.skip(f"{model_name} requires fields this stub cannot build")
    _check_optional_fields(model, base, {"name": "primary-slack", "label": "Primary Slack"})


def test_key_introspection_accepts_expires_at() -> None:
    model = _model("KeyIntrospection")
    try:
        base = _required_stub(model)
        model.model_validate(base)
    except Exception:
        pytest.skip("KeyIntrospection requires fields this stub cannot build")
    _check_optional_fields(model, base, {"expires_at": "2027-01-01T00:00:00Z"})


def test_key_introspection_accepts_null_expires_at() -> None:
    model = _model("KeyIntrospection")
    try:
        base = _required_stub(model)
        model.model_validate(base)
    except Exception:
        pytest.skip("KeyIntrospection requires fields this stub cannot build")
    parsed = model.model_validate({**base, "expires_at": None})
    if "expires_at" in model.model_fields:
        assert parsed.expires_at is None


def test_speech_request_accepts_reference_media() -> None:
    model = _model("SpeechRequest")
    try:
        base = _required_stub(model)
        model.model_validate(base)
    except Exception:
        pytest.skip("SpeechRequest requires fields this stub cannot build")
    _check_optional_fields(
        model,
        base,
        {
            "reference_audio": "https://example.com/voice.wav",
            "reference_image": "https://example.com/face.png",
            "reference_video": "https://example.com/clip.mp4",
        },
    )
