#!/usr/bin/env python3
"""compiler152 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler151 name the fix or the
  concrete absence: rendering/rasterizer settings (--gamma/
  --contrast/--lcd/--subpixel-rendering/--grayscale-rendering/
  --cleartype-rendering/--font-smoothing/--text-rendering/
  --stem-darkening/--embolden (was --mode)/--hinting-level),
  fontTools-subset spellings (--desubroutinize/--retain-gids/
  --legacy-cmap/--symbol-cmap/--unicode-cmap/--name-ids/
  --name-legacy/--name-languages/--layout-scripts/
  --notdef-glyph/--notdef-outline/--recommended-glyphs/
  --no-layout-closure/--passthrough-tables/--drop-tables/
  --cmap-format/--post-format (were --format)/
  --recalc-bounds/--recalc-timestamp/
  --no-recalc-timestamp), metadata/metrics fields
  (--head-flags/--mac-style/--fs-selection/--italic-angle/
  --underline-position/--underline-thickness/
  --strikeout-position/--strikeout-size/--typo-metrics/
  --use-typo-metrics/--win-metrics/--average-width/
  --avg-width/--kerning-pairs/--kerning-table/
  --gpos-kerning/--kern-feature/--frac (was --format)), and
  feature-file inputs (--feature-file/--fea/--fea-file/
  --features-file/--glyph-classes/--lookups/--mark-classes).
  Enum slips: --profile synthesized/fresh/scratch/blank/
  empty -> standalone, convert/transform/rebuild/
  regenerate/recompile/make name the distinction;
  --format json5/jsonc (was json) name strict JSON,
  sarif/junit/tap and csv/tsv/html/markdown/md/xml/toml/ini
  name the two formats; --mode discard/wipe/purge/scrub
  name both modes.  (--stab-host-time ignore stays
  unnamed: compiler150 pins its stock message.)  --selector-band logical-viewport/container
  units (20cqmin/20svb/20dvi), permil/ppm, typographic
  units (20pica/20twip), 20upem/20units-per-em name the
  unit (the number is not suggested back),
  20font-units/20design-units suggest the number (they are
  funits), and a decimal-with-unit (20.5px), a trailing
  decimal point (5.), symbol units (20 permil sign), a
  tilde range (20~30), a space separator (1 000), and a
  misplaced comma (1,00) name their fix.  Unrelated slips
  keep the stock message (--bogus, --format yaml,
  --mode preserve, --stab-host-time keep,
  --selector-band inf/twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint), the enum slips above (gasp
  included for discard/wipe/purge/scrub), and quoted
  selector_band units: the compiler151 container/
  spelled-out/data-size/count-noun units and the
  compiler152 units name the unit, font-units/
  design-units suggest the number, and the decimal-unit/
  trailing-dot/symbol/tilde/space-separator/misplaced-
  comma spellings name their fix.
- Outline JSON slips: top-level metadata (italicAngle/
  underlinePosition/underlineThickness/strikeoutPosition/
  strikeoutSize/macStyle/fsSelection/headFlags), table/
  subset/feature (kerningTable/gposKerning/kernFeature/
  legacyCmap/symbolCmap/unicodeCmap/cmapFormat/postFormat/
  nameIds/nameLegacy/nameLanguages/layoutScripts/
  notdefGlyph/notdefOutline/recommendedGlyphs/
  noLayoutClosure/passthroughTables/dropTables/
  desubroutinize/retainGids/recalcBounds/recalcTimestamp/
  featureFile/fea/feaFile/featuresFile/glyphClasses/
  lookups/markClasses/frac), metrics (typoMetrics/
  useTypoMetrics/winMetrics/averageWidth/avgWidth), and
  rendering (gamma/contrast/lcd/subpixelRendering/
  grayscaleRendering/cleartypeRendering/fontSmoothing/
  textRendering/stemDarkening/embolden/hintingLevel)
  fields; the same categories at item level; vertex
  rendering/subset/metadata/feature fields beside
  x/y/onCurve; kind words rendering/raster/subset/cmap/
  lookup/metrics/feature-file/kerning-pair (type field
  and array vertex); and string coordinates with the
  units above (the number is not suggested back except
  for font-units/design-units).  Codes stay TH070.
- Performance, result unchanged: outline _fast_contour
  skips the canonical scan for the x/onCurve/y field
  order too (its second field is onCurve, not y, so the
  canonical scan filtered the first vertex and its result
  was short whatever followed; compiler151 skipped only
  the non-x-first orders).  The second-field access is
  try-guarded, so a malformed first vertex keeps the old
  path.  on+0 for the onCurve conversion, a chained
  type(x) is type(y) check, and a key-tuple comparison
  measured no clear win and were not adopted.
  Equivalence with the original algorithm is pinned
  below; measured values are in the compiler152
  system-D report, this suite pins behavior, not
  timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import copy
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []

NEW_FLAGS = (
    "--gamma", "--contrast", "--lcd",
    "--subpixel-rendering", "--grayscale-rendering",
    "--cleartype-rendering", "--font-smoothing",
    "--text-rendering", "--stem-darkening", "--embolden",
    "--hinting-level", "--desubroutinize", "--retain-gids",
    "--legacy-cmap", "--symbol-cmap", "--unicode-cmap",
    "--name-ids", "--name-legacy", "--name-languages",
    "--layout-scripts", "--notdef-glyph",
    "--notdef-outline", "--recommended-glyphs",
    "--no-layout-closure", "--passthrough-tables",
    "--drop-tables", "--cmap-format", "--post-format",
    "--recalc-bounds", "--recalc-timestamp",
    "--no-recalc-timestamp", "--head-flags", "--mac-style",
    "--fs-selection", "--italic-angle",
    "--underline-position", "--underline-thickness",
    "--strikeout-position", "--strikeout-size",
    "--typo-metrics", "--use-typo-metrics", "--win-metrics",
    "--average-width", "--avg-width", "--kerning-pairs",
    "--kerning-table", "--gpos-kerning", "--kern-feature",
    "--frac", "--feature-file", "--fea", "--fea-file",
    "--features-file", "--glyph-classes", "--lookups",
    "--mark-classes")


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    sys.path.insert(0, str(ROOT))
    import cli_config
    import outline_input
    import truesharp

    hello = str(ROOT / "examples" / "hello.tsharp")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # --- CLI hints (subprocess, representative) --------
        cli_cases = [
            (["--gamma"], "rasterizer's job", None),
            (["--embolden"], "not emboldened",
             "did you mean --mode?"),
            (["--cmap-format"], "not a table format",
             "did you mean --format?"),
            (["--frac"], "feature tags are not enabled",
             "did you mean --format?"),
            (["--feature-file", "x.fea"],
             "feature files are not an input", None),
            (["--retain-gids"], "no subsetting", None),
            (["--desubroutinize"], "always TrueType", None),
            (["--recalc-bounds"], "bounds come from", None),
            (["--italic-angle", "0"],
             "metadata is not set", None),
            (["--typo-metrics"], "metrics()", None),
            (["--kerning-pairs"], "kerning is not set",
             None),
            (["--profile", "synthesized"],
             "did you mean 'standalone'?", None),
            (["--profile", "fresh"],
             "did you mean 'standalone'?", None),
            (["--profile", "blank"],
             "did you mean 'standalone'?", None),
            (["--profile", "convert"],
             "there is no convert profile", None),
            (["--profile", "rebuild"],
             "there is no rebuild profile", None),
            (["--format", "json5"], "no JSON5/JSONC format",
             "did you mean 'json'?"),
            (["--format", "jsonc"], "no JSON5/JSONC format",
             "did you mean 'json'?"),
            (["--format", "sarif"], "no sarif report format",
             None),
            (["--format", "csv"], "there is no csv format",
             None),
            (["--format", "toml"], "there is no toml format",
             None),
            (["--mode", "discard"], "discard does not pick",
             None),
            (["--mode", "wipe"], "wipe does not pick", None),
            (["--selector-band", "20cqmin"], "not cqmin",
             None),
            (["--selector-band", "20svb"], "not svb", None),
            (["--selector-band", "20permil"], "not permil",
             None),
            (["--selector-band", "20pica"], "not pica", None),
            (["--selector-band", "20upem"], "not upem", None),
            (["--selector-band", "20units-per-em"],
             "not units-per-em", None),
            (["--selector-band", "20font-units"],
             "write 20 without the unit", None),
            (["--selector-band", "20design-units"],
             "write 20 without the unit", None),
            (["--selector-band", "20.5px"],
             "whole number of funits, without a unit",
             None),
            (["--selector-band", "5."],
             "write 5 without a decimal point", None),
            (["--selector-band", "20‰"], "not a symbol unit",
             None),
            (["--selector-band", "20~30"], "not a range",
             None),
            (["--selector-band", "1 000"],
             "write 1000 without separators", None),
            (["--selector-band", "1,00"],
             "whole number of funits, without separators",
             None),
        ]
        for args, want, unwanted in cli_cases:
            rc, _out, err = run(["--no-config"] + args
                                + [hello])
            ok = rc == 2 and want in err and \
                (unwanted is None or unwanted not in err)
            check(f"cli {' '.join(args)}", ok,
                  err.strip()[-160:])

        hints = truesharp._unknown_flag_hints()
        check("flag hints all present",
              all(f in hints for f in NEW_FLAGS)
              and len(NEW_FLAGS) == 56)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints present",
              all(enum_hints.get(("--profile", w))
                  == "standalone"
                  for w in ("synthesized", "fresh",
                            "scratch", "blank", "empty")))

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--format", "yaml"],
                 "invalid choice: 'yaml' (choose from "
                 "'text', 'json')"),
                (["--mode", "preserve"],
                 "invalid choice: 'preserve' (choose from "
                 "'keep-append', 'replace')"),
                (["--stab-host-time", "keep"],
                 "invalid choice: 'keep' (choose from "
                 "'forbid', 'relocate')"),
                (["--stab-host-time", "ignore"],
                 "invalid choice: 'ignore' (choose from "
                 "'forbid', 'relocate')"),
                (["--selector-band", "inf"], "got 'inf'"),
                (["--selector-band", "twenty"],
                 "'none', got 'twenty'")):
            rc, _out, err = run(["--no-config"] + args
                                + [hello])
            tail = err.strip().splitlines()[-1]
            check(f"stock {' '.join(args)}",
                  rc == 2 and tail.endswith(want), tail)

        # --- config hints ----------------------------------
        def cfg_error(text):
            p = tmp / "probe.toml"
            p.write_text(text, encoding="utf-8")
            try:
                cli_config.load(p)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        for flag in NEW_FLAGS:
            key = flag[2:].replace("-", "_")
            for where, text in (
                    ("top", f"{key} = true\n"),
                    ("modify", f"[modify]\n{key} = true\n")):
                msg = cfg_error(text)
                if "did you mean" in msg or \
                        "allowed:" in msg or \
                        f"no {flag[2:]} setting" not in msg:
                    check(f"config {where} {key}", False,
                          msg)
        check("config absent hints both levels", True)
        for text, want in (
                ('profile = "synthesized"\n', "'standalone'"),
                ('profile = "fresh"\n', "'standalone'"),
                ('profile = "convert"\n',
                 "there is no 'convert' profile"),
                ('format = "json5"\n', "no JSON5/JSONC"),
                ('format = "sarif"\n', "no 'sarif' report"),
                ('format = "csv"\n', "no 'csv' format"),
                ('[modify]\nmode = "discard"\n',
                 "'discard' does not pick"),
                ('[modify.components]\ngasp = "wipe"\n',
                 "gasp supports only")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        # Quoted selector_band units (compiler151 units
        # drew no hint here; compiler152 units likewise).
        for value, want in (
                ("20cqi", "not cqi"),
                ("20dvh", "not dvh"),
                ("20pixels", "not pixels"),
                ("20kb", "not kb"),
                ("20ppem", "not ppem"),
                ("20cqmin", "not cqmin"),
                ("20font-units",
                 "write 20 without the unit or quotes"),
                ("20.5px", "whole number, without a unit"),
                ("5.", "write 5 without a decimal point"),
                ("20‰", "not a symbol unit"),
                ("20~30", "not a range"),
                ("1 000", "write 1000 without separators"),
                ("1,00", "whole number, without separators")):
            msg = cfg_error(
                f'[modify]\nselector_band = "{value}"\n')
            check(f"config selector_band {value!r}",
                  want in msg, msg)
        check("config bogus plain",
              "unknown key 'bogus'; allowed:" in
              cfg_error("bogus = 1\n"))

        # --- outline hints ---------------------------------
        base = {"unitsPerEm": 2048, "glyphs": {"H": {
            "contours": [[{"x": 0, "y": 0, "onCurve": True},
                          {"x": 100, "y": 0, "onCurve": True},
                          {"x": 100, "y": 100,
                           "onCurve": True}]]}}}

        def outline_error(doc):
            p = tmp / "probe.json"
            p.write_text(json.dumps(doc), encoding="utf-8")
            try:
                outline_input.load_outline_json(p)
            except outline_input.OutlineError as e:
                return e.code, str(e)
            return None, ""

        top_fields = (
            "italicAngle", "underlinePosition",
            "underlineThickness", "strikeoutPosition",
            "strikeoutSize", "macStyle", "fsSelection",
            "headFlags", "kerningTable", "gposKerning",
            "kernFeature", "legacyCmap", "symbolCmap",
            "unicodeCmap", "cmapFormat", "postFormat",
            "nameIds", "nameLegacy", "nameLanguages",
            "layoutScripts", "notdefGlyph",
            "notdefOutline", "recommendedGlyphs",
            "noLayoutClosure", "passthroughTables",
            "dropTables", "desubroutinize", "retainGids",
            "recalcBounds", "recalcTimestamp",
            "featureFile", "fea", "feaFile",
            "featuresFile", "glyphClasses", "lookups",
            "markClasses", "frac", "typoMetrics",
            "useTypoMetrics", "winMetrics",
            "averageWidth", "avgWidth", "gamma",
            "contrast", "lcd", "subpixelRendering",
            "grayscaleRendering", "cleartypeRendering",
            "fontSmoothing", "textRendering",
            "stemDarkening", "embolden", "hintingLevel")
        for field in top_fields:
            doc = copy.deepcopy(base)
            doc[field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "remove the extra field(s) -- only" in msg:
                check(f"outline top {field}", False, msg)
        check("outline top hints", True)
        for field in top_fields:
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"][field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "remove the extra field(s) -- an item" \
                    in msg:
                check(f"outline item {field}", False, msg)
        check("outline item hints", True)
        vertex_fields = (
            "gamma", "contrast", "lcd", "subpixelRendering",
            "grayscaleRendering", "cleartypeRendering",
            "fontSmoothing", "textRendering",
            "stemDarkening", "embolden", "hintingLevel",
            "desubroutinize", "retainGids", "legacyCmap",
            "symbolCmap", "unicodeCmap", "cmapFormat",
            "postFormat", "nameIds", "layoutScripts",
            "notdefGlyph", "dropTables",
            "passthroughTables", "recalcBounds",
            "italicAngle", "underlinePosition",
            "underlineThickness", "strikeoutPosition",
            "typoMetrics", "winMetrics", "averageWidth",
            "kerningPairs", "kerningTable", "gposKerning",
            "kernFeature", "featureFile", "fea",
            "glyphClasses", "lookups", "markClasses",
            "frac")
        for field in vertex_fields:
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0][field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    f"{field!r} is not part of" not in msg:
                check(f"outline vertex {field}", False, msg)
        check("outline vertex hints", True)
        for word in ("rendering", "raster", "subset",
                     "cmap", "lookup", "metrics",
                     "feature-file", "kerning-pair"):
            doc = copy.deepcopy(base)
            vertex = doc["glyphs"]["H"]["contours"][0][0]
            del vertex["onCurve"]
            vertex["type"] = word
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "does not say whether" not in msg:
                check(f"outline kind {word}", False, msg)
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0] = [0, 0, word]
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "does not say whether" not in msg:
                check(f"outline array kind {word}", False,
                      msg)
        check("outline kind-word hints", True)
        # String coordinates with the units above.
        for value, want in (
                ("20cqi", "not cqi"),
                ("20dvh", "not dvh"),
                ("20pixels", "not pixels"),
                ("20kb", "not kb"),
                ("20cqmin", "not cqmin"),
                ("20font-units",
                 "write 20 without the unit or quotes"),
                ("20.5px", "whole funits, without a unit"),
                ("5.", "write 5 without a decimal point"),
                ("20‰", "not a symbol unit"),
                ("20~30", "not a range"),
                ("1 000", "write 1000 without separators")):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0]["x"] = value
            code, msg = outline_error(doc)
            if code != "TH070" or want not in msg:
                check(f"outline coord {value!r}", False, msg)
        check("outline string-coordinate hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _fast_contour equivalence ---------------------
        # Reference: the pre-compiler152 algorithm
        # (canonical scan first unless the first field is
        # not x, then the permuted-order scan).  Outcomes
        # include the exception type, for malformed first
        # entries.
        def reference(contour):
            obj = outline_input._Obj
            skip = bool(contour) \
                and type(contour[0]) is obj \
                and len(contour[0]) == 3 \
                and isinstance(contour[0][0], tuple) \
                and len(contour[0][0]) == 2 \
                and contour[0][0][0] != "x"
            if not skip:
                try:
                    fast = [(x, y, 1 if on else 0)
                            for p in contour
                            if type(p) is obj
                            for (kx, x), (ky, y), (ko, on)
                            in (p,)
                            if kx == "x" and ky == "y"
                            and ko == "onCurve"
                            and type(x) is int
                            and type(y) is int
                            and type(on) is bool
                            and -32768 <= x <= 32767
                            and -32768 <= y <= 32767]
                except (TypeError, ValueError):
                    fast = None
                if fast is not None \
                        and len(fast) == len(contour):
                    return fast
            if not contour or type(contour[0]) is not obj \
                    or len(contour[0]) != 3:
                return None
            order = tuple(k for k, _v in contour[0])
            if sorted(order) != ["onCurve", "x", "y"] \
                    or order == ("x", "y", "onCurve"):
                return None
            try:
                cols = [dict(p) for p in contour]
                fast = [(d["x"], d["y"],
                         1 if d["onCurve"] else 0)
                        for p, d in zip(contour, cols)
                        if type(p) is obj
                        and tuple(k for k, _v in p) == order
                        and type(d["x"]) is int
                        and type(d["y"]) is int
                        and type(d["onCurve"]) is bool
                        and -32768 <= d["x"] <= 32767
                        and -32768 <= d["y"] <= 32767]
            except (TypeError, ValueError, KeyError):
                return None
            return fast if len(fast) == len(contour) else None

        def outcome(fn, contour):
            try:
                return ("ok", fn(contour))
            except Exception as e:  # noqa: BLE001
                return ("raise", type(e).__name__)

        rng = random.Random(152)
        orders = [("x", "y", "onCurve"), ("y", "x", "onCurve"),
                  ("x", "onCurve", "y"), ("y", "onCurve", "x"),
                  ("onCurve", "x", "y"), ("onCurve", "y", "x"),
                  ("x", "y", "z"), ("x", "x", "onCurve"),
                  ("x", "onCurve", "z")]
        mismatches = 0
        for _ in range(900):
            contour = []
            for _i in range(rng.randrange(0, 6)):
                order = rng.choice(orders)
                vals = {"x": rng.choice(
                            [0, 100, -32768, 32767, 32768,
                             True, 1.5, "3"]),
                        "y": rng.choice([0, -100, 32767,
                                         -32769, False]),
                        "onCurve": rng.choice([True, False,
                                               1, "true"]),
                        "z": 0}
                roll = rng.random()
                if roll < 0.08:
                    contour.append(rng.choice(
                        [None, [0, 0, True], "vertex", 3]))
                elif roll < 0.14:
                    # Malformed entries in the first
                    # vertex's slots.
                    contour.append(outline_input._Obj(
                        rng.choice([
                            [("x", 0), 7, ("y", 0)],
                            [("x", 0), "onCurve", ("y", 0)],
                            [("x", 0), ["onCurve", True],
                             ("y", 0)],
                            [("x", 0), ("onCurve",),
                             ("y", 0)],
                            [("x", 0),
                             ("onCurve", True, 9),
                             ("y", 0)],
                            [("x", 0), {"onCurve": True},
                             ("y", 0)],
                        ])))
                else:
                    contour.append(outline_input._Obj(
                        [(k, vals[k]) for k in order]))
            if outcome(outline_input._fast_contour, contour) \
                    != outcome(reference, contour):
                mismatches += 1
        check("fast-contour equivalence 900 cases",
              mismatches == 0, f"mismatches={mismatches}")

        # --- normal-input bytes pinned ----------------------
        anchors = [
            ("hello", ["--no-config", hello],
             "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8"
             "edf9a2f4a2004"),
            ("standalone-H",
             ["--no-config",
              str(ROOT / "examples" / "standalone-H.tsharp"),
              "--outline-json",
              str(ROOT / "examples" / "outline-H.json")],
             "ef754e1d799e29557ad5e9a65be64b9f579431557cda9c96bf"
             "381f0759f08e0c"),
        ]
        if DEJAVU.is_file():
            anchors.append(
                ("modify hint-H",
                 ["--no-config",
                  str(ROOT / "examples" / "hint-H.tsharp"),
                  "--input-font", str(DEJAVU)],
                 "a44655de8212ebc828373a292d1b7892f679649248b79b"
                 "774a2f53856833b55c"))
        for label, args, digest in anchors:
            out_path = tmp / f"{label}.ttf"
            rc, _out, err = run(args + ["-o", str(out_path)])
            ok = rc == 0 and err == "" and out_path.is_file() \
                and hashlib.sha256(
                    out_path.read_bytes()).hexdigest() == digest
            check(f"bytes pinned {label}", ok,
                  err.strip()[-200:])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler152_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
