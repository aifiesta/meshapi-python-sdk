"""Unit tests for ModelsResource.parameters / AsyncModelsResource.parameters."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import (
    AsyncModelsResource,
    ModelParameters,
    ModelsResource,
)

PAYLOAD: Dict[str, Any] = {
    "model_id": "openai/gpt-4o-mini",
    "published": True,
    "parameters": [
        {
            "name": "temperature",
            "description": "Sampling temperature.",
            "schema": {"type": "number", "minimum": 0, "maximum": 2},
            "defaults": {"/v1/chat/completions": 1},
            "support": "all",
            "providers": ["openai"],
        },
        {
            "name": "seed",
            "support": "unknown",
            "future_field": "kept",
        },
    ],
}


class _FakeSync:
    def __init__(self) -> None:
        self.calls: List[Tuple[str, Optional[dict]]] = []

    def get(self, path: str, params: Optional[dict] = None) -> Any:
        self.calls.append((path, params))
        return PAYLOAD


class _FakeAsync:
    def __init__(self) -> None:
        self.calls: List[Tuple[str, Optional[dict]]] = []

    async def get(self, path: str, params: Optional[dict] = None) -> Any:
        self.calls.append((path, params))
        return PAYLOAD


def _assert_parsed(result: ModelParameters) -> None:
    assert isinstance(result, ModelParameters)
    assert result.model_id == "openai/gpt-4o-mini"
    assert result.published is True
    temp, seed = result.parameters
    assert temp.name == "temperature"
    assert temp.value_schema == {"type": "number", "minimum": 0, "maximum": 2}
    assert temp.defaults == {"/v1/chat/completions": 1}
    assert temp.support == "all"
    assert temp.providers == ["openai"]
    assert seed.support == "unknown"
    assert seed.providers is None
    assert seed.model_extra == {"future_field": "kept"}


def test_parameters_sync_path_keeps_slash() -> None:
    http = _FakeSync()
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    _assert_parsed(result)


def test_parameters_sync_encodes_special_chars() -> None:
    http = _FakeSync()
    ModelsResource(http).parameters("vendor/model name")  # type: ignore[arg-type]
    assert http.calls[0][0] == "/v1/models/vendor/model%20name/parameters"


def test_parameters_async() -> None:
    http = _FakeAsync()
    result = asyncio.run(
        AsyncModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    )
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    _assert_parsed(result)


def test_parameters_empty_list_defaults() -> None:
    parsed = ModelParameters.model_validate({"model_id": "openai/gpt-4o-mini"})
    assert parsed.parameters == []
    assert parsed.published is None
