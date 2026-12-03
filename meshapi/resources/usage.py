"""Usage endpoints: ``/v1/usage``."""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

TagFilter = Union[Mapping[str, str], Sequence[str]]
"""Tag filter: a ``{key: value}`` mapping or ``"key=value"`` strings."""

_SPEND_TREND_PATH = "/v1/usage/spend-trend"


def _encode_tags(tags: Optional[TagFilter]) -> List[Tuple[str, str]]:
    """Encode a tag filter as repeated ``tag=key=value`` query pairs."""
    if not tags:
        return []
    if isinstance(tags, Mapping):
        pairs = [f"{k}={v}" for k, v in tags.items()]
    elif isinstance(tags, str):
        pairs = [tags]
    else:
        pairs = list(tags)
    out: List[Tuple[str, str]] = []
    for pair in pairs:
        key, sep, _ = pair.partition("=")
        if not sep or not key:
            raise ValueError(f"tag filter must be 'key=value', got {pair!r}")
        out.append(("tag", pair))
    return out


def _build_params(
    params: Optional[Mapping[str, Any]], tags: Optional[TagFilter]
) -> List[Tuple[str, Any]]:
    query: List[Tuple[str, Any]] = [
        (k, v) for k, v in (params or {}).items() if v is not None
    ]
    query.extend(_encode_tags(tags))
    return query


class UsageResource:
    """Synchronous access to usage endpoints."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def spend_trend(
        self,
        *,
        tags: Optional[TagFilter] = None,
        params: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Return spend over time from ``GET /v1/usage/spend-trend``.

        Args:
            tags: Only count requests carrying every given tag (AND across
                pairs). Sent as repeated ``tag=key=value`` query parameters.
                The API returns 422 when request tagging is not enabled.
            params: Other query parameters, passed through unchanged.

        Returns:
            The decoded JSON response.
        """
        return self._http.get(_SPEND_TREND_PATH, params=_build_params(params, tags))


class AsyncUsageResource:
    """Asynchronous access to usage endpoints."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def spend_trend(
        self,
        *,
        tags: Optional[TagFilter] = None,
        params: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Async variant of :meth:`UsageResource.spend_trend`."""
        return await self._http.get(
            _SPEND_TREND_PATH, params=_build_params(params, tags)
        )


__all__ = ["AsyncUsageResource", "TagFilter", "UsageResource"]
