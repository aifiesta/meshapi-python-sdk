import asyncio
from typing import Any, Dict, List, Tuple

from meshapi.resources.conversations import AsyncConversationsResource, ConversationsResource
from meshapi.resources.memory_bindings import AsyncMemoryBindingsResource, MemoryBindingsResource


class FakeHttp:
    def __init__(self, response: Dict[str, Any]) -> None:
        self.response = response
        self.calls: List[Tuple[str, str, Dict[str, Any]]] = []

    def request(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:
        self.calls.append((method, path, kwargs))
        return self.response


class FakeAsyncHttp(FakeHttp):
    async def request(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:  # type: ignore[override]
        self.calls.append((method, path, kwargs))
        return self.response


def test_create_conversation_drops_none_fields():
    http = FakeHttp({"id": "conv_1", "object": "conversation"})
    conv = ConversationsResource(http).create(metadata={"a": "b"})
    assert conv.id == "conv_1"
    assert http.calls == [("POST", "/v1/conversations", {"json": {"metadata": {"a": "b"}}})]


def test_list_items_parses_and_quotes_path():
    http = FakeHttp({"data": [{"id": "it_1", "role": "user", "content": "hi"}], "has_more": False})
    page = ConversationsResource(http).list_items("conv/1", limit=5)
    assert page.data[0].role == "user"
    method, path, kwargs = http.calls[0]
    assert (method, path) == ("GET", "/v1/conversations/conv%2F1/items")
    assert kwargs["params"] == {"limit": 5}


def test_close_turn_path():
    http = FakeHttp({})
    ConversationsResource(http).close_turn("c1", "t1")
    assert http.calls[0][1] == "/v1/conversations/c1/turns/t1/close"


def test_delete_conversation_unknown_fields_kept():
    http = FakeHttp({"id": "c1", "deleted": True, "extra": 1})
    result = ConversationsResource(http).delete("c1")
    assert result.deleted is True
    assert result.model_extra == {"extra": 1}


def test_async_retrieve():
    http = FakeAsyncHttp({"id": "c1"})
    conv = asyncio.run(AsyncConversationsResource(http).retrieve("c1"))
    assert conv.id == "c1"
    assert http.calls[0][:2] == ("GET", "/v1/conversations/c1")


def test_memory_binding_create_and_delete():
    http = FakeHttp({"id": "mb_1", "memory_id": "mem_1", "scope_type": "team", "scope_id": "team_1"})
    res = MemoryBindingsResource(http)
    binding = res.create(memory_id="mem_1", scope_type="team", scope_id="team_1")
    assert binding.scope_type == "team"
    assert http.calls[0] == (
        "POST",
        "/v1/memories/bindings",
        {"json": {"memory_id": "mem_1", "scope_type": "team", "scope_id": "team_1"}},
    )
    res.delete("mb_1")
    assert http.calls[1][:2] == ("DELETE", "/v1/memories/bindings/mb_1")


def test_async_copy_to_org():
    http = FakeAsyncHttp({"id": "mem_2"})
    asyncio.run(AsyncMemoryBindingsResource(http).copy_to_org("my-notes"))
    assert http.calls[0][:2] == ("POST", "/v1/memories/my-notes/copy-to-org")
