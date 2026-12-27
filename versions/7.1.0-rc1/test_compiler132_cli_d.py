#!/usr/bin/env python3
"""compiler132 system D: handoff processing / CLI usability
(beta2 maintenance).

The compiler131 handoffs this pins:

- CapHeight/Baseline band-empty TH004 now shows the measured
  band and coordinates (band centre/half-width, where the
  centre came from, nearest horizontal candidate edge mean Y,
  glyph Y range) in text (実測 line) and JSON
  (diagnostics[].selector_band), standalone and Modify.
  A TH004 that is not band-empty Baseline/CapHeight gets no
  such note.
- Writing TrueType bytes to a .otf output name warns (stderr
  in text, output_warning in JSON); bytes and exit code 0 are
  unchanged, --check/--list-references stay silent.
- --list-references prints its scale first (summary line:
  glyph vs retained prep/fpgm chunks, removable split,
  categories, pasteable entries, total lines); JSON gains
  glyph/removable/not-removable reference counts.
- Text output shows ignored_glyphs on success and
  ignored+missing glyphs on outline errors (JSON already
  carried them since compiler131).
- faq/cli-reference document BOM tolerance and the summary
  fields above.

Normal-input bytes are pinned to the pre-change SHA-256.
Counts here are this suite only; do not add to acceptance
headline.  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
LIB_SERIF = Path(
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")
NOTO_SANS = Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def rect(y0, y1, x0=100, x1=400):
    return {"contours": [[
        {"x": x, "y": y, "onCurve": True}
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]]}


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def outline(name, glyphs):
            p = tmp / name
            p.write_text(json.dumps(
                {"unitsPerEm": 2048, "glyphs": glyphs}),
                encoding="utf-8")
            return str(p)

        # --- band: standalone Baseline, measured values ---
        base_src = src(
            "base.tsharp",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
            ' Baseline.AlignToGrid(); }\nglyph("space") {}\n')
        base_json = outline("base.json", {
            "H": rect(100, 1400), "space": {"contours": []}})
        rc, out, err = run(["--no-config", base_src,
                            "--outline-json", base_json,
                            "-o", str(tmp / "x.ttf")])
        check("band standalone Baseline text",
              rc == 1 and "TH004" in err
              and "実測: glyph 'H' の Baseline 帯域は y=0±20"
                  "（[-20, 20] funits、中心 y=0）" in err
              and "上側 100（帯域上限より 80 funits 上）" in err
              and "グリフのY範囲は [100, 1400]" in err
              and "Contour[i].Extremes.Bottom" in err
              and "--selector-band は Modify 専用" in err,
              err.strip()[-300:])
        rc, out, err = run(["--no-config", "--format", "json",
                            base_src, "--outline-json", base_json,
                            "-o", str(tmp / "x.ttf")])
        doc = json.loads(out) if out.strip() else {}
        band = (doc.get("diagnostics") or [{}])[0].get(
            "selector_band") or {}
        check("band standalone Baseline JSON selector_band",
              rc == 1 and band.get("selector") == "Baseline"
              and band.get("glyph") == "H"
              and band.get("center_y") == 0
              and band.get("half_width") == 20
              and band.get("band") == [-20, 20]
              and band.get("nearest_edge_mean_y_above") == 100
              and band.get("nearest_edge_mean_y_below") is None
              and band.get("glyph_y_min") == 100
              and band.get("glyph_y_max") == 1400,
              str(band))

        # --- band: standalone CapHeight, declared H is centre ---
        cap_src = src(
            "cap.tsharp",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
            ' Baseline.AlignToGrid(); }\n'
            'glyph("E") { VerticalPair.Leftmost.AlignToGrid();'
            ' CapHeight.AlignToGrid(); }\nglyph("space") {}\n')
        cap_json = outline("cap.json", {
            "H": rect(0, 1400), "E": rect(0, 1200),
            "space": {"contours": []}})
        rc, out, err = run(["--no-config", cap_src,
                            "--outline-json", cap_json,
                            "-o", str(tmp / "x.ttf")])
        check("band standalone CapHeight declared-H centre",
              rc == 1
              and "CapHeight 帯域は y=1400±20（[1380, 1420] "
                  "funits、中心は宣言グリフ H の ymax 1400）" in err
              and "下側 1200（帯域下限より 180 funits 下）" in err,
              err.strip()[-300:])

        # --- band: no H declared -> auto .notdef centre named ---
        e_src = src(
            "e.tsharp",
            'glyph("E") { VerticalPair.Leftmost.AlignToGrid();'
            ' CapHeight.AlignToGrid(); }\nglyph("space") {}\n')
        e_json = outline("e.json", {
            "E": rect(0, 1341), "space": {"contours": []}})
        rc, out, err = run(["--no-config", e_src,
                            "--outline-json", e_json,
                            "-o", str(tmp / "x.ttf")])
        check("band standalone CapHeight .notdef centre named",
              rc == 1
              and "中心は自動 .notdef の ymax 1400" in err
              and "下側 1341（帯域下限より 39 funits 下）" in err
              and "H を宣言して輪郭を与えると" in err,
              err.strip()[-300:])
        if LIB_SERIF.is_file():
            rc, out, err = run(["--no-config", e_src,
                                "--outline-font", str(LIB_SERIF),
                                "-o", str(tmp / "x.ttf")])
            check("band Liberation Serif E via outline-font",
                  rc == 1 and "自動 .notdef の ymax 1400" in err
                  and "下側 1341" in err, err.strip()[-240:])

        # --- band: both sides, no candidate, alias form ---
        both_json = outline("both.json", {
            "H": rect(-100, 100), "space": {"contours": []}})
        rc, out, err = run(["--no-config", base_src,
                            "--outline-json", both_json,
                            "-o", str(tmp / "x.ttf")])
        check("band nearest edges on both sides",
              rc == 1 and "下側 -100" in err and "上側 100" in err,
              err.strip()[-240:])
        diamond = {"contours": [[
            {"x": x, "y": y, "onCurve": True} for x, y in
            ((400, 100), (700, 750), (400, 1400), (100, 750))]]}
        dia_json = outline("diamond.json", {
            "H": diamond, "space": {"contours": []}})
        dia_src = src(
            "dia.tsharp",
            'glyph("H") { Contour[0].Extremes.Left.AlignToGrid();'
            ' Baseline.AlignToGrid(); }\nglyph("space") {}\n')
        rc, out, err = run(["--no-config", dia_src,
                            "--outline-json", dia_json,
                            "-o", str(tmp / "x.ttf")])
        check("band no horizontal candidate edge at all",
              rc == 1 and "水平候補辺自体がありません" in err
              and "帯域を広げても候補は生まれない" in err,
              err.strip()[-240:])
        alias_src = src(
            "alias.tsharp",
            'glyph("H") { val b = Baseline;'
            ' VerticalPair.Leftmost.AlignToGrid();'
            ' b.AlignToGrid(); }\nglyph("space") {}\n')
        rc, out, err = run(["--no-config", alias_src,
                            "--outline-json", base_json,
                            "-o", str(tmp / "x.ttf")])
        check("band alias val b = Baseline still measured",
              rc == 1 and "実測: glyph 'H' の Baseline 帯域" in err,
              err.strip()[-240:])

        # --- band: Modify route (synthetic input font) ---
        # Generate an input font whose H ymax is 1400 and E top
        # is 1200, then Modify E CapHeight against it.
        gen_src = src(
            "gen.tsharp",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
            ' Baseline.AlignToGrid(); }\n'
            'glyph("E") { VerticalPair.Leftmost.AlignToGrid();'
            ' Baseline.AlignToGrid(); }\nglyph("space") {}\n')
        gen_json = outline("gen.json", {
            "H": rect(0, 1400), "E": rect(0, 1200),
            "space": {"contours": []}})
        input_font = tmp / "input.ttf"
        rc, out, err = run(["--no-config", gen_src,
                            "--outline-json", gen_json,
                            "-o", str(input_font)])
        check("band modify fixture font generated",
              rc == 0 and input_font.is_file(), (out + err)[:200])
        mod_src = src(
            "mod.tsharp",
            'glyph("E") { Baseline.AlignToGrid();'
            ' CapHeight.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", mod_src,
                            "--input-font", str(input_font),
                            "-o", str(tmp / "x.ttf")])
        check("band modify CapHeight text + widening value",
              rc == 1 and "TH004" in err
              and "CapHeight 帯域は y=1400±20（[1380, 1420] "
                  "funits、中心は入力フォントの H (U+0048) の"
                  "展開後 ymax 1400）" in err
              and "下側 1200（帯域下限より 180 funits 下）" in err
              and "--selector-band 200 以上" in err,
              err.strip()[-320:])
        if NOTO_SANS.is_file():
            x_src = src(
                "x.tsharp",
                'glyph("x") { Baseline.AlignToGrid();'
                ' CapHeight.AlignToGrid(); }\n')
            rc, out, err = run(["--no-config", x_src,
                                "--input-font", str(NOTO_SANS),
                                "-o", str(tmp / "x.ttf")])
            check("band modify Noto Sans x CapHeight",
                  rc == 1 and "y=714±10（[704, 724] funits" in err
                  and "下側 536" in err
                  and "--selector-band 178 以上" in err,
                  err.strip()[-280:])
            # Guard: a VerticalPair TH004 must not gain a band
            # note even though Baseline is also in the glyph.
            vp_src = src(
                "vp.tsharp",
                'glyph("x") { VerticalPair.Leftmost.AlignToGrid();'
                ' Baseline.AlignToGrid(); }\n')
            rc, out, err = run(["--no-config", vp_src,
                                "--input-font", str(NOTO_SANS),
                                "-o", str(tmp / "x.ttf")])
            check("band guard: VerticalPair TH004 has no 実測",
                  rc == 1 and "TH004" in err and "実測:" not in err,
                  err.strip()[-240:])

        # --- .otf output name warns, bytes/exit unchanged ---
        hello = str(ROOT / "examples" / "hello.tsharp")
        ttf_out, otf_out = tmp / "hello.ttf", tmp / "hello.otf"
        rc1, out1, err1 = run(["--no-config", hello,
                               "-o", str(ttf_out)])
        rc2, out2, err2 = run(["--no-config", hello,
                               "-o", str(otf_out)])
        check("otf warns on stderr, exit 0, bytes identical",
              rc1 == 0 and rc2 == 0
              and "warning:" in err2 and ".otf" in err2
              and "TrueType (glyf) bytes" in err2
              and "warning:" not in err1
              and otf_out.read_bytes() == ttf_out.read_bytes()
              and hashlib.sha256(
                  ttf_out.read_bytes()).hexdigest().startswith(
                      "9d2643200f39f2b7"),
              err2.strip()[:200])
        rc, out, err = run(["--no-config", "--format", "json",
                            hello, "-o", str(tmp / "hello.OTF")])
        doc = json.loads(out) if out.strip() else {}
        check("otf JSON output_warning, no fabricated code",
              rc == 0 and "TrueType (glyf) bytes" in
              doc.get("output_warning", "")
              and doc.get("diagnostics") == [], out.strip()[:240])
        rc, out, err = run(["--no-config", "--check", hello,
                            "-o", str(tmp / "nope.otf")])
        check("otf --check writes nothing and stays silent",
              rc == 0 and "warning:" not in err
              and not (tmp / "nope.otf").exists(),
              (out + err).strip()[:200])
        rc, out, err = run(["--no-config", "-q", hello,
                            "-o", str(otf_out)])
        check("otf warning survives --quiet",
              rc == 0 and out == "" and "warning:" in err,
              err.strip()[:160])
        mod_ok_src = src(
            "mod-ok.tsharp",
            'glyph("E") { VerticalPair.Leftmost.AlignToGrid();'
            ' Baseline.AlignToGrid(); }\n')
        rc, out, err = run(["--no-config", mod_ok_src,
                            "--input-font", str(input_font),
                            "-o", str(tmp / "mod.otf")])
        check("otf warning on Modify route too",
              rc == 0 and "warning:" in err and ".otf" in err,
              (out + err).strip()[:200])

        # --- --list-references counts before the listing ---
        if DEJAVU.is_file():
            hint_h = str(ROOT / "examples" / "hint-H.tsharp")
            rc, out, err = run(["--no-config", hint_h,
                                "--input-font", str(DEJAVU),
                                "--mode", "replace",
                                "--list-references"])
            lines = out.splitlines()
            summary_line = lines[1] if len(lines) > 1 else ""
            import re
            m = re.search(r"total listing: (\d+) line\(s\)",
                          summary_line)
            m2 = re.search(
                r"pasteable target-list entries: (\d+)",
                summary_line)
            check("list-references summary line states scale",
                  rc == 1
                  and lines[0].startswith("orphan references: ")
                  and summary_line.startswith("summary: ")
                  and "referencing-glyph chunk(s)" in summary_line
                  and "removable " in summary_line
                  and "categories (chunks):" in summary_line
                  and m is not None
                  and int(m.group(1)) == len(lines)
                  and m2 is not None
                  and int(m2.group(1)) == sum(
                      1 for line in lines
                      if line == "[[modify.glyphs]]"),
                  summary_line[:240])
            rc, out, err = run(["--no-config", "--format", "json",
                                hint_h, "--input-font", str(DEJAVU),
                                "--mode", "replace",
                                "--list-references"])
            doc = json.loads(out) if out.strip() else {}
            diag = (doc.get("diagnostics") or [{}])[0]
            check("list-references JSON counts",
                  rc == 1
                  and doc.get("reference_count", 0) > 0
                  and doc.get("removable_reference_count", -1)
                  + doc.get("not_removable_reference_count", -1)
                  == doc.get("reference_count")
                  and diag.get("glyph_reference_count")
                  == doc.get("glyph_reference_count")
                  and diag.get("removable_reference_count")
                  == doc.get("removable_reference_count"),
                  str({k: doc.get(k) for k in (
                      "reference_count", "glyph_reference_count",
                      "removable_reference_count",
                      "not_removable_reference_count")}))
            rc, out, err = run(["--no-config", hint_h,
                                "--input-font", str(DEJAVU),
                                "--list-references"])
            check("list-references zero stays one line, exit 0",
                  rc == 0 and out.startswith("orphan references: 0"),
                  out.strip()[:160])

        # --- text ignored/missing outline glyphs ---
        standalone = str(ROOT / "examples" / "standalone-H.tsharp")
        outline_h = json.loads(
            (ROOT / "examples" / "outline-H.json").read_text(
                encoding="utf-8"))
        extra = json.loads(json.dumps(outline_h))
        extra["glyphs"]["spcae"] = {"contours": []}
        extra_json = tmp / "extra.json"
        extra_json.write_text(json.dumps(extra), encoding="utf-8")
        plain_out, extra_out = tmp / "plain.ttf", tmp / "extra.ttf"
        rc1, out1, err1 = run(
            ["--no-config", standalone, "--outline-json",
             str(ROOT / "examples" / "outline-H.json"),
             "-o", str(plain_out)])
        rc2, out2, err2 = run(
            ["--no-config", standalone, "--outline-json",
             str(extra_json), "-o", str(extra_out)])
        check("text ignored_glyphs note on success, bytes same",
              rc1 == 0 and rc2 == 0
              and "note: ignored outline item(s) for undeclared "
                  "glyph(s): spcae" in out2
              and "ignored outline" not in out1
              and extra_out.read_bytes() == plain_out.read_bytes()
              and hashlib.sha256(
                  plain_out.read_bytes()).hexdigest().startswith(
                      "ef754e1d799e2955"),
              out2.strip()[:240])
        rc, out, err = run(
            ["--no-config", "-q", standalone, "--outline-json",
             str(extra_json), "-o", str(extra_out)])
        check("text ignored note suppressed by --quiet",
              rc == 0 and out == "" and err == "",
              (out + err).strip()[:160])
        missign = json.loads(json.dumps(outline_h))
        del missign["glyphs"]["space"]
        missign["glyphs"]["spcae"] = {"contours": []}
        missign_json = tmp / "missign.json"
        missign_json.write_text(json.dumps(missign),
                                encoding="utf-8")
        rc, out, err = run(
            ["--no-config", standalone, "--outline-json",
             str(missign_json), "-o", str(tmp / "x.ttf")])
        check("text ignored+missing notes on TH071 error",
              rc == 1 and "TH071" in err
              and "ignored outline item(s) for undeclared "
                  "glyph(s): spcae" in err
              and "declared glyph(s) with no outline item: "
                  "space" in err,
              err.strip()[-320:])
        many = json.loads(json.dumps(outline_h))
        for i in range(12):
            many["glyphs"][f"extra{i:02d}"] = {"contours": []}
        many_json = tmp / "many.json"
        many_json.write_text(json.dumps(many), encoding="utf-8")
        rc, out, err = run(
            ["--no-config", standalone, "--outline-json",
             str(many_json), "-o", str(extra_out)])
        check("text ignored list capped with remainder count",
              rc == 0 and "and 2 more" in out
              and "outline.ignored_glyphs" in out,
              out.strip()[:280])

        # --- docs: BOM + summary fields documented ---
        faq = (ROOT / "docs" / "faq.md").read_text(encoding="utf-8")
        cli_ref = (ROOT / "docs" / "cli-reference.md").read_text(
            encoding="utf-8")
        check("docs faq BOM/ignored/missing/otf/band",
              "ignored_glyphs" in faq and "missing_glyphs" in faq
              and "BOM" in faq and ".otf" in faq
              and "selector_band" in faq)
        check("docs cli-reference BOM/summary fields",
              "ignored_glyphs" in cli_ref
              and "missing_glyphs" in cli_ref
              and "output_warning" in cli_ref
              and "removable_reference_count" in cli_ref
              and "BOM" in cli_ref)

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler132_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
