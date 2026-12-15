"""Unit tests for model parameters and the search ``parameter`` filter."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import (
    AsyncModelsResource,
    ModelParameters,
    ModelsResource,
)


class _FakeSync:
    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[Dict[str, Any]]]] = []

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        self.calls.append((path, params))
        return self.response


class _FakeAsync(_FakeSync):
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.response


def test_parameters_path_keeps_provider_slash() -> None:
    http = _FakeSync({"model_id": "openai/gpt-4o-mini", "parameters": [{"name": "tools"}]})
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert isinstance(result, ModelParameters)
    assert result.model_id == "openai/gpt-4o-mini"
    assert result.parameters == [{"name": "tools"}]


def test_parameters_accepts_list_body() -> None:
    http = _FakeSync([{"name": "temperature"}])
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert result.model_id == "openai/gpt-4o-mini"
    assert result.parameters == [{"name": "temperature"}]


def test_parameters_keeps_unknown_fields() -> None:
    http = _FakeSync({"model_id": "openai/gpt-4o-mini", "parameters": [], "extra": 1})
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert result.model_dump()["extra"] == 1


def test_async_parameters() -> None:
    http = _FakeAsync({"model_id": "anthropic/claude-haiku-4.5", "parameters": []})
    result = asyncio.run(
        AsyncModelsResource(http).parameters("anthropic/claude-haiku-4.5")  # type: ignore[arg-type]
    )
    assert http.calls[0][0] == "/v1/models/anthropic/claude-haiku-4.5/parameters"
    assert result.parameters == []
