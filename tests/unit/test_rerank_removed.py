"""The rerank schemas are removed from the public API in v1.0.486.

`POST /v1/rerank` no longer documents its response shape, and the
`RerankResponse`, `RerankResult`, `RerankSpan` and `RerankUsage` schemas are
gone. The SDK must not export types for them.
"""

import pytest

import meshapi
from meshapi import _types

REMOVED = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED)
def test_removed_rerank_type_is_not_exported(name: str) -> None:
    assert name not in getattr(meshapi, "__all__", ())
    assert not hasattr(meshapi, name)


@pytest.mark.parametrize("name", REMOVED)
def test_removed_rerank_type_is_not_defined_in_types(name: str) -> None:
    assert not hasattr(_types, name)


def test_clients_expose_no_rerank_resource() -> None:
    assert not hasattr(meshapi.MeshAPI, "rerank")
    assert not hasattr(meshapi.AsyncMeshAPI, "rerank")
