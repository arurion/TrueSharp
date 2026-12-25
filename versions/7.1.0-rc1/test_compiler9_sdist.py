#!/usr/bin/env python3
"""sdist docs bundling + bundled-markdown link integrity tests.

Builds the sdist from a throwaway copy of the working tree (so the
build leaves no egg-info/build residue in the tree), then checks
mechanically, from the tar itself:

  * docs/*.md, examples/README.md and STATUS.md are in the sdist
    (STATUS.md is what README/docs link to as the residual-FAIL
    ledger; without it those links dangle inside the sdist);
  * every relative markdown link in the bundled README.md,
    docs/*.md and examples/README.md resolves to a file that is
    also in the sdist (anchor fragments are stripped, not
    validated; external URLs are skipped, none exist today);
  * a wheel rebuilt from the extracted sdist still builds offline
    (--no-build-isolation --no-deps) and the wheel allowlist in
    setup.py is unchanged in effect: runtime files only, no
    docs/, no STATUS.md, no examples/README.md.

No network.  Requires setuptools (and pip for the wheel rebuild)
in the running interpreter; absence is an explicit FAIL, not a
skip.  Counts here are this suite only; do not add to the
acceptance headline.  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations

import os
import posixpath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = []

DOCS = [
    "docs/tutorial.md",
    "docs/cli-reference.md",
    "docs/examples.md",
    "docs/development.md",
    "examples/README.md",
    "STATUS.md",
    "README.md",
]
LINK_SOURCES = [d for d in DOCS if d != "STATUS.md"]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def relative_links(markdown: str):
    """Relative link targets in markdown (fenced code excluded)."""
    text = re.sub(r"```.*?```", "", markdown, flags=re.S)
    targets = re.findall(
        r"!?\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)"
        r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)",
        text,
    )
    targets += re.findall(r"^\[[^\]]+\]:\s*(<[^>]+>|\S+)", text, re.M)
    out = []
    for t in targets:
        t = t.strip("<>")
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", t) or t.startswith("//"):
            continue  # external / mailto: not sdist-internal
        path = urllib.parse.unquote(t.split("#", 1)[0].split("?", 1)[0])
        if path:
            out.append(path)
    return out


def main():
    try:
        import setuptools  # noqa: F401
        have_setuptools = True
    except ImportError:
        have_setuptools = False
    check("setuptools available for offline sdist build",
          have_setuptools)
    if not have_setuptools:
        return finish()

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        src = tmp / "src"
        shutil.copytree(
            ROOT, src,
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", ".git", "build", "dist",
                "*.egg-info"),
        )
        dist = tmp / "dist"
        env = dict(os.environ, PIP_NO_INDEX="1",
                   SETUPTOOLS_SCM_PRETEND_VERSION="7.1.0b2")
        r = subprocess.run(
            [sys.executable, "setup.py", "sdist",
             "--dist-dir", str(dist)],
            cwd=src, capture_output=True, text=True, env=env)
        sdists = sorted(dist.glob("*.tar.gz")) if dist.is_dir() else []
        check("sdist builds offline from tree copy",
              r.returncode == 0 and len(sdists) == 1,
              f"rc={r.returncode} files={[p.name for p in sdists]}"
              + ("" if r.returncode == 0
                 else " stderr=" + r.stderr.strip()[-400:]))
        if len(sdists) != 1:
            return finish()
        sdist = sdists[0]

        with tarfile.open(sdist) as tar:
            members = {}
            for m in tar.getmembers():
                # strip the single top-level "<name>-<version>/" dir
                rel = m.name.split("/", 1)[1] if "/" in m.name else ""
                if rel and m.isfile():
                    members[rel] = m
            texts = {}
            for rel in LINK_SOURCES:
                if rel in members:
                    f = tar.extractfile(members[rel])
                    texts[rel] = f.read().decode("utf-8")

        for rel in DOCS:
            check(f"sdist contains {rel}", rel in members)

        # Every relative link in the bundled markdown must resolve
        # to another file inside the same sdist.
        dangling = []
        n_links = 0
        for rel in LINK_SOURCES:
            if rel not in texts:
                dangling.append(f"{rel} (source itself missing)")
                continue
            base = posixpath.dirname(rel)
            for target in relative_links(texts[rel]):
                n_links += 1
                resolved = posixpath.normpath(
                    posixpath.join(base, target))
                if resolved.startswith("../") or resolved == "..":
                    dangling.append(f"{rel} -> {target} (escapes sdist)")
                elif resolved not in members and not any(
                        k.startswith(resolved.rstrip("/") + "/")
                        for k in members):
                    dangling.append(f"{rel} -> {target} "
                                    f"(resolved {resolved})")
        check(f"all {n_links} relative links in bundled "
              f"README/docs/examples-README resolve inside sdist",
              n_links > 0 and not dangling,
              "; ".join(dangling))

        # Wheel rebuilt from the extracted sdist: must still build
        # offline, and docs must NOT leak into the wheel (setup.py
        # allowlist is runtime-files-only by policy).
        extract = tmp / "extract"
        extract.mkdir()
        with tarfile.open(sdist) as tar:
            tar.extractall(extract, filter="data")
        roots = [p for p in extract.iterdir() if p.is_dir()]
        check("sdist extracts to a single top-level directory",
              len(roots) == 1, f"{[p.name for p in roots]}")
        if len(roots) != 1:
            return finish()
        wheel_dir = tmp / "wheel"
        r = subprocess.run(
            [sys.executable, "-m", "pip", "wheel",
             "--no-build-isolation", "--no-deps", "--no-cache-dir",
             "--no-index", "-w", str(wheel_dir), str(roots[0])],
            capture_output=True, text=True, env=env)
        wheels = (sorted(wheel_dir.glob("*.whl"))
                  if wheel_dir.is_dir() else [])
        check("wheel rebuilds offline from extracted sdist",
              r.returncode == 0 and len(wheels) == 1,
              f"rc={r.returncode} files={[p.name for p in wheels]}"
              + ("" if r.returncode == 0
                 else " stderr=" + r.stderr.strip()[-400:]))
        if len(wheels) == 1:
            names = zipfile.ZipFile(wheels[0]).namelist()
            check("wheel contains runtime entry points",
                  "truesharp/cli.py" in names
                  and "truesharp/__main__.py" in names
                  and "truesharp/spec/"
                      "truesharp-spec-7.1.0-rc1-draft.md" in names,
                  f"{len(names)} files")
            leaked = [n for n in names
                      if n.startswith("docs/")
                      or ("/docs/" in n
                          and not n.endswith("docs/release-notes.md"))
                      or n.endswith("STATUS.md")
                      or n.endswith("examples/README.md")]
            check("wheel stays runtime-only + release-notes (no other docs/STATUS/"
                  "examples-README)", not leaked, "; ".join(leaked))
    return finish()


def finish():
    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
