import asyncio
from typing import Any, Dict, List, Optional, Tuple

from meshapi.resources.models import AsyncModelsResource, ModelsResource

MODEL = "openai/gpt-4o-mini"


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
    body = {"model_id": MODEL, "parameters": [{"name": "temperature"}]}
    http = _FakeHttp(body)
    result = ModelsResource(http).parameters(MODEL)  # type: ignore[arg-type]
    assert http.calls == [(f"/v1/models/{MODEL}/parameters", None)]
    assert result == body


def test_parameters_handles_empty_body() -> None:
    http = _FakeHttp(None)
    assert ModelsResource(http).parameters(MODEL) == {}  # type: ignore[arg-type]


def test_async_parameters() -> None:
    http = _FakeAsyncHttp({"parameters": []})
    result = asyncio.run(AsyncModelsResource(http).parameters(MODEL))  # type: ignore[arg-type]
    assert http.calls == [(f"/v1/models/{MODEL}/parameters", None)]
    assert result == {"parameters": []}
