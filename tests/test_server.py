import pytest

from chyls import spec
from chyls.jsonrpc import notification
from chyls.server import (
    dispatch,
    dispatch_json,
    dispatch_message,
    effect,
    handlers_from_namespace,
    make_server,
    merge_maps,
)
from tests.fixtures import macro_registry


def make_fixture_server():
    return make_server(
        "fixture",
        "1.0.0",
        macro_registry.REGISTRY,
        handlers_from_namespace(macro_registry, macro_registry.REGISTRY),
    )


def test_make_server_composes_capabilities_and_commands():
    server = make_fixture_server()

    assert server["capabilities"] == {
        "hoverProvider": True,
        "completionProvider": {"resolveProvider": False, "triggerCharacters": ["."]},
        "executeCommandProvider": {"commands": ["example.ping"]},
    }
    assert set(server["features"]) == {
        "textDocument/hover",
        "textDocument/completion",
        "textDocument/didOpen",
    }


def test_initialize_is_builtin_and_records_lifecycle_state():
    result = dispatch_message(
        make_fixture_server(),
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"rootUri": "file:///tmp"}},
    )

    assert result["server"]["state"]["lifecycle"]["initializeParams"] == {"rootUri": "file:///tmp"}
    assert result["messages"] == [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "capabilities": {
                    "hoverProvider": True,
                    "completionProvider": {"resolveProvider": False, "triggerCharacters": ["."]},
                    "executeCommandProvider": {"commands": ["example.ping"]},
                },
                "serverInfo": {"name": "fixture", "version": "1.0.0"},
            },
        }
    ]


def test_initialized_shutdown_and_exit_update_lifecycle():
    server = make_fixture_server()
    server = dispatch_message(server, {"jsonrpc": "2.0", "id": 1, "method": "initialize"})["server"]
    server = dispatch_message(server, {"jsonrpc": "2.0", "method": "initialized"})["server"]
    server = dispatch_message(server, {"jsonrpc": "2.0", "id": 2, "method": "shutdown"})["server"]
    result = dispatch_message(server, {"jsonrpc": "2.0", "method": "exit"})

    lifecycle = result["server"]["state"]["lifecycle"]
    assert lifecycle["initialized"] is True
    assert lifecycle["shutdown"] is True
    assert lifecycle["exiting"] is True


def test_feature_dispatch_returns_handler_result():
    result = dispatch_message(
        make_fixture_server(),
        {"jsonrpc": "2.0", "id": 2, "method": "textDocument/hover", "params": {}},
    )

    assert result["messages"] == [{"jsonrpc": "2.0", "id": 2, "result": {"contents": "hi"}}]


def test_effect_can_replace_state_and_emit_notifications():
    def remember(event):
        state = dict(event["state"])
        state["last"] = event["params"]
        return effect(
            result={"remembered": True},
            state=state,
            notifications=[notification("example/remembered", {"state": state})],
        )

    server = make_server("effects", "1.0.0", spec.registry(spec.request("example/remember", "remember")), {"remember": remember})

    result = dispatch_message(
        server,
        {"jsonrpc": "2.0", "id": 3, "method": "example/remember", "params": {"uri": "file:///a.hy"}},
    )

    assert result["server"]["state"] == {"last": {"uri": "file:///a.hy"}}
    assert result["messages"] == [
        {"jsonrpc": "2.0", "id": 3, "result": {"remembered": True}},
        notification("example/remembered", {"state": {"last": {"uri": "file:///a.hy"}}}),
    ]


def test_command_dispatch_uses_execute_command_params():
    result = dispatch_message(
        make_fixture_server(),
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "workspace/executeCommand",
            "params": {"command": "example.ping", "arguments": ["a", "b"]},
        },
    )

    assert result["messages"] == [{"jsonrpc": "2.0", "id": 4, "result": {"args": ["a", "b"]}}]


def test_unknown_request_gets_method_not_found_error_but_notification_is_silent():
    server = make_fixture_server()

    request_result = dispatch_message(server, {"jsonrpc": "2.0", "id": 9, "method": "missing"})
    notification_result = dispatch_message(server, {"jsonrpc": "2.0", "method": "missing"})

    assert request_result["messages"][0]["error"]["code"] == -32601
    assert notification_result["messages"] == []


def test_dispatch_threads_state_through_batches():
    def remember(event):
        return effect(state={"last": event["params"]}, result={"ok": True})

    server = make_server("batch", "1.0.0", spec.registry(spec.request("remember", "remember")), {"remember": remember})

    result = dispatch(
        server,
        [
            {"jsonrpc": "2.0", "id": 1, "method": "remember", "params": {"n": 1}},
            {"jsonrpc": "2.0", "id": 2, "method": "remember", "params": {"n": 2}},
        ],
    )

    assert result["server"]["state"] == {"last": {"n": 2}}
    assert [message.get("id") for message in result["messages"] if "id" in message] == [1, 2]


def test_empty_batch_is_invalid_request():
    result = dispatch(make_fixture_server(), [])

    assert result["messages"][0]["error"]["code"] == -32600


def test_dispatch_json_parses_payload_and_reports_parse_errors():
    server = make_fixture_server()

    ok = dispatch_json(server, b'{"jsonrpc":"2.0","id":1,"method":"initialize"}')
    bad = dispatch_json(server, b'{not json')

    assert ok["messages"][0]["result"]["serverInfo"]["name"] == "fixture"
    assert bad["messages"][0]["error"]["code"] == -32700


def test_make_server_rejects_missing_handlers_by_default():
    with pytest.raises(ValueError, match="handler is not installed"):
        make_server("missing", "1.0.0", spec.registry(spec.request("x", "missing")), {})


def test_missing_handler_can_be_deferred_to_dispatch():
    server = make_server(
        "missing",
        "1.0.0",
        spec.registry(spec.request("x", "missing")),
        {},
        strict_handlers=False,
    )

    result = dispatch_message(server, {"jsonrpc": "2.0", "id": 1, "method": "x"})

    assert result["messages"][0]["error"]["code"] == -32603


def test_merge_maps_is_recursive():
    assert merge_maps({"a": {"b": 1}}, {"a": {"c": 2}}) == {"a": {"b": 1, "c": 2}}
