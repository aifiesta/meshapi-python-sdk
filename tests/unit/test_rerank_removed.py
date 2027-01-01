"""The rerank surface is removed from the API and from the SDK.

``POST /v1/rerank`` and the ``RerankResponse``, ``RerankResult``,
``RerankSpan`` and ``RerankUsage`` schemas are no longer part of the public
spec, so the SDK must not export them or expose a ``rerank`` resource.
"""

from __future__ import annotations

import pytest

import meshapi

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())


def test_clients_have_no_rerank_resource() -> None:
    client = meshapi.MeshAPI(token="rsk_test", base_url="http://localhost:8000")
    assert not hasattr(client, "rerank")


def test_async_client_has_no_rerank_resource() -> None:
    client = meshapi.AsyncMeshAPI(token="rsk_test", base_url="http://localhost:8000")
    assert not hasattr(client, "rerank")
