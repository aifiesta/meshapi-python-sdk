"""The rerank surface is removed from the API.

``POST /v1/rerank`` no longer exists, and the ``RerankResponse``,
``RerankResult``, ``RerankSpan`` and ``RerankUsage`` schemas are gone. The SDK
must not export any of them.
"""

from __future__ import annotations

import pytest

import meshapi
from meshapi import _types

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_removed_type_is_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_removed_type_is_not_modelled(name: str) -> None:
    assert not hasattr(_types, name)


def test_no_rerank_resource_module() -> None:
    with pytest.raises(ImportError):
        __import__("meshapi.resources.rerank")


@pytest.mark.parametrize("client_name", ("MeshAPI", "AsyncMeshAPI"))
def test_clients_expose_no_rerank_attribute(client_name: str) -> None:
    client_cls = getattr(meshapi, client_name)
    assert not hasattr(client_cls, "rerank")
