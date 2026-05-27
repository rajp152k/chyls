# chyls examples

Run examples with uv from the repository root.

## echo_server.hy

A minimal generic server with hover, completion, and one command:

```sh
uv run hy examples/echo_server.hy --smoke
```

Without `--smoke`, the example serves LSP JSON-RPC over stdio.

## todo_diagnostics.hy

A language-agnostic document-sync and diagnostics example. It publishes an
informational diagnostic for each `TODO` marker in an opened document:

```sh
uv run hy examples/todo_diagnostics.hy --smoke
```
