"""Unit tests for models.parameters() and the search ``parameter`` filter."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import AsyncModelsResource, ModelsResource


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


_PAGE = {"data": [], "total": 0}


def test_parameters_keeps_slash_in_model_id() -> None:
    http = _FakeHttp({"model_id": "openai/gpt-4o-mini", "parameters": []})
    out = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert out["model_id"] == "openai/gpt-4o-mini"


def test_parameters_handles_empty_body() -> None:
    http = _FakeHttp(None)
    assert ModelsResource(http).parameters("openai/gpt-4o-mini") == {}  # type: ignore[arg-type]


def test_async_parameters() -> None:
    http = _FakeAsyncHttp({"parameters": []})
    out = asyncio.run(AsyncModelsResource(http).parameters("anthropic/claude-haiku-4.5"))  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/anthropic/claude-haiku-4.5/parameters", None)]
    assert out == {"parameters": []}


def test_search_sends_repeated_parameter() -> None:
    http = _FakeHttp(_PAGE)
    try:
        ModelsResource(http).search(parameter=["tools", "response_format"])  # type: ignore[arg-type]
    except Exception:
        pass  # page shape is covered by contract tests
    path, params = http.calls[0]
    assert path == "/v1/models/search"
    assert params is not None and params["parameter"] == ["tools", "response_format"]


def test_search_accepts_single_string_parameter() -> None:
    http = _FakeHttp(_PAGE)
    try:
        ModelsResource(http).search(parameter="tools")  # type: ignore[arg-type]
    except Exception:
        pass
    _, params = http.calls[0]
    assert params is not None and params["parameter"] == ["tools"]


def test_search_without_parameter_omits_it() -> None:
    http = _FakeHttp(_PAGE)
    try:
        ModelsResource(http).search()  # type: ignore[arg-type]
    except Exception:
        pass
    _, params = http.calls[0]
    assert params is None or "parameter" not in params
