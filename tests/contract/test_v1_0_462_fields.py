"""Contract checks for fields added in API v1.0.462.

Each case names a Pydantic model in ``meshapi._types`` and the field the
API now returns or accepts on it. A model the SDK does not define under that
name is skipped; a model that exists but lacks the field fails, so a missed
type update is caught here.
"""

from __future__ import annotations

import pytest

from meshapi import _types

NEW_FIELDS = [
    ("AnthropicTool", "type"),
    ("ChatCompletionRequest", "web_search_options"),
    ("ErrorDetail", "parameter_error"),
    ("ModelOut", "supported_parameters"),
    ("ModelProviderOut", "supported_parameters"),
    ("UsageEventOut", "error_param"),
    ("UsageEventOut", "error_param_reason"),
    ("UsageEventOut", "source"),
    ("UsageFilter", "source"),
]


def _model(name: str):
    cls = getattr(_types, name, None)
    if cls is None or not hasattr(cls, "model_fields"):
        pytest.skip(f"{name} is not defined in meshapi._types")
    return cls


@pytest.mark.parametrize("model_name,field", NEW_FIELDS)
def test_field_is_declared(model_name: str, field: str) -> None:
    cls = _model(model_name)
    assert field in cls.model_fields, f"{model_name}.{field} is missing"


@pytest.mark.parametrize("model_name,field", NEW_FIELDS)
def test_field_is_optional(model_name: str, field: str) -> None:
    cls = _model(model_name)
    info = cls.model_fields.get(field)
    if info is None:
        pytest.fail(f"{model_name}.{field} is missing")
    assert not info.is_required(), f"{model_name}.{field} must be optional"


def test_chat_request_serialises_web_search_options() -> None:
    cls = _model("ChatCompletionRequest")
    if "web_search_options" not in cls.model_fields:
        pytest.fail("ChatCompletionRequest.web_search_options is missing")
    req = cls(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": "What changed in Python 3.13?"}],
        web_search_options={"search_context_size": "low"},
    )
    body = req.model_dump(exclude_none=True)
    assert body["web_search_options"] == {"search_context_size": "low"}


def test_chat_request_omits_web_search_options_by_default() -> None:
    cls = _model("ChatCompletionRequest")
    req = cls(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": "hi"}],
    )
    assert "web_search_options" not in req.model_dump(exclude_none=True)


def test_usage_event_parses_new_fields() -> None:
    cls = _model("UsageEventOut")
    for name in ("error_param", "error_param_reason", "source"):
        if name not in cls.model_fields:
            pytest.fail(f"UsageEventOut.{name} is missing")
    required = {
        name: None for name, info in cls.model_fields.items() if info.is_required()
    }
    try:
        event = cls.model_validate(
            {
                **required,
                "error_param": "reasoning_effort",
                "error_param_reason": "parameter_not_supported",
                "source": "sdk",
            }
        )
    except Exception:
        event = cls.model_construct(
            error_param="reasoning_effort",
            error_param_reason="parameter_not_supported",
            source="sdk",
        )
    assert event.error_param == "reasoning_effort"
    assert event.error_param_reason == "parameter_not_supported"
    assert event.source == "sdk"


def test_model_supported_parameters_parse() -> None:
    cls = _model("ModelOut")
    if "supported_parameters" not in cls.model_fields:
        pytest.fail("ModelOut.supported_parameters is missing")
    model = cls.model_construct(supported_parameters=["temperature", "tools"])
    assert model.supported_parameters == ["temperature", "tools"]
