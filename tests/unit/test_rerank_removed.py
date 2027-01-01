"""The rerank surface is removed from the API as of spec v1.0.534.

`POST /v1/rerank` and its schemas (`RerankResponse`, `RerankResult`,
`RerankSpan`, `RerankUsage`) no longer exist, so the SDK must not expose them.
"""

import meshapi
from meshapi import _types

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


def test_rerank_types_are_not_exported() -> None:
    for name in REMOVED_TYPES:
        assert not hasattr(meshapi, name), f"{name} should be removed from meshapi"
        assert name not in getattr(meshapi, "__all__", ()), f"{name} still listed in __all__"


def test_rerank_types_are_not_defined() -> None:
    for name in REMOVED_TYPES:
        assert not hasattr(_types, name), f"{name} should be removed from meshapi._types"


def test_clients_have_no_rerank_resource() -> None:
    sync_client = meshapi.MeshAPI(api_key="rsk_test", base_url="http://localhost:8000")
    async_client = meshapi.AsyncMeshAPI(api_key="rsk_test", base_url="http://localhost:8000")
    assert not hasattr(sync_client, "rerank")
    assert not hasattr(async_client, "rerank")
