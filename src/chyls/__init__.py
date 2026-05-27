"""chyls: composable Hy language server generation."""

from __future__ import annotations

import hy  # noqa: F401 - installs the import hook for chyls' Hy modules.

__version__ = "1.0.0"


def main() -> None:
    """Backward-compatible entry point; delegates to the real CLI."""

    from .cli import main as cli_main

    cli_main()
