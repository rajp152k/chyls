"""Command line entry point for chyls."""

from __future__ import annotations

import argparse
import importlib.metadata
import sys

import hy  # noqa: F401 - ensure Hy modules can be imported by applications.


def _version() -> str:
    try:
        return importlib.metadata.version("chyls")
    except importlib.metadata.PackageNotFoundError:  # pragma: no cover - editable edge
        from chyls import __version__

        return __version__


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="chyls",
        description="Composable Hy Language Server Protocol engine generation framework.",
    )
    parser.add_argument("--version", action="store_true", help="print the installed chyls version")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("doctor", help="print a small environment check")

    args = parser.parse_args(argv)
    if args.version:
        print(_version())
        return
    if args.command == "doctor":
        print(f"chyls {_version()}")
        print(f"python {sys.version.split()[0]}")
        print("hy import hook: ok")
        return
    parser.print_help()
