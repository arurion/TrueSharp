#!/usr/bin/env python3
"""Compiler round 4: [[modify.glyphs]], --no-* config override,
contextual hints, replace clearing via empty targets, wider real
fonts. Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration."""
from __future__ import annotations
import json, struct, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RESULTS = []

def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")

def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout, r.stderr

def checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(data), 4):
        total = (total + struct.unpack(">I", data[i:i+4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA

HINT_H = 'glyph("H") {\n  VerticalPair.Leftmost.AlignToGrid();\n  Baseline.AlignToGrid();\n}\n'

def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        src = tmp / "hint-H.tsharp"; src.write_text(HINT_H)

        # --- [[modify.glyphs]] target list ---
        cfg = tmp / "truesharp.toml"
        cfg.write_text(f'''[modify]
input = "{DEJAVU}"
[[modify.glyphs]]
unicode = 0x48
name = "H"
[[modify.glyphs]]
name = ".notdef"
[[modify.glyphs]]
name = ".notdef"
''')
        out = tmp / "out.ttf"
        rc, so, se = run([str(src), "--config", str(cfg), "-o", str(out),
                          "--format", "json"])
        try:
            summary = json.loads(so)
        except Exception:
            summary = {}
        check("glyphs target list + dedup + empty target",
              rc == 0 and summary.get("target_gids") == [0, 43]
              and checksum_ok(out), f"rc={rc} {se[:200]}")

        # declaration outside target list -> TH073
        cfg.write_text(f'''[modify]
input = "{DEJAVU}"
[[modify.glyphs]]
name = ".notdef"
''')
        rc, so, se = run([str(src), "--config", str(cfg),
                          "-o", str(tmp / "x.ttf")])
        check("declared glyph outside glyphs list -> TH073",
              rc == 1 and "TH073" in se and "対象リスト" in se, se[:200])

        # inconsistent combined designation -> TH072; missing -> TH071
        for entries, code in [
                ('unicode = 0x48\nname = "A"', "TH072"),
                ('name = "NoSuchGlyphXYZ"', "TH071"),
                ('gid = 999999', "TH071")]:
            cfg.write_text(f'[modify]\ninput = "{DEJAVU}"\n'
                           f'[[modify.glyphs]]\n{entries}\n')
            rc, so, se = run([str(src), "--config", str(cfg),
                              "-o", str(tmp / "x.ttf")])
            check(f"glyphs designation error {code}",
                  rc == 1 and code in se, se[:160])

        # bad glyphs schema -> exit 2
        for body in ['[[modify.glyphs]]\nfoo = 1\n',
                     '[[modify.glyphs]]\nunicode = "H"\n',
                     'glyphs = []\n']:
            cfg.write_text(f'[modify]\ninput = "{DEJAVU}"\n{body}')
            rc, so, se = run([str(src), "--config", str(cfg),
                              "-o", str(tmp / "x.ttf")])
            check("glyphs schema error exit2", rc == 2, f"rc={rc} {se[:120]}")

        # replace: listing referencing glyphs as empty targets clears
        # them; with only H+.notdef listed, other references remain
        # and TH073 must still fire (no unsafe relaxation).
        cfg.write_text(f'''[modify]
input = "{DEJAVU}"
mode = "replace"
[[modify.glyphs]]
unicode = 0x48
[[modify.glyphs]]
name = ".notdef"
''')
        rc, so, se = run([str(src), "--config", str(cfg),
                          "-o", str(tmp / "x.ttf")])
        check("replace still TH073 when references remain",
              rc == 1 and "TH073" in se and "具体策" in se, se[:200])

        # --- --no-* overrides true config values ---
        cfg.write_text("check = true\nquiet = true\n")
        out2 = tmp / "hello.ttf"
        rc, so, se = run([str(ROOT / "examples/hello.tsharp"),
                          "--config", str(cfg), "--no-check",
                          "--no-quiet", "-o", str(out2)])
        check("--no-check/--no-quiet override config true",
              rc == 0 and out2.is_file() and "ok:" in so,
              f"rc={rc} out={so.strip()}")
        rc, so, se = run([str(ROOT / "examples/hello.tsharp"),
                          "--config", str(cfg), "-o", str(tmp / "y.ttf")])
        check("config check=true still honored without override",
              rc == 0 and not (tmp / "y.ttf").exists())
        cfg.write_text('[modify]\nselector_band = 9999\n')
        rc, so, se = run([str(src), "--config", str(cfg),
                          "--input-font", DEJAVU,
                          "--selector-band", "none",
                          "-o", str(tmp / "band.ttf")])
        check("--selector-band none clears config value",
              rc == 0 and (tmp / "band.ttf").is_file(), f"rc={rc} {se[:160]}")

        # --- contextual hints ---
        bad = tmp / "bad.tsharp"
        bad.write_text('glyph("H") { VerticalPair.Leftmostt.AlignToGrid(); }\n')
        rc, so, se = run([str(bad), "--no-config", "-o", str(tmp / "b.ttf")])
        check("context hint did-you-mean (text)",
              rc == 1 and "具体策" in se and "Leftmost" in se, se[:200])
        rc, so, se = run([str(bad), "--no-config", "--format", "json",
                          "-o", str(tmp / "b.ttf")])
        try:
            diag = json.loads(so)["diagnostics"][0]
        except Exception:
            diag = {}
        check("context hint in JSON",
              "Leftmost" in (diag.get("context_hint") or ""), str(diag)[:200])

        # --- wider real fonts (present ones only; missing = FAIL) ---
        fonts = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Oblique.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
        ]
        for font in fonts:
            name = Path(font).name
            if not Path(font).is_file():
                check(f"real font {name} present", False, "missing")
                continue
            out_f = tmp / (Path(font).stem + "-hinted.ttf")
            rc, so, se = run([str(src), "--no-config",
                              "--input-font", font, "-o", str(out_f)])
            if "Serif" in name:
                # Serif H stems make VerticalPair.Leftmost genuinely
                # ambiguous: TH067 is the correct safe stop, and the
                # extremes-based source must succeed instead.
                check(f"real font modify {name} TH067 safe stop",
                      rc == 1 and "TH067" in se, f"rc={rc} {se[:160]}")
                alt = tmp / "serif.tsharp"
                alt.write_text(
                    'glyph("H") { Baseline.AlignToGrid(); '
                    'CapHeight.AlignToGrid(); '
                    'Contour[0].Extremes.Left.Touch(); '
                    'Contour[0].Extremes.Right.Touch(); }\n')
                rc, so, se = run([str(alt), "--no-config",
                                  "--input-font", font, "-o", str(out_f)])
                check(f"real font modify {name} extremes source",
                      rc == 0 and out_f.is_file() and checksum_ok(out_f),
                      f"rc={rc} {se[:160]}")
            else:
                check(f"real font modify {name}",
                      rc == 0 and out_f.is_file() and checksum_ok(out_f),
                      f"rc={rc} {se[:160]}")

    # Non-Latin font without an H glyph: TH071 safe stop.
    arabic = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
    if Path(arabic).is_file():
        rc, so, se = run([str(ROOT / "examples/hint-H.tsharp"), "--no-config", "--input-font",
                          arabic, "--check"])
        check("real font without H -> TH071",
              rc == 1 and "TH071" in se, f"rc={rc} {se[:120]}")
    else:
        check("real font without H -> TH071", False, "font missing")

    # Composite / zero-contour diagnostics + char-literal glyphs
    # (real-font survey findings).
    with tempfile.TemporaryDirectory() as td3:
        tmp3 = Path(td3)
        for label, source, code in [
                ("composite Agrave -> TH032",
                 'glyph("Agrave") { VerticalPair.Leftmost.AlignToGrid(); }',
                 "TH032"),
                ("zero-contour space -> TH069",
                 'glyph("space") { Baseline.AlignToGrid(); }', "TH069"),
                ("char literal À resolves via cmap -> TH032",
                 'glyph("À") { VerticalPair.Leftmost.AlignToGrid(); }',
                 "TH032")]:
            f = tmp3 / "x.tsharp"; f.write_text(source + "\n")
            rc, so, se = run([str(f), "--no-config",
                              "--input-font", DEJAVU, "--check"])
            check(label, rc == 1 and code in se, f"rc={rc} {se[:120]}")

    # --- retained FDEF ID range proof (replace widening + guard) ---
    sys.path.insert(0, str(ROOT / "modify"))
    import modify_proto as mp
    ids, err = mp._retained_fdef_ids("x", bytes([0xB0, 5, 0x2C, 0x01, 0x2D]))
    check("FDEF id extraction proven", ids == [5] and err is None)
    # compiler52: a jump inside the FDEF body cannot change the ID
    # popped at FDEF, so it is proven now (was unprovable); a jump
    # before the FDEF in the same segment stays unprovable.
    ids, err = mp._retained_fdef_ids(
        "x", bytes([0xB0, 5, 0x2C, 0xB0, 0, 0x1C, 0x2D]))
    check("FDEF id proven despite jump in body",
          ids == [5] and err is None)
    for label, bc in [
            ("dynamic id", bytes([0x4B, 0x2C, 0x01, 0x2D])),
            ("jump before FDEF",
             bytes([0xB0, 0, 0x1C, 0xB0, 5, 0x2C, 0x01, 0x2D])),
            ("unclosed", bytes([0xB0, 5, 0x2C, 0x01]))]:
        ids, err = mp._retained_fdef_ids("x", bc)
        check(f"FDEF id unprovable: {label}", err is not None)
    # Collision guard via a real font with an injected retained FDEF:
    # keep-append + new function range covering the retained ID must
    # stop (previously silent overwrite); range outside must pass.
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables import ttProgram
    with tempfile.TemporaryDirectory() as td2:
        tmp2 = Path(td2)
        font = TTFont(DEJAVU)
        prog = ttProgram.Program()
        prog.fromBytecode(bytes([0xB0, 200, 0x2C, 0x01, 0x2D]))
        font["glyf"]["B"].program = prog
        injected = tmp2 / "injected.ttf"
        font.save(str(injected))
        base_fdef = mp.existing_max_fdef(TTFont(DEJAVU)) + 1
        # retained ID 200: choose new_functions so range covers it
        # only if base <= 200; otherwise use ID = base_fdef instead.
        if base_fdef > 200:
            font = TTFont(DEJAVU)
            prog = ttProgram.Program()
            prog.fromBytecode(bytes([0xB8, base_fdef >> 8,
                                     base_fdef & 0xFF, 0x2C, 0x01, 0x2D]))
            font["glyf"]["B"].program = prog
            font.save(str(injected))
            retained_id = base_fdef
        else:
            retained_id = 200
        cfg_ka = mp.ModifyConfig(mode="keep-append")
        plan = mp.plan_bases(TTFont(str(injected)), cfg_ka, False)
        covering = retained_id - plan.base_fdef + 1
        try:
            mp._check_orphan_references(
                TTFont(str(injected)), plan,
                mp.Payload(new_functions=covering))
            collision = ""
        except mp.ModifyError as e:
            collision = e.code
        check("retained FDEF collision -> TH073",
              collision == "TH073", f"base={plan.base_fdef} id={retained_id}")
        try:
            mp._check_orphan_references(
                TTFont(str(injected)), plan,
                mp.Payload(new_functions=0))
            ok_zero = True
        except mp.ModifyError:
            ok_zero = False
        check("retained FDEF with no new functions accepted", ok_zero)

    passed = sum(RESULTS)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1

if __name__ == "__main__":
    raise SystemExit(main())
