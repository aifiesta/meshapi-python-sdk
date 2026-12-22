"""Guard tests for the removal of the rerank surface.

As of API v1.0.504, ``POST /v1/rerank`` is no longer part of the public
contract. The ``RerankResponse``, ``RerankResult``, ``RerankSpan`` and
``RerankUsage`` schemas are removed as well. The SDK must not expose a
rerank resource or any of those types.
"""

from __future__ import annotations

import importlib

import pytest

import meshapi

REMOVED_TYPES = (
    "RerankResponse",
    "RerankResult",
    "RerankSpan",
    "RerankUsage",
    "RerankRequest",
)


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_defined_in_types_module(name: str) -> None:
    types_module = importlib.import_module("meshapi._types")
    assert not hasattr(types_module, name)


def test_rerank_resource_module_does_not_exist() -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("meshapi.resources.rerank")


@pytest.mark.parametrize("client_name", ["MeshAPI", "AsyncMeshAPI"])
def test_clients_have_no_rerank_attribute(client_name: str) -> None:
    client_cls = getattr(meshapi, client_name)
    assert not hasattr(client_cls, "rerank")


@pytest.mark.parametrize("name", ["RerankResource", "AsyncRerankResource"])
def test_rerank_resource_classes_are_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", ())
