"""Models resource — GET /v1/models[/search|/{model_id}|/{model_id}/parameters].

``free()`` and ``paid()`` are kept as convenience wrappers over
``list(free=...)``. The backend's ``/v1/models/free`` and ``/v1/models/paid``
shortcuts were removed in favour of the ``?free=`` query parameter; the method
names stay so callers don't have to change.

``parameters(model_id)`` returns the request parameters a model accepts and,
per parameter, the value each supporting provider applies when the request
omits it (``provider_defaults``).
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Union
from urllib.parse import quote

from pydantic import BaseModel, ConfigDict

from .._http import AsyncHttpClient, SyncHttpClient
from .._types import ModelInfo, ModelSearchParams, ModelsPage


# ---------------------------------------------------------------------------
# Model parameters — GET /v1/models/{model_id}/parameters
# ---------------------------------------------------------------------------


class ProviderParameterDefault(BaseModel):
    """The value a provider applies when a request omits the parameter.

    ``source`` says where the value comes from: ``doc`` (the provider's
    documentation), ``admin`` or ``probe``. ``source_url`` links to the page
    that states it, when there is one.
    """

    model_config = ConfigDict(extra="allow")

    provider: Optional[str] = None
    value: Any = None
    source: Optional[str] = None
    source_url: Optional[str] = None


class ModelParameter(BaseModel):
    """One request parameter a model accepts.

    ``provider_defaults`` is either a list of :class:`ProviderParameterDefault`
    or a mapping keyed by provider, depending on the server's shape.
    """

    model_config = ConfigDict(extra="allow")

    name: Optional[str] = None
    provider_defaults: Optional[
        Union[List[ProviderParameterDefault], Dict[str, ProviderParameterDefault]]
    ] = None


class ModelParameters(BaseModel):
    """Response of ``GET /v1/models/{model_id}/parameters``."""

    model_config = ConfigDict(extra="allow")

    model_id: Optional[str] = None
    parameters: List[ModelParameter] = []


def _parse_parameters(model_id: str, data: Any) -> ModelParameters:
    if isinstance(data, list):
        return ModelParameters.model_validate({"model_id": model_id, "parameters": data})
    result = ModelParameters.model_validate(data or {})
    if result.model_id is None:
        result.model_id = model_id
    return result


def _model_path(model_id: str) -> str:
    # Encode special chars but keep "/" — the backend route is
    # /v1/models/{model_id:path}, so provider-prefixed ids like
    # "openai/gpt-4o" stay a single path parameter.
    return f"/v1/models/{quote(model_id, safe='/')}"


def _search_query(
    params: Optional[ModelSearchParams], parameter: Optional[str]
) -> Optional[Dict[str, Any]]:
    qs = (params or ModelSearchParams()).model_dump(exclude_none=True)
    if parameter is not None:
        qs["parameter"] = parameter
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
        parameter: Optional[str] = None,
    ) -> ModelsPage:
        """Search the catalog.

        Pass ``parameter`` (for example ``"temperature"``) to keep only models
        that accept that request parameter.
        """
        data = self._http.get("/v1/models/search", params=_search_query(params, parameter))
        return ModelsPage.model_validate(data)

    def get(self, model_id: str) -> ModelInfo:
        data = self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    def parameters(self, model_id: str) -> ModelParameters:
        """List the request parameters ``model_id`` accepts.

        Each parameter carries ``provider_defaults``: the value each supporting
        provider applies when the request omits it.
        """
        data = self._http.get(f"{_model_path(model_id)}/parameters")
        return _parse_parameters(model_id, data)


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
        parameter: Optional[str] = None,
    ) -> ModelsPage:
        """See :meth:`ModelsResource.search`."""
        data = await self._http.get(
            "/v1/models/search", params=_search_query(params, parameter)
        )
        return ModelsPage.model_validate(data)

    async def get(self, model_id: str) -> ModelInfo:
        data = await self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    async def parameters(self, model_id: str) -> ModelParameters:
        """See :meth:`ModelsResource.parameters`."""
        data = await self._http.get(f"{_model_path(model_id)}/parameters")
        return _parse_parameters(model_id, data)
