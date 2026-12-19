#!/usr/bin/env python3
"""Build staging for the TrueSharp 7.1.0-rc1 package (unfrozen draft).

Metadata lives in pyproject.toml; this file only stages sources.

The working tree is the single source of truth and keeps its layout
(truesharp.py + kit/patched/ + modify/ + spec/ + examples/).  At
build time an explicit allowlist of those files is copied into the
installed package, preserving relative paths:

    truesharp/__init__.py, __main__.py   (packaging/truesharp/)
    truesharp/cli.py                     (copy of ./truesharp.py)
    truesharp/diag_catalog.py            (diagnostic messages/hints)
    truesharp/cli_config.py              (truesharp.toml handling)
    truesharp/outline_input.py           (standalone outline input)
    truesharp/kit/patched/<module>.py    (import closure of fullpath)
    truesharp/modify/<module>.py         (Modify profile modules)
    truesharp/spec/truesharp-spec-7.1.0-rc1-draft.md
    truesharp/examples/*                 (.tsharp/.trs/.json/.toml.example)

so the existing relative-path logic in truesharp.py,
kit/patched/fullpath.py and modify/*.py works unchanged when
installed.  Nothing else is staged: no ELF binaries (ftrun,
ots-sanitize, qemu, ...), no test suites, logs, reports, generated
fonts or secrets.  A missing allowlisted file fails the build
loudly instead of producing a silently incomplete package.

Editable installs (`pip install -e .`) are not supported: they
would expose only packaging/truesharp/ without the staged files.
Build a wheel/sdist, or run ./truesharp.py directly in the tree.
Private use only; do not upload to a public index.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

ROOT = Path(__file__).resolve().parent

# Import closure of kit/patched/fullpath.py (standalone entry),
# verified by AST scan; see reports/compiler2-packaging.md.
PATCHED_MODULES = [
    "cmapspec", "comptest", "extraction", "fullfont", "fullpath",
    "geo", "gposspec", "refparser", "stage2_cases", "stage4_cases",
    "tsc", "tsfuzz", "tsparse", "vthelpers", "vtlib", "ws_guard",
]
# Modify profile modules reached via fullpath._load_modify_source().
MODIFY_MODULES = [
    "generate", "modify_proto", "source", "stackpeak", "storage_plan",
]
EXAMPLES = [
    "compute.trs", "hello.tsharp", "hint-H.tsharp", "outline-H.json",
    "standalone-H.tsharp", "truesharp.toml.example",
]
SPEC = "spec/truesharp-spec-7.1.0-rc1-draft.md"
# CLI support modules imported by truesharp.py from its own
# directory (ROOT is inserted into sys.path), so they stage at the
# package root next to cli.py.
CLI_MODULES = ["cli_config.py", "diag_catalog.py", "outline_input.py"]

# (source relative to ROOT, destination relative to package dir)
STAGED = (
    [("truesharp.py", "cli.py")]
    + [(m, m) for m in CLI_MODULES]
    + [(f"kit/patched/{m}.py", f"kit/patched/{m}.py")
       for m in PATCHED_MODULES]
    + [(f"modify/{m}.py", f"modify/{m}.py") for m in MODIFY_MODULES]
    + [(SPEC, SPEC)]
    + [(f"examples/{e}", f"examples/{e}") for e in EXAMPLES]
)


class StagingBuildPy(build_py):
    def run(self) -> None:
        super().run()
        pkg_dir = Path(self.build_lib) / "truesharp"
        for src_rel, dst_rel in STAGED:
            src = ROOT / src_rel
            if not src.is_file():
                raise SystemExit(
                    f"packaging: allowlisted source missing: {src_rel}")
            dst = pkg_dir / dst_rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)


setup(cmdclass={"build_py": StagingBuildPy})
