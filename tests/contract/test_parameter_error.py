from meshapi._types_params import (
    ParameterError,
    RemoveParameterAction,
    UseProviderAction,
    parse_parameter_error,
    parse_supported_parameters,
)

ERROR_BODY = {
    "error": {
        "message": "top_p is not supported for this model",
        "type": "invalid_request_error",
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


def test_parameter_error_parses_both_action_types():
    pe = parse_parameter_error(ERROR_BODY)
    assert isinstance(pe, ParameterError)
    assert pe.parameter == "top_p"
    assert pe.reason == "parameter_not_supported"
    assert isinstance(pe.actions[0], RemoveParameterAction)
    assert isinstance(pe.actions[1], UseProviderAction)
    assert pe.providers_to_try() == ["anthropic"]


def test_parameter_error_absent_is_none():
    assert parse_parameter_error({"error": {"message": "bad"}}) is None
    assert parse_parameter_error(None) is None


def test_parameter_error_accepts_inner_detail():
    pe = parse_parameter_error(ERROR_BODY["error"])
    assert pe is not None and pe.parameter == "top_p"


def test_unknown_fields_are_kept():
    body = {"parameter_error": {"parameter": "n", "reason": "value_not_supported", "extra": 1}}
    pe = parse_parameter_error(body)
    assert pe is not None and pe.actions == []


def test_supported_parameters_on_model_and_provider_row():
    model = {"id": "openai/gpt-4o-mini", "supported_parameters": ["temperature", "top_p"]}
    row = {"provider": "openai", "supported_parameters": None}
    assert parse_supported_parameters(model) == ["temperature", "top_p"]
    assert parse_supported_parameters(row) is None
    assert parse_supported_parameters({"id": "x"}) is None
