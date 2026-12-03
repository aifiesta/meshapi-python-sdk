"""Pydantic models for parameter-level error details and tag filters.

These types cover the additions in API v1.0.449:

* ``ErrorDetail.parameter_error``: when a provider rejects a parameter the
  request sent, the error body can name it and suggest what to do next.
* ``GET /v1/usage/spend-trend`` accepts repeated ``tag=key=value`` filters.
"""

from __future__ import annotations

from typing import List, Mapping, Optional, Sequence, Tuple, Union

from pydantic import BaseModel, ConfigDict, Field

try:  # Python 3.9 ships Annotated and Literal in typing.
    from typing import Annotated, Literal
except ImportError:  # pragma: no cover
    from typing_extensions import Annotated, Literal  # type: ignore


# ---------------------------------------------------------------------------
# Parameter errors (ErrorDetail.parameter_error)
# ---------------------------------------------------------------------------


class RemoveParameterAction(BaseModel):
    """Suggests retrying the request without ``parameter``."""

    model_config = ConfigDict(extra="allow")

    type: Literal["remove_parameter"] = "remove_parameter"
    parameter: str


class UseProviderAction(BaseModel):
    """Suggests retrying the same model pinned to ``provider``, which supports the parameter."""

    model_config = ConfigDict(extra="allow")

    type: Literal["use_provider"] = "use_provider"
    provider: str


ParameterErrorAction = Annotated[
    Union[RemoveParameterAction, UseProviderAction],
    Field(discriminator="type"),
]
"""An action in ``ParameterError.actions``, discriminated on ``type``."""


class ParameterError(BaseModel):
    """Names the request parameter a provider rejected.

    Present on ``ErrorDetail.parameter_error`` only when the cause can be
    named; otherwise the field is ``None``.

    Attributes:
        parameter: The parameter as you spelled it in the request.
        reason: ``parameter_not_supported`` or ``value_not_supported``.
        decided_by: Who rejected the parameter, for example ``provider``.
        confidence: How the cause was determined, for example ``inferred``.
        actions: Suggested next steps.
    """

    model_config = ConfigDict(extra="allow")

    parameter: str
    reason: Optional[str] = None
    decided_by: Optional[str] = None
    confidence: Optional[str] = None
    actions: List[ParameterErrorAction] = Field(default_factory=list)


def parse_parameter_error(error_detail: Optional[Mapping[str, object]]) -> Optional[ParameterError]:
    """Return the ``parameter_error`` block from a raw ``error`` object, if any.

    Args:
        error_detail: The ``error`` object of an API error body.

    Returns:
        A :class:`ParameterError`, or ``None`` when the block is absent.
    """
    if not error_detail:
        return None
    raw = error_detail.get("parameter_error")
    if not isinstance(raw, Mapping):
        return None
    return ParameterError.model_validate(raw)


# ---------------------------------------------------------------------------
# Tag filters (GET /v1/usage/spend-trend ?tag)
# ---------------------------------------------------------------------------

TagFilter = Union[Mapping[str, str], Sequence[Tuple[str, str]]]
"""Tag filters as a mapping or a sequence of ``(key, value)`` pairs."""


def encode_tag_filters(tags: Optional[TagFilter]) -> List[Tuple[str, str]]:
    """Encode tag filters as repeated ``tag=key=value`` query pairs.

    Pairs are combined with AND by the API.

    Raises:
        ValueError: If a key is empty or contains ``=``.
    """
    if not tags:
        return []
    items = tags.items() if isinstance(tags, Mapping) else tags
    encoded: List[Tuple[str, str]] = []
    for key, value in items:
        key = str(key)
        if not key or "=" in key:
            raise ValueError(f"invalid tag key: {key!r}")
        encoded.append(("tag", f"{key}={value}"))
    return encoded
