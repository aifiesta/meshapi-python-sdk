"""Unit tests for model parameters lookup and the ``parameter`` search filter."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import AsyncModelsResource, ModelsResource

PARAMS_BODY = {
    "model": "openai/gpt-4o-mini",
    "parameters": [
        {"name": "temperature", "support": "all"},
        {"name": "seed", "support": "some"},
    ],
}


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


def test_parameters_keeps_slash_in_model_id() -> None:
    http = _StubHttp(PARAMS_BODY)
    out = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert out["parameters"][0]["support"] == "all"


def test_async_parameters() -> None:
    http = _AsyncStubHttp(PARAMS_BODY)
    out = asyncio.run(AsyncModelsResource(http).parameters("openai/gpt-4o-mini"))  # type: ignore[arg-type]
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert out["model"] == "openai/gpt-4o-mini"


def test_search_sends_repeated_parameter() -> None:
    http = _StubHttp({"data": []})
    try:
        ModelsResource(http).search(parameter=["tools", "seed"])  # type: ignore[arg-type]
    except Exception:
        # Page parsing depends on the page schema; the query is what we check.
        pass
    path, params = http.calls[0]
    assert path == "/v1/models/search"
    assert params is not None and params["parameter"] == ["tools", "seed"]


def test_search_accepts_single_parameter_string() -> None:
    http = _StubHttp({"data": []})
    try:
        ModelsResource(http).search(parameter="tools")  # type: ignore[arg-type]
    except Exception:
        pass
    assert http.calls[0][1] is not None and http.calls[0][1]["parameter"] == ["tools"]
