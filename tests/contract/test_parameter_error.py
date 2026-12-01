from meshapi._parameter_error import ParameterError, parse_parameter_error


def test_parses_full_envelope():
    body = {
        "error": {
            "message": "logprobs is not supported",
            "type": "invalid_request_error",
            "param": "logprobs",
            "parameter_error": {
                "parameter": "logprobs",
                "reason": "parameter_not_supported",
                "decided_by": "provider",
                "confidence": "inferred",
                "action": "remove_parameter",
            },
        }
    }
    pe = parse_parameter_error(body)
    assert isinstance(pe, ParameterError)
    assert pe.parameter == "logprobs"
    assert pe.reason == "parameter_not_supported"
    assert pe.decided_by == "provider"
    assert pe.confidence == "inferred"
    assert pe.action == "remove_parameter"


def test_parses_inner_detail():
    detail = {"message": "x", "parameter_error": {"parameter": "max_output_tokens", "reason": "value_not_supported"}}
    pe = parse_parameter_error(detail)
    assert pe is not None
    assert pe.parameter == "max_output_tokens"
    assert pe.reason == "value_not_supported"


def test_absent_block_returns_none():
    assert parse_parameter_error({"error": {"message": "bad"}}) is None
    assert parse_parameter_error({"error": {"message": "bad", "parameter_error": None}}) is None
    assert parse_parameter_error({"error": "plain string"}) is None
    assert parse_parameter_error(None) is None


def test_unknown_fields_are_kept():
    pe = parse_parameter_error({"parameter_error": {"parameter": "seed", "future_field": 1}})
    assert pe is not None
    assert pe.model_extra == {"future_field": 1}
