"""The rerank surface is removed as of spec v1.0.532.

``POST /v1/rerank`` and its ``RerankResponse``, ``RerankResult``, ``RerankSpan``
and ``RerankUsage`` schemas are no longer part of the public API, so the SDK
must not export them or expose a ``rerank`` resource.
"""

from __future__ import annotations

import pytest

import meshapi
from meshapi import _types

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())
    assert not hasattr(_types, name)


def test_clients_have_no_rerank_resource() -> None:
    client = meshapi.MeshAPI(api_key="rsk_test")
    async_client = meshapi.AsyncMeshAPI(api_key="rsk_test")

    assert not hasattr(client, "rerank")
    assert not hasattr(async_client, "rerank")
