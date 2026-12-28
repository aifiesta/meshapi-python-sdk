import asyncio

import pytest

from meshapi._types_conversations import Conversation, ConversationItemList, ConversationList
from meshapi.resources.conversations import AsyncConversationsResource, ConversationsResource


class FakeHttp:
    def __init__(self, response=None):
        self.response = response if response is not None else {}
        self.calls = []

    def request(self, method, path, **kwargs):
        self.calls.append((method, path, kwargs))
        return self.response


class FakeAsyncHttp(FakeHttp):
    async def request(self, method, path, **kwargs):
        self.calls.append((method, path, kwargs))
        return self.response


def test_create_posts_body_and_parses():
    http = FakeHttp({"id": "conv_1", "object": "conversation"})
    conv = ConversationsResource(http).create(metadata={"k": "v"})
    assert isinstance(conv, Conversation)
    assert conv.id == "conv_1"
    assert http.calls == [("POST", "/v1/conversations", {"json": {"metadata": {"k": "v"}}})]


def test_list_drops_none_params():
    http = FakeHttp({"data": [{"id": "conv_1"}], "has_more": False})
    page = ConversationsResource(http).list(limit=5)
    assert isinstance(page, ConversationList)
    assert page.data[0].id == "conv_1"
    assert http.calls[0][2] == {"params": {"limit": 5}}


def test_retrieve_and_delete_paths_are_encoded():
    http = FakeHttp({"id": "a/b", "deleted": True})
    res = ConversationsResource(http)
    res.retrieve("a/b")
    deleted = res.delete("a/b")
    assert http.calls[0][:2] == ("GET", "/v1/conversations/a%2Fb")
    assert http.calls[1][:2] == ("DELETE", "/v1/conversations/a%2Fb")
    assert deleted.deleted is True


def test_items_compact_and_close_turn():
    http = FakeHttp({"data": [{"id": "item_1", "role": "user"}]})
    res = ConversationsResource(http)
    items = res.items.list("conv_1", order="asc")
    assert isinstance(items, ConversationItemList)
    res.items.create("conv_1", items=[{"role": "user", "content": "hi"}])
    res.compact("conv_1")
    res.close_turn("conv_1", "turn_1")
    paths = [c[:2] for c in http.calls]
    assert paths == [
        ("GET", "/v1/conversations/conv_1/items"),
        ("POST", "/v1/conversations/conv_1/items"),
        ("POST", "/v1/conversations/conv_1/compact"),
        ("POST", "/v1/conversations/conv_1/turns/turn_1/close"),
    ]


def test_empty_id_is_rejected():
    with pytest.raises(ValueError):
        ConversationsResource(FakeHttp()).retrieve("")


def test_async_retrieve():
    http = FakeAsyncHttp({"id": "conv_2"})
    conv = asyncio.run(AsyncConversationsResource(http).retrieve("conv_2"))
    assert conv.id == "conv_2"
    assert http.calls[0][:2] == ("GET", "/v1/conversations/conv_2")
