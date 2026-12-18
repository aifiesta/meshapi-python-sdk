"""The rerank surface is removed from the public API as of v1.0.488.

`POST /v1/rerank` no longer exists, and the `RerankResponse`, `RerankResult`,
`RerankSpan` and `RerankUsage` schemas are gone. The SDK must not expose them.
"""

import importlib

import pytest

import meshapi

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage", "RerankRequest")


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_exported(name: str) -> None:
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", [])


@pytest.mark.parametrize("name", REMOVED_TYPES)
def test_rerank_types_are_not_defined(name: str) -> None:
    types_module = importlib.import_module("meshapi._types")
    assert not hasattr(types_module, name)


def test_rerank_resource_is_not_exported() -> None:
    for name in ("RerankResource", "AsyncRerankResource"):
        assert not hasattr(meshapi, name)


def test_rerank_resource_module_is_absent() -> None:
    with pytest.raises(ImportError):
        importlib.import_module("meshapi.resources.rerank")
