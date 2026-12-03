"""Types for the ``parameter_error`` block on API error bodies.

When an upstream provider rejects a request because of a parameter the
caller sent, the error body's ``error`` object can carry a
``parameter_error`` block. It names the parameter, the reason, and the
actions the caller can take, such as removing the parameter or retrying
on another provider of the same model.

The block is optional. It is ``None`` when the gateway cannot name the
parameter the provider rejected.
"""

from __future__ import annotations

from typing import Any, List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

try:  # Python 3.9+
    from typing import Annotated, Literal
except ImportError:  # pragma: no cover
    from typing_extensions import Annotated, Literal  # type: ignore


__all__ = [
    "RemoveParameterAction",
    "UseProviderAction",
    "ParameterErrorAction",
    "ParameterError",
    "ErrorDetail",
    "parse_parameter_error",
]


class RemoveParameterAction(BaseModel):
    """Retry the request without ``parameter``."""

    model_config = ConfigDict(extra="allow")

    type: Literal["remove_parameter"] = "remove_parameter"
    parameter: str


class UseProviderAction(BaseModel):
    """Retry the request pinned to ``provider``, which supports the parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["use_provider"] = "use_provider"
    provider: str


ParameterErrorAction = Annotated[
    Union[RemoveParameterAction, UseProviderAction],
    Field(discriminator="type"),
]
"""An action on a ``parameter_error`` block, discriminated on ``type``."""


class ParameterError(BaseModel):
    """Names the parameter an upstream provider rejected.

    Attributes:
        parameter: The parameter, in the spelling the caller used
            (for example ``max_output_tokens`` on ``/v1/responses``).
        reason: ``parameter_not_supported`` or ``value_not_supported``.
        decided_by: Who rejected the parameter, for example ``provider``.
        confidence: How the cause was determined, for example ``inferred``.
        actions: What the caller can do next.
    """

    model_config = ConfigDict(extra="allow")

    parameter: str
    reason: str
    decided_by: Optional[str] = None
    confidence: Optional[str] = None
    actions: List[ParameterErrorAction] = Field(default_factory=list)

    def providers(self) -> List[str]:
        """Return the providers suggested by ``use_provider`` actions."""
        return [a.provider for a in self.actions if isinstance(a, UseProviderAction)]


class ErrorDetail(BaseModel):
    """The ``error`` object of an API error body.

    ``parameter_error`` is set only when the gateway can name the
    parameter an upstream provider rejected.
    """

    model_config = ConfigDict(extra="allow")

    message: Optional[str] = None
    type: Optional[str] = None
    code: Optional[str] = None
    param: Optional[str] = None
    details: Optional[Any] = None
    parameter_error: Optional[ParameterError] = None


def parse_parameter_error(body: Any) -> Optional[ParameterError]:
    """Extract the ``parameter_error`` block from an error response body.

    Accepts either the full body (``{"error": {...}}``) or the ``error``
    object itself. Returns ``None`` when no block is present.
    """
    if not isinstance(body, dict):
        return None
    detail = body.get("error", body)
    if not isinstance(detail, dict):
        return None
    block = detail.get("parameter_error")
    if not isinstance(block, dict):
        return None
    return ParameterError.model_validate(block)
