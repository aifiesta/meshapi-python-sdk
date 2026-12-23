"""Guards for spec v1.0.510: the rerank surface is not part of the public API.

The ``RerankResponse``, ``RerankResult``, ``RerankSpan`` and ``RerankUsage``
schemas and the ``POST /v1/rerank`` operation's documented responses were
removed from the public spec. The SDK must not expose rerank types or a
rerank resource.
"""

from __future__ import annotations

import importlib.util

import pytest

import meshapi

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_removed_rerank_type_is_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_removed_rerank_type_is_not_defined_in_types(name: str) -> None:
    from meshapi import _types

    assert not hasattr(_types, name)


def test_no_rerank_resource_module() -> None:
    assert importlib.util.find_spec("meshapi.resources.rerank") is None


@pytest.mark.parametrize("client_cls_name", ["MeshAPI", "AsyncMeshAPI"])
def test_client_classes_do_not_declare_rerank(client_cls_name: str) -> None:
    client_cls = getattr(meshapi, client_cls_name)
    assert "rerank" not in vars(client_cls)
