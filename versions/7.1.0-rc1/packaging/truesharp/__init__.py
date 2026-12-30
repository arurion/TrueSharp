"""TrueSharp 7.1.0 reference compiler package (formal
completion declared 2026-12-30; scope limited to the current
glyf/CLI).

Private packaging of the working-tree compiler; do not upload to
PyPI or any public index.  Known limits are recorded in the
source tree's STATUS.md / LIMITATIONS.md and are not removed by
the formal declaration.

Public surface is deliberately small:
  __version__     "7.1.0"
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

__version__ = "7.1.0"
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
