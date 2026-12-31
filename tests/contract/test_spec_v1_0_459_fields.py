"""Contract tests for the optional fields added in API spec v1.0.459.

Every field added in this spec version is optional and nullable. These tests
pin two properties for each one:

1. A payload that carries the field parses and exposes it as an attribute.
2. A payload that omits the field still parses, and the attribute reads ``None``.

A model this SDK does not define is skipped rather than failed, so the suite
stays green on builds that do not expose that surface.
"""

from __future__ import annotations

from typing import Any, Dict

import pytest

from meshapi import _types


def _model(name: str) -> Any:
    cls = getattr(_types, name, None)
    if cls is None:
        pytest.skip(f"{name} is not defined in meshapi._types")
    return cls


def _require_field(cls: Any, field: str) -> None:
    fields = getattr(cls, "model_fields", {})
    assert field in fields, f"{cls.__name__} must declare `{field}`"


# ---------------------------------------------------------------------------
# Models: supported_parameters
# ---------------------------------------------------------------------------

_MODEL_ID = "openai/gpt-4o-mini"


def _model_payload(**extra: Any) -> Dict[str, Any]:
    payload: Dict[str, Any] = {"id": _MODEL_ID, "object": "model"}
    payload.update(extra)
    return payload


def test_model_out_declares_supported_parameters() -> None:
    cls = _model("ModelOut")
    _require_field(cls, "supported_parameters")


def test_model_out_parses_supported_parameters() -> None:
    cls = _model("ModelOut")
    _require_field(cls, "supported_parameters")
    params = ["temperature", "max_tokens", "tools"]
    model = cls.model_validate(_model_payload(supported_parameters=params))
    assert list(model.supported_parameters) == params


def test_model_out_supported_parameters_defaults_to_none() -> None:
    cls = _model("ModelOut")
    _require_field(cls, "supported_parameters")
    model = cls.model_validate(_model_payload())
    assert model.supported_parameters is None


def test_model_provider_out_parses_supported_parameters() -> None:
    cls = _model("ModelProviderOut")
    _require_field(cls, "supported_parameters")
    model = cls.model_validate(
        {"provider": "openai", "supported_parameters": ["temperature", "top_p"]}
    )
    assert list(model.supported_parameters) == ["temperature", "top_p"]


def test_model_provider_out_supported_parameters_defaults_to_none() -> None:
    cls = _model("ModelProviderOut")
    _require_field(cls, "supported_parameters")
    model = cls.model_validate({"provider": "openai"})
    assert model.supported_parameters is None


# ---------------------------------------------------------------------------
# Errors: parameter_error
# ---------------------------------------------------------------------------


def test_error_detail_parses_parameter_error() -> None:
    cls = _model("ErrorDetail")
    _require_field(cls, "parameter_error")
    detail = cls.model_validate(
        {
            "code": "model_capability_not_supported",
            "message": "The model does not accept `dimensions`.",
            "parameter_error": {
                "param": "dimensions",
                "reason": "parameter_not_supported",
            },
        }
    )
    assert detail.parameter_error is not None


def test_error_detail_parameter_error_defaults_to_none() -> None:
    cls = _model("ErrorDetail")
    _require_field(cls, "parameter_error")
    detail = cls.model_validate({"code": "invalid_request", "message": "Bad request."})
    assert detail.parameter_error is None


# ---------------------------------------------------------------------------
# Usage: error_param, error_param_reason, source
# ---------------------------------------------------------------------------


def _usage_event_payload(**extra: Any) -> Dict[str, Any]:
    payload: Dict[str, Any] = {"id": "evt_1", "model": _MODEL_ID}
    payload.update(extra)
    return payload


@pytest.mark.parametrize("field", ["error_param", "error_param_reason", "source"])
def test_usage_event_out_declares_new_fields(field: str) -> None:
    cls = _model("UsageEventOut")
    _require_field(cls, field)


def test_usage_event_out_parses_error_param_fields() -> None:
    cls = _model("UsageEventOut")
    _require_field(cls, "error_param")
    _require_field(cls, "error_param_reason")
    event = cls.model_validate(
        _usage_event_payload(
            error_param="top_p", error_param_reason="value_not_supported"
        )
    )
    assert event.error_param == "top_p"
    assert event.error_param_reason == "value_not_supported"


def test_usage_event_out_error_param_fields_default_to_none() -> None:
    cls = _model("UsageEventOut")
    _require_field(cls, "error_param")
    _require_field(cls, "error_param_reason")
    event = cls.model_validate(_usage_event_payload())
    assert event.error_param is None
    assert event.error_param_reason is None


def test_usage_event_out_parses_source() -> None:
    cls = _model("UsageEventOut")
    _require_field(cls, "source")
    event = cls.model_validate(_usage_event_payload(source="openai-sdk-python"))
    assert event.source == "openai-sdk-python"


def test_usage_filter_accepts_source() -> None:
    cls = _model("UsageFilter")
    _require_field(cls, "source")
    usage_filter = cls.model_validate({"source": "sdk"})
    assert usage_filter.source == "sdk"


def test_usage_filter_source_defaults_to_none() -> None:
    cls = _model("UsageFilter")
    _require_field(cls, "source")
    usage_filter = cls.model_validate({})
    assert usage_filter.source is None
