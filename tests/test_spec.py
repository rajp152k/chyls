import pytest

from chyls import spec
from chyls.examples import echo


def test_constructor_specs_are_plain_data():
    hover = spec.request("textDocument/hover", "hover", capability={"hoverProvider": True})

    assert hover == {
        "kind": "request",
        "method": "textDocument/hover",
        "handler": "hover",
        "capability": {"hoverProvider": True},
    }


def test_hy_macros_emit_registry_data():
    assert echo.REGISTRY[0]["method"] == "textDocument/hover"
    assert echo.REGISTRY[0]["handler"] == "hover"
    assert echo.REGISTRY[-1]["kind"] == "command"
    assert echo.REGISTRY[-1]["command"] == "example.ping"


def test_invalid_feature_kind_is_rejected():
    with pytest.raises(ValueError, match="feature kind"):
        spec.make_feature("x", "handler", kind="event")
