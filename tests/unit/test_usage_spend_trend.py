import asyncio

import pytest

from meshapi._parameters import encode_tag_filters
from meshapi.resources.usage import AsyncUsageResource, UsageResource


class _FakeSync:
    def __init__(self):
        self.calls = []

    def get(self, path, params=None):
        self.calls.append((path, params))
        return {"data": []}


class _FakeAsync:
    def __init__(self):
        self.calls = []

    async def get(self, path, params=None):
        self.calls.append((path, params))
        return {"data": []}


def test_tags_are_sent_as_repeated_tag_params():
    http = _FakeSync()
    UsageResource(http).spend_trend(tags={"env": "prod", "team": "search"})
    path, params = http.calls[0]
    assert path == "/v1/usage/spend-trend"
    assert params == [("tag", "env=prod"), ("tag", "team=search")]


def test_tag_pairs_keep_order_and_duplicates():
    assert encode_tag_filters([("a", "1"), ("a", "2")]) == [("tag", "a=1"), ("tag", "a=2")]


def test_no_tags_sends_no_tag_params():
    http = _FakeSync()
    UsageResource(http).spend_trend(extra_query={"x": "y", "skip": None})
    assert http.calls[0][1] == [("x", "y")]


@pytest.mark.parametrize("key", ["", "a=b"])
def test_invalid_tag_key_is_rejected(key):
    with pytest.raises(ValueError):
        encode_tag_filters({key: "v"})


def test_async_spend_trend_sends_tags():
    http = _FakeAsync()
    asyncio.run(AsyncUsageResource(http).spend_trend(tags={"env": "prod"}))
    assert http.calls[0][1] == [("tag", "env=prod")]
