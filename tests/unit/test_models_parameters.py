"""Unit tests for models.parameters() and models.search(parameter=...)."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import AsyncModelsResource, ModelsResource

PARAMS_BODY = {
    "model_id": "openai/gpt-4o-mini",
    "parameters": [
        {
            "name": "temperature",
            "provider_defaults": [
                {"provider": "openai", "value": 1, "source": "doc", "source_url": None}
            ],
        }
    ],
}


class _StubHttp:
    def __init__(self, body: Any) -> None:
        self.body = body
        self.calls: List[Tuple[str, Optional[Dict[str, Any]]]] = []

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        self.calls.append((path, params))
        return self.body


class _AsyncStubHttp(_StubHttp):
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.body


def test_parameters_hits_model_parameters_path() -> None:
    http = _StubHttp(PARAMS_BODY)
    out = ModelsResource(http).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert out["parameters"][0]["provider_defaults"][0]["source"] == "doc"


def test_parameters_encodes_special_chars_but_keeps_slash() -> None:
    http = _StubHttp({})
    ModelsResource(http).parameters("openai/gpt 4o")  # type: ignore[arg-type]
    assert http.calls[0][0] == "/v1/models/openai/gpt%204o/parameters"


def test_parameters_empty_body_returns_empty_dict() -> None:
    http = _StubHttp(None)
    assert ModelsResource(http).parameters("openai/gpt-4o-mini") == {}  # type: ignore[arg-type]


def test_async_parameters() -> None:
    http = _AsyncStubHttp(PARAMS_BODY)
    out = asyncio.run(AsyncModelsResource(http).parameters("openai/gpt-4o-mini"))  # type: ignore[arg-type]
    assert http.calls == [("/v1/models/openai/gpt-4o-mini/parameters", None)]
    assert out == PARAMS_BODY


def test_search_sends_parameter_query() -> None:
    http = _StubHttp({"data": []})
    try:
        ModelsResource(http).search(parameter="temperature")  # type: ignore[arg-type]
    except Exception:
        # ModelsPage validation of the stub body is not under test here.
        pass
    path, params = http.calls[0]
    assert path == "/v1/models/search"
    assert params is not None and params["parameter"] == "temperature"


def test_search_without_parameter_omits_it() -> None:
    http = _StubHttp({"data": []})
    try:
        ModelsResource(http).search()  # type: ignore[arg-type]
    except Exception:
        pass
    _, params = http.calls[0]
    assert params is None or "parameter" not in params
