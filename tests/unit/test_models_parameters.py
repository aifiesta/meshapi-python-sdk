"""Unit tests for the models ``parameter`` search filter and ``parameters()``."""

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


def test_parameters_path_keeps_provider_prefix() -> None:
    http = _FakeHttp({"model_id": "openai/gpt-4o-mini", "parameters": []})
    out = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert out["model_id"] == "openai/gpt-4o-mini"


def test_parameters_empty_body_returns_empty_dict() -> None:
    http = _FakeHttp(None)
    assert ModelsResource(http).parameters("openai/gpt-4o-mini") == {}  # type: ignore[arg-type]


def test_async_parameters() -> None:
    http = _FakeAsyncHttp({"parameters": [{"name": "seed", "support": "all"}]})
    out = asyncio.run(AsyncModelsResource(http).parameters("openai/gpt-4o-mini"))  # type: ignore[arg-type]
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert out["parameters"][0]["support"] == "all"
