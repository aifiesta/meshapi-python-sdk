"""Contract test for `VideoSubmitResponse.adjusted_parameters` (spec v1.0.534).

When the gateway serves a different named tier than the one requested (for
example a resolution), the submit response lists each change as
`{name, requested, served}`. The field is optional and absent when nothing
was adjusted.
"""

from meshapi import _types


def test_video_submit_response_declares_adjusted_parameters() -> None:
    fields = _types.VideoSubmitResponse.model_fields
    assert "adjusted_parameters" in fields
    field = fields["adjusted_parameters"]
    assert not field.is_required()
    assert field.default is None


def test_adjusted_parameter_parses_from_wire() -> None:
    item = _types.AdjustedParameter.model_validate(
        {"name": "resolution", "requested": "360p", "served": "720p"}
    )
    assert item.name == "resolution"
    assert item.requested == "360p"
    assert item.served == "720p"


def test_adjusted_parameter_is_exported() -> None:
    import meshapi

    assert hasattr(meshapi, "AdjustedParameter")
    assert "AdjustedParameter" in meshapi.__all__
