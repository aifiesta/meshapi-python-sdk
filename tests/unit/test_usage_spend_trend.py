import asyncio

import pytest

from meshapi.resources.usage import (
    AsyncUsageResource,
    SpendTrendResponse,
    UsageResource,
    build_spend_trend_params,
)


class FakeHttp:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def get(self, path, params=None):
        self.calls.append((path, params))
        return self.response


class FakeAsyncHttp(FakeHttp):
    async def get(self, path, params=None):
        self.calls.append((path, params))
        return self.response


def test_tags_become_repeated_params():
    params = build_spend_trend_params(tag={"env": "prod", "team": "a=b"})
    assert params == [("tag", "env=prod"), ("tag", "team=a=b")]


def test_tag_strings_and_pairs():
    assert build_spend_trend_params(tag=["env=prod", ("app", "web")]) == [
        ("tag", "env=prod"),
        ("tag", "app=web"),
    ]


def test_invalid_tags_raise():
    with pytest.raises(ValueError):
        build_spend_trend_params(tag=["env"])
    with pytest.raises(ValueError):
        build_spend_trend_params(tag={"": "x"})
    with pytest.raises(TypeError):
        build_spend_trend_params(tag="env=prod")


def test_extra_params_drop_none():
    assert build_spend_trend_params(extra={"days": 7, "x": None, "flag": True}) == [
        ("days", "7"),
        ("flag", "true"),
    ]


def test_sync_spend_trend():
    http = FakeHttp({"points": []})
    result = UsageResource(http).spend_trend(tag={"env": "prod"}, days=7)
    assert isinstance(result, SpendTrendResponse)
    assert http.calls == [("/v1/usage/spend-trend", [("days", "7"), ("tag", "env=prod")])]


def test_sync_spend_trend_without_tag():
    http = FakeHttp({})
    UsageResource(http).spend_trend()
    assert http.calls == [("/v1/usage/spend-trend", [])]


def test_async_spend_trend():
    http = FakeAsyncHttp({"points": []})
    result = asyncio.run(AsyncUsageResource(http).spend_trend(tag=["env=prod"]))
    assert isinstance(result, SpendTrendResponse)
    assert http.calls == [("/v1/usage/spend-trend", [("tag", "env=prod")])]
