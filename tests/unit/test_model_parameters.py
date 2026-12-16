"""Unit tests for models.parameters() and the search ?parameter filter."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import (
    AsyncModelsResource,
    ModelParameters,
    ModelsResource,
)

PAYLOAD = {
    "model_id": "openai/gpt-4o-mini",
    "parameters": [
        {
            "name": "temperature",
            "provider_defaults": [
                {
                    "provider": "openai",
                    "value": 1,
                    "source": "doc",
                    "source_url": "https://example.com/docs",
                }
            ],
        }
    ],
}


class FakeHttp:
    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[Dict[str, Any]]]] = []

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        self.calls.append((path, params))
        return self.response


class FakeAsyncHttp(FakeHttp):
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.response


def test_parameters_hits_route_and_keeps_slash():
    http = FakeHttp(PAYLOAD)
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert isinstance(result, ModelParameters)
    param = result.parameters[0]
    assert param.name == "temperature"
    default = param.provider_defaults[0]
    assert default.provider == "openai"
    assert default.source == "doc"
    assert default.value == 1


def test_parameters_accepts_bare_list_and_unknown_fields():
    http = FakeHttp([{"name": "top_p", "supported": True}])
    result = ModelsResource(http).parameters("anthropic/claude-haiku-4.5")
    assert result.model_id == "anthropic/claude-haiku-4.5"
    assert result.parameters[0].name == "top_p"
    assert result.parameters[0].provider_defaults is None


def test_parameters_accepts_provider_keyed_defaults():
    http = FakeHttp(
        {"parameters": [{"name": "top_p", "provider_defaults": {"openai": {"value": 1, "source": "doc"}}}]}
    )
    result = ModelsResource(http).parameters("openai/gpt-4o-mini")
    defaults = result.parameters[0].provider_defaults
    assert isinstance(defaults, dict)
    assert defaults["openai"].value == 1


def test_search_forwards_parameter():
    http = FakeHttp({"data": []})
    try:
        ModelsResource(http).search(parameter="temperature")
    except Exception:
        pass  # page shape is covered by contract tests; only the query matters here
    assert http.calls[0][0] == "/v1/models/search"
    assert (http.calls[0][1] or {}).get("parameter") == "temperature"


def test_search_without_parameter_omits_it():
    http = FakeHttp({"data": []})
    try:
        ModelsResource(http).search()
    except Exception:
        pass
    assert "parameter" not in (http.calls[0][1] or {})


def test_async_parameters():
    http = FakeAsyncHttp(PAYLOAD)
    result = asyncio.run(AsyncModelsResource(http).parameters("openai/gpt-4o-mini"))
    assert http.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert result.parameters[0].provider_defaults[0].source_url == "https://example.com/docs"
