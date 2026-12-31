"""Unit tests for models.parameters() and the ?parameter= search filter."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import AsyncModelsResource, ModelsResource


class _StubHttp:
    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[Dict[str, Any]]]] = []

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        self.calls.append((path, params))
        return self.response


class _AsyncStubHttp(_StubHttp):
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.response


def test_parameters_keeps_provider_prefix_in_path() -> None:
    http = _StubHttp({"model_id": "openai/gpt-4o-mini", "parameters": []})
    out = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert out["model_id"] == "openai/gpt-4o-mini"


def test_parameters_returns_empty_dict_for_empty_body() -> None:
    http = _StubHttp(None)
    assert ModelsResource(http).parameters("openai/gpt-4o-mini") == {}  # type: ignore[arg-type]


def test_async_parameters() -> None:
    http = _AsyncStubHttp({"parameters": []})
    out = asyncio.run(AsyncModelsResource(http).parameters("openai/gpt-4o-mini"))  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert out == {"parameters": []}
