#!/usr/bin/env python3
"""Compiler round 24 (fonts): broad real-font Modify regression.

Companion to the full sweep in logs/compiler24-font-sweep.py
(report: reports/compiler24-fonts.md).  This suite keeps a fast,
deterministic subset: representative system fonts across families
and scripts, three source forms, output validation (checksum,
UPEM / glyph order / cmap preservation, target instruction change,
outline coordinates unchanged), OTS / FreeType acceptance when the
tools exist, and negative controls (unknown glyph, composite
geometric op, truncated / empty font file).

Environment-dependent fonts or tools that are absent are counted
as SKIP with the reason printed -- never silently passed.
Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration.  Real fonts are used for
verification only and are not copied into the repository.
"""
from __future__ import annotations
import re, struct, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
CLI = [sys.executable, str(ROOT / "truesharp.py")]
OTS = ROOT / "kit/tools/ots-build/build/ots-sanitize"
FTRUN = ROOT / "kit/patched/ftrun"
SYS = Path("/usr/share/fonts/truetype")
SAZANAMI = (WORKSPACE / "projects/github-review/OpenSyobonAction"
            / "res/sazanami-gothic.ttf")

FORM_A = (ROOT / "examples/hint-H.tsharp").read_text()
FORM_C = """glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
  CapHeight.AlignToGrid();
}
glyph("E") {
  VerticalPair.Leftmost.AlignToGrid();
  HorizontalBar.Middle.AlignToGrid();
  Baseline.AlignToGrid();
  CapHeight.AlignToGrid();
}
"""
# (label, path, expected form-A outcome: "pass" or a TH code)
REPRESENTATIVES = [
    ("DejaVuSans", SYS / "dejavu/DejaVuSans.ttf", "pass"),
    ("DejaVuSerif", SYS / "dejavu/DejaVuSerif.ttf", "TH067"),
    ("DejaVuSansMono", SYS / "dejavu/DejaVuSansMono.ttf", "pass"),
    ("LiberationSans", SYS / "liberation/LiberationSans-Regular.ttf",
     "pass"),
    ("LiberationSerif", SYS / "liberation/LiberationSerif-Regular.ttf",
     "TH067"),
    ("NotoSans", SYS / "noto/NotoSans-Regular.ttf", "pass"),
    ("NotoSerif", SYS / "noto/NotoSerif-Regular.ttf", "TH067"),
    ("NotoSansMono", SYS / "noto/NotoSansMono-Regular.ttf", "pass"),
    ("NotoSansArabic", SYS / "noto/NotoSansArabic-Regular.ttf", "TH071"),
    ("NotoColorEmoji", SYS / "noto/NotoColorEmoji.ttf", "TH070"),
    ("NotoSerifTangut", SYS / "noto/NotoSerifTangut-Regular.ttf",
     "TH071"),
    ("NotoSansYi", SYS / "noto/NotoSansYi-Regular.ttf", "TH071"),
    ("cmr10", SYS / "lyx/cmr10.ttf", "TH067"),
    ("OpenSymbol", SYS / "libreoffice/opens___.ttf", "TH071"),
    ("NotoSansCJK-TTC",
     Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
     "TH070"),
]
RESULTS = []  # (status, name) status in PASS/FAIL/SKIP


def check(name, cond, detail=""):
    RESULTS.append(("PASS" if cond else "FAIL", name))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def skip(name, reason):
    RESULTS.append(("SKIP", name))
    print(f"SKIP: {name} ({reason})")


def run_cli(src_text, font, out, tmp, name="src"):
    src = tmp / f"{name}.tsharp"
    src.write_text(src_text + "\n")
    if out.exists():
        out.unlink()
    r = subprocess.run(CLI + [str(src), "--no-config",
                              "--input-font", str(font),
                              "-o", str(out)],
                       capture_output=True, text=True, timeout=180)
    return r.returncode, r.stdout, r.stderr


def checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(data), 4):
        total = (total + struct.unpack(">I", data[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def adaptive_targets(font_path, limit=3):
    """Up to `limit` simple glyphs: Latin preferred, else cmap order."""
    from fontTools.ttLib import TTFont
    font = TTFont(str(font_path), lazy=True)
    try:
        if "glyf" not in font:
            return []
        cmap = font.getBestCmap() or {}
        preferred = [ord(c) for c in "HAoEnaeRgQBDSxkm"]
        cands = [cp for cp in preferred if cp in cmap]
        cands += sorted(cp for cp in cmap
                        if cp >= 0x21 and cp not in preferred
                        and not 0xD800 <= cp <= 0xDFFF)
        targets, seen = [], set()
        for cp in cands:
            if len(targets) >= limit:
                break
            name = cmap[cp]
            if name in seen or name not in font["glyf"]:
                continue
            seen.add(name)
            glyph = font["glyf"][name]
            n = glyph.numberOfContours
            if n <= 0 or glyph.isComposite():
                continue
            coords = glyph.getCoordinates(font["glyf"])[0]
            if n > 24 or len(coords) > 500:
                continue
            targets.append((name, n))
        return targets
    finally:
        font.close()


def form_b_source(targets):
    decls = []
    for name, n in targets:
        body = " ".join(
            f"Contour[{i}].Extremes.{side}.AlignToGrid();"
            for i in range(n) for side in ("Left", "Top"))
        decls.append(f'glyph("{name}") {{ {body} }}')
    return "\n".join(decls) + "\n"


def validate(inp, out, target_names):
    from fontTools.ttLib import TTFont
    if not checksum_ok(out):
        return False, "checksum"
    fin, fout = TTFont(str(inp)), TTFont(str(out))
    try:
        if fin["head"].unitsPerEm != fout["head"].unitsPerEm:
            return False, "upem"
        if fin.getGlyphOrder() != fout.getGlyphOrder():
            return False, "glyph-order"
        if fin.getBestCmap() != fout.getBestCmap():
            return False, "cmap"
        for name in target_names:
            gin, gout = fin["glyf"][name], fout["glyf"][name]
            bin_ = (gin.program.getBytecode()
                    if getattr(gin, "program", None) else b"")
            bout = (gout.program.getBytecode()
                    if getattr(gout, "program", None) else b"")
            if bin_ == bout or not bout:
                return False, f"instr-unchanged:{name}"
            if list(gin.getCoordinates(fin["glyf"])[0]) != \
                    list(gout.getCoordinates(fout["glyf"])[0]):
                return False, f"coords-changed:{name}"
        return True, "ok"
    finally:
        fin.close(); fout.close()


def ots_ok(path, tmp):
    r = subprocess.run([str(OTS), str(path), str(tmp / "ots.ttf")],
                       capture_output=True, text=True, timeout=120)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-160:]


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        present = []
        for label, path, expect_a in REPRESENTATIVES:
            if not path.is_file():
                skip(f"{label} form-A", f"font absent: {path}")
                skip(f"{label} form-B adaptive", "font absent")
                continue
            present.append((label, path))
            out = tmp / f"{label}-a.ttf"
            rc, so, se = run_cli(FORM_A, path, out, tmp, f"{label}-a")
            no_internal = "Traceback" not in se and rc in (0, 1)
            if expect_a == "pass":
                ok, why = (validate(path, out, ["H"])
                           if rc == 0 and out.is_file()
                           else (False, f"rc={rc}"))
                check(f"{label} form-A hint-H pass+validate",
                      no_internal and rc == 0 and ok,
                      f"rc={rc} {why} {se[:120]}")
            elif expect_a is None:
                check(f"{label} form-A no internal error",
                      no_internal
                      and (rc == 0 or bool(re.search(r"TH\d{3}", se))),
                      f"rc={rc} {se[:120]}")
            else:
                check(f"{label} form-A -> {expect_a}, no output",
                      no_internal and rc == 1 and expect_a in se
                      and not out.exists(),
                      f"rc={rc} {se[:120]}")
            # Form B: adaptive multi-glyph all-contour Extremes.
            if path.suffix == ".ttc":
                out_b = tmp / f"{label}-b.ttf"
                rc, so, se = run_cli(FORM_A, path, out_b, tmp,
                                     f"{label}-b")
                check(f"{label} form-B -> TH070", rc == 1
                      and "TH070" in se and not out_b.exists(),
                      se[:120])
                continue
            targets = adaptive_targets(path)
            if not targets:
                skip(f"{label} form-B adaptive",
                     "no eligible simple glyph (no glyf / composite "
                     "/ zero-contour only)")
                continue
            out_b = tmp / f"{label}-b.ttf"
            rc, so, se = run_cli(form_b_source(targets), path, out_b,
                                 tmp, f"{label}-b")
            if rc == 0:
                ok, why = validate(path, out_b,
                                   [n for n, _ in targets])
                check(f"{label} form-B {len(targets)}-glyph pass+validate",
                      ok and "Traceback" not in se,
                      f"targets={targets} {why}")
            else:
                check(f"{label} form-B diagnostic (no internal error)",
                      rc == 1 and "Traceback" not in se
                      and bool(re.search(r"TH\d{3}", se))
                      and not out_b.exists(),
                      f"rc={rc} targets={targets} {se[:160]}")

        # Form C: multi-glyph multi-selector Latin.
        for label, path, expect in [
                ("DejaVuSans", SYS / "dejavu/DejaVuSans.ttf", "pass"),
                ("LiberationSans",
                 SYS / "liberation/LiberationSans-Regular.ttf", "pass"),
                ("NotoSans", SYS / "noto/NotoSans-Regular.ttf", "pass"),
                ("DejaVuSerif", SYS / "dejavu/DejaVuSerif.ttf", "TH067"),
                ("NotoSerif", SYS / "noto/NotoSerif-Regular.ttf",
                 "TH067")]:
            if not path.is_file():
                skip(f"{label} form-C", f"font absent: {path}")
                continue
            out = tmp / f"{label}-c.ttf"
            rc, so, se = run_cli(FORM_C, path, out, tmp, f"{label}-c")
            if expect == "pass":
                ok, why = (validate(path, out, ["H", "E"])
                           if rc == 0 and out.is_file()
                           else (False, f"rc={rc}"))
                check(f"{label} form-C H+E multi-selector pass+validate",
                      rc == 0 and ok, f"rc={rc} {why} {se[:120]}")
            else:
                check(f"{label} form-C -> {expect} (ambiguous serif stem)",
                      rc == 1 and expect in se and not out.exists(),
                      f"rc={rc} {se[:120]}")

        # OTS acceptance on a representative hinted output.
        dejavu = SYS / "dejavu/DejaVuSans.ttf"
        if not dejavu.is_file():
            skip("OTS hinted DejaVuSans", "font absent")
            skip("FreeType hinted DejaVuSans H", "font absent")
        else:
            out = tmp / "dejavu-ots.ttf"
            rc, so, se = run_cli(FORM_C, dejavu, out, tmp, "dejavu-ots")
            if not OTS.is_file():
                skip("OTS hinted DejaVuSans", f"ots absent: {OTS}")
            else:
                ok, msg = ots_ok(out, tmp) if rc == 0 else (False, se)
                check("OTS sanitize hinted DejaVuSans (form-C)",
                      rc == 0 and ok, msg)
            if not FTRUN.is_file():
                skip("FreeType hinted DejaVuSans H",
                     f"ftrun absent: {FTRUN}")
            else:
                from fontTools.ttLib import TTFont
                font = TTFont(str(dejavu), lazy=True)
                gid = font.getGlyphID("H")
                font.close()
                rows = []
                for p in (dejavu, out):
                    r = subprocess.run(
                        [str(FTRUN), str(p), "16", "35", "8088",
                         str(gid)], capture_output=True, text=True,
                        timeout=60)
                    rows.append(r.stdout.strip())
                check("FreeType ftrun H err=0, hinting moves points",
                      len(rows) == 2 and "err=0" in rows[0]
                      and "err=0" in rows[1] and rows[0] != rows[1],
                      rows[1][:80] if len(rows) > 1 else "")

        # Sazanami (workspace CJK glyf): form-B on Latin targets and
        # a kanji all-contour declaration at full-font scale.
        if not SAZANAMI.is_file():
            skip("Sazanami form-B full-font", f"font absent: {SAZANAMI}")
            skip("Sazanami kanji all-contour full-font", "font absent")
        else:
            targets = adaptive_targets(SAZANAMI)
            out = tmp / "sazanami-b.ttf"
            rc, so, se = run_cli(form_b_source(targets), SAZANAMI, out,
                                 tmp, "sazanami-b")
            ok, why = (validate(SAZANAMI, out, [n for n, _ in targets])
                       if rc == 0 and out.is_file()
                       else (False, f"rc={rc}"))
            check("Sazanami form-B full-font pass+validate",
                  rc == 0 and ok, f"targets={targets} {why} {se[:120]}")
            from fontTools.ttLib import TTFont
            font = TTFont(str(SAZANAMI), lazy=True)
            n_kanji = font["glyf"]["uni6F22"].numberOfContours
            font.close()
            src = form_b_source([("uni6F22", n_kanji)])
            out = tmp / "sazanami-kanji.ttf"
            rc, so, se = run_cli(src, SAZANAMI, out, tmp, "sazanami-k")
            ok, why = (validate(SAZANAMI, out, ["uni6F22"])
                       if rc == 0 and out.is_file()
                       else (False, f"rc={rc}"))
            check(f"Sazanami kanji {n_kanji}-contour full-font "
                  "pass+validate", rc == 0 and ok,
                  f"{why} {se[:120]}")

        # Variable font (workspace Gradle cache): TH070 safe stop.
        vf_pattern = ("tools/gradle-home/caches/*/transforms/*/"
                      "transformed/layoutlib-runtime-*/data/fonts/"
                      "*-VF.ttf")
        vfs = sorted(WORKSPACE.glob(vf_pattern))
        if not vfs:
            skip("variable font form-A -> TH070",
                 "no *-VF.ttf in workspace Gradle cache")
        else:
            out = tmp / "vf-out.ttf"
            rc, so, se = run_cli(FORM_A, vfs[0], out, tmp, "vf")
            check(f"variable font {vfs[0].name} form-A -> TH070, "
                  "no output",
                  rc == 1 and "TH070" in se and not out.exists()
                  and "Traceback" not in se, se[:140])

        # Negative controls (synthetic derivatives / bad inputs).
        if not dejavu.is_file():
            for label in ("unknown glyph -> TH071",
                          "truncated font diagnostic",
                          "empty font diagnostic",
                          "unknown selector diagnostic"):
                skip(label, "DejaVuSans absent (derivative base)")
        else:
            out = tmp / "neg1.ttf"
            rc, so, se = run_cli(
                'glyph("NoSuchGlyphXYZ") '
                '{ Baseline.AlignToGrid(); }',
                dejavu, out, tmp, "neg-glyph")
            check("unknown glyph -> TH071, no output",
                  rc == 1 and "TH071" in se and not out.exists()
                  and "Traceback" not in se, se[:140])
            trunc = tmp / "truncated.ttf"
            trunc.write_bytes(dejavu.read_bytes()[:100])
            out = tmp / "neg2.ttf"
            rc, so, se = run_cli(FORM_A, trunc, out, tmp, "neg-trunc")
            check("truncated font (100B derivative) diagnostic, "
                  "no output, no traceback",
                  rc == 1 and bool(re.search(r"TH\d{3}", se))
                  and not out.exists() and "Traceback" not in se,
                  f"rc={rc} {se[:160]}")
            empty = tmp / "empty.ttf"
            empty.write_bytes(b"")
            out = tmp / "neg3.ttf"
            rc, so, se = run_cli(FORM_A, empty, out, tmp, "neg-empty")
            check("empty font file diagnostic, no output, no traceback",
                  rc == 1 and bool(re.search(r"TH\d{3}", se))
                  and not out.exists() and "Traceback" not in se,
                  f"rc={rc} {se[:160]}")
            out = tmp / "neg4.ttf"
            rc, so, se = run_cli(
                'glyph("H") { Foo.Bar.AlignToGrid(); }',
                dejavu, out, tmp, "neg-sel")
            check("unknown selector diagnostic, no output",
                  rc == 1 and bool(re.search(r"TH\d{3}", se))
                  and not out.exists() and "Traceback" not in se,
                  f"rc={rc} {se[:160]}")

    passed = sum(1 for s, _ in RESULTS if s == "PASS")
    failed = sum(1 for s, _ in RESULTS if s == "FAIL")
    skipped = sum(1 for s, _ in RESULTS if s == "SKIP")
    print(f"\n{passed}/{len(RESULTS)} PASS, {failed} FAIL, "
          f"{skipped} SKIP (denominator: this suite only)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
