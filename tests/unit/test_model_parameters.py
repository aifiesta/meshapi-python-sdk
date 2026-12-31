"""Unit tests for models.parameters() and the search ``parameter`` filter."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import (
    AsyncModelsResource,
    ModelParameters,
    ModelsResource,
)

PARAMS_BODY = {
    "model_id": "openai/gpt-4o-mini",
    "published": True,
    "parameters": [
        {
            "name": "temperature",
            "description": "Sampling temperature.",
            "support": "all",
            "providers": [{"provider": "openai", "verdict": "supported"}],
            "defaults": {"/v1/chat/completions": 1},
        },
        {"name": "seed", "support": "unknown", "providers": []},
    ],
}


class FakeHttp:
    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[Dict[str, Any]]]] = []

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        self.calls.append((path, params))
        return self.response


class AsyncFakeHttp(FakeHttp):
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.response


def test_parameters_path_keeps_provider_prefix() -> None:
    http = FakeHttp(PARAMS_BODY)
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert isinstance(result, ModelParameters)
    assert result.published is True
    assert [p.name for p in result.parameters] == ["temperature", "seed"]
    assert result.parameters[0].defaults == {"/v1/chat/completions": 1}
    assert result.parameters[1].support == "unknown"


def test_parameters_accepts_bare_list() -> None:
    http = FakeHttp(PARAMS_BODY["parameters"])
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert len(result.parameters) == 2


def test_search_sends_repeated_parameter() -> None:
    http = FakeHttp({"data": []})
    try:
        ModelsResource(http).search(parameter=["tools", "seed"])  # type: ignore[arg-type]
    except Exception:
        pass  # page shape is validated elsewhere; only the request matters here
    path, params = http.calls[0]
    assert path == "/v1/models/search"
    assert params is not None and params["parameter"] == ["tools", "seed"]


def test_async_parameters() -> None:
    http = AsyncFakeHttp(PARAMS_BODY)
    result = asyncio.run(
        AsyncModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    )
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert result.parameters[0].name == "temperature"
