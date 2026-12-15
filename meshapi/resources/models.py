"""Models resource — GET /v1/models[/search|/{model_id}|/{model_id}/parameters].

``free()`` and ``paid()`` are kept as convenience wrappers over
``list(free=...)``. The backend's ``/v1/models/free`` and ``/v1/models/paid``
shortcuts were removed in favour of the ``?free=`` query parameter; the method
names stay so callers don't have to change.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Sequence
from urllib.parse import quote

from .._http import AsyncHttpClient, SyncHttpClient
from .._types import ModelInfo, ModelSearchParams, ModelsPage


def _model_path(model_id: str) -> str:
    # Encode special chars but keep "/" — the backend route is
    # /v1/models/{model_id:path}, so provider-prefixed ids like
    # "openai/gpt-4o" stay a single path parameter.
    return f"/v1/models/{quote(model_id, safe='/')}"


def _search_query(
    params: Optional[ModelSearchParams],
    parameter: Optional[Sequence[str]],
) -> Optional[Dict[str, Any]]:
    qs: Dict[str, Any] = (params or ModelSearchParams()).model_dump(exclude_none=True)
    if parameter is not None:
        if isinstance(parameter, str):
            names = [parameter]
        else:
            names = [str(p) for p in parameter]
        if names:
            # Sent as a repeated ``?parameter=`` query value.
            qs["parameter"] = names
    return qs or None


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
            parameter: Request parameter names (for example ``["tools", "seed"]``).
                A model matches only when its ``supported_parameters`` holds
                every name. Names are case-insensitive; an unknown name matches
                nothing.
        """
        data = self._http.get("/v1/models/search", params=_search_query(params, parameter))
        return ModelsPage.model_validate(data)

    def get(self, model_id: str) -> ModelInfo:
        data = self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    def parameters(self, model_id: str) -> Dict[str, Any]:
        """Return every request parameter of a model's surface.

        Calls ``GET /v1/models/{model_id}/parameters``. Each entry carries a
        description, value schema, per-endpoint defaults, endpoint spellings,
        and a ``support`` value of ``all``, ``some``, ``none`` or ``unknown``.
        """
        data = self._http.get(f"{_model_path(model_id)}/parameters")
        return data or {}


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
        """See :meth:`ModelsResource.search`."""
        data = await self._http.get(
            "/v1/models/search", params=_search_query(params, parameter)
        )
        return ModelsPage.model_validate(data)

    async def get(self, model_id: str) -> ModelInfo:
        data = await self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    async def parameters(self, model_id: str) -> Dict[str, Any]:
        """See :meth:`ModelsResource.parameters`."""
        data = await self._http.get(f"{_model_path(model_id)}/parameters")
        return data or {}
