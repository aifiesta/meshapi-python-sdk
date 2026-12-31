"""Typed helpers for parameter-level error details and supported-parameter lists.

These models cover three additive, optional fields in the API:

- ``ErrorDetail.parameter_error``: set on some 4xx errors when the provider
  rejected a parameter the request sent.
- ``ModelOut.supported_parameters``: the chat parameters every active provider
  of a model supports. ``None`` when not yet published.
- ``ModelProviderOut.supported_parameters``: the same list for one provider.

All three may be absent or ``None``. Treat ``None`` as "unknown", not as
"nothing is supported".
"""

from __future__ import annotations

from typing import Any, List, Mapping, Optional

from pydantic import BaseModel, ConfigDict

__all__ = [
    "ParameterError",
    "parse_parameter_error",
    "get_supported_parameters",
    "supports_parameter",
]


class ParameterError(BaseModel):
    """Details about a request parameter that caused an error.

    Attributes:
        parameter: The parameter name, as spelled in the request.
        reason: ``"parameter_not_supported"`` or ``"value_not_supported"``.
        decided_by: Who rejected the parameter, for example ``"provider"``.
        confidence: How the cause was determined, for example ``"inferred"``.
        action: The suggested fix, for example ``"remove_parameter"``.
    """

    model_config = ConfigDict(extra="allow")

    parameter: Optional[str] = None
    reason: Optional[str] = None
    decided_by: Optional[str] = None
    confidence: Optional[str] = None
    action: Optional[Any] = None


def _get(obj: Any, key: str) -> Any:
    if obj is None:
        return None
    if isinstance(obj, Mapping):
        return obj.get(key)
    value = getattr(obj, key, None)
    if value is None:
        extra = getattr(obj, "model_extra", None) or {}
        value = extra.get(key)
    return value


def parse_parameter_error(body: Any) -> Optional[ParameterError]:
    """Return the ``parameter_error`` block from an error body, if present.

    Accepts either the full error envelope (``{"error": {...}}``) or the inner
    error detail object, as a dict or a Pydantic model.

    Returns:
        A :class:`ParameterError`, or ``None`` when the error names no parameter.
    """
    detail = _get(body, "error")
    if detail is None or isinstance(detail, str):
        detail = body
    raw = _get(detail, "parameter_error")
    if raw is None:
        return None
    if isinstance(raw, ParameterError):
        return raw
    if isinstance(raw, BaseModel):
        raw = raw.model_dump()
    if not isinstance(raw, Mapping):
        return None
    return ParameterError.model_validate(dict(raw))


def get_supported_parameters(obj: Any) -> Optional[List[str]]:
    """Return ``supported_parameters`` from a model or provider entry.

    Works with dicts and Pydantic models (including ones that keep unknown
    fields in ``model_extra``).

    Returns:
        The list of parameter names, or ``None`` when the list is not published.
    """
    value = _get(obj, "supported_parameters")
    if value is None:
        return None
    return [str(v) for v in value]


def supports_parameter(obj: Any, parameter: str) -> Optional[bool]:
    """Check whether a model or provider entry lists ``parameter``.

    Returns:
        ``True`` or ``False`` when the list is published, ``None`` when unknown.
    """
    params = get_supported_parameters(obj)
    if params is None:
        return None
    return parameter in params
