from chyls.examples import echo
from chyls.jsonrpc import notification
from chyls.server import (
    dispatch,
    dispatch_message,
    handlers_from_namespace,
    make_server,
    merge_maps,
)
from chyls import spec


def make_echo_server():
    return make_server(
        "echo",
        "0.1.0",
        echo.REGISTRY,
        handlers_from_namespace(echo, echo.REGISTRY),
    )


def test_make_server_composes_capabilities_and_commands():
    server = make_echo_server()

    assert server["capabilities"] == {
        "hoverProvider": True,
        "executeCommandProvider": {"commands": ["example.ping"]},
    }
    assert set(server["features"]) == {"textDocument/hover", "chyls/remember"}


def test_initialize_is_builtin():
    result = dispatch_message(
        make_echo_server(),
        {"jsonrpc": "2.0", "id": 1, "method": "initialize"},
    )

    assert result["messages"] == [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "capabilities": {
                    "hoverProvider": True,
                    "executeCommandProvider": {"commands": ["example.ping"]},
                },
                "serverInfo": {"name": "echo", "version": "0.1.0"},
            },
        }
    ]


def test_feature_dispatch_returns_handler_result():
    result = dispatch_message(
        make_echo_server(),
        {"jsonrpc": "2.0", "id": 2, "method": "textDocument/hover", "params": {}},
    )

    assert result["messages"][0]["result"]["contents"]["value"] == "Hello from chyls"


def test_effect_can_replace_state_and_emit_notifications():
    server = make_echo_server()

    result = dispatch_message(
        server,
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "chyls/remember",
            "params": {"uri": "file:///a.hy"},
        },
    )

    assert result["server"]["state"] == {"last": {"uri": "file:///a.hy"}}
    assert result["messages"] == [
        {"jsonrpc": "2.0", "id": 3, "result": {"remembered": True}},
        notification("chyls/remembered", {"state": {"last": {"uri": "file:///a.hy"}}}),
    ]


def test_command_dispatch_uses_execute_command_params():
    result = dispatch_message(
        make_echo_server(),
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "workspace/executeCommand",
            "params": {"command": "example.ping", "arguments": ["a", "b"]},
        },
    )

    assert result["messages"] == [
        {"jsonrpc": "2.0", "id": 4, "result": {"ok": True, "args": ["a", "b"]}}
    ]


def test_unknown_request_gets_method_not_found_error_but_notification_is_silent():
    server = make_echo_server()

    request_result = dispatch_message(
        server, {"jsonrpc": "2.0", "id": 9, "method": "missing"}
    )
    notification_result = dispatch_message(
        server, {"jsonrpc": "2.0", "method": "missing"}
    )

    assert request_result["messages"][0]["error"]["code"] == -32601
    assert notification_result["messages"] == []


def test_dispatch_threads_state_through_batches():
    result = dispatch(
        make_echo_server(),
        [
            {"jsonrpc": "2.0", "id": 1, "method": "chyls/remember", "params": {"n": 1}},
            {"jsonrpc": "2.0", "id": 2, "method": "chyls/remember", "params": {"n": 2}},
        ],
    )

    assert result["server"]["state"] == {"last": {"n": 2}}
    assert [message.get("id") for message in result["messages"] if "id" in message] == [1, 2]


def test_duplicate_methods_are_rejected():
    registry = spec.registry(spec.request("x", "a"), spec.request("x", "b"))

    try:
        make_server("dup", "0", registry, {})
    except ValueError as exc:
        assert "duplicate feature" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected duplicate feature rejection")


def test_merge_maps_is_recursive():
    assert merge_maps({"a": {"b": 1}}, {"a": {"c": 2}}) == {"a": {"b": 1, "c": 2}}
