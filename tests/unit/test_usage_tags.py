import pytest

from meshapi._usage_tags import encode_tag_filter, spend_trend_params


def test_mapping_encodes_each_pair():
    assert encode_tag_filter({"team": "search", "env": "prod"}) == [
        "team=search",
        "env=prod",
    ]


def test_pairs_and_strings():
    assert encode_tag_filter([("team", "search")]) == ["team=search"]
    assert encode_tag_filter(["env=prod"]) == ["env=prod"]
    assert encode_tag_filter(None) == []


def test_value_may_contain_equals():
    assert encode_tag_filter(["k=a=b"]) == ["k=a=b"]


@pytest.mark.parametrize("bad", [["novalue"], ["=v"], [("", "v")]])
def test_invalid_tags_raise(bad):
    with pytest.raises(ValueError):
        encode_tag_filter(bad)


def test_spend_trend_params_repeats_tag():
    params = spend_trend_params({"team": "search", "env": "prod"}, days=30, granularity=None)
    assert params == [("days", "30"), ("tag", "team=search"), ("tag", "env=prod")]
