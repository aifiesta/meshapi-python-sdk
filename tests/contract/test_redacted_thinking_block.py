"""Contract tests for the `redacted_thinking` content block."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from meshapi._types_messages import RedactedThinkingBlock, is_redacted_thinking_block

FIXTURE = {"type": "redacted_thinking", "data": "EmwKAhgBEgyopaque"}


def test_parses_fixture() -> None:
    block = RedactedThinkingBlock.model_validate(FIXTURE)
    assert block.type == "redacted_thinking"
    assert block.data == "EmwKAhgBEgyopaque"


def test_round_trips_unchanged() -> None:
    block = RedactedThinkingBlock.model_validate(FIXTURE)
    assert block.model_dump() == FIXTURE


def test_type_defaults() -> None:
    assert RedactedThinkingBlock(data="x").type == "redacted_thinking"


def test_rejects_other_type() -> None:
    with pytest.raises(ValidationError):
        RedactedThinkingBlock.model_validate({"type": "thinking", "data": "x"})


def test_requires_data() -> None:
    with pytest.raises(ValidationError):
        RedactedThinkingBlock.model_validate({"type": "redacted_thinking"})


def test_keeps_unknown_fields() -> None:
    block = RedactedThinkingBlock.model_validate({**FIXTURE, "extra": 1})
    assert block.model_dump()["extra"] == 1


def test_detection_helper() -> None:
    assert is_redacted_thinking_block(FIXTURE)
    assert is_redacted_thinking_block(RedactedThinkingBlock(data="x"))
    assert not is_redacted_thinking_block({"type": "text", "text": "hi"})
