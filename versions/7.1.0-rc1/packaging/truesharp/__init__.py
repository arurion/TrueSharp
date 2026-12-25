"""TrueSharp 7.1.0-beta2 reference compiler package (beta2 in
preparation, not yet declared; unfrozen draft).

Private, pre-release packaging of the working-tree compiler; this
is not a GA / freeze / completion declaration.  Known limits are
recorded in the source tree's STATUS.md.

Public surface is deliberately small:
  __version__     "7.1.0b2"
  compile_entry   the existing single entry point
                  (kit/patched/fullpath.compile_entry), loaded lazily
  compile_entry_unified
                  same entry, unified EntryResult return type
                  (compiler8), loaded lazily
  main            the CLI entry point (truesharp.cli:main), lazily

The staged subdirectories kit/patched/ and modify/ keep the
working-tree layout and are loaded through sys.path exactly as in
the tree; they are not importable subpackages.
"""
from __future__ import annotations

import sys
from pathlib import Path

__version__ = "7.1.0b2"
__all__ = ["__version__", "compile_entry",
           "compile_entry_unified", "main"]


def __getattr__(name: str):
    if name == "main":
        from .cli import main

        return main
    if name in ("compile_entry", "compile_entry_unified"):
        root = Path(__file__).resolve().parent
        for p in (str(root / "kit" / "patched"), str(root / "modify")):
            if p not in sys.path:
                sys.path.insert(0, p)
        import fullpath

        return getattr(fullpath, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
