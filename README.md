chyls: composable hy language server
====================================

A macro-driven generation framework for building modular, highly 
composable Language Server Protocol engines.

chyls is an independent, generic LSP engine-generation framework. It is not a
HyGround adapter and it does not assume any particular programming language,
parser, editor, or analysis backend. You provide protocol specs, handlers, and
state transitions; chyls provides the data model, dispatch engine, JSON-RPC/LSP
framing, and Hy macro authoring layer.

Why chyls
---------

pygls is an excellent Python LSP framework. chyls explores a different center of
gravity: language servers as composable data first, with Hy macros as a concise
way to generate that data.

Design principles:

- **Data first**: features, commands, capabilities, diagnostics, and server state
  are plain dictionaries/tuples.
- **Composable**: registries can be combined, validated, inspected, transformed,
  and tested before serving.
- **Runtime-light**: JSON-RPC dispatch and stdio framing are small, explicit, and
  transport-independent.
- **Hy-native authoring**: macros give ergonomic LSP declarations while keeping
  runtime behavior visible and testable.
- **Language agnostic**: handlers can wrap any analyzer, parser, indexer, or
  compiler pipeline.

Features
--------

- Hy registry macros: `defregistry`, `on-request`, `on-notification`,
  `on-command`
- Plain-data constructors and registry validation
- Capability composition, including `workspace/executeCommand`
- Built-in `initialize`, `initialized`, `shutdown`, and `exit` lifecycle handling
- Request, notification, command, and batch dispatch
- Handler effects for replacement state plus outbound notifications
- JSON-RPC helpers and LSP `Content-Length` stdio framing
- Generic text-document workspace state helpers with UTF-8/UTF-16/UTF-32
  position conversion
- Protocol convenience helpers for positions, ranges, diagnostics, messages,
  position encoding, and common capabilities
- Root `examples/` with runnable smoke demos

Development
-----------

Use `uv` for all Python dependency management:

```sh
uv sync --dev
uv run pytest
uv build
```

CLI checks:

```sh
uv run chyls --version
uv run chyls doctor
```

Minimal Hy server
-----------------

```hy
(require chyls.spec [defregistry on-request on-command])
(import chyls.server [handlers-from-namespace make-server])

(defn hover [event]
  {"contents" {"kind" "markdown" "value" "Hello from chyls"}})

(defn ping [event]
  {"ok" True "args" (.get event "arguments" [])})

(defregistry REGISTRY
  (on-request "textDocument/hover" hover
    :capability {"hoverProvider" True})
  (on-command "example.ping" ping))

(defn make-example-server []
  (make-server
    "example"
    "1.0.0"
    REGISTRY
    (handlers-from-namespace (globals) REGISTRY)))
```

Embedding from Python
---------------------

```python
from chyls import spec
from chyls.server import dispatch_message, make_server


def hover(event):
    return {"contents": {"kind": "markdown", "value": "Hello from Python"}}


registry = spec.registry(
    spec.request("textDocument/hover", "hover", capability={"hoverProvider": True})
)
server = make_server("example", "1.0.0", registry, {"hover": hover})
result = dispatch_message(server, {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
```

Examples
--------

```sh
uv run hy examples/echo_server.hy --smoke
uv run hy examples/todo_diagnostics.hy --smoke
```

- `examples/echo_server.hy` shows hover, completion, command registration, and
  stdio serving.
- `examples/todo_diagnostics.hy` shows document synchronization, state effects,
  and diagnostic publication.

Package layout
--------------

- `chyls.spec` — registry constructors, composition, validation, and macros
- `chyls.server` — generated server maps, lifecycle, effects, and dispatch
- `chyls.jsonrpc` — JSON-RPC message constructors and parse/dump helpers
- `chyls.stdio` — LSP framing and stdio serve loop
- `chyls.workspace` — generic text-document state helpers
- `chyls.protocol` — small LSP data helpers
- `chyls.cli` — development CLI

Version target
--------------

The repository is being shaped as a v1.0 foundation for generic LSP engine
generation. Future integrations, including HyGround, should depend on this
public surface rather than embedding project-specific assumptions in chyls.
