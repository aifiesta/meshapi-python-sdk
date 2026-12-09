"""Contract tests for fields added in API spec v1.0.458.

Each test parses a local fixture shaped like the public API response and checks
that the SDK model keeps the new field. A test is skipped when the SDK does not
export the model it targets.
"""

from __future__ import annotations

import importlib
from typing import Any, Dict

import pytest


def _model(name: str) -> Any:
    types = importlib.import_module("meshapi._types")
    cls = getattr(types, name, None)
    if cls is None:
        pytest.skip(f"meshapi._types does not export {name}")
    return cls


def _parse(name: str, payload: Dict[str, Any]) -> Any:
    return _model(name).model_validate(payload)


def test_model_out_supported_parameters() -> None:
    assert "supported_parameters" in _model("ModelOut").model_fields
    model = _parse(
        "ModelOut",
        {
            "id": "openai/gpt-4o-mini",
            "object": "model",
            "supported_parameters": ["temperature", "max_tokens", "tools"],
        },
    )
    assert model.supported_parameters == ["temperature", "max_tokens", "tools"]


def test_model_out_supported_parameters_is_optional() -> None:
    model = _parse("ModelOut", {"id": "openai/gpt-4o-mini", "object": "model"})
    assert getattr(model, "supported_parameters", None) is None


def test_model_provider_out_supported_parameters() -> None:
    assert "supported_parameters" in _model("ModelProviderOut").model_fields


def test_error_detail_parameter_error() -> None:
    assert "parameter_error" in _model("ErrorDetail").model_fields


def test_usage_event_out_source() -> None:
    assert "source" in _model("UsageEventOut").model_fields


def test_usage_filter_source() -> None:
    assert "source" in _model("UsageFilter").model_fields
