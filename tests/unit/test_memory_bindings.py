import asyncio

from meshapi._types_conversations import MemoryBinding, MemoryBindingList
from meshapi.resources.memory_bindings import (
    AsyncMemoryBindingsResource,
    MemoryBindingsResource,
)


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


def test_list_and_create():
    http = FakeHttp({"data": [{"id": "mb_1", "memory_id": "mem_1"}]})
    res = MemoryBindingsResource(http)
    page = res.list()
    assert isinstance(page, MemoryBindingList)
    assert page.data[0].memory_id == "mem_1"
    http.response = {"id": "mb_2"}
    binding = res.create(memory_id="mem_1")
    assert isinstance(binding, MemoryBinding)
    assert http.calls[1] == ("POST", "/v1/memories/bindings", {"json": {"memory_id": "mem_1"}})


def test_preview_delete_and_copy():
    http = FakeHttp({})
    res = MemoryBindingsResource(http)
    res.preview(memory_id="mem_1")
    res.delete("mb_1")
    res.copy_to_org("my memory")
    assert [c[:2] for c in http.calls] == [
        ("POST", "/v1/memories/bindings/preview"),
        ("DELETE", "/v1/memories/bindings/mb_1"),
        ("POST", "/v1/memories/my%20memory/copy-to-org"),
    ]


def test_async_delete():
    http = FakeAsyncHttp({})
    asyncio.run(AsyncMemoryBindingsResource(http).delete("mb_9"))
    assert http.calls[0][:2] == ("DELETE", "/v1/memories/bindings/mb_9")
