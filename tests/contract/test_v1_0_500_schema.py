"""Contract checks for the optional fields added in spec v1.0.500.

- `ConnectionCreated` and `ConnectionOut` gain optional `name` and `label`.
- `KeyIntrospection` gains optional `expires_at`.
- `SpeechRequest` gains optional `reference_audio`, `reference_image` and
  `reference_video`.

Each field is additive, so it must not be required. A model that this SDK does
not define yet is skipped rather than failed.
"""

from typing import Any

import pytest

from meshapi import _types

ADDED_FIELDS = [
    ("ConnectionCreated", "name"),
    ("ConnectionCreated", "label"),
    ("ConnectionOut", "name"),
    ("ConnectionOut", "label"),
    ("KeyIntrospection", "expires_at"),
    ("SpeechRequest", "reference_audio"),
    ("SpeechRequest", "reference_image"),
    ("SpeechRequest", "reference_video"),
]


def _model(name: str) -> Any:
    model = getattr(_types, name, None)
    if model is None:
        pytest.skip(f"{name} is not modelled in this SDK")
    return model


@pytest.mark.parametrize("model_name,field", ADDED_FIELDS)
def test_added_field_is_present(model_name: str, field: str) -> None:
    model = _model(model_name)
    assert field in model.model_fields


@pytest.mark.parametrize("model_name,field", ADDED_FIELDS)
def test_added_field_is_optional(model_name: str, field: str) -> None:
    model = _model(model_name)
    if field not in model.model_fields:
        pytest.fail(f"{model_name}.{field} is missing")
    assert not model.model_fields[field].is_required()
