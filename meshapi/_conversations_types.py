"""Pydantic models for conversations and memory bindings.

These models accept unknown fields so that new server-side fields do not
break parsing.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class _Open(BaseModel):
    model_config = ConfigDict(extra="allow")


# ---------------------------------------------------------------------------
# Conversations
# ---------------------------------------------------------------------------


class Conversation(_Open):
    """A stored conversation."""

    id: str
    object: Optional[str] = None
    created_at: Optional[Any] = None
    updated_at: Optional[Any] = None
    metadata: Optional[Dict[str, Any]] = None


class ConversationList(_Open):
    """A page of conversations returned by `GET /v1/conversations`."""

    data: List[Conversation] = Field(default_factory=list)
    has_more: Optional[bool] = None
    next_cursor: Optional[str] = None


class ConversationItem(_Open):
    """One item (message or event) stored in a conversation."""

    id: Optional[str] = None
    type: Optional[str] = None
    role: Optional[str] = None
    content: Optional[Any] = None
    turn_id: Optional[str] = None
    created_at: Optional[Any] = None


class ConversationItemList(_Open):
    """A page of items returned by `GET /v1/conversations/{conversation_id}/items`."""

    data: List[ConversationItem] = Field(default_factory=list)
    has_more: Optional[bool] = None
    next_cursor: Optional[str] = None


class ConversationDeleted(_Open):
    """Result of a conversation or item delete."""

    id: Optional[str] = None
    deleted: Optional[bool] = None


class ConversationCompactResult(_Open):
    """Result of `POST /v1/conversations/{conversation_id}/compact`."""


class ConversationTurnClosed(_Open):
    """Result of `POST /v1/conversations/{conversation_id}/turns/{turn_id}/close`."""


# ---------------------------------------------------------------------------
# Memory bindings
# ---------------------------------------------------------------------------


class MemoryBinding(_Open):
    """A memory bound to an org, team, project or key."""

    id: str
    memory_id: Optional[str] = None
    scope_type: Optional[str] = None
    scope_id: Optional[str] = None
    created_at: Optional[Any] = None


class MemoryBindingList(_Open):
    """Bindings returned by `GET /v1/memories/bindings`."""

    data: List[MemoryBinding] = Field(default_factory=list)


class MemoryBindingPreview(_Open):
    """Result of `POST /v1/memories/bindings/preview`."""


class MemoryBindingDeleted(_Open):
    """Result of `DELETE /v1/memories/bindings/{binding_id}`."""

    id: Optional[str] = None
    deleted: Optional[bool] = None


class MemoryCopyResult(_Open):
    """Result of `POST /v1/memories/{slug_or_id}/copy-to-org`."""


__all__ = [
    "Conversation",
    "ConversationList",
    "ConversationItem",
    "ConversationItemList",
    "ConversationDeleted",
    "ConversationCompactResult",
    "ConversationTurnClosed",
    "MemoryBinding",
    "MemoryBindingList",
    "MemoryBindingPreview",
    "MemoryBindingDeleted",
    "MemoryCopyResult",
]
