#!/usr/bin/env python3
"""K08 round 2: disposition drivers for the 8 GA "partial" rows.

Rows: v40 compatibility, SHP batch, GPOS, composite glyphs, whole
font, mini compiler, Phase 3/5/7, geometry compiler.

Method: kit/patched is copied to a temp dir (kit/ itself is never
written) and existing drivers are run there under fixed conditions;
rows without a verdict driver get a small new driver here (v40
SHPIX-after-IUP, SHP 254-batch, composite flags, whole-font
OTS/FreeType).  Each row prints the GA claim, the fixed condition,
the actual result, and a disposition.  A disposition of GA-FAIL
means the GA number/claim was NOT reproduced (missing dependency,
count mismatch, or verdict conflation); GA-FAIL rows are printed
loudly and counted separately from wrapper check failures.

This does NOT declare GA/freeze and must not be counted into any
acceptance tally.  Exit code is non-zero only if a wrapper check
(fixed-condition expectation) fails.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KIT = os.path.join(ROOT, "kit", "patched")
QEMU = os.path.join(ROOT, "kit", "tools", "ftruncnt",
                    "qemu-i386-static")
OTS = os.path.join(ROOT, "kit", "tools", "ots-build", "build",
                   "ots-sanitize")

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


def disposition(row, text):
    print(f"DISPOSITION {row}: {text}")


tmp = tempfile.mkdtemp(prefix="k08-partial8-")
work = os.path.join(tmp, "patched")
shutil.copytree(KIT, work, ignore=shutil.ignore_patterns(
    "__pycache__", "*.ttf", "*.pyc"))
env = dict(os.environ)
if os.path.exists(QEMU):
    env["QEMU_I386"] = QEMU
sys.path.insert(0, work)
os.chdir(work)


def run_driver(args, timeout=300):
    o = subprocess.run([sys.executable] + args, cwd=work, env=env,
                       capture_output=True, text=True, timeout=timeout)
    return o.returncode, o.stdout + o.stderr


import vtlib  # noqa: E402
from vtlib import NOAUTO, P, build_font, op  # noqa: E402

BUILDS = ("ftrun", "ftrun2121")


def run_glyph(path, build, ppem=16, interp=35, gids=(1,)):
    vtlib.FTRUN = os.path.join(work, build)
    r, _ = vtlib.run(path, ppem=ppem, interp=interp,
                     flags=NOAUTO | 0x80, gids=gids)
    return r


# ---------------------------------------------------------------- v40
print("== 1. v40 compatibility ==")
print("GA: no count; DELTAP/SHPIX partial only. DELTAP v40 already "
      "covered by test_k08_ga_drivers_a (interp40). New here: "
      "SHPIX after IUP, interp{35,40} x INSTCTRL{off,on} x 2 builds")
bad = []
for instctrl in (False, True):
    prog = bytes([0xB1, 4, 3, 0x8E]) if instctrl else b""
    prog += (op("SVTCA1") + op("IUP0") + op("IUP1")
             + P(1) + op("SLOOP") + P(0) + P(64) + op("SHPIX"))
    with vtlib.temp_ttf("t_v40-") as path:
        build_font(path, prog, npts=4)
        for b in BUILDS:
            for interp in (35, 40):
                r = run_glyph(path, b, interp=interp)
                exp = 0 if (interp == 40 and not instctrl) else 64
                got = r[0]["pts"][0][0] if r and r[0]["pts"] else None
                if not r or r[0]["err"] or got != exp:
                    bad.append((b, interp, instctrl, got, exp))
check("v40 SHPIX-after-IUP 8 executions match spec rule",
      not bad, str(bad))
disposition("v40", "7.1新規固定実測 (8実行)。GA件数は無く再現主張は"
            "しない。DELTAP分はdrivers_a側")

# ---------------------------------------------------------------- SHP
print("== 2. SHP batch ==")
print("GA: no count; no standalone boundary driver. New here: "
      "600 points, rep MDAP[0]+SHPIX+64, followers SHP[1] in "
      "254/254/91 batches, 2 builds")
N = 600
prog = op("SVTCA0") + P(0) + bytes([0x2E])
prog += P(1) + op("SLOOP") + P(0) + P(64) + op("SHPIX")
for i in range(1, N, 254):
    ch = list(range(i, min(i + 254, N)))
    prog += P(len(ch)) + op("SLOOP") + b"".join(P(q) for q in ch)
    prog += bytes([0x33])  # SHP[1]
bad = []
with vtlib.temp_ttf("t_shp-") as path:
    build_font(path, prog, npts=N, maxstack=300)
    for b in BUILDS:
        r = run_glyph(path, b)
        ys = [p[1] for p in r[0]["pts"]] if r else []
        # build_font's duplicate last point collapses: 599 returned
        if not r or r[0]["err"] or len(ys) < 599 \
                or not all(y == 64 for y in ys):
            bad.append((b, r[0]["err"] if r else None, len(ys)))
check("SHP[1] 254-batch followers all move +64 (2 builds)",
      not bad, str(bad))
disposition("SHP", "7.1新規固定実測 (600点・254バッチ・2ビルド)。"
            "GA件数は無く再現主張はしない")

# --------------------------------------------------------------- GPOS
print("== 3. GPOS ==")
print("GA: 2,390 checked vs HarfBuzz, 1 run, originally "
      "non-deterministic. Current gpos_test.py: seed fixed, "
      "900x3 probe structure")
rc, out = run_driver(["gpos_test.py"])
print(out.strip()[-500:])
m = re.search(r"TOTAL checked=(\d+) empty=(\d+) mismatches=(\d+)", out)
if m:
    checked, empty, mism = (int(m.group(i)) for i in (1, 2, 3))
    check("GPOS driver runs, mismatches=0", rc == 0 and mism == 0,
          f"checked={checked} empty={empty}")
    if checked != 2390:
        ga_fail("GPOS", f"checked={checked} != GA 2390 "
                "(deterministic but count mismatch)")
    disposition("GPOS", "部分対応のまま (件数不一致)")
else:
    ga_fail("GPOS", "driver did not run in this environment "
            f"(rc={rc}); GA 2390 not reproduced")
    disposition("GPOS", "未再現 (実行環境の依存欠落。期待値は"
                "書き換えていない)")

# ----------------------------------------------------------- composite
print("== 4. composite glyphs ==")
print("GA: no count (offset width, empty/nested empty, "
      "instructions). comptest.py is library-only; new driver here")
import comptest  # noqa: E402
fd, path = tempfile.mkstemp(suffix=".ttf")
os.close(fd)
comptest.build(path, [("X", [("A", 10, 20), ("acute", 300, -5)],
                       b"\x00"),
                      ("E", [("space", 0, 0)], None),
                      ("N", [("X", 0, 0)], None)])
fx, ilen_x = comptest.parse_flags(path, "X")
fe, ilen_e = comptest.parse_flags(path, "E")
fn, ilen_n = comptest.parse_flags(path, "N")
print(f"X flags={fx} ilen={ilen_x}; E flags={fe} ilen={ilen_e}; "
      f"N flags={fn} ilen={ilen_n}")
check("composite byte offset (10,20) no WORDS bit, MORE set",
      fx[0][0] & 0x0001 == 0 and fx[0][0] & 0x0020
      and fx[0][2:] == (10, 20))
check("composite word offset (300,-5) WORDS+INSTRUCTIONS, ilen=1",
      fx[1][0] & 0x0001 and fx[1][0] & 0x0100
      and fx[1][2:] == (300, -5) and ilen_x == 1)
check("composite empty component and nested composite parse",
      fe[0][2:] == (0, 0) and ilen_e is None
      and fn[0][1] == 4 and ilen_n is None)
disposition("複合グリフ", "7.1新規固定実測 (3ケース)。GA件数は無く"
            "再現主張はしない")

# ----------------------------------------------------------- whole font
print("== 5. whole font ==")
print("GA: no count (OTS accept, HarfBuzz kern, FreeType load). "
      "fullfont.py is library-only; new driver here")
import fullfont  # noqa: E402
curve = [[(100, 0), (100, 1400), (600, 1400), (600, 0)]]
fullfont.make(path, [("A", 0x41, curve), ("V", 0x56, curve)],
              [1000, 1000], kern={("A", "V"): -80})
ots_ok = None
if os.path.exists(OTS):
    o = subprocess.run([OTS, path], capture_output=True, text=True)
    ots_ok = o.returncode == 0
    print(f"OTS rc={o.returncode} {o.stdout.strip()[:80]}")
check("whole font OTS accepts", ots_ok is True,
      f"ots_ok={ots_ok}")
r = run_glyph(path, "ftrun", gids=(1, 2))
check("whole font FreeType loads both glyphs err=0",
      len(r) == 2 and all(d["err"] == 0 for d in r),
      str([(d["err"], len(d["pts"])) for d in r]))
try:
    import uharfbuzz  # noqa: F401
    hb_ok = True
except ImportError:
    hb_ok = False
if not hb_ok:
    ga_fail("フォント全体", "HarfBuzz kern leg not run "
            "(uharfbuzz absent); OTS/FreeType legs only")
disposition("フォント全体", "部分対応のまま (HarfBuzz脚未実行)"
            if not hb_ok else "7.1新規固定実測")

# -------------------------------------------------------- mini compiler
print("== 6. mini compiler (scalar subset) ==")
print("GA: seed0..9 x 60 = 600 programs, 2 builds = 1,200 "
      "executions, mismatches 0 (function-call branch unreachable "
      "in generator). Running tsdrive.py 0 10 60")
rc, out = run_driver(["tsdrive.py", "0", "10", "60"])
print(out.strip()[-600:])
m = re.search(r"program executions.*?: (\d+), value mismatches: "
              r"(\d+), VM errors: (\d+)", out)
if m:
    tot, badv, errs = (int(m.group(i)) for i in (1, 2, 3))
    check("mini compiler value mismatches = 0", badv == 0,
          f"executions={tot} vm_errors={errs} rc={rc}")
    if tot != 1200:
        ga_fail("ミニコンパイラ",
                f"executions={tot} != GA 1200 (runner count "
                "differs: ftruncnt32 leg included)")
    if errs:
        ga_fail("ミニコンパイラ",
                f"VM errors={errs} (err139 loop-cap cases; "
                "tsdrive verdict conflates them with failures, "
                f"rc={rc})")
    disposition("ミニコンパイラ", "部分対応のまま (実行数・"
                "err139判定の不一致)")
else:
    ga_fail("ミニコンパイラ", f"tsdrive did not complete rc={rc}")
    disposition("ミニコンパイラ", "未再現")

# ------------------------------------------------------------ Phase357
print("== 7. Phase 3/5/7 ==")
print("GA: IP, 600-point SHPIX, MIRP representative values. "
      "phase_test.py prints values only; wrapper asserts them. "
      "v40 leg is row 1 above")
rc, out = run_driver(["phase_test.py"])
print(out.strip())
check("phase IP y = [123, 288] both builds",
      out.count("y[1],y[2] = 123 288") == 2)
check("phase SHPIX 600 all +40 both builds",
      out.count("all points moved by +40: True") == 2)
check("phase MIRP[0x1D]=256 / MIRP[0x00]=150 both builds",
      out.count("MIRP[0x1D] err 0 point1.y = 256") == 2
      and out.count("MIRP[0x00] err 0 point1.y = 150") == 2)
disposition("Phase 3/5/7", "判定付きで7.1固定実測 (IP/SHPIX600/"
            "MIRP)。GA件数は600点のみで再現主張はしない")

# -------------------------------------------------------------- geometry
print("== 8. geometry compiler (straight contours) ==")
print("GA: seed0..143 x 15ppem x Preserve2 x 2builds = 8,640 "
      "executions; compared rate 1,473/2,954=49.9% (1 condition). "
      "Running geo_test.py 0 144")
rc, out = run_driver(["geo_test.py", "0", "144"])
print(out.strip())
m = re.search(r"compared axis coords: (\d+)/(\d+) = ([\d.]+)%", out)
check("geometry mismatches/errors = 0, rc=0",
      rc == 0 and "cases with mismatches/errors: 0" in out)
if m:
    comp, total = int(m.group(1)), int(m.group(2))
    print(f"compared {comp}/{total} = {m.group(3)}% "
          "(touched axis coords only; simulator shares selector "
          "resolution with compiler)")
    ga_fail("幾何コンパイラ",
            f"compared {comp}/{total} is the all-conditions "
            "denominator, not GA's 1,473/2,954 single-condition "
            "rate; execution count 8,640 is not printed by driver")
disposition("幾何コンパイラ", "部分対応のまま (分母の定義不一致。"
            "全座標一致とは主張しない)")

shutil.rmtree(tmp, ignore_errors=True)
print(f"RESULT: wrapper checks {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL; GA-FAIL rows: {ga_fails} "
      "(no GA/freeze declaration; not for acceptance tally)")
sys.exit(1 if fails else 0)
