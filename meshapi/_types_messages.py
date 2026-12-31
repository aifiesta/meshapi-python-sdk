"""Pydantic models for Anthropic-style `/v1/messages` content blocks.

This module holds content block types added to the `AnthropicMessage.content`
union. Import them from `meshapi` once they are re-exported in `__init__.py`.
"""

from __future__ import annotations

from typing import Any, Dict, Literal

from pydantic import BaseModel, ConfigDict

__all__ = ["RedactedThinkingBlock", "is_redacted_thinking_block"]


# ---------------------------------------------------------------------------
# Messages: redacted thinking block
# ---------------------------------------------------------------------------


class RedactedThinkingBlock(BaseModel):
    """A `redacted_thinking` content block in an `AnthropicMessage`.

    Claude returns this block when part of its reasoning is encrypted. Send it
    back unchanged, in its original position, in the next assistant turn so a
    tool-using conversation keeps its reasoning between steps.

    Attributes:
        type: Always ``"redacted_thinking"``.
        data: The opaque, encrypted reasoning payload. Do not modify it.

    Example:
        >>> block = RedactedThinkingBlock(data="EmwKAhgBEgy...")
        >>> block.model_dump()
        {'type': 'redacted_thinking', 'data': 'EmwKAhgBEgy...'}
    """

    model_config = ConfigDict(extra="allow")

    type: Literal["redacted_thinking"] = "redacted_thinking"
    data: str


def is_redacted_thinking_block(block: Any) -> bool:
    """Return ``True`` if ``block`` is a redacted thinking block.

    Accepts either a :class:`RedactedThinkingBlock` instance or a raw dict as
    found in a parsed `/v1/messages` response.
    """
    if isinstance(block, RedactedThinkingBlock):
        return True
    if isinstance(block, dict):
        raw: Dict[str, Any] = block
        return raw.get("type") == "redacted_thinking"
    return getattr(block, "type", None) == "redacted_thinking"
