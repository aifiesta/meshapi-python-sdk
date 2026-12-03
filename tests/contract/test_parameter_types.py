from meshapi._parameter_types import (
    ParameterError,
    RemoveParameterAction,
    UseProviderAction,
)


def test_parameter_error_parses_both_action_types():
    err = ParameterError.model_validate(
        {
            "parameter": "top_p",
            "reason": "parameter_not_supported",
            "decided_by": "provider",
            "confidence": "inferred",
            "actions": [
                {"type": "remove_parameter", "parameter": "top_p"},
                {"type": "use_provider", "provider": "anthropic"},
            ],
        }
    )
    assert isinstance(err.actions[0], RemoveParameterAction)
    assert err.actions[0].parameter == "top_p"
    assert isinstance(err.actions[1], UseProviderAction)
    assert err.actions[1].provider == "anthropic"


def test_parameter_error_minimal():
    err = ParameterError.model_validate(
        {"parameter": "n", "reason": "value_not_supported"}
    )
    assert err.actions == []
    assert err.decided_by is None
