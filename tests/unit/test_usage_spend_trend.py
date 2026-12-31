import asyncio

import pytest

from meshapi.resources.usage import AsyncUsageResource, UsageResource


class _FakeHttp:
    def __init__(self):
        self.calls = []

    def get(self, path, params=None):
        self.calls.append((path, params))
        return {"data": []}


class _FakeAsyncHttp(_FakeHttp):
    async def get(self, path, params=None):  # type: ignore[override]
        self.calls.append((path, params))
        return {"data": []}


def test_spend_trend_without_tags():
    http = _FakeHttp()
    assert UsageResource(http).spend_trend() == {"data": []}
    assert http.calls == [("/v1/usage/spend-trend", [])]


def test_spend_trend_tags_mapping_repeats_tag_param():
    http = _FakeHttp()
    UsageResource(http).spend_trend(tags={"env": "prod", "team": "search"})
    _, params = http.calls[0]
    assert params == [("tag", "env=prod"), ("tag", "team=search")]


def test_spend_trend_tags_strings_and_passthrough_params():
    http = _FakeHttp()
    UsageResource(http).spend_trend(
        tags=["env=prod"], params={"days": 7, "skip": None}
    )
    _, params = http.calls[0]
    assert params == [("days", 7), ("tag", "env=prod")]


@pytest.mark.parametrize("bad", [["env"], ["=prod"]])
def test_spend_trend_rejects_malformed_tag(bad):
    with pytest.raises(ValueError):
        UsageResource(_FakeHttp()).spend_trend(tags=bad)


def test_async_spend_trend_tags():
    http = _FakeAsyncHttp()
    result = asyncio.run(AsyncUsageResource(http).spend_trend(tags={"env": "dev"}))
    assert result == {"data": []}
    assert http.calls == [("/v1/usage/spend-trend", [("tag", "env=dev")])]
