"""Helpers for the repeated ``tag`` filter on usage endpoints.

``GET /v1/usage/spend-trend`` accepts a repeated ``tag=key=value`` query
parameter. Pairs are combined with AND. The API answers 422 when request
tags are not enabled for the organization.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Optional, Tuple, Union

__all__ = ["TagFilter", "encode_tag_filter", "spend_trend_params"]

TagFilter = Union[Mapping[str, str], Iterable[Tuple[str, str]], Iterable[str]]
"""A mapping, ``(key, value)`` pairs, or pre-encoded ``"key=value"`` strings."""


def _pair(key: str, value: str) -> str:
    key = str(key)
    if not key or "=" in key:
        raise ValueError(f"invalid tag key: {key!r}")
    return f"{key}={value}"


def encode_tag_filter(tags: Optional[TagFilter]) -> List[str]:
    """Encode a tag filter as a list of ``"key=value"`` strings."""
    if tags is None:
        return []
    if isinstance(tags, Mapping):
        return [_pair(k, v) for k, v in tags.items()]
    out: List[str] = []
    for item in tags:
        if isinstance(item, str):
            key, sep, value = item.partition("=")
            if not sep:
                raise ValueError(f"tag must be 'key=value': {item!r}")
            out.append(_pair(key, value))
        else:
            key, value = item
            out.append(_pair(key, value))
    return out


def spend_trend_params(
    tags: Optional[TagFilter] = None,
    **params: Union[str, int, None],
) -> List[Tuple[str, str]]:
    """Build query params for ``GET /v1/usage/spend-trend``.

    Returns a list of tuples so ``tag`` repeats once per pair. ``None``
    values in ``params`` are dropped.
    """
    query: List[Tuple[str, str]] = [
        (k, str(v)) for k, v in params.items() if v is not None
    ]
    query.extend(("tag", t) for t in encode_tag_filter(tags))
    return query
