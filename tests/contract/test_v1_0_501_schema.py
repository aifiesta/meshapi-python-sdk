"""Contract checks for API spec v1.0.501.

This release removes the rerank surface (`POST /v1/rerank` and the
`RerankResponse`, `RerankResult`, `RerankSpan` and `RerankUsage` schemas).
These tests make sure the SDK does not expose a rerank resource or rerank
types, so callers are not offered an operation the API no longer serves.
"""

from __future__ import annotations

import pytest

import meshapi


REMOVED_RERANK_TYPES = (
    "RerankResponse",
    "RerankResult",
    "RerankSpan",
    "RerankUsage",
)


@pytest.mark.parametrize("name", REMOVED_RERANK_TYPES)
def test_rerank_types_are_not_exported(name: str) -> None:
    """Removed rerank schemas are not part of the public package."""
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())


@pytest.mark.parametrize("name", REMOVED_RERANK_TYPES)
def test_rerank_types_are_not_defined_in_types_module(name: str) -> None:
    """Removed rerank schemas are not defined in the models module."""
    from meshapi import _types

    assert not hasattr(_types, name)


def test_sync_client_has_no_rerank_resource() -> None:
    """`MeshAPI` does not offer a `rerank` resource."""
    assert not hasattr(meshapi.MeshAPI, "rerank")


def test_async_client_has_no_rerank_resource() -> None:
    """`AsyncMeshAPI` does not offer a `rerank` resource."""
    assert not hasattr(meshapi.AsyncMeshAPI, "rerank")
