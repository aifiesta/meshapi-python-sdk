from meshapi._parameter_types import (
    ParameterError,
    RemoveParameterAction,
    UseProviderAction,
    parse_parameter_error,
)


BODY = {
    "error": {
        "message": "top_p is not supported",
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


def test_parses_full_block():
    pe = parse_parameter_error(BODY)
    assert isinstance(pe, ParameterError)
    assert pe.parameter == "top_p"
    assert pe.reason == "parameter_not_supported"
    assert pe.decided_by == "provider"
    assert isinstance(pe.actions[0], RemoveParameterAction)
    assert pe.actions[0].parameter == "top_p"
    assert isinstance(pe.actions[1], UseProviderAction)
    assert pe.actions[1].provider == "anthropic"


def test_accepts_inner_error_object():
    pe = parse_parameter_error(BODY["error"])
    assert pe is not None and pe.parameter == "top_p"


def test_absent_block_returns_none():
    assert parse_parameter_error({"error": {"message": "boom"}}) is None
    assert parse_parameter_error(None) is None
    assert parse_parameter_error("oops") is None


def test_malformed_block_returns_none():
    assert parse_parameter_error({"error": {"parameter_error": {"reason": "x"}}}) is None


def test_actions_default_empty():
    pe = ParameterError(parameter="max_tokens", reason="value_not_supported")
    assert pe.actions == []
