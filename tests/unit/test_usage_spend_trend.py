import asyncio

import pytest

from meshapi.resources.usage import AsyncUsageResource, UsageResource


class FakeHttp:
    def __init__(self):
        self.calls = []

    def get(self, path, params=None):
        self.calls.append((path, params))
        return {"data": []}


class AsyncFakeHttp(FakeHttp):
    async def get(self, path, params=None):  # type: ignore[override]
        self.calls.append((path, params))
        return {"data": []}


def test_no_tag_sends_no_tag_param():
    http = FakeHttp()
    UsageResource(http).spend_trend()
    path, params = http.calls[0]
    assert path == "/v1/usage/spend-trend"
    assert params == []


def test_mapping_tags_become_repeated_params():
    http = FakeHttp()
    UsageResource(http).spend_trend(tag={"team": "search", "env": "prod"})
    _, params = http.calls[0]
    assert ("tag", "team=search") in params
    assert ("tag", "env=prod") in params


def test_string_and_list_tags():
    http = FakeHttp()
    res = UsageResource(http)
    res.spend_trend(tag="team=search")
    res.spend_trend(tag=["a=1", "b=2"])
    assert http.calls[0][1] == [("tag", "team=search")]
    assert http.calls[1][1] == [("tag", "a=1"), ("tag", "b=2")]


def test_other_params_pass_through():
    http = FakeHttp()
    UsageResource(http).spend_trend(tag="a=1", days=7, unused=None)
    assert http.calls[0][1] == [("days", 7), ("tag", "a=1")]


def test_invalid_tag_raises():
    with pytest.raises(ValueError):
        UsageResource(FakeHttp()).spend_trend(tag="novalue")


def test_async_spend_trend():
    http = AsyncFakeHttp()
    result = asyncio.run(AsyncUsageResource(http).spend_trend(tag={"team": "search"}))
    assert result == {"data": []}
    assert http.calls[0] == ("/v1/usage/spend-trend", [("tag", "team=search")])
