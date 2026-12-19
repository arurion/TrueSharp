#!/usr/bin/env python3
"""Compiler round 5 (fonts): CJK glyf / variable-font verification.

Real fonts found in this environment (verification use only; nothing
is copied into the repository):
- Sazanami Gothic (workspace, glyf, UPEM 1024, CJK) -- full-font
  Modify was measured manually (reports/compiler7-fonts.md); this
  suite uses a runtime subset of its real outlines for speed.
- Noto Sans/Serif CJK (system, TTC + CFF) -- must stop with TH070.
- Noto *-VF variable fonts (workspace Gradle cache, fvar+gvar) --
  must stop with TH070, including fvar-stripped derivatives that
  still carry variation tables / a GDEF Item Variation Store.
- Noto Serif Tangut / Noto Sans Yi (system glyf, complex
  multi-contour and composite glyphs).

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import struct, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
CLI = [sys.executable, str(ROOT / "truesharp.py")]
SAZANAMI = (WORKSPACE / "projects/github-review/OpenSyobonAction"
            / "res/sazanami-gothic.ttf")
CJK_TTC = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
TANGUT = Path("/usr/share/fonts/truetype/noto/NotoSerifTangut-Regular.ttf")
YI = Path("/usr/share/fonts/truetype/noto/NotoSansYi-Regular.ttf")
OTS = ROOT / "kit/tools/ots-build/build/ots-sanitize"
RESULTS = []

def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")

def run_cli(src_text, font, out, tmp, name="src"):
    src = tmp / f"{name}.tsharp"
    src.write_text(src_text + "\n")
    r = subprocess.run(CLI + [str(src), "--no-config",
                              "--input-font", str(font),
                              "-o", str(out)],
                       capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr

def checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(data), 4):
        total = (total + struct.unpack(">I", data[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA

def all_contours_src(glyph, n_contours):
    body = " ".join(
        f"Contour[{i}].Extremes.{side}.AlignToGrid();"
        for i in range(n_contours) for side in ("Left", "Top"))
    return f'glyph("{glyph}") {{ {body} }}'

def subset_font(src_path, text, out_path):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    font = TTFont(str(src_path))
    opts = subset.Options()
    opts.layout_features = "*"
    opts.name_IDs = "*"
    opts.notdef_outline = True
    ss = subset.Subsetter(opts)
    ss.populate(text=text)
    ss.subset(font)
    font.save(str(out_path))
    return out_path

def find_variable_font():
    pattern = ("tools/gradle-home/caches/*/transforms/*/transformed/"
               "layoutlib-runtime-*/data/fonts/*-VF.ttf")
    cands = sorted(WORKSPACE.glob(pattern))
    for cand in cands:
        if cand.name == "NotoSansTamilUI-VF.ttf":
            return cand, len(cands)
    return (cands[0] if cands else None), len(cands)

def main():
    from fontTools.ttLib import TTCollection, TTFont
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # --- inventory: real CJK (TTC+CFF) must safe-stop ---
        check("system CJK TTC present", CJK_TTC.is_file(), str(CJK_TTC))
        if CJK_TTC.is_file():
            coll = TTCollection(str(CJK_TTC), lazy=True)
            member = coll.fonts[0]
            check("CJK TTC member is OTTO/CFF UPEM1000",
                  member.sfntVersion == "OTTO" and "CFF " in member
                  and member["head"].unitsPerEm == 1000
                  and "glyf" not in member,
                  f"{member['name'].getDebugName(4)}")
            rc, so, se = run_cli('glyph("H") { Baseline.AlignToGrid(); }',
                                 CJK_TTC, tmp / "cjk-ttc.ttf", tmp, "ttc")
            check("CJK TTC modify -> TH070, no output",
                  rc == 1 and "TH070" in se
                  and not (tmp / "cjk-ttc.ttf").exists(), se[:160])
        else:
            check("CJK TTC member is OTTO/CFF UPEM1000", False, "missing")
            check("CJK TTC modify -> TH070, no output", False, "missing")

        # --- inventory: real CJK glyf (Sazanami) ---
        check("Sazanami Gothic present", SAZANAMI.is_file(),
              str(SAZANAMI))
        if not SAZANAMI.is_file():
            for label in ("sazanami glyf/UPEM/cmap", "subset contours",
                          "kanji all-contour modify", "OTS",
                          "FreeType ftrun", "FreeType ftrun2121",
                          "Baseline-only TH002", "IgnoreDof modify",
                          "hi Baseline TH004", "char-literal kanji"):
                check(label, False, "Sazanami missing")
        else:
            font = TTFont(str(SAZANAMI), lazy=True)
            cmap = font.getBestCmap()
            check("sazanami glyf/UPEM/cmap",
                  "glyf" in font and font["head"].unitsPerEm == 1024
                  and cmap.get(0x6F22) == "uni6F22"
                  and cmap.get(0x9B31) == "uni9B31",
                  f"glyphs={font['maxp'].numGlyphs}")
            font.close()
            sub = subset_font(SAZANAMI, "漢字日あア鬱龍永H",
                              tmp / "sazanami-sub.ttf")
            sfont = TTFont(str(sub))
            n_kanji = sfont["glyf"]["uni6F22"].numberOfContours
            n_hi = sfont["glyf"]["uni65E5"].numberOfContours
            check("subset keeps real contours (kanji7/hi3, UPEM1024)",
                  n_kanji == 7 and n_hi == 3
                  and sfont["head"].unitsPerEm == 1024,
                  f"kanji={n_kanji} hi={n_hi}")
            coords_before = list(
                sfont["glyf"]["uni6F22"].getCoordinates(
                    sfont["glyf"])[0])
            kanji_gid = sfont.getGlyphID("uni6F22")
            sfont.close()

            # Multi-glyph, every contour anchored on both axes.
            src = (all_contours_src("uni6F22", n_kanji) + " "
                   + all_contours_src("uni65E5", n_hi))
            out = tmp / "sazanami-hinted.ttf"
            rc, so, se = run_cli(src, sub, out, tmp, "kanji")
            ok = rc == 0 and out.is_file() and checksum_ok(out)
            detail = f"rc={rc} {se[:160]}"
            if ok:
                ofont = TTFont(str(out))
                glyph = ofont["glyf"]["uni6F22"]
                instr = len(glyph.program.getBytecode()) \
                    if getattr(glyph, "program", None) else 0
                coords_after = list(
                    glyph.getCoordinates(ofont["glyf"])[0])
                ok = (instr > 0 and coords_after == coords_before
                      and ofont["head"].unitsPerEm == 1024)
                detail = f"instr={instr}B coords_same=" \
                         f"{coords_after == coords_before}"
                ofont.close()
            check("kanji+hi all-contour modify (subset of real outlines)",
                  ok, detail)

            if OTS.is_file() and out.is_file():
                r = subprocess.run([str(OTS), str(out),
                                    str(tmp / "ots.ttf")],
                                   capture_output=True, text=True)
                check("OTS sanitize hinted CJK output",
                      r.returncode == 0, (r.stdout + r.stderr)[-160:])
            else:
                check("OTS sanitize hinted CJK output", False,
                      "ots or output missing")

            # FreeType (both builds): err=0 and hinting moves points.
            for binary in ("ftrun", "ftrun2121"):
                exe = ROOT / "kit/patched" / binary
                rows = []
                for path in (sub, out):
                    r = subprocess.run(
                        [str(exe), str(path), "16", "35", "8088",
                         str(kanji_gid)],
                        capture_output=True, text=True)
                    rows.append(r.stdout.strip())
                check(f"FreeType {binary} kanji err=0, points move",
                      len(rows) == 2 and "err=0" in rows[0]
                      and "err=0" in rows[1] and rows[0] != rows[1],
                      rows[1][:80] if len(rows) > 1 else "")

            # DoF is per contour: Baseline alone cannot anchor a
            # 7-contour kanji -> TH002 (documented, safe stop).
            rc, so, se = run_cli(
                'glyph("uni6F22") { Baseline.AlignToGrid(); }',
                sub, tmp / "x.ttf", tmp, "dof")
            check("kanji Baseline-only -> TH002 per-contour DoF",
                  rc == 1 and "TH002" in se, se[:160])
            # The documented escape hatch must work in Modify too
            # (regression: source IgnoreDof was not propagated to
            # the generator, so this used to fail with TH002).
            rc, so, se = run_cli(
                'unsafe(IgnoreDof) glyph("uni6F22") '
                '{ Baseline.AlignToGrid(); }',
                sub, tmp / "ignoredof.ttf", tmp, "ignoredof")
            check("kanji unsafe(IgnoreDof) modify succeeds",
                  rc == 0 and (tmp / "ignoredof.ttf").is_file(),
                  f"rc={rc} {se[:160]}")
            # 日 has no horizontal edge in the Baseline band
            # (UPEM1024, band=10): TH004 safe stop, not a guess.
            rc, so, se = run_cli(
                'glyph("uni65E5") { Baseline.AlignToGrid(); }',
                sub, tmp / "y.ttf", tmp, "hi-base")
            check("hi Baseline -> TH004 (no edge in band)",
                  rc == 1 and "TH004" in se, se[:160])
            # Char-literal declaration resolves through cmap.
            rc, so, se = run_cli(
                'unsafe(IgnoreDof) glyph("漢") '
                '{ Baseline.AlignToGrid(); }',
                sub, tmp / "charlit.ttf", tmp, "charlit")
            check("char-literal glyph(kanji) modify succeeds",
                  rc == 0 and (tmp / "charlit.ttf").is_file(),
                  f"rc={rc} {se[:160]}")

        # --- complex multi-contour glyf: Tangut (13 contours) ---
        check("Tangut glyf present", TANGUT.is_file(), str(TANGUT))
        if TANGUT.is_file():
            tsub = subset_font(TANGUT, chr(0x1850A),
                               tmp / "tangut-sub.ttf")
            tfont = TTFont(str(tsub))
            name = tfont.getBestCmap()[0x1850A]
            n = tfont["glyf"][name].numberOfContours
            tfont.close()
            rc, so, se = run_cli(all_contours_src(name, n), tsub,
                                 tmp / "tangut-hinted.ttf", tmp, "tangut")
            check(f"Tangut {name} {n}-contour modify",
                  rc == 0 and n == 13
                  and checksum_ok(tmp / "tangut-hinted.ttf"),
                  f"rc={rc} {se[:160]}")
        else:
            check("Tangut 13-contour modify", False, "missing")

        # --- composite glyf: Yi ---
        check("Yi glyf present", YI.is_file(), str(YI))
        if YI.is_file():
            ysub = subset_font(YI, chr(0xA2B1), tmp / "yi-sub.ttf")
            yfont = TTFont(str(ysub))
            yname = yfont.getBestCmap()[0xA2B1]
            is_comp = yfont["glyf"][yname].isComposite()
            comps = [(c.glyphName, c.x, c.y)
                     for c in yfont["glyf"][yname].components] \
                if is_comp else []
            yfont.close()
            rc, so, se = run_cli(
                f'glyph("{yname}") '
                '{ Contour[0].Extremes.Left.AlignToGrid(); }',
                ysub, tmp / "yi-x.ttf", tmp, "yi-geo")
            check("Yi composite geometric op -> TH032",
                  is_comp and rc == 1 and "TH032" in se,
                  f"{yname} comps={comps} {se[:120]}")
            compose = ", ".join(
                f'"{g}" @({x}.funits,{y}.funits)' for g, x, y in comps)
            rc, so, se = run_cli(
                f'glyph("{yname}") {{ compose({compose}); }}',
                ysub, tmp / "yi-compose.ttf", tmp, "yi-compose")
            check("Yi composite exact compose is no-op success",
                  rc == 0 and (tmp / "yi-compose.ttf").is_file(),
                  f"rc={rc} {se[:160]}")
        else:
            check("Yi composite geometric op -> TH032", False, "missing")
            check("Yi composite exact compose is no-op success",
                  False, "missing")

        # --- real variable font: TH070, never silent breakage ---
        vf, vf_count = find_variable_font()
        check("real variable font present (fvar+gvar)",
              vf is not None and vf.is_file(),
              f"candidates={vf_count} chosen={vf}")
        if vf is None:
            for label in ("VF modify -> TH070 fvar",
                          "fvar-stripped VF -> TH070",
                          "gvar-only derivative -> TH070",
                          "GDEF VarStore-only derivative -> TH070",
                          "STAT-only derivative modify + OTS"):
                check(label, False, "no VF found")
        else:
            vfont = TTFont(str(vf), lazy=True)
            axes = [(a.axisTag, a.minValue, a.maxValue)
                    for a in vfont["fvar"].axes] \
                if "fvar" in vfont else []
            check("VF tables/axes inventory",
                  "fvar" in vfont and "gvar" in vfont and bool(axes),
                  f"{vf.name} axes={axes}")
            a_name = vfont.getBestCmap().get(0x41)
            vfont.close()
            full = TTFont(str(vf))
            n_a = full["glyf"][a_name].numberOfContours
            full.close()
            src_a = all_contours_src(a_name, n_a)
            rc, so, se = run_cli(src_a, vf, tmp / "vf-out.ttf",
                                 tmp, "vf")
            check("VF modify -> TH070 fvar, no output",
                  rc == 1 and "TH070" in se and "fvar" in se
                  and not (tmp / "vf-out.ttf").exists(), se[:160])

            def derivative(name, drop, strip_varstore=False):
                font = TTFont(str(vf))
                for tag in drop:
                    if tag in font:
                        del font[tag]
                if strip_varstore and "GDEF" in font:
                    font["GDEF"].table.VarStore = None
                path = tmp / f"{name}.ttf"
                font.save(str(path))
                font.close()
                return path

            # fvar removed but gvar/HVAR/MVAR/avar + VarStore remain:
            # used to succeed and emit an OTS-rejected font.
            for label, path in [
                    ("fvar-stripped VF -> TH070",
                     derivative("nofvar", ["fvar"])),
                    ("gvar-only derivative -> TH070",
                     derivative("gvaronly",
                                ["fvar", "HVAR", "MVAR", "avar",
                                 "STAT"])),
                    ("GDEF VarStore-only derivative -> TH070",
                     derivative("varstore",
                                ["fvar", "gvar", "HVAR", "MVAR",
                                 "avar"]))]:
                out = tmp / (path.stem + "-out.ttf")
                rc, so, se = run_cli(src_a, path, out, tmp, path.stem)
                check(label + ", no output",
                      rc == 1 and "TH070" in se and not out.exists(),
                      se[:160])
            # STAT alone is legitimate in a static font: once every
            # variation table / VarStore is gone, Modify must work
            # and the output must pass OTS.
            stat_only = derivative(
                "statonly", ["fvar", "gvar", "HVAR", "MVAR", "avar"],
                strip_varstore=True)
            out = tmp / "statonly-out.ttf"
            rc, so, se = run_cli(src_a, stat_only, out, tmp, "stat")
            ots_ok = False
            if rc == 0 and OTS.is_file():
                r = subprocess.run([str(OTS), str(out),
                                    str(tmp / "ots-stat.ttf")],
                                   capture_output=True, text=True)
                ots_ok = r.returncode == 0
            check("STAT-only derivative modify + OTS",
                  rc == 0 and out.is_file() and checksum_ok(out)
                  and ots_ok, f"rc={rc} {se[:160]}")

    passed = sum(RESULTS)
    print(f"\n{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1

if __name__ == "__main__":
    sys.exit(main())
