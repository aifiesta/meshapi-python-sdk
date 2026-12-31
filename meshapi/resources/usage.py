"""Usage endpoints: ``GET /v1/usage/spend-trend``."""

from __future__ import annotations

from typing import Any, Iterable, List, Mapping, Optional, Tuple, Union

__all__ = ["UsageResource", "AsyncUsageResource", "TagFilter"]

TagFilter = Union[Mapping[str, str], Iterable[str]]
"""Tag filter: a ``{key: value}`` mapping or an iterable of ``"key=value"`` strings."""

_SPEND_TREND_PATH = "/v1/usage/spend-trend"


def _tag_pairs(tag: Optional[TagFilter]) -> List[Tuple[str, str]]:
    if tag is None:
        return []
    if isinstance(tag, str):
        items: List[str] = [tag]
    elif isinstance(tag, Mapping):
        items = [f"{k}={v}" for k, v in tag.items()]
    else:
        items = list(tag)
    pairs: List[Tuple[str, str]] = []
    for item in items:
        if not isinstance(item, str) or "=" not in item or item.startswith("="):
            raise ValueError(f"tag filter must be 'key=value', got {item!r}")
        pairs.append(("tag", item))
    return pairs


def _build_params(tag: Optional[TagFilter], params: Mapping[str, Any]) -> List[Tuple[str, Any]]:
    out: List[Tuple[str, Any]] = [(k, v) for k, v in params.items() if v is not None]
    out.extend(_tag_pairs(tag))
    return out


class UsageResource:
    """Synchronous access to usage endpoints."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def spend_trend(self, *, tag: Optional[TagFilter] = None, **params: Any) -> Any:
        """Return the spend trend from ``GET /v1/usage/spend-trend``.

        Args:
            tag: Only count requests carrying every given tag. Pass a mapping
                (``{"team": "search"}``) or ``"key=value"`` strings. Each pair
                is sent as a repeated ``tag`` query parameter and pairs are
                combined with AND. The API answers 422 when request tags are
                not enabled for your account.
            **params: Other query parameters, passed through unchanged.
        """
        return self._http.get(_SPEND_TREND_PATH, params=_build_params(tag, params))


class AsyncUsageResource:
    """Asynchronous access to usage endpoints."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def spend_trend(self, *, tag: Optional[TagFilter] = None, **params: Any) -> Any:
        """Async variant of :meth:`UsageResource.spend_trend`."""
        return await self._http.get(_SPEND_TREND_PATH, params=_build_params(tag, params))
