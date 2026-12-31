"""Unit tests for the spec v1.0.529 changes.

- ``ErrorDetail`` gains two optional fields: ``param_reason`` and
  ``accepted_values``. A 422 can now say why a parameter was refused and,
  for closed sets, which values the API accepts.
- The rerank models (``RerankResponse``, ``RerankResult``, ``RerankSpan``,
  ``RerankUsage``) are removed from the public surface.
"""

from __future__ import annotations

import pytest

import meshapi
from meshapi import _types


def _error_detail_cls():
    cls = getattr(_types, "ErrorDetail", None)
    if cls is None:
        pytest.fail("meshapi._types.ErrorDetail is missing")
    return cls


def test_error_detail_parses_param_reason_and_accepted_values() -> None:
    ErrorDetail = _error_detail_cls()
    detail = ErrorDetail.model_validate(
        {
            "message": "Unsupported aspect ratio.",
            "type": "invalid_request_error",
            "code": "invalid_parameter",
            "param": "ratio",
            "param_reason": "not_in_accepted_values",
            "accepted_values": ["16:9", "9:16", "1:1"],
        }
    )
    assert detail.param_reason == "not_in_accepted_values"
    assert detail.accepted_values == ["16:9", "9:16", "1:1"]


def test_error_detail_new_fields_are_optional() -> None:
    ErrorDetail = _error_detail_cls()
    detail = ErrorDetail.model_validate(
        {"message": "Bad request.", "type": "invalid_request_error"}
    )
    assert detail.param_reason is None
    assert detail.accepted_values is None


def test_error_detail_accepts_non_string_accepted_values() -> None:
    ErrorDetail = _error_detail_cls()
    detail = ErrorDetail.model_validate(
        {
            "message": "Unsupported value.",
            "param": "generate_audio",
            "param_reason": "not_in_accepted_values",
            "accepted_values": [True, False],
        }
    )
    assert detail.accepted_values == [True, False]


@pytest.mark.parametrize(
    "name", ["RerankResponse", "RerankResult", "RerankSpan", "RerankUsage"]
)
def test_rerank_models_are_removed(name: str) -> None:
    assert not hasattr(_types, name)
    assert not hasattr(meshapi, name)
    assert name not in getattr(meshapi, "__all__", [])
