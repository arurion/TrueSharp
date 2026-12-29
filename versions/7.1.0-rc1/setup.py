#!/usr/bin/env python3
"""Build staging for the TrueSharp 7.1.0-beta2 package (beta2 in
preparation, not yet declared; unfrozen draft).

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

Editable installs (`pip install -e .`) stage symlinks (copies where
symlinks are unavailable) of the same allowlist into
packaging/truesharp/, so edits to the working-tree sources are
picked up live.  Those staged links/copies are generated files:
they are gitignored and must not be committed or bundled.  Note a
plain copy fallback does NOT track later edits; re-run the editable
install after editing in that case.

sdist metadata: setuptools (measured 68.1.2, both the legacy
``setup.py sdist`` path and PEP 517 ``build_sdist``) writes the
sdist ``PKG-INFO`` without any ``Requires-Dist`` lines, even though
pyproject.toml declares dependencies; only the wheel conversion
adds them to wheel ``METADATA``.  Tools that read the sdist
``PKG-INFO`` alone therefore cannot see the dependencies.  The
``sdist`` command below patches ``Requires-Dist`` into the release
tree's ``PKG-INFO`` (top-level and egg-info copy) from the
distribution's own install/extras requirements -- pyproject.toml
stays the single source of truth, nothing is duplicated here.
The patch is idempotent: entries setuptools already emitted (in
any equivalent spelling) are not repeated, so a future setuptools
that writes them natively needs no change here.  Only the sdist
release tree is touched; the working-tree egg-info and wheel
metadata generation are unchanged.  Verified by
test_compiler11_pkginfo.py.
Private use only; do not upload to a public index.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py
from setuptools.command.develop import develop
from setuptools.command.editable_wheel import editable_wheel
from setuptools.command.sdist import sdist

ROOT = Path(__file__).resolve().parent

# Import closure of kit/patched/fullpath.py (standalone entry),
# verified by AST scan; see reports/compiler2-packaging.md.
PATCHED_MODULES = [
    "cmapspec", "comptest", "extraction", "fullfont", "fullpath",
    "geo", "gposspec", "ins_estimate", "refparser", "stage2_cases",
    "stage4_cases",
    "tsc", "tsfuzz", "tsparse", "vthelpers", "vtlib", "ws_guard",
]
# Modify profile modules reached via fullpath._load_modify_source().
MODIFY_MODULES = [
    "generate", "modify_proto", "source", "stackpeak", "storage_plan",
]
EXAMPLES = [
    "compute.trs", "hello.tsharp", "hint-H.tsharp", "outline-H.json",
    "standalone-H.tsharp", "truesharp.toml.example",
    "turing-sieve.trs", "hint-ppem.tsharp", "modify-capitals.tsharp",
    "font-metrics.tsharp", "explicit-points.tsharp",
    "compose-acute.tsharp", "outline-compose.json",
    "round-O.tsharp", "outline-O.json",
    "lowercase-i-p.tsharp", "outline-lowercase.json",
    "punctuation.tsharp", "outline-punctuation.json",
    "tabular-digits.tsharp", "outline-digits.json",
    "fullwidth-kana.tsharp", "outline-kana.json",
    "combining-marks.tsharp", "outline-marks.json",
    "whitespace.tsharp", "outline-whitespace.json",
    "astral-plane.tsharp", "outline-astral.json",
    "arrows.tsharp", "outline-arrows.json",
    "greek-letters.tsharp", "outline-greek.json",
    "math-operators.tsharp", "outline-math.json",
    "brackets.tsharp", "outline-brackets.json",
    "currency-symbols.tsharp", "outline-currency.json",
    "cyrillic-letters.tsharp", "outline-cyrillic.json",
    "hebrew-letters.tsharp", "outline-hebrew.json",
    "arabic-letters.tsharp", "outline-arabic.json",
    "devanagari-letters.tsharp", "outline-devanagari.json",
    "thai-letters.tsharp", "outline-thai.json",
    "hangul-syllables.tsharp", "outline-hangul.json",
    "georgian-letters.tsharp", "outline-georgian.json",
    "armenian-letters.tsharp", "outline-armenian.json",
    "ethiopic-syllables.tsharp", "outline-ethiopic.json",
    "runic-letters.tsharp", "outline-runic.json",
    "mongolian-letters.tsharp", "outline-mongolian.json",
    "tibetan-letters.tsharp", "outline-tibetan.json",
    "lao-letters.tsharp", "outline-lao.json",
    "khmer-letters.tsharp", "outline-khmer.json",
    "myanmar-letters.tsharp", "outline-myanmar.json",
    "sinhala-letters.tsharp", "outline-sinhala.json",
    "malayalam-letters.tsharp", "outline-malayalam.json",
    "cherokee-letters.tsharp", "outline-cherokee.json",
    "bengali-letters.tsharp", "outline-bengali.json",
    "gujarati-letters.tsharp", "outline-gujarati.json",
    "gurmukhi-letters.tsharp", "outline-gurmukhi.json",
    "oriya-letters.tsharp", "outline-oriya.json",
    "tamil-letters.tsharp", "outline-tamil.json",
    "kannada-letters.tsharp", "outline-kannada.json",
    "telugu-letters.tsharp", "outline-telugu.json",
    "syriac-letters.tsharp", "outline-syriac.json",
    "thaana-letters.tsharp", "outline-thaana.json",
    "nko-letters.tsharp", "outline-nko.json",
    "ogham-letters.tsharp", "outline-ogham.json",
    "tifinagh-letters.tsharp", "outline-tifinagh.json",
    "glagolitic-letters.tsharp", "outline-glagolitic.json",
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
    + [("docs/release-notes.md", "docs/release-notes.md")]
    + [("LIMITATIONS.md", "LIMITATIONS.md")]
    + [(f"examples/{e}", f"examples/{e}") for e in EXAMPLES]
)


def _stage_into(pkg_dir: Path, link: bool) -> None:
    for src_rel, dst_rel in STAGED:
        src = ROOT / src_rel
        if not src.is_file():
            raise SystemExit(
                f"packaging: allowlisted source missing: {src_rel}")
        dst = pkg_dir / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink() or dst.exists():
            dst.unlink()
        if link:
            try:
                dst.symlink_to(src)
                continue
            except OSError:
                pass  # fall back to a copy (see module docstring)
        shutil.copyfile(src, dst)


class StagingBuildPy(build_py):
    def run(self) -> None:
        super().run()
        _stage_into(Path(self.build_lib) / "truesharp", link=False)


class StagingEditableWheel(editable_wheel):
    def run(self) -> None:
        _stage_into(ROOT / "packaging" / "truesharp", link=True)
        super().run()


class StagingDevelop(develop):
    def run(self) -> None:
        _stage_into(ROOT / "packaging" / "truesharp", link=True)
        super().run()


def _parse_requirement(text: str):
    """PEP 508 parse via setuptools' vendored packaging, or None."""
    try:
        from setuptools.extern.packaging.requirements import (
            Requirement,
        )
    except Exception:
        return None
    try:
        return Requirement(text)
    except Exception:
        return None


def _requires_dist_key(text: str):
    """Canonical identity of a Requires-Dist value, for dedupe.

    Equivalent spellings (``fonttools>=4.46`` vs
    ``fonttools >=4.46``, marker quote style) map to one key, so
    entries a future setuptools emits natively are recognised and
    not duplicated by the sdist patch below.
    """
    req = _parse_requirement(text)
    if req is None:
        return ("raw", text.strip())
    return (
        re.sub(r"[-_.]+", "-", req.name).lower(),
        tuple(sorted(req.extras)),
        str(req.specifier),
        req.url or "",
        str(req.marker) if req.marker else "",
    )


def _format_requires_dist(requirement: str, marker: str | None) -> str:
    """One Requires-Dist value, spelled as wheel METADATA spells it."""
    req = _parse_requirement(requirement)
    if req is None:
        text = requirement.strip()
        if marker and ";" not in text:
            text += f" ; {marker}"
        elif marker:
            base, _, own = text.partition(";")
            text = f"{base.strip()} ; ({own.strip()}) and ({marker})"
        return text
    extras = (f"[{','.join(sorted(req.extras))}]"
              if req.extras else "")
    text = f"{req.name}{extras}"
    if req.url:
        text += f" @ {req.url}"
    elif req.specifier:
        text += f" {req.specifier}"
    markers = [str(req.marker)] if req.marker else []
    if marker:
        markers.append(marker)
    if markers:
        joined = " and ".join(
            f"({m})" if len(markers) > 1 else m for m in markers)
        text += f" ; {joined}"
    return text


def _desired_requires_dist(dist) -> list[str]:
    """Requires-Dist values implied by the distribution itself.

    ``install_requires`` holds the unconditional requirements.
    setuptools moves marker-carrying ones (here
    ``tomli>=2.0; python_version < "3.11"``) into
    ``extras_require`` under a ``":<condition>"`` key, and real
    extras under ``"<extra>"`` / ``"<extra>:<condition>"`` keys;
    all three shapes are unfolded back into markers, mirroring
    what the wheel conversion does from requires.txt.  Duplicates
    across representations collapse to one entry.
    """
    desired: list[str] = []
    seen = set()

    def add(requirement: str, marker: str | None = None) -> None:
        text = _format_requires_dist(requirement, marker)
        key = _requires_dist_key(text)
        if key not in seen:
            seen.add(key)
            desired.append(text)

    for requirement in dist.install_requires or []:
        add(requirement)
    for extra in sorted(dist.extras_require or {}):
        name, _, condition = extra.partition(":")
        markers = []
        if condition:
            markers.append(condition)
        if name:
            normalized = re.sub(r"[-_.]+", "-", name).lower()
            markers.append(f'extra == "{normalized}"')
        marker = " and ".join(
            f"({m})" if len(markers) > 1 else m
            for m in markers) or None
        for requirement in dist.extras_require[extra]:
            add(requirement, marker)
    return desired


def _patch_pkg_info(path: Path, desired: list[str]) -> None:
    """Insert missing Requires-Dist lines into a PKG-INFO header."""
    if not desired or not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    if "\r\n\r\n" in text:
        header, _, body = text.partition("\r\n\r\n")
        header = header.replace("\r\n", "\n")
        body = body.replace("\r\n", "\n")
        separator = "\n\n"
    else:
        header, separator, body = text.partition("\n\n")
    existing = {
        _requires_dist_key(line.split(":", 1)[1].strip())
        for line in header.splitlines()
        if line.lower().startswith("requires-dist:")
    }
    missing = [d for d in desired
               if _requires_dist_key(d) not in existing]
    if not missing:
        return
    lines = header.splitlines()
    lines.extend(f"Requires-Dist: {d}" for d in missing)
    patched = "\n".join(lines) + "\n"
    if separator:
        patched += "\n" + body
    # The release tree may hard-link the working-tree egg-info;
    # unlink first so patching never mutates the source tree.
    path.unlink()
    path.write_text(patched, encoding="utf-8")


class RequiresDistSdist(sdist):
    """sdist whose PKG-INFO carries Requires-Dist (see docstring)."""

    def make_release_tree(self, base_dir, files) -> None:
        super().make_release_tree(base_dir, files)
        if self.dry_run:
            return
        desired = _desired_requires_dist(self.distribution)
        base = Path(base_dir)
        _patch_pkg_info(base / "PKG-INFO", desired)
        egg_info = self.get_finalized_command("egg_info").egg_info
        if egg_info:
            rel = Path(egg_info)
            # Only the in-tree egg-info copy is patched; an
            # absolute or escaping --egg-base points at the
            # source tree and must not be rewritten.
            if not rel.is_absolute() and ".." not in rel.parts:
                _patch_pkg_info(base / rel / "PKG-INFO", desired)


setup(cmdclass={"build_py": StagingBuildPy,
                "editable_wheel": StagingEditableWheel,
                "develop": StagingDevelop,
                "sdist": RequiresDistSdist})
