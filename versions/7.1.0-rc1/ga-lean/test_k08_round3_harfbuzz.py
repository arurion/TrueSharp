#!/usr/bin/env python3
"""K08 round 3: HarfBuzz legs that were unexecuted in round 2.

Round 2 left two GA-FAIL rows solely because `uharfbuzz` was not
importable from the system python: (a) GPOS (GA claim: 2,390 checks
vs HarfBuzz, originally non-deterministic) and (b) the whole-font
HarfBuzz kern leg (no GA count; OTS/FreeType legs were done).

Dependency policy: `uharfbuzz` must come from a public distribution
only (PyPI wheel, or the pre-existing audit venv which carries the
same 0.57.0).  This script does NOT install anything; if the import
fails it prints FAIL with the install command and exits non-zero,
so a missing dependency can never pass silently.

Method: kit/patched is copied to a temp dir (kit/ itself is never
written) and the existing `gpos_test.py` driver is run there under
its fixed seed (20261217, fixed before pair generation).  The
whole-font leg builds the round-2 A/V font (kern -80) via
fullfont.make and shapes AV/VA/AA/VV with kern on/off.

Expectations are not rewritten to fit: the GPOS checked count is
compared against the GA number 2,390 as-is, and a mismatch is
reported as GA-FAIL separately from wrapper failures.  No GA /
freeze / completion claim is made either way.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KIT = os.path.join(ROOT, "kit", "patched")
GA_GPOS_CHECKED = 2390

fails = []
ga_fails = []
count = 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def ga_fail(row, why):
    ga_fails.append(row)
    print(f"GA-FAIL {row}: {why}")


try:
    import uharfbuzz as hb
except ImportError:
    print("FAIL uharfbuzz not importable; install from PyPI only, "
          "e.g. `python3 -m pip install uharfbuzz` (public "
          "distribution), or run under the audit venv python. "
          "HarfBuzz legs NOT executed; GA-FAIL rows stand.")
    sys.exit(1)

print(f"uharfbuzz version: {getattr(hb, '__version__', 'unknown')}")

tmp = tempfile.mkdtemp(prefix="k08-hb-")
work = os.path.join(tmp, "patched")
shutil.copytree(KIT, work, ignore=shutil.ignore_patterns(
    "__pycache__", "*.ttf", "*.pyc"))
env = dict(os.environ)
sys.path.insert(0, work)
os.chdir(work)

# ---------------------------------------------------------------- GPOS
print("== 1. GPOS (gpos_test.py, fixed seed 20261217) ==")
print(f"GA: {GA_GPOS_CHECKED} checked vs HarfBuzz, 1 run, originally "
      "non-deterministic (seed fixed after pair generation). "
      "Current driver fixes the seed before generation.")
o = subprocess.run([sys.executable, "gpos_test.py"], cwd=work, env=env,
                   capture_output=True, text=True, timeout=600)
out = o.stdout + o.stderr
print(out.strip())
m = re.search(r"TOTAL checked=(\d+) empty=(\d+) mismatches=(\d+)", out)
if m:
    checked, empty, mism = (int(m.group(i)) for i in (1, 2, 3))
    check("GPOS driver rc=0, mismatches=0, empty=0",
          o.returncode == 0 and mism == 0 and empty == 0,
          f"rc={o.returncode} checked={checked} empty={empty} "
          f"mismatches={mism}")
    if checked != GA_GPOS_CHECKED:
        # Fixed-seed arithmetic: small pairs=289 distinct of 300
        # draws (11 collisions) -> 289+300=589, plus 900+900 for
        # the two chunked configs = 2389.  The GA run's 2390 is
        # consistent with 290 distinct small pairs in its
        # non-deterministic draw; that explains the off-by-one
        # but does not turn it into a reproduction.
        ga_fail("GPOS", f"checked={checked} != GA {GA_GPOS_CHECKED} "
                "(deterministic run, count mismatch; expectation "
                "not rewritten)")
    else:
        print(f"DISPOSITION GPOS: checked={checked} equals the GA "
              "count under the fixed-seed driver, mismatches=0. "
              "The original GA case set was non-deterministic, so "
              "this is count-and-result agreement under fixed "
              "conditions, not proof the identical case set ran.")
else:
    check("GPOS driver produced TOTAL line", False,
          f"rc={o.returncode}")
    ga_fail("GPOS", "driver did not complete; GA count not "
            "reproduced")

# ----------------------------------------------------------- whole font
print("== 2. whole font HarfBuzz kern leg ==")
print("GA: no count (OTS accept / HarfBuzz kern / FreeType load). "
      "Round 2 did OTS+FreeType; this is the missing kern leg on "
      "the same A/V font, kern (A,V)=-80, advances 1000.")
import fullfont  # noqa: E402

fd, path = tempfile.mkstemp(prefix="t_wholefont-", suffix=".ttf")
os.close(fd)
curve = [[(100, 0), (100, 1400), (600, 1400), (600, 0)]]
fullfont.make(path, [("A", 0x41, curve), ("V", 0x56, curve)],
              [1000, 1000], kern={("A", "V"): -80})
face = hb.Face(hb.Blob.from_file_path(path))
font = hb.Font(face)


def shape(text, kern=True):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": kern})
    return [(i.codepoint, p.x_advance)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


av = shape("AV")
va = shape("VA")
aa = shape("AA")
vv = shape("VV")
av_off = shape("AV", kern=False)
print(f"AV={av} VA={va} AA={aa} VV={vv} AV(kern off)={av_off}")
check("whole font AV kerned advance 920 (=1000-80), V advance 1000",
      [a for _, a in av] == [920, 1000], str(av))
check("whole font VA/AA/VV unkerned (1000,1000)",
      [a for _, a in va] == [1000, 1000]
      and [a for _, a in aa] == [1000, 1000]
      and [a for _, a in vv] == [1000, 1000],
      f"VA={va} AA={aa} VV={vv}")
check("whole font AV with kern feature off is 1000,1000",
      [a for _, a in av_off] == [1000, 1000], str(av_off))
os.unlink(path)
print("DISPOSITION フォント全体: HarfBuzz kern leg executed "
      "(AV -80 only, feature-off control). Combined with round-2 "
      "OTS/FreeType legs this row is a 7.1 fixed-condition "
      "measurement; GA had no count, so no GA reproduction is "
      "claimed.")

shutil.rmtree(tmp, ignore_errors=True)
print(f"RESULT: wrapper checks {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL; GA-FAIL rows: {ga_fails} "
      "(no GA/freeze declaration; not for acceptance tally)")
sys.exit(1 if fails else 0)
