"""Parameter metadata types: published parameter lists and parameter errors.

These models describe two related surfaces:

- ``supported_parameters`` on ``ModelOut`` (``GET /v1/models``) and on each
  ``ModelProviderOut`` row (``GET /v1/models/{id}/providers``): the request
  parameters a model, or one provider of it, is known to support. The value
  is ``None`` when the list is not yet complete or not published.
- ``ErrorDetail.parameter_error``: an optional block on an error response
  that names the request parameter an upstream provider rejected and the
  actions you can take to fix the request.
"""

from __future__ import annotations

from typing import Any, List, Mapping, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

try:  # Python 3.9 compatible imports
    from typing import Annotated, Literal
except ImportError:  # pragma: no cover
    from typing_extensions import Annotated, Literal  # type: ignore


__all__ = [
    "RemoveParameterAction",
    "UseProviderAction",
    "ParameterErrorAction",
    "ParameterError",
    "parse_parameter_error",
    "parse_supported_parameters",
]


class RemoveParameterAction(BaseModel):
    """Resend the request without ``parameter``."""

    model_config = ConfigDict(extra="allow")

    type: Literal["remove_parameter"] = "remove_parameter"
    parameter: str


class UseProviderAction(BaseModel):
    """Resend the request pinned to ``provider``, which supports the parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["use_provider"] = "use_provider"
    provider: str


ParameterErrorAction = Annotated[
    Union[RemoveParameterAction, UseProviderAction],
    Field(discriminator="type"),
]
"""One suggested fix, discriminated on ``type``."""


class ParameterError(BaseModel):
    """The ``parameter_error`` block of an error response.

    Attributes:
        parameter: The request parameter the provider rejected, in the
            spelling you sent (for example ``max_output_tokens`` on
            ``/v1/responses``).
        reason: ``parameter_not_supported`` or ``value_not_supported``.
        decided_by: Who rejected the parameter, for example ``provider``.
        confidence: How the cause was determined, for example ``inferred``.
        actions: Suggested fixes, in order.
    """

    model_config = ConfigDict(extra="allow")

    parameter: str
    reason: str
    decided_by: Optional[str] = None
    confidence: Optional[str] = None
    actions: List[ParameterErrorAction] = Field(default_factory=list)

    def providers_to_try(self) -> List[str]:
        """Return the providers suggested by ``use_provider`` actions."""
        return [a.provider for a in self.actions if isinstance(a, UseProviderAction)]


def parse_parameter_error(error_body: Optional[Mapping[str, Any]]) -> Optional[ParameterError]:
    """Extract ``error.parameter_error`` from an error response body.

    Accepts either the full body (``{"error": {...}}``) or the inner error
    detail. Returns ``None`` when the block is absent.
    """
    if not error_body:
        return None
    detail: Any = error_body.get("error", error_body)
    if not isinstance(detail, Mapping):
        return None
    block = detail.get("parameter_error")
    if not block:
        return None
    return ParameterError.model_validate(block)


def parse_supported_parameters(model_or_row: Optional[Mapping[str, Any]]) -> Optional[List[str]]:
    """Return ``supported_parameters`` from a model or provider row, or ``None``.

    ``None`` means the list is not published or not complete; it does not
    mean the model supports no parameters.
    """
    if not model_or_row:
        return None
    value = model_or_row.get("supported_parameters")
    if value is None:
        return None
    return [str(p) for p in value]
