from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from meshapi._parameter_error import get_supported_parameters, supports_parameter


class _ExtraModel(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: str


class _TypedModel(BaseModel):
    id: str
    supported_parameters: Optional[List[str]] = None


def test_model_dict_with_list():
    model = {"id": "openai/gpt-4o-mini", "supported_parameters": ["temperature", "top_p"]}
    assert get_supported_parameters(model) == ["temperature", "top_p"]
    assert supports_parameter(model, "temperature") is True
    assert supports_parameter(model, "logprobs") is False


def test_null_means_unknown():
    model = {"id": "openai/gpt-4o-mini", "supported_parameters": None}
    assert get_supported_parameters(model) is None
    assert supports_parameter(model, "temperature") is None
    assert get_supported_parameters({"id": "openai/gpt-4o-mini"}) is None


def test_provider_row_in_model_extra():
    row = _ExtraModel.model_validate({"id": "openai", "supported_parameters": ["seed"]})
    assert get_supported_parameters(row) == ["seed"]


def test_typed_field():
    m = _TypedModel(id="anthropic/claude-haiku-4.5", supported_parameters=["max_tokens"])
    assert supports_parameter(m, "max_tokens") is True
    assert get_supported_parameters(_TypedModel(id="x")) is None
