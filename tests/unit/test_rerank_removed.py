"""The rerank schemas are no longer part of the public contract (v1.0.487).

`RerankResponse`, `RerankResult`, `RerankSpan` and `RerankUsage` were removed
from the API, and `POST /v1/rerank` no longer documents a 404 response. The
SDK must not export any of these types.
"""

import meshapi
from meshapi import _types

REMOVED = ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage")


def test_rerank_types_are_not_exported_from_the_package():
    for name in REMOVED:
        assert not hasattr(meshapi, name), f"{name} should be removed from meshapi"


def test_rerank_types_are_not_in_all():
    exported = set(getattr(meshapi, "__all__", ()))
    for name in REMOVED:
        assert name not in exported, f"{name} should be removed from meshapi.__all__"


def test_rerank_types_are_not_defined_in_types_module():
    for name in REMOVED:
        assert not hasattr(_types, name), f"{name} should be removed from meshapi._types"
