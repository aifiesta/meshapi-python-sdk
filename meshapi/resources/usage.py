"""Usage analytics: ``GET /v1/usage/spend-trend``."""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

__all__ = ["UsageResource", "AsyncUsageResource", "TagFilter"]

TagFilter = Union[Mapping[str, str], Sequence[str]]
"""Tag filter: a ``{key: value}`` mapping or a list of ``"key=value"`` strings."""

_SPEND_TREND_PATH = "/v1/usage/spend-trend"


def _tag_pairs(tag: Optional[TagFilter]) -> List[str]:
    if tag is None:
        return []
    if isinstance(tag, Mapping):
        return [f"{k}={v}" for k, v in tag.items()]
    if isinstance(tag, str):
        raise TypeError("tag must be a mapping or a list of 'key=value' strings")
    pairs: List[str] = []
    for item in tag:
        if "=" not in item:
            raise ValueError(f"tag filter {item!r} must be of the form 'key=value'")
        pairs.append(item)
    return pairs


def _build_spend_trend_params(
    tag: Optional[TagFilter] = None,
    **query: Any,
) -> List[Tuple[str, str]]:
    params: List[Tuple[str, str]] = []
    for key, value in query.items():
        if value is None:
            continue
        if isinstance(value, bool):
            value = "true" if value else "false"
        params.append((key, str(value)))
    for pair in _tag_pairs(tag):
        params.append(("tag", pair))
    return params


class UsageResource:
    """Synchronous usage analytics."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def spend_trend(
        self,
        *,
        tag: Optional[TagFilter] = None,
        **query: Any,
    ) -> Dict[str, Any]:
        """Get the spend trend, optionally filtered by request tags.

        Args:
            tag: Only count requests carrying every given tag (AND across
                pairs). Pass ``{"team": "search"}`` or ``["team=search"]``.
                Each pair is sent as a repeated ``tag=key=value`` parameter.
            **query: Other query parameters accepted by the endpoint.

        Returns:
            The decoded JSON response.

        Raises:
            MeshAPIError: A 422 is returned when tag filtering is not enabled
                for your organization; the chart is never silently unfiltered.
        """
        params = _build_spend_trend_params(tag, **query)
        return self._http.get(_SPEND_TREND_PATH, params=params)


class AsyncUsageResource:
    """Asynchronous usage analytics."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def spend_trend(
        self,
        *,
        tag: Optional[TagFilter] = None,
        **query: Any,
    ) -> Dict[str, Any]:
        """Get the spend trend, optionally filtered by request tags.

        See :meth:`UsageResource.spend_trend`.
        """
        params = _build_spend_trend_params(tag, **query)
        return await self._http.get(_SPEND_TREND_PATH, params=params)
