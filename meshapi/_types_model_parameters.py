"""Pydantic models for GET /v1/models/{model_id}/parameters.

These models describe every request parameter a model's surface accepts,
with its description, value schema, per-endpoint defaults, endpoint
spellings and which providers support it.

Unknown fields are kept (``extra="allow"``) so new keys the API adds later
stay readable without an SDK upgrade.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


ParameterSupport = Literal["all", "some", "none", "unknown"]
"""How widely a parameter is supported across the model's providers.

- ``all``: every provider serving the model supports it. The names with
  ``support == "all"`` equal the model's ``supported_parameters``.
- ``some``: at least one provider supports it, but not every one.
- ``none``: no provider supports it.
- ``unknown``: no provider of the model has a verdict for it. An ``unknown``
  parameter names no provider.
"""


class ModelParameter(BaseModel):
    """One request parameter of a model's surface."""

    model_config = ConfigDict(extra="allow", populate_by_name=True)

    name: str
    """Canonical parameter name, e.g. ``"temperature"``."""

    description: Optional[str] = None
    """Plain-language description of the parameter."""

    value_schema: Optional[Dict[str, Any]] = Field(
        default=None,
        validation_alias=AliasChoices("value_schema", "schema"),
    )
    """JSON Schema describing the accepted values."""

    defaults: Optional[Dict[str, Any]] = None
    """Maps an endpoint to the value assumed when the request omits the parameter."""

    spellings: Optional[Dict[str, Any]] = None
    """Maps an endpoint to the name the parameter takes on that endpoint."""

    support: Optional[Union[ParameterSupport, str]] = None
    """One of ``all``, ``some``, ``none`` or ``unknown``."""

    providers: Optional[List[Any]] = None
    """Providers that support the parameter. Empty when ``support`` is ``unknown``."""


class ModelParameters(BaseModel):
    """Response of ``GET /v1/models/{model_id}/parameters``."""

    model_config = ConfigDict(extra="allow", populate_by_name=True)

    model_id: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("model_id", "model", "id"),
    )
    """The model the parameters belong to."""

    published: Optional[bool] = None
    """False while the parameter matrix is not yet published for general use."""

    parameters: List[ModelParameter] = Field(default_factory=list)
    """Every parameter of the model's surface."""

    def supported(self) -> List[str]:
        """Return the names every provider of the model supports."""
        return [p.name for p in self.parameters if p.support == "all"]

    def get(self, name: str) -> Optional[ModelParameter]:
        """Return the parameter called ``name``, or ``None`` when absent."""
        for p in self.parameters:
            if p.name == name:
                return p
        return None


__all__ = ["ModelParameter", "ModelParameters", "ParameterSupport"]
