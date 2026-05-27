chyls: composable hy language server
====================================

A macro-driven generation framework for building modular, highly 
composable Language Server Protocol engines.

Why this should exist
--------------------

Yes: a Hy-native LSP generation framework is worth building if the goal is to
make language-server surfaces declarative, inspectable, and reusable. pygls is a
strong Python runtime, but Hy gives us macros and homoiconic data structures for
expressing protocol capabilities as data first, then generating runtime wiring
from that data.

chyls is designed around data-oriented programming:

- LSP features are plain maps, not hidden decorator side effects.
- Registries are composable values that can be merged, inspected, tested, and
  transformed before runtime.
- Runtime dispatch consumes normalized data and emits JSON-RPC messages.
- Macros provide a concise Hy authoring interface without sacrificing the data
  model underneath.

Status
------

Early bootstrap. The current implementation is intentionally small: it provides
spec constructors, Hy registry macros, a minimal in-process JSON-RPC dispatcher,
command dispatch, capability composition, and stdio frame helpers.

Installation for development
----------------------------

Use `uv` for all Python dependency management:

```sh
uv sync --dev
uv run pytest
```

Tiny example
------------

```hy
(require chyls.spec [defregistry on-request on-command])

(defn hover [event]
  {"contents" {"kind" "markdown" "value" "Hello from chyls"}})

(defn ping [event]
  {"ok" True "args" (.get event "arguments" [])})

(defregistry REGISTRY
  (on-request "textDocument/hover" hover
    :capability {"hoverProvider" True})
  (on-command "example.ping" ping
    :doc "Return a small health-check payload."))
```

Python embedding:

```python
from chyls.examples import echo
from chyls.server import dispatch_message, handlers_from_namespace, make_server

server = make_server(
    "example",
    "0.1.0",
    echo.REGISTRY,
    handlers_from_namespace(echo, echo.REGISTRY),
)
out = dispatch_message(server, {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
```

HyGround migration path
-----------------------

HyGround can migrate from a pygls-facing DSL to chyls in layers:

1. Keep HyGround's analysis/indexing modules unchanged.
2. Port the `lsp_specs.hy` registry to chyls registry data.
3. Adapt handlers to consume chyls event maps.
4. Replace pygls registration with chyls stdio/runtime dispatch.
5. Add end-to-end JSON-RPC tests that mirror the existing HyGround pygls tests.

The intended mature endpoint is a framework where language servers are generated
from composable Hy registries plus explicit runtime state transitions.
