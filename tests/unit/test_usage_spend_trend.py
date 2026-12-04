import asyncio

import pytest

from meshapi.resources.usage import (
    AsyncUsageResource,
    UsageResource,
    _build_spend_trend_params,
)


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


def test_no_tag_sends_no_tag_param():
    assert _build_spend_trend_params(None) == []


def test_mapping_tag_is_sent_as_repeated_pairs():
    params = _build_spend_trend_params({"team": "search", "env": "prod"})
    assert params == [("tag", "team=search"), ("tag", "env=prod")]


def test_list_tag_is_sent_as_given():
    params = _build_spend_trend_params(["team=search"])
    assert params == [("tag", "team=search")]


def test_malformed_tag_is_rejected():
    with pytest.raises(ValueError):
        _build_spend_trend_params(["team"])


def test_bare_string_tag_is_rejected():
    with pytest.raises(TypeError):
        _build_spend_trend_params("team=search")


def test_other_query_params_pass_through_and_none_is_dropped():
    params = _build_spend_trend_params({"team": "a"}, days=7, granularity=None)
    assert params == [("days", "7"), ("tag", "team=a")]


def test_sync_spend_trend_hits_endpoint():
    http = _FakeSync()
    UsageResource(http).spend_trend(tag={"team": "search"})
    assert http.calls == [("/v1/usage/spend-trend", [("tag", "team=search")])]


def test_async_spend_trend_hits_endpoint():
    http = _FakeAsync()
    asyncio.run(AsyncUsageResource(http).spend_trend(tag=["env=prod"]))
    assert http.calls == [("/v1/usage/spend-trend", [("tag", "env=prod")])]
