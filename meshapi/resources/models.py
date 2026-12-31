"""Models resource — GET /v1/models[/search|/{model_id}|/{model_id}/parameters].

``free()`` and ``paid()`` are kept as convenience wrappers over
``list(free=...)``. The backend's ``/v1/models/free`` and ``/v1/models/paid``
shortcuts were removed in favour of the ``?free=`` query parameter; the method
names stay so callers don't have to change.

``parameters()`` returns every request parameter of a model's surface: its
description, value schema, the defaults assumed per endpoint when a request
omits it, and how widely the model's providers support it.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from urllib.parse import quote

from pydantic import BaseModel, ConfigDict, Field

from .._http import AsyncHttpClient, SyncHttpClient
from .._types import ModelInfo, ModelSearchParams, ModelsPage


# ---------------------------------------------------------------------------
# Model parameters — GET /v1/models/{model_id}/parameters
# ---------------------------------------------------------------------------

ParameterSupport = Literal["all", "some", "none", "unknown"]


class ModelParameter(BaseModel):
    """One request parameter of a model's surface.

    ``support`` is ``"all"`` when every provider of the model accepts the
    parameter, ``"some"`` or ``"none"`` otherwise, and ``"unknown"`` when no
    provider has a verdict for it (an ``"unknown"`` entry names no provider).
    The names with ``support == "all"`` equal the model's
    ``supported_parameters``.

    ``defaults`` maps an endpoint to the value assumed when the request omits
    the parameter. Unrecognised fields are kept so newer responses still parse.
    """

    model_config = ConfigDict(extra="allow", populate_by_name=True)

    name: str
    description: Optional[str] = None
    value_schema: Optional[Dict[str, Any]] = Field(default=None, alias="schema")
    defaults: Optional[Dict[str, Any]] = None
    support: Optional[str] = None
    providers: Optional[List[Any]] = None


class ModelParameters(BaseModel):
    """Response of ``GET /v1/models/{model_id}/parameters``.

    ``published`` is ``False`` while the support verdicts are not yet public.
    """

    model_config = ConfigDict(extra="allow")

    model_id: Optional[str] = None
    published: Optional[bool] = None
    parameters: List[ModelParameter] = Field(default_factory=list)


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
        """List every request parameter of ``model_id`` and its provider support.

        Calls ``GET /v1/models/{model_id}/parameters``.

        Example::

            params = client.models.parameters("openai/gpt-4o-mini")
            supported = [p.name for p in params.parameters if p.support == "all"]
        """
        data = self._http.get(f"{_model_path(model_id)}/parameters")
        return ModelParameters.model_validate(data)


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
        """List every request parameter of ``model_id`` and its provider support.

        Calls ``GET /v1/models/{model_id}/parameters``. See
        :meth:`ModelsResource.parameters`.
        """
        data = await self._http.get(f"{_model_path(model_id)}/parameters")
        return ModelParameters.model_validate(data)
