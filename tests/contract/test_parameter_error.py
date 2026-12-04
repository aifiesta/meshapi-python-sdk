from meshapi._param_types import (
    ParameterError,
    RemoveParameterAction,
    UnknownParameterAction,
    UseProviderAction,
    parse_parameter_error,
    supports_parameter,
)

ERROR_BODY = {
    "error": {
        "message": "top_k is not supported",
        "type": "invalid_request_error",
        "param": "top_k",
        "parameter_error": {
            "parameter": "top_k",
            "reason": "parameter_not_supported",
            "decided_by": "provider",
            "confidence": "inferred",
            "actions": [
                {"type": "remove_parameter", "parameter": "top_k"},
                {"type": "use_provider", "provider": "anthropic"},
            ],
        },
    }
}


def test_parses_actions_by_type():
    block = parse_parameter_error(ERROR_BODY)
    assert isinstance(block, ParameterError)
    assert block.reason == "parameter_not_supported"
    assert isinstance(block.actions[0], RemoveParameterAction)
    assert isinstance(block.actions[1], UseProviderAction)
    assert block.parameters_to_remove == ["top_k"]
    assert block.suggested_providers == ["anthropic"]


def test_accepts_inner_detail():
    block = parse_parameter_error(ERROR_BODY["error"])
    assert block is not None and block.parameter == "top_k"


def test_missing_block_is_none():
    assert parse_parameter_error({"error": {"message": "x"}}) is None
    assert parse_parameter_error(None) is None


def test_unknown_action_is_kept():
    block = ParameterError.model_validate(
        {"actions": [{"type": "future_action", "hint": "x"}]}
    )
    assert isinstance(block.actions[0], UnknownParameterAction)
    assert block.actions[0].model_extra == {"hint": "x"}


def test_null_actions_become_empty():
    assert ParameterError.model_validate({"actions": None}).actions == []


def test_supports_parameter():
    model = {"id": "openai/gpt-4o-mini", "supported_parameters": ["temperature"]}
    assert supports_parameter(model, "temperature") is True
    assert supports_parameter(model, "top_k") is False
    assert supports_parameter({"id": "openai/gpt-4o-mini", "supported_parameters": None}, "temperature") is None
