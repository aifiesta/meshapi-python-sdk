"""Models resource — GET /v1/models[/search|/{model_id}|/{model_id}/parameters].

``free()`` and ``paid()`` are kept as convenience wrappers over
``list(free=...)``. The backend's ``/v1/models/free`` and ``/v1/models/paid``
shortcuts were removed in favour of the ``?free=`` query parameter; the method
names stay so callers don't have to change.
"""

from __future__ import annotations

from typing import List, Literal, Optional
from urllib.parse import quote

from .._http import AsyncHttpClient, SyncHttpClient
from .._types import ModelInfo, ModelSearchParams, ModelsPage
from .._types_model_parameters import ModelParameters


def _model_path(model_id: str) -> str:
    # Encode special chars but keep "/" — the backend route is
    # /v1/models/{model_id:path}, so provider-prefixed ids like
    # "openai/gpt-4o" stay a single path parameter.
    return f"/v1/models/{quote(model_id, safe='/')}"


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

    def search(self, params: Optional[ModelSearchParams] = None) -> ModelsPage:
        qs = (params or ModelSearchParams()).model_dump(exclude_none=True)
        data = self._http.get("/v1/models/search", params=qs or None)
        return ModelsPage.model_validate(data)

    def get(self, model_id: str) -> ModelInfo:
        data = self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    def parameters(self, model_id: str) -> ModelParameters:
        """List every request parameter of a model.

        Calls ``GET /v1/models/{model_id}/parameters``. Each parameter carries
        its description, value schema, per-endpoint defaults, endpoint
        spellings and a ``support`` verdict (``all``, ``some``, ``none`` or
        ``unknown``) with the providers that support it.

        Example::

            params = client.models.parameters("openai/gpt-4o-mini")
            print(params.supported())
        """
        data = self._http.get(f"{_model_path(model_id)}/parameters")
        return ModelParameters.model_validate(data or {})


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

    async def search(self, params: Optional[ModelSearchParams] = None) -> ModelsPage:
        qs = (params or ModelSearchParams()).model_dump(exclude_none=True)
        data = await self._http.get("/v1/models/search", params=qs or None)
        return ModelsPage.model_validate(data)

    async def get(self, model_id: str) -> ModelInfo:
        data = await self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    async def parameters(self, model_id: str) -> ModelParameters:
        """List every request parameter of a model.

        Async variant of :meth:`ModelsResource.parameters`; calls
        ``GET /v1/models/{model_id}/parameters``.
        """
        data = await self._http.get(f"{_model_path(model_id)}/parameters")
        return ModelParameters.model_validate(data or {})
