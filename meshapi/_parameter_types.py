"""Types for the optional ``parameter_error`` block on API error bodies.

When an upstream provider rejects a request because of a parameter the
request sent, the error body's ``error`` object can carry a
``parameter_error`` block. It names the parameter, why it was refused,
and what you can do about it.

The block is optional. It is absent when the cause cannot be named.
"""

from __future__ import annotations

from typing import Any, List, Mapping, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

try:  # Python 3.9+ ships Annotated and Literal in typing
    from typing import Annotated, Literal
except ImportError:  # pragma: no cover
    from typing_extensions import Annotated, Literal  # type: ignore


__all__ = [
    "RemoveParameterAction",
    "UseProviderAction",
    "ParameterErrorAction",
    "ParameterError",
    "parse_parameter_error",
]


class RemoveParameterAction(BaseModel):
    """Retry the request without ``parameter``."""

    model_config = ConfigDict(extra="allow")

    type: Literal["remove_parameter"] = "remove_parameter"
    parameter: str
    """The request parameter to drop."""


class UseProviderAction(BaseModel):
    """Retry the request pinned to ``provider``, which supports the parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["use_provider"] = "use_provider"
    provider: str
    """A provider of the same model that lists the parameter as supported."""


ParameterErrorAction = Annotated[
    Union[RemoveParameterAction, UseProviderAction],
    Field(discriminator="type"),
]
"""One suggested action, discriminated on ``type``."""


class ParameterError(BaseModel):
    """The ``error.parameter_error`` block on an API error body."""

    model_config = ConfigDict(extra="allow")

    parameter: str
    """The parameter the provider refused, in the spelling you sent."""

    reason: str
    """``parameter_not_supported`` or ``value_not_supported``."""

    decided_by: Optional[str] = None
    """Who decided the refusal, for example ``provider``."""

    confidence: Optional[str] = None
    """How the cause was determined, for example ``inferred``."""

    actions: List[ParameterErrorAction] = Field(default_factory=list)
    """Suggested next steps, in order."""


def parse_parameter_error(body: Any) -> Optional[ParameterError]:
    """Return the ``parameter_error`` block from an error body, if present.

    Accepts either the full error body (``{"error": {...}}``) or the inner
    ``error`` object. Returns ``None`` when the block is absent or malformed.

    Example::

        try:
            client.chat.completions.create(...)
        except MeshAPIError as exc:
            pe = parse_parameter_error(exc.body)
            if pe is not None:
                print(pe.parameter, pe.reason)
    """
    if not isinstance(body, Mapping):
        return None
    detail = body.get("error", body)
    if not isinstance(detail, Mapping):
        return None
    raw = detail.get("parameter_error")
    if not isinstance(raw, Mapping):
        return None
    try:
        return ParameterError.model_validate(raw)
    except Exception:
        return None
