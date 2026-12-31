"""Models resource — GET /v1/models[/search|/{model_id}|/{model_id}/parameters].

``free()`` and ``paid()`` are kept as convenience wrappers over
``list(free=...)``. The backend's ``/v1/models/free`` and ``/v1/models/paid``
shortcuts were removed in favour of the ``?free=`` query parameter; the method
names stay so callers don't have to change.

``search()`` accepts a repeatable ``parameter`` filter: a model matches only
when its ``supported_parameters`` holds every name given (AND semantics, unlike
the other list filters). Names are case-insensitive and an unknown name matches
nothing.

``parameters()`` returns every parameter of a model's surface, with its
description, value schema, per-endpoint defaults, endpoint spellings and which
providers support it.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Sequence
from urllib.parse import quote

from .._http import AsyncHttpClient, SyncHttpClient
from .._types import ModelInfo, ModelSearchParams, ModelsPage


def _search_query(
    params: Optional[ModelSearchParams],
    parameter: Optional[Sequence[str]],
) -> Optional[Dict[str, Any]]:
    qs: Dict[str, Any] = (params or ModelSearchParams()).model_dump(exclude_none=True)
    if parameter is not None:
        if isinstance(parameter, str):
            names = [parameter]
        else:
            names = [p for p in parameter]
        if names:
            # httpx encodes a list value as a repeated query key:
            # ?parameter=tools&parameter=seed
            qs["parameter"] = names
    return qs or None


def _parameters_path(model_id: str) -> str:
    # Keep "/" so provider-prefixed ids stay readable in the path.
    return f"/v1/models/{quote(model_id, safe='/')}/parameters"


class ModelsResource:
    def __init__(self, http: SyncHttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        free: Optional[bool] = None,
        type: Optional[Literal["text", "embedding", "image", "audio", "video"]] = None,
        provider: Optional[str] = None,
    ) -> List[ModelInfo]:
        params = {}
        if free is not None:
            params["free"] = str(free).lower()
        if type is not None:
            params["type"] = type
        if provider is not None:
            params["provider"] = provider
        data = self._http.get("/v1/models", params=params or None)
        return [ModelInfo.model_validate(m) for m in (data or [])]

    def free(self) -> List[ModelInfo]:
        return self.list(free=True)

    def paid(self) -> List[ModelInfo]:
        return self.list(free=False)

    def search(
        self,
        params: Optional[ModelSearchParams] = None,
        *,
        parameter: Optional[Sequence[str]] = None,
    ) -> ModelsPage:
        """Search the model catalog.

        Args:
            params: Standard search filters.
            parameter: Parameter names the model must support. Every name must
                be in the model's ``supported_parameters`` (AND). Names are
                case-insensitive; an unknown name matches no model.
        """
        data = self._http.get("/v1/models/search", params=_search_query(params, parameter))
        return ModelsPage.model_validate(data)

    def get(self, model_id: str) -> ModelInfo:
        # Encode special chars but keep "/" — the backend route is
        # /v1/models/{model_id:path}, so provider-prefixed ids like
        # "openai/gpt-4o" stay a single path parameter.
        data = self._http.get(f"/v1/models/{quote(model_id, safe='/')}")
        return ModelInfo.model_validate(data)

    def parameters(self, model_id: str) -> Dict[str, Any]:
        """Return the parameter reference for a model.

        Each parameter carries its description, value schema, ``defaults``
        (per endpoint, the value assumed when the request omits it), endpoint
        spellings and ``support`` (``all``, ``some``, ``none`` or ``unknown``)
        with the providers that support it.
        """
        data = self._http.get(_parameters_path(model_id))
        return dict(data or {})


class AsyncModelsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(
        self,
        *,
        free: Optional[bool] = None,
        type: Optional[Literal["text", "embedding", "image", "audio", "video"]] = None,
        provider: Optional[str] = None,
    ) -> List[ModelInfo]:
        params = {}
        if free is not None:
            params["free"] = str(free).lower()
        if type is not None:
            params["type"] = type
        if provider is not None:
            params["provider"] = provider
        data = await self._http.get("/v1/models", params=params or None)
        return [ModelInfo.model_validate(m) for m in (data or [])]

    async def free(self) -> List[ModelInfo]:
        return await self.list(free=True)

    async def paid(self) -> List[ModelInfo]:
        return await self.list(free=False)

    async def search(
        self,
        params: Optional[ModelSearchParams] = None,
        *,
        parameter: Optional[Sequence[str]] = None,
    ) -> ModelsPage:
        """Async variant of :meth:`ModelsResource.search`."""
        data = await self._http.get(
            "/v1/models/search", params=_search_query(params, parameter)
        )
        return ModelsPage.model_validate(data)

    async def get(self, model_id: str) -> ModelInfo:
        # See sync get(): keep "/" for the {model_id:path} route.
        data = await self._http.get(f"/v1/models/{quote(model_id, safe='/')}")
        return ModelInfo.model_validate(data)

    async def parameters(self, model_id: str) -> Dict[str, Any]:
        """Async variant of :meth:`ModelsResource.parameters`."""
        data = await self._http.get(_parameters_path(model_id))
        return dict(data or {})
