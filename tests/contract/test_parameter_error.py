import pytest
from pydantic import ValidationError

from meshapi._parameter_types import (
    ErrorDetail,
    RemoveParameterAction,
    UseProviderAction,
    parse_parameter_error,
)

BODY = {
    "error": {
        "message": "top_p is not supported",
        "type": "invalid_request_error",
        "code": "unprocessable_entity",
        "param": "top_p",
        "parameter_error": {
            "parameter": "top_p",
            "reason": "parameter_not_supported",
            "decided_by": "provider",
            "confidence": "inferred",
            "actions": [
                {"type": "remove_parameter", "parameter": "top_p"},
                {"type": "use_provider", "provider": "anthropic"},
            ],
        },
    }
}


def test_error_detail_parses_parameter_error():
    detail = ErrorDetail.model_validate(BODY["error"])
    pe = detail.parameter_error
    assert pe is not None
    assert pe.parameter == "top_p"
    assert pe.reason == "parameter_not_supported"
    assert isinstance(pe.actions[0], RemoveParameterAction)
    assert isinstance(pe.actions[1], UseProviderAction)
    assert pe.providers() == ["anthropic"]


def test_parameter_error_is_optional():
    detail = ErrorDetail.model_validate({"message": "bad", "code": "x"})
    assert detail.parameter_error is None


def test_parse_helper_accepts_body_or_detail():
    assert parse_parameter_error(BODY).parameter == "top_p"
    assert parse_parameter_error(BODY["error"]).parameter == "top_p"
    assert parse_parameter_error({"error": {"message": "x"}}) is None
    assert parse_parameter_error("not json") is None


def test_unknown_action_type_is_rejected():
    with pytest.raises(ValidationError):
        ErrorDetail.model_validate(
            {
                "parameter_error": {
                    "parameter": "top_p",
                    "reason": "value_not_supported",
                    "actions": [{"type": "other"}],
                }
            }
        )
