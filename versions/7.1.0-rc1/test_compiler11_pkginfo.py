#!/usr/bin/env python3
"""sdist PKG-INFO / wheel METADATA verification (compiler round 11).

Regression test for the residual FAIL recorded in
reports/compiler10-sdist-venv.md: setuptools (measured 68.1.2)
writes the sdist ``PKG-INFO`` with no ``Requires-Dist`` lines at
all -- on both the legacy ``setup.py sdist`` path and the PEP 517
``build_sdist`` path -- even though pyproject.toml declares
dependencies.  Only the wheel conversion added them, to wheel
``METADATA``.  setup.py now patches ``Requires-Dist`` into the
sdist release tree (top-level and egg-info ``PKG-INFO``),
idempotently, deriving the values from the distribution itself.

This suite builds, from a throwaway copy of the working tree and
fully offline:

  * an sdist via legacy ``setup.py sdist``;
  * an sdist via PEP 517 ``setuptools.build_meta.build_sdist``
    (a second build in the same tree, so duplicate accumulation
    would show);
  * a wheel rebuilt from the extracted legacy sdist
    (``pip wheel --no-build-isolation --no-deps --no-index``);

and checks mechanically that ``PKG-INFO`` (both copies) and wheel
``METADATA`` carry exactly the dependencies pyproject.toml
declares -- ``fonttools>=4.46`` and
``tomli>=2.0; python_version < "3.11"`` -- with no duplicates,
that identity fields (name, version, requires-python, the
``Private :: Do Not Upload`` classifier, description payload)
survive the patch, and that the console-script entry point is
still declared.  Requirement comparison is semantic (spacing and
marker quote style normalised), not byte equality, so a future
setuptools emitting equivalent spellings natively still passes --
but a missing, extra, duplicated or marker-stripped dependency
fails.

No network.  Requires setuptools (and pip for the wheel rebuild)
in the running interpreter; absence is an explicit FAIL, not a
skip.  Counts here are this suite only; do not add to the
acceptance headline.  Not a GA/freeze/completion declaration.
Private use only; nothing is uploaded.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tarfile
import re
import tempfile
import zipfile
from email.parser import Parser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = []

# The dependencies pyproject.toml is expected to declare.  The
# pyproject cross-check below fails if the two drift apart, so
# updating one without the other is a deliberate, visible act.
EXPECTED_REQUIRES_DIST = {
    "fonttools<4.70,>=4.46",  # normalize_requirement sorted form
    'tomli>=2.0;python_version<"3.11"',
}


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def normalize_requirement(text: str) -> str:
    """Semantic normal form: no spaces, double-quoted markers."""
    base, _, marker = text.partition(";")
    base = "".join(base.split()).lower()
    # sort version-specifier clauses: setuptools may reorder them
    m = re.match(r"^([a-z0-9_.-]+)(.*)$", base)
    if m and "," in m.group(2):
        clauses = sorted(c for c in m.group(2).split(",") if c)
        base = m.group(1) + ",".join(clauses)
    marker = "".join(marker.split()).replace("'", '"')
    return f"{base};{marker}" if marker else base


def requires_dist(msg) -> list[str]:
    return [normalize_requirement(v)
            for v in (msg.get_all("Requires-Dist") or [])]


def check_requires_dist(label, msg):
    got = requires_dist(msg)
    check(f"{label} Requires-Dist is exactly the declared "
          f"dependencies, no duplicates",
          len(got) == len(EXPECTED_REQUIRES_DIST)
          and set(got) == EXPECTED_REQUIRES_DIST,
          f"got={sorted(got)}")


def check_identity(label, msg):
    classifiers = msg.get_all("Classifier") or []
    payload = msg.get_payload() or ""
    check(f"{label} identity fields intact",
          msg["Metadata-Version"] == "2.1"
          and msg["Name"] == "truesharp"
          and msg["Version"] == "7.1.0rc2"
          and set(msg["Requires-Python"].split(","))
          == {">=3.10", "<3.14"}
          and "Private :: Do Not Upload" in classifiers
          and msg["Description-Content-Type"] == "text/markdown"
          and payload.lstrip().startswith("# TrueSharp 7.1.0 RC2（正式版候補）"),
          f"Metadata-Version={msg['Metadata-Version']} "
          f"Name={msg['Name']} Version={msg['Version']} "
          f"Requires-Python={msg['Requires-Python']}")


def read_sdist(sdist: Path):
    """Return ({relpath: text} for PKG-INFO/entry_points, members)."""
    texts = {}
    members = set()
    with tarfile.open(sdist) as tar:
        for m in tar.getmembers():
            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
            if not rel or not m.isfile():
                continue
            members.add(rel)
            if rel in ("PKG-INFO",
                       "truesharp.egg-info/PKG-INFO",
                       "truesharp.egg-info/entry_points.txt"):
                texts[rel] = tar.extractfile(m).read().decode(
                    "utf-8", "replace")
    return texts, members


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

    # pyproject.toml is the source of truth the PKG-INFO patch
    # must mirror; pin it against EXPECTED_REQUIRES_DIST so a
    # dependency change updates both deliberately.
    try:
        try:
            import tomllib
        except ModuleNotFoundError:  # Python 3.10
            import tomli as tomllib
        with open(ROOT / "pyproject.toml", "rb") as f:
            pyproject = tomllib.load(f)
        declared = {normalize_requirement(d) for d in
                    pyproject["project"]["dependencies"]}
    except Exception as exc:  # missing parser / malformed file
        declared = set()
        check("pyproject.toml dependencies readable", False,
              repr(exc))
    if declared:
        check("pyproject.toml declares the expected dependencies",
              declared == EXPECTED_REQUIRES_DIST,
              f"declared={sorted(declared)}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        src = tmp / "src"
        # Copy only what an sdist can contain (same policy as
        # test_compiler10_sdist_venv.py): heavy working-tree dirs
        # outside MANIFEST.in just burn tmpfs.  If MANIFEST.in
        # ever grows into them, the contains/install checks fail
        # loudly instead of silently passing.
        heavy = {("ga-lean",), ("logs",), ("reports",),
                 ("kit", "tools"), ("kit", "harness"),
                 ("kit", "results")}

        def ignore(dirpath, names):
            rel = Path(dirpath).relative_to(ROOT).parts
            return [n for n in names
                    if n in ("__pycache__", ".git", "build", "dist")
                    or n.endswith((".pyc", ".egg-info"))
                    or rel + (n,) in heavy]

        shutil.copytree(ROOT, src, ignore=ignore)
        env = dict(os.environ, PIP_NO_INDEX="1",
                   PIP_DISABLE_PIP_VERSION_CHECK="1")

        builds = [
            ("legacy setup.py sdist",
             [sys.executable, "setup.py", "sdist",
              "--dist-dir", str(tmp / "dist-legacy")],
             tmp / "dist-legacy"),
            ("PEP 517 build_sdist",
             [sys.executable, "-c",
              "import sys; from setuptools import build_meta; "
              "build_meta.build_sdist(sys.argv[1])",
              str(tmp / "dist-pep517")],
             tmp / "dist-pep517"),
        ]
        sdists = {}
        for label, cmd, dist in builds:
            r = subprocess.run(cmd, cwd=src, capture_output=True,
                               text=True, env=env)
            found = (sorted(dist.glob("*.tar.gz"))
                     if dist.is_dir() else [])
            check(f"{label} builds offline from tree copy",
                  r.returncode == 0 and len(found) == 1
                  and found[0].name
                  == "truesharp-7.1.0rc2.tar.gz",
                  f"rc={r.returncode} "
                  f"files={[p.name for p in found]}"
                  + ("" if r.returncode == 0
                     else " stderr=" + r.stderr.strip()[-400:]))
            if len(found) == 1:
                sdists[label] = found[0]
        if len(sdists) != len(builds):
            return finish()

        legacy_pkg_info = None
        for label, sdist in sdists.items():
            texts, members = read_sdist(sdist)
            check(f"{label}: sdist contains PKG-INFO, egg-info "
                  f"PKG-INFO, pyproject.toml, setup.py and this "
                  f"test",
                  {"PKG-INFO", "truesharp.egg-info/PKG-INFO",
                   "pyproject.toml", "setup.py",
                   "test_compiler11_pkginfo.py"} <= members,
                  f"{len(members)} files")
            if "PKG-INFO" not in texts:
                continue
            msg = Parser().parsestr(texts["PKG-INFO"])
            check_identity(f"{label} PKG-INFO", msg)
            check_requires_dist(f"{label} PKG-INFO", msg)
            if label.startswith("legacy"):
                legacy_pkg_info = msg
                entry_points = texts.get(
                    "truesharp.egg-info/entry_points.txt", "")
                check("legacy sdist entry_points declares the "
                      "truesharp console script",
                      "truesharp = truesharp.cli:main"
                      in entry_points,
                      entry_points.strip().replace("\n", " / "))
            egg_text = texts.get("truesharp.egg-info/PKG-INFO")
            if egg_text is not None:
                egg_msg = Parser().parsestr(egg_text)
                check_requires_dist(
                    f"{label} egg-info PKG-INFO", egg_msg)
                check(f"{label} egg-info PKG-INFO agrees with "
                      f"top-level PKG-INFO",
                      requires_dist(egg_msg)
                      == requires_dist(msg)
                      and egg_msg["Name"] == msg["Name"]
                      and egg_msg["Version"] == msg["Version"])

        # Wheel rebuilt from the extracted legacy sdist: its
        # METADATA must carry the same Requires-Dist set, once
        # each -- the patched egg-info PKG-INFO inside the sdist
        # must not turn into duplicates here.
        extract = tmp / "extract"
        extract.mkdir()
        with tarfile.open(sdists["legacy setup.py sdist"]) as tar:
            tar.extractall(extract, filter="data")
        roots = [p for p in extract.iterdir() if p.is_dir()]
        check("legacy sdist extracts to a single top-level "
              "directory", len(roots) == 1,
              f"{[p.name for p in roots]}")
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
            with zipfile.ZipFile(wheels[0]) as zf:
                names = zf.namelist()
                metadata_name = next(
                    (n for n in names
                     if n.endswith(".dist-info/METADATA")), None)
                entry_name = next(
                    (n for n in names
                     if n.endswith(".dist-info/entry_points.txt")),
                    None)
                metadata = (zf.read(metadata_name).decode(
                    "utf-8", "replace") if metadata_name else "")
                entry_points = (zf.read(entry_name).decode(
                    "utf-8", "replace") if entry_name else "")
            msg = Parser().parsestr(metadata)
            check_identity("wheel METADATA", msg)
            check_requires_dist("wheel METADATA", msg)
            if legacy_pkg_info is not None:
                check("wheel METADATA Requires-Dist equals sdist "
                      "PKG-INFO Requires-Dist",
                      set(requires_dist(msg))
                      == set(requires_dist(legacy_pkg_info)))
            check("wheel entry_points declares the truesharp "
                  "console script",
                  "truesharp = truesharp.cli:main" in entry_points,
                  entry_points.strip().replace("\n", " / "))
    return finish()


def finish():
    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
