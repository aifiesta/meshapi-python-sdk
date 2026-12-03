"""Pydantic models for parameter support and parameter errors.

These types describe two additive parts of the API:

- ``ErrorDetail.parameter_error``: present on an error when the upstream
  provider rejected a parameter that the request sent.
- ``ModelOut.supported_parameters`` and ``ModelProviderOut.supported_parameters``:
  the request parameters a model (on every provider) or a single provider
  supports. Both are ``None`` when the list is not published or incomplete.
"""

from __future__ import annotations

from typing import List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

try:  # Python 3.9+
    from typing import Annotated
except ImportError:  # pragma: no cover
    from typing_extensions import Annotated  # type: ignore


# ---------------------------------------------------------------------------
# Parameter errors
# ---------------------------------------------------------------------------


class RemoveParameterAction(BaseModel):
    """Suggests resending the request without ``parameter``."""

    model_config = ConfigDict(extra="allow")

    type: Literal["remove_parameter"] = "remove_parameter"
    parameter: str


class UseProviderAction(BaseModel):
    """Suggests pinning ``provider``, which supports the rejected parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["use_provider"] = "use_provider"
    provider: str


ParameterErrorAction = Annotated[
    Union[RemoveParameterAction, UseProviderAction],
    Field(discriminator="type"),
]
"""An action on a parameter error, discriminated on ``type``."""


class ParameterError(BaseModel):
    """Describes which sent parameter the provider rejected and how to recover.

    Attributes:
        parameter: The parameter name, in the spelling the caller used.
        reason: ``parameter_not_supported`` or ``value_not_supported``.
        decided_by: Who rejected it, for example ``provider``.
        confidence: How the cause was determined, for example ``inferred``.
        actions: Suggested next steps.
    """

    model_config = ConfigDict(extra="allow")

    parameter: str
    reason: str
    decided_by: Optional[str] = None
    confidence: Optional[str] = None
    actions: List[ParameterErrorAction] = Field(default_factory=list)


__all__ = [
    "ParameterError",
    "ParameterErrorAction",
    "RemoveParameterAction",
    "UseProviderAction",
]
