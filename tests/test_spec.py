import pytest

from chyls import spec
from tests.fixtures import macro_registry


def test_constructor_specs_are_plain_data():
    hover = spec.request("textDocument/hover", "hover", capability={"hoverProvider": True})

    assert hover == {
        "kind": "request",
        "method": "textDocument/hover",
        "handler": "hover",
        "capability": {"hoverProvider": True},
    }


def test_hy_macros_emit_registry_data():
    assert macro_registry.REGISTRY[0]["method"] == "textDocument/hover"
    assert macro_registry.REGISTRY[0]["handler"] == "hover"
    assert macro_registry.REGISTRY[2]["kind"] == "notification"
    assert macro_registry.REGISTRY[-1]["command"] == "example.ping"


def test_combine_registries_preserves_order():
    one = spec.registry(spec.request("a", "handler_a"))
    two = spec.registry(spec.command("cmd", "handler_b"))

    assert spec.combine_registries(one, two) == (one[0], two[0])


def test_handler_names_are_unique_and_ordered():
    registry = spec.registry(
        spec.request("a", "shared"),
        spec.notification("b", "shared"),
        spec.command("cmd", "other"),
    )

    assert spec.handler_names(registry) == ["shared", "other"]


def test_invalid_feature_kind_is_rejected():
    with pytest.raises(ValueError, match="feature kind"):
        spec.make_feature("x", "handler", kind="event")


def test_validate_registry_reports_duplicates_and_missing_handlers():
    registry = spec.registry(spec.request("x", "a"), spec.request("x", "b"))

    issues = spec.validate_registry(registry, handlers={"a": lambda event: None}, require_handlers=True)

    assert {issue["code"] for issue in issues} == {"duplicate-method", "missing-handler"}


def test_assert_valid_registry_raises_readable_error():
    with pytest.raises(ValueError, match="handler is not installed"):
        spec.assert_valid_registry(
            spec.registry(spec.command("cmd", "missing")),
            handlers={},
            require_handlers=True,
        )


def test_validate_registry_handles_malformed_specs_without_crashing():
    issues = spec.validate_registry(
        spec.registry({"kind": "request", "method": [], "handler": "h"}, {"kind": "command", "command": None})
    )

    assert {issue["code"] for issue in issues} == {"invalid-method", "invalid-command", "missing-handler"}
