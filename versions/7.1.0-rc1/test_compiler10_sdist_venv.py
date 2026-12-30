#!/usr/bin/env python3
"""Current-sdist install into a plain separate venv (compiler round 10).

Two parts, deliberately separated:

* Offline (always run): build the sdist from a throwaway copy of
  the working tree and check its identity / declared dependencies
  from the tar itself.  No network.
* Network (opt-in): create a plain venv (NO
  --system-site-packages), `pip install` the sdist WITH its
  dependencies and build isolation (so setuptools and
  fonttools>=4.46 are resolved from the index; --no-cache-dir
  forces a real fetch), then run the installed console script
  from a cwd outside the working tree: --help / --version,
  examples/*.tsharp and *.trs, standalone outline input, Modify
  on a real font, --check, and diagnostic / usage exit codes.
  Every case is also run through the working-tree CLI
  (`python3 truesharp.py`) with identical relative arguments, and
  exit code, stdout, stderr and output-file bytes must match
  exactly.  Note the two sides may run different fontTools
  versions (working tree vs whatever the index resolves), so this
  is also a dependency-compatibility check, not only a packaging
  check.

The network part runs only when TRUESHARP_SDIST_VENV_NETWORK=1 is
set, because it needs index access and installs packages; without
it those checks are reported as SKIP with the reason and are NOT
counted in the PASS denominator.  A SKIP here is not evidence the
install works.  In network mode a missing DejaVuSans is a FAIL,
never a silent skip (same policy as test_cli.py).

Counts here are this suite only; do not add to the acceptance
headline.  Not a GA/freeze/completion declaration.  Private use
only; the sdist is built and installed locally, never uploaded.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
NETWORK_ENV = "TRUESHARP_SDIST_VENV_NETWORK"
RESULTS = []
SKIPS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def skip(name, reason):
    SKIPS.append(name)
    print(f"SKIP: {name} ({reason})")


def clean_env():
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME")}
    env["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    return env


def run(cmd, cwd, timeout=180):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True,
                           env=clean_env(), timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return None, b"", f"timeout after {timeout}s".encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()[:16] if data else "-"


def build_sdist(tmp: Path):
    """Offline: build sdist from a tree copy; return its path/None."""
    try:
        import setuptools  # noqa: F401
        have_setuptools = True
    except ImportError:
        have_setuptools = False
    check("setuptools available for offline sdist build",
          have_setuptools)
    if not have_setuptools:
        return None
    src = tmp / "src"
    # Copy only what an sdist can contain: the heavy working-tree
    # dirs below are outside MANIFEST.in (ELF tools, Lean, logs,
    # reports) and copying them just burns tmpfs.  If MANIFEST.in
    # ever grows into them, the contains-checks / install below
    # fail loudly instead of silently passing.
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
    dist = tmp / "dist"
    env = dict(clean_env(), PIP_NO_INDEX="1")
    r = subprocess.run(
        [sys.executable, "setup.py", "sdist",
         "--dist-dir", str(dist)],
        cwd=src, capture_output=True, text=True, env=env)
    sdists = sorted(dist.glob("*.tar.gz")) if dist.is_dir() else []
    check("current sdist builds offline from tree copy",
          r.returncode == 0 and len(sdists) == 1,
          f"rc={r.returncode} files={[p.name for p in sdists]}"
          + ("" if r.returncode == 0
             else " stderr=" + r.stderr.strip()[-400:]))
    shutil.rmtree(src, ignore_errors=True)  # free tmpfs for venv
    if len(sdists) != 1:
        return None
    sdist = sdists[0]
    check("sdist is truesharp-7.1.0rc2.tar.gz",
          sdist.name == "truesharp-7.1.0rc2.tar.gz",
          f"{sdist.name} {sdist.stat().st_size} bytes "
          f"sha256={hashlib.sha256(sdist.read_bytes()).hexdigest()}")
    with tarfile.open(sdist) as tar:
        members = {}
        for m in tar.getmembers():
            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
            if rel and m.isfile():
                members[rel] = m
        pkg_info = ""
        if "PKG-INFO" in members:
            pkg_info = tar.extractfile(
                members["PKG-INFO"]).read().decode("utf-8", "replace")
        pyproject = ""
        if "pyproject.toml" in members:
            pyproject = tar.extractfile(
                members["pyproject.toml"]).read().decode(
                    "utf-8", "replace")
    for rel in ("pyproject.toml", "setup.py", "truesharp.py",
                "examples/hello.tsharp", "examples/compute.trs",
                "examples/hint-H.tsharp",
                "examples/standalone-H.tsharp",
                "examples/outline-H.json"):
        check(f"sdist contains {rel}", rel in members)
    # Dependencies live in pyproject.toml; pip regenerates wheel
    # metadata from it at install time.  The sdist PKG-INFO must
    # also carry them as Requires-Dist lines (setup.py patches
    # them into the release tree; setuptools alone writes none --
    # see reports/compiler11-pkginfo.md and the full metadata
    # verification in test_compiler11_pkginfo.py).
    requires_dist = [line for line in pkg_info.splitlines()
                     if line.startswith("Requires-Dist:")]
    check("sdist pyproject.toml declares fonttools>=4.46,<4.70 and "
          "PKG-INFO carries Requires-Dist",
          '"fonttools>=4.46,<4.70"' in pyproject
          and len(requires_dist) == 2
          and any("fonttools" in line and ">=4.46" in line
                  for line in requires_dist)
          and any("tomli" in line and ">=2.0" in line
                  and "python_version" in line
                  for line in requires_dist),
          "PKG-INFO Requires-Dist lines: "
          + "; ".join(requires_dist))
    return sdist


def network_part(tmp: Path, sdist: Path):
    """Network: plain venv + dependency-resolving install + runs."""
    check("real font present DejaVuSans (Modify input)",
          DEJAVU.is_file(), str(DEJAVU))
    venv = tmp / "venv"
    rc, _, err = run([sys.executable, "-m", "venv", str(venv)],
                     cwd=tmp, timeout=300)
    check("plain venv created", rc == 0,
          err.decode("utf-8", "replace").strip()[-300:] if rc else "")
    if rc != 0:
        return
    cfg = (venv / "pyvenv.cfg").read_text(encoding="utf-8")
    check("venv has no system-site-packages",
          "include-system-site-packages = false" in cfg)
    bindir = venv / ("Scripts" if os.name == "nt" else "bin")
    venv_python = bindir / ("python.exe" if os.name == "nt"
                            else "python")
    console = bindir / ("truesharp.exe" if os.name == "nt"
                        else "truesharp")

    # Dependency-resolving install: no --no-deps, no
    # --no-build-isolation, no cache.  This is the network part.
    rc, out, err = run(
        [str(venv_python), "-m", "pip", "install",
         "--no-cache-dir", str(sdist)],
        cwd=tmp, timeout=900)
    tail = (out + err).decode("utf-8", "replace").strip().splitlines()
    check("pip install sdist with dependencies (build isolation)",
          rc == 0 and console.is_file(),
          tail[-1] if tail else f"rc={rc}")
    if rc != 0:
        for line in tail[-15:]:
            print("  pip:", line)
        return

    rc, out, _ = run(
        [str(venv_python), "-c",
         "import fontTools, truesharp;"
         "print(fontTools.version); print(truesharp.__version__);"
         "print(truesharp.__file__)"],
        cwd=tmp)
    lines = out.decode("utf-8", "replace").strip().splitlines()
    ft_version = lines[0] if lines else "?"
    check("venv resolved fonttools and truesharp 7.1.0rc2",
          rc == 0 and len(lines) == 3 and lines[1] == "7.1.0rc2",
          f"fonttools={ft_version} truesharp="
          f"{lines[1] if len(lines) > 1 else '?'}")
    check("installed package lives inside the venv",
          len(lines) == 3
          and Path(lines[2]).is_relative_to(venv),
          lines[2] if len(lines) > 2 else "")
    rc, out, _ = run([str(venv_python), "-m", "truesharp",
                      "--version"], cwd=tmp)
    check("python -m truesharp --version exit0",
          rc == 0 and b"unfrozen" in out,
          out.decode("utf-8", "replace").strip())
    bundled = sorted(
        p.name for p in
        (Path(lines[2]).parent / "examples").glob("*")) \
        if len(lines) == 3 else []
    check("installed package bundles examples",
          {"hello.tsharp", "compute.trs", "hint-H.tsharp",
           "standalone-H.tsharp", "outline-H.json"} <= set(bundled),
          ",".join(bundled))

    # Run from a cwd outside the working tree, on the examples as
    # shipped in the sdist, and byte-compare with the tree CLI.
    work = tmp / "work"
    (work / "venv-out").mkdir(parents=True)
    (work / "ws-out").mkdir()
    # Examples as shipped in the sdist (extract only those).
    (work / "examples").mkdir()
    with tarfile.open(sdist) as tar:
        for m in tar.getmembers():
            parts = m.name.split("/", 2)
            if len(parts) == 3 and parts[1] == "examples" \
                    and m.isfile():
                data = tar.extractfile(m).read()
                (work / "examples" / parts[2]).write_bytes(data)
    (work / "bad.tsharp").write_text(
        'glyph("A") { var x: int = 1.px; }\n', encoding="utf-8")
    font = str(DEJAVU)
    cases = [
        ("--help", ["--help"], 0, None),
        ("--version", ["--version"], 0, None),
        ("examples/hello.tsharp",
         ["../examples/hello.tsharp", "-o", "hello.ttf"],
         0, "hello.ttf"),
        ("examples/compute.trs",
         ["../examples/compute.trs", "-o", "compute.ttf"],
         0, "compute.ttf"),
        ("examples/standalone-H.tsharp --outline-json",
         ["../examples/standalone-H.tsharp",
          "--outline-json", "../examples/outline-H.json",
          "-o", "H.ttf"], 0, "H.ttf"),
        ("examples/standalone-H.tsharp --outline-font",
         ["../examples/standalone-H.tsharp",
          "--outline-font", font, "-o", "H-font.ttf"],
         0, "H-font.ttf"),
        ("examples/hint-H.tsharp Modify",
         ["../examples/hint-H.tsharp", "--input-font", font,
          "-o", "hinted.ttf"], 0, "hinted.ttf"),
        ("examples/hint-H.tsharp Modify --check",
         ["../examples/hint-H.tsharp", "--input-font", font,
          "--check"], 0, None),
        ("examples/compute.trs --check",
         ["../examples/compute.trs", "--check"], 0, None),
        ("diagnostic TH104 exit1",
         ["../bad.tsharp", "-o", "bad.ttf"], 1, "bad.ttf"),
        ("diagnostic json exit1",
         ["../bad.tsharp", "--format", "json"], 1, None),
        ("usage missing source exit2",
         ["../missing.trs"], 2, None),
    ]
    ws_cli = [sys.executable, str(ROOT / "truesharp.py")]
    for name, args, want_rc, outfile in cases:
        got = {}
        for label, cmd, sub in (("venv", [str(console)], "venv-out"),
                                ("ws", ws_cli, "ws-out")):
            rc, out, err = run(cmd + args, cwd=work / sub)
            data = None
            if outfile and (work / sub / outfile).is_file():
                data = (work / sub / outfile).read_bytes()
            got[label] = (rc, out, err, data)
        v, w = got["venv"], got["ws"]
        ok = v == w and v[0] == want_rc
        detail = (f"venv rc={v[0]} ws rc={w[0]} want={want_rc} "
                  f"stdout_same={v[1] == w[1]} "
                  f"stderr_same={v[2] == w[2]}")
        if outfile:
            detail += (f" file venv="
                       f"{len(v[3]) if v[3] else None}B/{sha(v[3])} "
                       f"ws={len(w[3]) if w[3] else None}B/"
                       f"{sha(w[3])}")
        if not ok and v[2]:
            detail += " venv_stderr=" + v[2].decode(
                "utf-8", "replace").strip().splitlines()[0]
        check(f"venv == workspace CLI byte-identical: {name}",
              ok, detail)


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        sdist = build_sdist(tmp)
        if sdist is None:
            return finish()
        if os.environ.get(NETWORK_ENV) == "1":
            network_part(tmp, sdist)
        else:
            skip("plain-venv dependency-resolving install + "
                 "console-script runs + byte comparison",
                 f"network part: set {NETWORK_ENV}=1 to run; "
                 "needs package-index access and installs "
                 "setuptools/fonttools into a throwaway venv")
    return finish()


def finish():
    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS"
          + (f", {len(SKIPS)} SKIP (not counted)"
             if SKIPS else ""))
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
