"""/v1/usage/spend-trend"""

from __future__ import annotations

from typing import Any, List, Mapping, Optional, Tuple

from .._http import AsyncHttpClient, SyncHttpClient
from .._parameters import TagFilter, encode_tag_filters

_SPEND_TREND_PATH = "/v1/usage/spend-trend"


def _build_params(
    tags: Optional[TagFilter], extra_query: Optional[Mapping[str, Any]]
) -> List[Tuple[str, Any]]:
    params: List[Tuple[str, Any]] = []
    if extra_query:
        for key, value in extra_query.items():
            if value is not None:
                params.append((key, value))
    params.extend(encode_tag_filters(tags))
    return params


class UsageResource:
    """Synchronous access to usage analytics."""

    def __init__(self, http: SyncHttpClient) -> None:
        self._http = http

    def spend_trend(
        self,
        *,
        tags: Optional[TagFilter] = None,
        extra_query: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        """Get spend over time from ``GET /v1/usage/spend-trend``.

        Args:
            tags: Only count requests carrying every given tag, as a mapping
                or ``(key, value)`` pairs. Sent as repeated ``tag=key=value``.
            extra_query: Other query parameters to pass through unchanged.

        Returns:
            The decoded JSON response.

        Raises:
            MeshAPIError: A 422 is returned when tags are sent while request
                tagging is not enabled for your account.
        """
        return self._http.get(_SPEND_TREND_PATH, params=_build_params(tags, extra_query))


class AsyncUsageResource:
    """Asynchronous access to usage analytics."""

    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def spend_trend(
        self,
        *,
        tags: Optional[TagFilter] = None,
        extra_query: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        """Async variant of :meth:`UsageResource.spend_trend`."""
        return await self._http.get(_SPEND_TREND_PATH, params=_build_params(tags, extra_query))
