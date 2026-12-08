"""Contract checks for the fields added in API spec v1.0.456.

The gateway now returns:

- ``supported_parameters`` on each model from ``GET /v1/models`` and on each
  provider row of a model.
- ``source`` on usage events, plus a matching ``source`` filter on usage queries.
- ``parameter_error`` on error details.

These checks confirm the SDK models declare the new fields, so values from the
API are kept instead of being dropped during parsing. Every field is optional,
so older responses without them still parse.

Each check skips if the SDK does not ship the type under any of its expected
names.
"""

from __future__ import annotations

from typing import Iterable, Type

import pytest
from pydantic import BaseModel

from meshapi import _types


def _resolve(names: Iterable[str]) -> Type[BaseModel]:
    """Return the first SDK model class found under one of ``names``."""
    for name in names:
        cls = getattr(_types, name, None)
        if isinstance(cls, type) and issubclass(cls, BaseModel):
            return cls
    pytest.skip("SDK type not present: one of " + ", ".join(names))
    raise AssertionError("unreachable")


def _assert_optional_field(cls: Type[BaseModel], field: str) -> None:
    assert field in cls.model_fields, f"{cls.__name__} is missing `{field}`"
    assert not cls.model_fields[field].is_required(), (
        f"{cls.__name__}.{field} must be optional so older responses still parse"
    )


@pytest.mark.parametrize(
    "names, field",
    [
        (("Model", "ModelOut"), "supported_parameters"),
        (("ModelProvider", "ModelProviderOut"), "supported_parameters"),
        (("UsageEvent", "UsageEventOut"), "source"),
        (("UsageFilter",), "source"),
        (("ErrorDetail",), "parameter_error"),
    ],
)
def test_new_field_is_declared_and_optional(names, field):
    cls = _resolve(names)
    _assert_optional_field(cls, field)
