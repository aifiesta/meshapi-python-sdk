"""Guards for the removal of the rerank surface in API v1.0.507.

``POST /v1/rerank`` and its schemas (``RerankResponse``, ``RerankResult``,
``RerankSpan``, ``RerankUsage``) are no longer part of the public API. The SDK
must not expose them.
"""

import meshapi

REMOVED_TYPES = (
    "RerankResponse",
    "RerankResult",
    "RerankSpan",
    "RerankUsage",
)


def test_rerank_types_are_not_exported() -> None:
    for name in REMOVED_TYPES:
        assert not hasattr(meshapi, name), f"{name} should be removed"


def test_rerank_types_are_not_in_all() -> None:
    exported = getattr(meshapi, "__all__", [])
    for name in REMOVED_TYPES:
        assert name not in exported, f"{name} should not be in __all__"


def test_rerank_resource_classes_are_not_exported() -> None:
    assert not hasattr(meshapi, "RerankResource")
    assert not hasattr(meshapi, "AsyncRerankResource")


def test_clients_have_no_rerank_attribute() -> None:
    assert not hasattr(meshapi.MeshAPI, "rerank")
    assert not hasattr(meshapi.AsyncMeshAPI, "rerank")
