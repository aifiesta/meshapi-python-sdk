"""Usage resource: ``GET /v1/usage/spend-trend``."""

from __future__ import annotations

from typing import Any, List, Mapping, Optional, Sequence, Tuple, Union

from pydantic import BaseModel, ConfigDict

__all__ = [
    "SpendTrendResponse",
    "TagFilter",
    "build_spend_trend_params",
    "UsageResource",
    "AsyncUsageResource",
]

_SPEND_TREND_PATH = "/v1/usage/spend-trend"

TagFilter = Union[Mapping[str, str], Sequence[str], Sequence[Tuple[str, str]]]


class SpendTrendResponse(BaseModel):
    """Response of ``GET /v1/usage/spend-trend``. Unknown fields are kept as-is."""

    model_config = ConfigDict(extra="allow")


def _tag_pairs(tag: TagFilter) -> List[Tuple[str, str]]:
    if isinstance(tag, Mapping):
        items: List[Tuple[str, str]] = [(str(k), str(v)) for k, v in tag.items()]
    elif isinstance(tag, str):
        raise TypeError("tag must be a mapping or a sequence, not a single string")
    else:
        items = []
        for entry in tag:
            if isinstance(entry, str):
                if "=" not in entry:
                    raise ValueError(f"tag filter {entry!r} must be in key=value form")
                key, value = entry.split("=", 1)
                items.append((key, value))
            else:
                key, value = entry
                items.append((str(key), str(value)))
    for key, _ in items:
        if not key or "=" in key:
            raise ValueError(f"invalid tag key {key!r}")
    return items


def _format_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def build_spend_trend_params(
    *, tag: Optional[TagFilter] = None, extra: Optional[Mapping[str, Any]] = None
) -> List[Tuple[str, str]]:
    """Build the query string for ``GET /v1/usage/spend-trend``.

    Each tag pair becomes one repeated ``tag=key=value`` parameter. ``None``
    values in ``extra`` are dropped.
    """
    params: List[Tuple[str, str]] = []
    for name, value in (extra or {}).items():
        if value is None:
            continue
        params.append((name, _format_value(value)))
    if tag is not None:
        for key, value in _tag_pairs(tag):
            params.append(("tag", f"{key}={value}"))
    return params


class UsageResource:
    """Synchronous access to usage endpoints."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def spend_trend(self, *, tag: Optional[TagFilter] = None, **params: Any) -> SpendTrendResponse:
        """Get the spend trend, optionally filtered by request tags.

        Args:
            tag: Tag filters as a mapping (``{"env": "prod"}``), ``"key=value"``
                strings or ``(key, value)`` pairs. Multiple pairs are ANDed.
            **params: Other query parameters passed through unchanged.

        The API answers 422 when tag filtering is not enabled for the caller,
        rather than returning an unfiltered trend.
        """
        query = build_spend_trend_params(tag=tag, extra=params)
        data = self._http.get(_SPEND_TREND_PATH, params=query)
        return SpendTrendResponse.model_validate(data)


class AsyncUsageResource:
    """Asynchronous access to usage endpoints."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def spend_trend(
        self, *, tag: Optional[TagFilter] = None, **params: Any
    ) -> SpendTrendResponse:
        """Get the spend trend, optionally filtered by request tags.

        See :meth:`UsageResource.spend_trend` for the arguments.
        """
        query = build_spend_trend_params(tag=tag, extra=params)
        data = await self._http.get(_SPEND_TREND_PATH, params=query)
        return SpendTrendResponse.model_validate(data)
