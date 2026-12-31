"""`KeyIntrospection` carries an optional `expires_at` as of v1.0.488."""

import importlib

import pytest


def _key_introspection_model():
    types_module = importlib.import_module("meshapi._types")
    model = getattr(types_module, "KeyIntrospection", None)
    if model is None:
        pytest.skip("KeyIntrospection is not modelled in this SDK build")
    return model


def test_key_introspection_has_expires_at() -> None:
    model = _key_introspection_model()
    assert "expires_at" in model.model_fields


def test_key_introspection_expires_at_is_optional() -> None:
    model = _key_introspection_model()
    assert not model.model_fields["expires_at"].is_required()
