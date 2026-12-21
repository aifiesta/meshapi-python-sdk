"""The rerank surface is removed from the public API as of spec v1.0.500.

`POST /v1/rerank` no longer exists, and the `RerankResponse`, `RerankResult`,
`RerankSpan` and `RerankUsage` schemas are gone. The SDK must not expose any
of them.
"""

import importlib.util

import pytest

import meshapi

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_defined(name: str) -> None:
    from meshapi import _types

    assert not hasattr(_types, name)


def test_rerank_resource_module_is_absent() -> None:
    assert importlib.util.find_spec("meshapi.resources.rerank") is None


@pytest.mark.parametrize("client_cls_name", ["MeshAPI", "AsyncMeshAPI"])
def test_clients_have_no_rerank_resource(client_cls_name: str) -> None:
    client_cls = getattr(meshapi, client_cls_name)
    assert not hasattr(client_cls, "rerank")
    for resource_name in ("RerankResource", "AsyncRerankResource"):
        assert not hasattr(meshapi, resource_name)
