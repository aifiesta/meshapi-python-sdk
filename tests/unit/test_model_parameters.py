"""Unit tests for models.parameters() — GET /v1/models/{model_id}/parameters."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi._types_model_parameters import ModelParameters
from meshapi.resources.models import AsyncModelsResource, ModelsResource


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
            "providers": [],
            "future_field": "kept",
        },
    ],
}


class _SyncStub:
    def __init__(self, response: Any) -> None:
        self.response = response
        self.calls: List[Tuple[str, Optional[dict]]] = []

    def get(self, path: str, params: Optional[dict] = None) -> Any:
        self.calls.append((path, params))
        return self.response


class _AsyncStub(_SyncStub):
    async def get(self, path: str, params: Optional[dict] = None) -> Any:  # type: ignore[override]
        self.calls.append((path, params))
        return self.response


def test_parameters_path_keeps_slash() -> None:
    stub = _SyncStub(PAYLOAD)
    ModelsResource(stub).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert stub.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"


def test_parameters_path_encodes_special_chars() -> None:
    stub = _SyncStub(PAYLOAD)
    ModelsResource(stub).parameters("openai/gpt-4o-mini:beta")  # type: ignore[arg-type]
    assert stub.calls[0][0] == "/v1/models/openai/gpt-4o-mini%3Abeta/parameters"


def test_parameters_parses_response() -> None:
    stub = _SyncStub(PAYLOAD)
    result = ModelsResource(stub).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert isinstance(result, ModelParameters)
    assert result.model_id == "openai/gpt-4o-mini"
    assert result.published is True
    temp = result.get("temperature")
    assert temp is not None
    assert temp.value_schema == {"type": "number", "minimum": 0, "maximum": 2}
    assert temp.defaults == {"/v1/chat/completions": 1}
    assert result.supported() == ["temperature"]
    seed = result.get("seed")
    assert seed is not None and seed.support == "unknown" and seed.providers == []
    assert seed.model_extra == {"future_field": "kept"}
    assert result.get("missing") is None


def test_parameters_empty_body() -> None:
    stub = _SyncStub(None)
    result = ModelsResource(stub).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    assert result.parameters == []


def test_async_parameters() -> None:
    stub = _AsyncStub(PAYLOAD)
    result = asyncio.run(
        AsyncModelsResource(stub).parameters("openai/gpt-4o-mini")  # type: ignore[arg-type]
    )
    assert stub.calls[0][0] == "/v1/models/openai/gpt-4o-mini/parameters"
    assert result.supported() == ["temperature"]
