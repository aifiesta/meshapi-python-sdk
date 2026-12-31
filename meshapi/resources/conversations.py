"""/v1/conversations endpoints.

Stored conversations must be enabled for the organization. Calls made by an
organization without stored conversations answer 403.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from urllib.parse import quote

from .._conversations_types import (
    Conversation,
    ConversationCompactResult,
    ConversationDeleted,
    ConversationItemList,
    ConversationList,
    ConversationTurnClosed,
)


def _seg(value: str) -> str:
    return quote(str(value), safe="")


def _clean(values: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in values.items() if v is not None}


class ConversationsResource:
    """Synchronous access to stored conversations."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def create(
        self,
        *,
        items: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **extra: Any,
    ) -> Conversation:
        """Create a conversation (`POST /v1/conversations`)."""
        body = _clean({"items": items, "metadata": metadata, **extra})
        return Conversation.model_validate(self._http.request("POST", "/v1/conversations", json=body))

    def list(self, *, limit: Optional[int] = None, cursor: Optional[str] = None) -> ConversationList:
        """List conversations (`GET /v1/conversations`)."""
        params = _clean({"limit": limit, "cursor": cursor})
        return ConversationList.model_validate(self._http.request("GET", "/v1/conversations", params=params))

    def retrieve(self, conversation_id: str) -> Conversation:
        """Get one conversation (`GET /v1/conversations/{conversation_id}`)."""
        return Conversation.model_validate(
            self._http.request("GET", f"/v1/conversations/{_seg(conversation_id)}")
        )

    def delete(self, conversation_id: str) -> ConversationDeleted:
        """Delete a conversation (`DELETE /v1/conversations/{conversation_id}`)."""
        return ConversationDeleted.model_validate(
            self._http.request("DELETE", f"/v1/conversations/{_seg(conversation_id)}")
        )

    def list_items(
        self, conversation_id: str, *, limit: Optional[int] = None, cursor: Optional[str] = None
    ) -> ConversationItemList:
        """List items (`GET /v1/conversations/{conversation_id}/items`)."""
        params = _clean({"limit": limit, "cursor": cursor})
        return ConversationItemList.model_validate(
            self._http.request("GET", f"/v1/conversations/{_seg(conversation_id)}/items", params=params)
        )

    def add_items(self, conversation_id: str, *, items: List[Dict[str, Any]]) -> ConversationItemList:
        """Append items (`POST /v1/conversations/{conversation_id}/items`)."""
        return ConversationItemList.model_validate(
            self._http.request("POST", f"/v1/conversations/{_seg(conversation_id)}/items", json={"items": items})
        )

    def delete_items(self, conversation_id: str) -> ConversationDeleted:
        """Delete all items (`DELETE /v1/conversations/{conversation_id}/items`)."""
        return ConversationDeleted.model_validate(
            self._http.request("DELETE", f"/v1/conversations/{_seg(conversation_id)}/items")
        )

    def compact(self, conversation_id: str, **extra: Any) -> ConversationCompactResult:
        """Summarize older items (`POST /v1/conversations/{conversation_id}/compact`)."""
        return ConversationCompactResult.model_validate(
            self._http.request("POST", f"/v1/conversations/{_seg(conversation_id)}/compact", json=_clean(extra))
        )

    def close_turn(self, conversation_id: str, turn_id: str) -> ConversationTurnClosed:
        """Close a turn (`POST /v1/conversations/{conversation_id}/turns/{turn_id}/close`)."""
        path = f"/v1/conversations/{_seg(conversation_id)}/turns/{_seg(turn_id)}/close"
        return ConversationTurnClosed.model_validate(self._http.request("POST", path, json={}))


class AsyncConversationsResource:
    """Asynchronous access to stored conversations."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def create(
        self,
        *,
        items: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **extra: Any,
    ) -> Conversation:
        """Create a conversation (`POST /v1/conversations`)."""
        body = _clean({"items": items, "metadata": metadata, **extra})
        return Conversation.model_validate(await self._http.request("POST", "/v1/conversations", json=body))

    async def list(self, *, limit: Optional[int] = None, cursor: Optional[str] = None) -> ConversationList:
        """List conversations (`GET /v1/conversations`)."""
        params = _clean({"limit": limit, "cursor": cursor})
        return ConversationList.model_validate(await self._http.request("GET", "/v1/conversations", params=params))

    async def retrieve(self, conversation_id: str) -> Conversation:
        """Get one conversation (`GET /v1/conversations/{conversation_id}`)."""
        return Conversation.model_validate(
            await self._http.request("GET", f"/v1/conversations/{_seg(conversation_id)}")
        )

    async def delete(self, conversation_id: str) -> ConversationDeleted:
        """Delete a conversation (`DELETE /v1/conversations/{conversation_id}`)."""
        return ConversationDeleted.model_validate(
            await self._http.request("DELETE", f"/v1/conversations/{_seg(conversation_id)}")
        )

    async def list_items(
        self, conversation_id: str, *, limit: Optional[int] = None, cursor: Optional[str] = None
    ) -> ConversationItemList:
        """List items (`GET /v1/conversations/{conversation_id}/items`)."""
        params = _clean({"limit": limit, "cursor": cursor})
        return ConversationItemList.model_validate(
            await self._http.request("GET", f"/v1/conversations/{_seg(conversation_id)}/items", params=params)
        )

    async def add_items(self, conversation_id: str, *, items: List[Dict[str, Any]]) -> ConversationItemList:
        """Append items (`POST /v1/conversations/{conversation_id}/items`)."""
        return ConversationItemList.model_validate(
            await self._http.request(
                "POST", f"/v1/conversations/{_seg(conversation_id)}/items", json={"items": items}
            )
        )

    async def delete_items(self, conversation_id: str) -> ConversationDeleted:
        """Delete all items (`DELETE /v1/conversations/{conversation_id}/items`)."""
        return ConversationDeleted.model_validate(
            await self._http.request("DELETE", f"/v1/conversations/{_seg(conversation_id)}/items")
        )

    async def compact(self, conversation_id: str, **extra: Any) -> ConversationCompactResult:
        """Summarize older items (`POST /v1/conversations/{conversation_id}/compact`)."""
        return ConversationCompactResult.model_validate(
            await self._http.request(
                "POST", f"/v1/conversations/{_seg(conversation_id)}/compact", json=_clean(extra)
            )
        )

    async def close_turn(self, conversation_id: str, turn_id: str) -> ConversationTurnClosed:
        """Close a turn (`POST /v1/conversations/{conversation_id}/turns/{turn_id}/close`)."""
        path = f"/v1/conversations/{_seg(conversation_id)}/turns/{_seg(turn_id)}/close"
        return ConversationTurnClosed.model_validate(await self._http.request("POST", path, json={}))
