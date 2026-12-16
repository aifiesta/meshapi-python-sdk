"""Unit tests for models.parameters() and models.search(parameter=...)."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import AsyncModelsResource, ModelsResource

_PAGE: Dict[str, Any] = {"data": []}


class _FakeHttp:
    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[Dict[str, Any]]]] = []

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        self.calls.append((path, params))
        return self.response


class _FakeAsyncHttp(_FakeHttp):
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.response


def test_parameters_keeps_slash_in_model_id() -> None:
    body = {"model_id": "openai/gpt-4o-mini", "parameters": []}
    http = _FakeHttp(body)
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert result == body


def test_parameters_returns_empty_dict_on_empty_body() -> None:
    http = _FakeHttp(None)
    assert ModelsResource(http).parameters("openai/gpt-4o-mini") == {}  # type: ignore[arg-type]


def test_async_parameters() -> None:
    body = {"parameters": [{"name": "temperature"}]}
    http = _FakeAsyncHttp(body)
    result = asyncio.run(
        AsyncModelsResource(http).parameters("anthropic/claude-haiku-4.5")  # type: ignore[arg-type]
    )
    assert http.calls == [("/v1/models/anthropic/claude-haiku-4.5/parameters", None)]
    assert result == body


def test_search_sends_parameter_query() -> None:
    http = _FakeHttp(_PAGE)
    try:
        ModelsResource(http).search(parameter="temperature")  # type: ignore[arg-type]
    except Exception:
        pass
    path, params = http.calls[0]
    assert path == "/v1/models/search"
    assert params is not None and params["parameter"] == "temperature"


def test_search_without_parameter_omits_it() -> None:
    http = _FakeHttp(_PAGE)
    try:
        ModelsResource(http).search()  # type: ignore[arg-type]
    except Exception:
        pass
    _, params = http.calls[0]
    assert not params or "parameter" not in params
