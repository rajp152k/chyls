Contributing to chyls
=====================

chyls uses `uv` for Python dependency management.

Development loop
----------------

```sh
uv sync --dev
uv run pytest
uv build
```

Engineering expectations
------------------------

- Keep the core framework generic and language-agnostic.
- Keep project-specific language analysis outside chyls.
- Prefer plain data structures at API boundaries.
- Add tests for registry validation, dispatch behavior, state transitions, and
  transport framing when changing runtime behavior.
- Add or update root `examples/` when introducing user-facing API patterns.

Branching
---------

Use focused feature branches, for example:

```sh
git checkout -b feature/document-sync-improvements
```

Then open a pull request after tests pass.
