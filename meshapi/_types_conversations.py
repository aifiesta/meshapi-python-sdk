"""Pydantic models for stored conversations and memory bindings.

These models mirror the public API schemas added in spec v1.0.523. Unknown
fields are kept (``extra="allow"``) so newer server fields stay readable on
older SDK versions.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


# ---------------------------------------------------------------------------
# Conversations
# ---------------------------------------------------------------------------


class Conversation(_Model):
    """A stored conversation. Pass its ``id`` as ``conversation`` on chat,
    Responses or Messages requests to continue it."""

    id: str
    object: Optional[str] = None
    created_at: Optional[Any] = None
    updated_at: Optional[Any] = None
    metadata: Optional[Dict[str, Any]] = None


class ConversationList(_Model):
    """A page of conversations returned by ``GET /v1/conversations``."""

    object: Optional[str] = None
    data: List[Conversation] = []
    has_more: Optional[bool] = None
    first_id: Optional[str] = None
    last_id: Optional[str] = None


class ConversationDeleted(_Model):
    """Result of deleting a conversation."""

    id: Optional[str] = None
    object: Optional[str] = None
    deleted: Optional[bool] = None


class ConversationItem(_Model):
    """One item (message or other content) stored in a conversation."""

    id: Optional[str] = None
    type: Optional[str] = None
    role: Optional[str] = None
    content: Optional[Any] = None
    created_at: Optional[Any] = None


class ConversationItemList(_Model):
    """A page of items returned by ``GET /v1/conversations/{id}/items``."""

    object: Optional[str] = None
    data: List[ConversationItem] = []
    has_more: Optional[bool] = None
    first_id: Optional[str] = None
    last_id: Optional[str] = None


# ---------------------------------------------------------------------------
# Memory bindings
# ---------------------------------------------------------------------------


class MemoryBinding(_Model):
    """A binding that attaches a memory to an org, team, project or key."""

    id: str
    object: Optional[str] = None
    memory_id: Optional[str] = None
    created_at: Optional[Any] = None


class MemoryBindingList(_Model):
    """Response of ``GET /v1/memories/bindings``."""

    object: Optional[str] = None
    data: List[MemoryBinding] = []
    has_more: Optional[bool] = None


class MemoryBindingPreview(_Model):
    """Response of ``POST /v1/memories/bindings/preview``. The exact shape is
    kept open; read fields as attributes or via ``model_dump()``."""


class MemoryCopyResult(_Model):
    """Response of ``POST /v1/memories/{slug_or_id}/copy-to-org``."""

    id: Optional[str] = None


__all__ = [
    "Conversation",
    "ConversationList",
    "ConversationDeleted",
    "ConversationItem",
    "ConversationItemList",
    "MemoryBinding",
    "MemoryBindingList",
    "MemoryBindingPreview",
    "MemoryCopyResult",
]
