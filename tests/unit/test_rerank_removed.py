"""The rerank surface is removed from the API as of v1.0.503.

`POST /v1/rerank` no longer exists, and the `RerankResponse`, `RerankResult`,
`RerankSpan` and `RerankUsage` schemas are gone. These tests make sure the SDK
does not expose a rerank resource or rerank types.
"""

import importlib.util

import meshapi
from meshapi import _types

REMOVED_TYPES = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


def test_rerank_types_not_exported() -> None:
    exported = set(getattr(meshapi, "__all__", ()))
    for name in REMOVED_TYPES:
        assert name not in exported
        assert not hasattr(meshapi, name)


def test_rerank_types_not_defined() -> None:
    for name in REMOVED_TYPES:
        assert not hasattr(_types, name)


def test_rerank_resource_module_absent() -> None:
    assert importlib.util.find_spec("meshapi.resources.rerank") is None


def test_rerank_resource_classes_not_exported() -> None:
    for name in ("RerankResource", "AsyncRerankResource"):
        assert not hasattr(meshapi, name)
