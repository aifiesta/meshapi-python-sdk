"""/v1/conversations: stored conversations and their items."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from .._types_conversations import (
    Conversation,
    ConversationDeleted,
    ConversationItem,
    ConversationItemList,
    ConversationList,
)


def _seg(value: str) -> str:
    if not value:
        raise ValueError("path parameter must be a non-empty string")
    return quote(str(value), safe="")


def _params(**kwargs: Any) -> Dict[str, Any]:
    return {k: v for k, v in kwargs.items() if v is not None}


def _parse_item(data: Any) -> Any:
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        return ConversationItemList.model_validate(data)
    return ConversationItem.model_validate(data or {})


class ConversationItemsResource:
    """Items inside a stored conversation."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list(
        self,
        conversation_id: str,
        *,
        limit: Optional[int] = None,
        after: Optional[str] = None,
        order: Optional[str] = None,
    ) -> ConversationItemList:
        """List the items of a conversation (``GET /v1/conversations/{id}/items``)."""
        data = self._http.request(
            "GET",
            f"/v1/conversations/{_seg(conversation_id)}/items",
            params=_params(limit=limit, after=after, order=order),
        )
        return ConversationItemList.model_validate(data)

    def create(self, conversation_id: str, **body: Any) -> Any:
        """Add items to a conversation (``POST /v1/conversations/{id}/items``).

        Keyword arguments are sent as the JSON body, for example ``items=[...]``.
        """
        data = self._http.request(
            "POST", f"/v1/conversations/{_seg(conversation_id)}/items", json=body
        )
        return _parse_item(data)

    def delete(self, conversation_id: str, **body: Any) -> Any:
        """Delete items from a conversation (``DELETE /v1/conversations/{id}/items``)."""
        return self._http.request(
            "DELETE",
            f"/v1/conversations/{_seg(conversation_id)}/items",
            json=body or None,
        )


class ConversationsResource:
    """Create, read, compact and delete stored conversations.

    Continue a conversation by passing its id as ``conversation`` on
    ``client.chat.completions.create``, ``client.responses.create`` or Messages.
    """

    def __init__(self, http: Any) -> None:
        self._http = http
        self.items = ConversationItemsResource(http)

    def create(self, **body: Any) -> Conversation:
        """Create a conversation (``POST /v1/conversations``)."""
        data = self._http.request("POST", "/v1/conversations", json=body)
        return Conversation.model_validate(data)

    def list(
        self, *, limit: Optional[int] = None, after: Optional[str] = None
    ) -> ConversationList:
        """List conversations (``GET /v1/conversations``)."""
        data = self._http.request(
            "GET", "/v1/conversations", params=_params(limit=limit, after=after)
        )
        return ConversationList.model_validate(data)

    def retrieve(self, conversation_id: str) -> Conversation:
        """Get one conversation (``GET /v1/conversations/{id}``)."""
        data = self._http.request("GET", f"/v1/conversations/{_seg(conversation_id)}")
        return Conversation.model_validate(data)

    def delete(self, conversation_id: str) -> ConversationDeleted:
        """Delete a conversation (``DELETE /v1/conversations/{id}``)."""
        data = self._http.request(
            "DELETE", f"/v1/conversations/{_seg(conversation_id)}"
        )
        return ConversationDeleted.model_validate(data or {})

    def compact(self, conversation_id: str, **body: Any) -> Any:
        """Summarise earlier turns (``POST /v1/conversations/{id}/compact``)."""
        return self._http.request(
            "POST", f"/v1/conversations/{_seg(conversation_id)}/compact", json=body
        )

    def close_turn(self, conversation_id: str, turn_id: str, **body: Any) -> Any:
        """Close an open turn
        (``POST /v1/conversations/{id}/turns/{turn_id}/close``)."""
        return self._http.request(
            "POST",
            f"/v1/conversations/{_seg(conversation_id)}/turns/{_seg(turn_id)}/close",
            json=body,
        )


class AsyncConversationItemsResource:
    """Async variant of :class:`ConversationItemsResource`."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list(
        self,
        conversation_id: str,
        *,
        limit: Optional[int] = None,
        after: Optional[str] = None,
        order: Optional[str] = None,
    ) -> ConversationItemList:
        data = await self._http.request(
            "GET",
            f"/v1/conversations/{_seg(conversation_id)}/items",
            params=_params(limit=limit, after=after, order=order),
        )
        return ConversationItemList.model_validate(data)

    async def create(self, conversation_id: str, **body: Any) -> Any:
        data = await self._http.request(
            "POST", f"/v1/conversations/{_seg(conversation_id)}/items", json=body
        )
        return _parse_item(data)

    async def delete(self, conversation_id: str, **body: Any) -> Any:
        return await self._http.request(
            "DELETE",
            f"/v1/conversations/{_seg(conversation_id)}/items",
            json=body or None,
        )


class AsyncConversationsResource:
    """Async variant of :class:`ConversationsResource`."""

    def __init__(self, http: Any) -> None:
        self._http = http
        self.items = AsyncConversationItemsResource(http)

    async def create(self, **body: Any) -> Conversation:
        data = await self._http.request("POST", "/v1/conversations", json=body)
        return Conversation.model_validate(data)

    async def list(
        self, *, limit: Optional[int] = None, after: Optional[str] = None
    ) -> ConversationList:
        data = await self._http.request(
            "GET", "/v1/conversations", params=_params(limit=limit, after=after)
        )
        return ConversationList.model_validate(data)

    async def retrieve(self, conversation_id: str) -> Conversation:
        data = await self._http.request(
            "GET", f"/v1/conversations/{_seg(conversation_id)}"
        )
        return Conversation.model_validate(data)

    async def delete(self, conversation_id: str) -> ConversationDeleted:
        data = await self._http.request(
            "DELETE", f"/v1/conversations/{_seg(conversation_id)}"
        )
        return ConversationDeleted.model_validate(data or {})

    async def compact(self, conversation_id: str, **body: Any) -> Any:
        return await self._http.request(
            "POST", f"/v1/conversations/{_seg(conversation_id)}/compact", json=body
        )

    async def close_turn(self, conversation_id: str, turn_id: str, **body: Any) -> Any:
        return await self._http.request(
            "POST",
            f"/v1/conversations/{_seg(conversation_id)}/turns/{_seg(turn_id)}/close",
            json=body,
        )


__all__ = [
    "ConversationsResource",
    "AsyncConversationsResource",
    "ConversationItemsResource",
    "AsyncConversationItemsResource",
]
