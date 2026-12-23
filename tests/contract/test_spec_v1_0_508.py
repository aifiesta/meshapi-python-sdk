"""Contract checks for API spec v1.0.508.

In v1.0.508 the API removes `POST /v1/rerank` together with the
`RerankResponse`, `RerankResult`, `RerankSpan` and `RerankUsage` schemas.
The SDK must not expose a rerank surface or any of those types.
"""

import importlib.util

import meshapi

REMOVED_TYPES = (
    "RerankResponse",
    "RerankResult",
    "RerankSpan",
    "RerankUsage",
)


def test_rerank_types_are_not_exported() -> None:
    for name in REMOVED_TYPES:
        assert not hasattr(meshapi, name), f"{name} was removed from the API and must not be exported"
        assert name not in getattr(meshapi, "__all__", ()), f"{name} must not be listed in __all__"


def test_rerank_types_are_not_defined_in_types_module() -> None:
    from meshapi import _types

    for name in REMOVED_TYPES:
        assert not hasattr(_types, name), f"{name} was removed from the API and must not be defined"


def test_rerank_resource_module_does_not_exist() -> None:
    assert importlib.util.find_spec("meshapi.resources.rerank") is None


def test_clients_do_not_expose_rerank() -> None:
    assert not hasattr(meshapi.MeshAPI, "rerank")
    assert not hasattr(meshapi.AsyncMeshAPI, "rerank")
