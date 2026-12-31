"""Contract tests for fields added in API v1.0.457.

Covers the additive, non-breaking schema changes:

- ``ModelOut.supported_parameters``
- ``ModelProviderOut.supported_parameters``
- ``ErrorDetail.parameter_error``
- ``UsageEventOut.source`` / ``UsageFilter.source``

Each test parses a local fixture-style payload. A type that this SDK does
not expose yet is skipped. A type that is exposed but lacks the new field
fails, so the gap shows up in CI.
"""

from __future__ import annotations

from typing import Any, Dict

import pytest

import meshapi._types as types_mod


def _model_class(name: str) -> Any:
    cls = getattr(types_mod, name, None)
    if cls is None:
        pytest.skip(f"{name} is not exposed by meshapi._types")
    return cls


def _require_field(cls: Any, field: str) -> None:
    fields = getattr(cls, "model_fields", {})
    assert field in fields, f"{cls.__name__} is missing the v1.0.457 field '{field}'"


def _model_payload(**extra: Any) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "id": "openai/gpt-4o-mini",
        "object": "model",
        "created": 1735689600,
        "owned_by": "openai",
    }
    payload.update(extra)
    return payload


class TestModelSupportedParameters:
    def test_model_out_parses_supported_parameters(self) -> None:
        cls = _model_class("ModelOut")
        _require_field(cls, "supported_parameters")
        model = cls.model_validate(
            _model_payload(supported_parameters=["temperature", "max_tokens", "tools"])
        )
        assert model.supported_parameters == ["temperature", "max_tokens", "tools"]

    def test_model_out_supported_parameters_is_optional(self) -> None:
        cls = _model_class("ModelOut")
        _require_field(cls, "supported_parameters")
        model = cls.model_validate(_model_payload())
        assert model.supported_parameters is None

    def test_model_provider_out_parses_supported_parameters(self) -> None:
        cls = _model_class("ModelProviderOut")
        _require_field(cls, "supported_parameters")
        fields = cls.model_fields
        payload: Dict[str, Any] = {"supported_parameters": ["temperature", "top_p"]}
        for name, info in fields.items():
            if name in payload or not info.is_required():
                continue
            payload[name] = "openai"
        provider = cls.model_validate(payload)
        assert provider.supported_parameters == ["temperature", "top_p"]


class TestErrorDetailParameterError:
    def test_error_detail_parses_parameter_error(self) -> None:
        cls = _model_class("ErrorDetail")
        _require_field(cls, "parameter_error")
        payload: Dict[str, Any] = {
            "message": "Unsupported parameter: logprobs",
            "type": "invalid_request_error",
            "code": "invalid_request",
            "parameter_error": {"parameter": "logprobs"},
        }
        detail = cls.model_validate(payload)
        assert detail.parameter_error is not None


class TestUsageSource:
    def test_usage_event_out_parses_source(self) -> None:
        cls = _model_class("UsageEventOut")
        _require_field(cls, "source")
        fields = cls.model_fields
        payload: Dict[str, Any] = {"source": "openai-sdk-python"}
        for name, info in fields.items():
            if name in payload or not info.is_required():
                continue
            pytest.skip("UsageEventOut requires fields not covered by this fixture")
        event = cls.model_validate(payload)
        assert event.source == "openai-sdk-python"

    def test_usage_filter_accepts_source(self) -> None:
        cls = _model_class("UsageFilter")
        _require_field(cls, "source")
        usage_filter = cls.model_validate({"source": "unknown"})
        assert usage_filter.source == "unknown"
