"""Models resource — GET /v1/models[/search|/{model_id}|/{model_id}/parameters].

``free()`` and ``paid()`` are kept as convenience wrappers over
``list(free=...)``. The backend's ``/v1/models/free`` and ``/v1/models/paid``
shortcuts were removed in favour of the ``?free=`` query parameter; the method
names stay so callers don't have to change.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Sequence
from urllib.parse import quote

from pydantic import BaseModel, ConfigDict, Field

from .._http import AsyncHttpClient, SyncHttpClient
from .._types import ModelInfo, ModelSearchParams, ModelsPage


# ---------------------------------------------------------------------------
# Model parameters — GET /v1/models/{model_id}/parameters
# ---------------------------------------------------------------------------


class ModelParameterProvider(BaseModel):
    """One provider's support verdict for a parameter."""

    model_config = ConfigDict(extra="allow")

    provider: Optional[str] = None
    verdict: Optional[str] = None


class ModelParameter(BaseModel):
    """A single request parameter on the model's surface.

    ``support`` is ``"all"``, ``"some"``, ``"none"`` or ``"unknown"``. An
    ``"unknown"`` parameter names no provider. ``defaults`` maps an endpoint
    to the value assumed when the request omits the parameter. Fields not
    modelled here (for example the value schema and endpoint spellings) stay
    available as extra attributes.
    """

    model_config = ConfigDict(extra="allow", populate_by_name=True)

    name: str
    description: Optional[str] = None
    support: Optional[str] = None
    providers: Optional[List[Any]] = None
    defaults: Optional[Dict[str, Any]] = None


class ModelParameters(BaseModel):
    """Response of ``GET /v1/models/{model_id}/parameters``."""

    model_config = ConfigDict(extra="allow")

    model_id: Optional[str] = None
    published: Optional[bool] = None
    parameters: List[ModelParameter] = Field(default_factory=list)


def _parse_parameters(data: Any) -> ModelParameters:
    if isinstance(data, list):
        return ModelParameters(parameters=[ModelParameter.model_validate(p) for p in data])
    return ModelParameters.model_validate(data or {})


def _search_query(
    params: Optional[ModelSearchParams], parameter: Optional[Sequence[str]]
) -> Optional[Dict[str, Any]]:
    qs: Dict[str, Any] = (params or ModelSearchParams()).model_dump(exclude_none=True)
    if parameter:
        # Repeated ``?parameter=`` values; a model matches only when it
        # supports every name (AND).
        qs["parameter"] = list(parameter)
    return qs or None


def _model_path(model_id: str) -> str:
    # Encode special chars but keep "/" — provider-prefixed ids like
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

    def search(
        self,
        params: Optional[ModelSearchParams] = None,
        *,
        parameter: Optional[Sequence[str]] = None,
    ) -> ModelsPage:
        """Search the catalog.

        ``parameter`` filters to models whose ``supported_parameters`` hold
        every given name. Names are case-insensitive; an unknown name matches
        no model.
        """
        data = self._http.get("/v1/models/search", params=_search_query(params, parameter))
        return ModelsPage.model_validate(data)

    def get(self, model_id: str) -> ModelInfo:
        data = self._http.get(_model_path(model_id))
        return ModelInfo.model_validate(data)

    def parameters(self, model_id: str) -> ModelParameters:
        """List every parameter of the model's surface with its provider support."""
        data = self._http.get(f"{_model_path(model_id)}/parameters")
        return _parse_parameters(data)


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

    async def parameters(self, model_id: str) -> ModelParameters:
        """See :meth:`ModelsResource.parameters`."""
        data = await self._http.get(f"{_model_path(model_id)}/parameters")
        return _parse_parameters(data)
