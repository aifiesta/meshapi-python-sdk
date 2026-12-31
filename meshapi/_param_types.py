"""Pydantic models for parameter-level error details and parameter support.

These types describe the optional ``parameter_error`` block that the API can
attach to an error body when an upstream provider rejects a parameter the
request sent. They also provide helpers for reading the ``supported_parameters``
lists published on model listings and provider rows.
"""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Mapping, Optional, Union

from pydantic import BaseModel, ConfigDict, field_validator

__all__ = [
    "RemoveParameterAction",
    "UseProviderAction",
    "UnknownParameterAction",
    "ParameterAction",
    "ParameterError",
    "parse_parameter_error",
    "supports_parameter",
]


class RemoveParameterAction(BaseModel):
    """Suggests retrying the request without the named parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["remove_parameter"] = "remove_parameter"
    parameter: str


class UseProviderAction(BaseModel):
    """Suggests retrying on another provider of the same model that supports the parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["use_provider"] = "use_provider"
    provider: str


class UnknownParameterAction(BaseModel):
    """An action type this SDK version does not know yet; all fields are kept."""

    model_config = ConfigDict(extra="allow")

    type: str


ParameterAction = Union[RemoveParameterAction, UseProviderAction, UnknownParameterAction]

_KNOWN_ACTIONS = {
    "remove_parameter": RemoveParameterAction,
    "use_provider": UseProviderAction,
}


class ParameterError(BaseModel):
    """The ``parameter_error`` block of an API error.

    Attributes:
        parameter: The parameter the provider rejected, in the caller's spelling.
        reason: ``parameter_not_supported`` or ``value_not_supported``.
        decided_by: Who decided the rejection (for example ``provider``).
        confidence: How the cause was determined (for example ``inferred``).
        actions: Suggested fixes, discriminated on ``type``.
    """

    model_config = ConfigDict(extra="allow")

    parameter: Optional[str] = None
    reason: Optional[str] = None
    decided_by: Optional[str] = None
    confidence: Optional[str] = None
    actions: List[ParameterAction] = []

    @field_validator("actions", mode="before")
    @classmethod
    def _parse_actions(cls, value: Any) -> Any:
        if value is None:
            return []
        if not isinstance(value, list):
            return value
        parsed: List[BaseModel] = []
        for item in value:
            if isinstance(item, BaseModel):
                parsed.append(item)
                continue
            if isinstance(item, Mapping):
                model = _KNOWN_ACTIONS.get(str(item.get("type")), UnknownParameterAction)
                parsed.append(model.model_validate(dict(item)))
                continue
            parsed.append(item)
        return parsed

    @property
    def suggested_providers(self) -> List[str]:
        """Providers named by ``use_provider`` actions, in the order given."""
        return [a.provider for a in self.actions if isinstance(a, UseProviderAction)]

    @property
    def parameters_to_remove(self) -> List[str]:
        """Parameters named by ``remove_parameter`` actions, in the order given."""
        return [a.parameter for a in self.actions if isinstance(a, RemoveParameterAction)]


def parse_parameter_error(body: Any) -> Optional[ParameterError]:
    """Read the ``parameter_error`` block from an error body, if present.

    Accepts either the full error envelope (``{"error": {...}}``) or the inner
    error detail object. Returns ``None`` when no block is present.
    """
    if not isinstance(body, Mapping):
        return None
    detail: Any = body.get("error", body)
    if not isinstance(detail, Mapping):
        return None
    block = detail.get("parameter_error")
    if not isinstance(block, Mapping):
        return None
    return ParameterError.model_validate(dict(block))


def supports_parameter(obj: Union[Mapping[str, Any], Any], parameter: str) -> Optional[bool]:
    """Check a model or provider row's ``supported_parameters`` for ``parameter``.

    Returns ``None`` when the list is not published (null), so callers can tell
    "unknown" apart from "not supported".
    """
    if isinstance(obj, Mapping):
        params = obj.get("supported_parameters")
    else:
        params = getattr(obj, "supported_parameters", None)
        if params is None:
            extra: Optional[Dict[str, Any]] = getattr(obj, "model_extra", None)
            if extra:
                params = extra.get("supported_parameters")
    if params is None:
        return None
    return parameter in params
