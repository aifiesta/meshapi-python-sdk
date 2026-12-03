from meshapi._parameters import (
    ParameterError,
    RemoveParameterAction,
    UseProviderAction,
    parse_parameter_error,
)

ERROR_BODY = {
    "error": {
        "message": "top_p is not supported for this model",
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


def test_parameter_error_parses_discriminated_actions():
    pe = parse_parameter_error(ERROR_BODY["error"])
    assert isinstance(pe, ParameterError)
    assert pe.parameter == "top_p"
    assert pe.reason == "parameter_not_supported"
    assert isinstance(pe.actions[0], RemoveParameterAction)
    assert pe.actions[0].parameter == "top_p"
    assert isinstance(pe.actions[1], UseProviderAction)
    assert pe.actions[1].provider == "anthropic"


def test_missing_parameter_error_is_none():
    assert parse_parameter_error({"message": "bad"}) is None
    assert parse_parameter_error(None) is None


def test_actions_default_to_empty():
    pe = ParameterError.model_validate({"parameter": "max_output_tokens"})
    assert pe.actions == []
