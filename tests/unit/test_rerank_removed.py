"""Unit tests confirming the rerank surface is removed (spec v1.0.485).

``RerankResponse``, ``RerankResult``, ``RerankSpan`` and ``RerankUsage`` are
no longer part of the public API, and ``POST /v1/rerank`` is no longer
documented.
"""

from __future__ import annotations

import pytest

import meshapi
from meshapi import _types

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_type_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", [])


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_type_not_defined(name: str) -> None:
    assert not hasattr(_types, name)


@pytest.mark.parametrize("client_cls", [meshapi.MeshAPI, meshapi.AsyncMeshAPI])
def test_client_has_no_rerank_resource(client_cls: type) -> None:
    assert not hasattr(client_cls, "rerank")
