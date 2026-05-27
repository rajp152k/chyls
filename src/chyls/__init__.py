"""chyls: composable Hy language server generation."""

from __future__ import annotations

import hy  # noqa: F401 - installs the import hook for chyls' Hy modules.

__version__ = "0.1.0"


def main() -> None:
    """Minimal console entry point for the bootstrap package."""

    print("chyls: composable hy language server")
