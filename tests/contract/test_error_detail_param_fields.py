"""Contract tests for spec v1.0.528.

- ``ErrorDetail`` gains two optional fields, ``param_reason`` and
  ``accepted_values``, which name why a parameter was rejected and, for
  closed sets, which values the API accepts.
- The rerank schemas (``RerankResponse``, ``RerankResult``, ``RerankSpan``,
  ``RerankUsage``) are removed from the public contract.
"""

from __future__ import annotations

import meshapi
from meshapi._types import ErrorDetail


def test_error_detail_parses_param_reason_and_accepted_values() -> None:
    payload = {
        "message": "Unsupported aspect ratio.",
        "type": "invalid_request_error",
        "code": "invalid_parameter",
        "param": "ratio",
        "param_reason": "unsupported_value",
        "accepted_values": ["16:9", "9:16", "1:1"],
    }

    detail = ErrorDetail.model_validate(payload)

    assert detail.param == "ratio"
    assert detail.param_reason == "unsupported_value"
    assert detail.accepted_values == ["16:9", "9:16", "1:1"]


def test_error_detail_new_fields_are_optional() -> None:
    detail = ErrorDetail.model_validate(
        {"message": "Bad request.", "type": "invalid_request_error"}
    )

    assert detail.param_reason is None
    assert detail.accepted_values is None


def test_error_detail_round_trips_new_fields() -> None:
    detail = ErrorDetail.model_validate(
        {
            "message": "Unsupported resolution.",
            "type": "invalid_request_error",
            "param": "resolution",
            "param_reason": "unsupported_value",
            "accepted_values": ["720p", "1080p"],
        }
    )

    dumped = detail.model_dump(exclude_none=True)

    assert dumped["param_reason"] == "unsupported_value"
    assert dumped["accepted_values"] == ["720p", "1080p"]


def test_rerank_types_are_not_exported() -> None:
    for name in ("RerankResponse", "RerankResult", "RerankSpan", "RerankUsage"):
        assert not hasattr(meshapi, name), f"{name} should be removed"
        assert name not in getattr(meshapi, "__all__", [])
