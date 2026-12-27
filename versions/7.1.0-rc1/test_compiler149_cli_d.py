#!/usr/bin/env python3
"""compiler149 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler148 name the fix:
  target-glyph spellings (--glyph-name/--unicode/
  --codepoint/--gid -> [[modify.glyphs]]), metrics
  spellings (--advance-width/--lsb/--rsb/--line-gap/
  --line-height/--baseline/--capheight/--xheight, set in
  the source), component-mode spellings (--fpgm/--prep/
  --cvt/--gasp-mode (was --mode)/--component/
  --components-mode/--hinting-mode/--instruction-mode),
  --band-half-width, --host-time, --skip-check (was
  --check, the opposite), --no-validate/--validate-font/
  --ignore-errors, --list-glyphs/--dump/--inspect/
  --info/--about/--license, table spellings (--os2/
  --head/--name-table/--post/--cmap/--maxp/--hmtx/
  --glyf/--loca/--kern/--gpos/--gsub), variable-font
  and format spellings (--variable-font/--instances/
  --axes/--axis/--designspace/--ufo/--opentype/
  --truetype/--cff/--type1/--postscript/--svg/--colr/
  --bitmap/--color-font/--emoji), font-input spellings
  ambiguous between the two inputs (--glyphs-file,
  --source-font (was --outline-font)/--target-font/
  --donor-font/--reference-font), --metrics-font/
  --copy-metrics/--copy-kerning (outlines only are
  borrowed), --remove-hints/--clear-hints,
  --deterministic/--reproducible/--timestamp/--modified
  (was --mode)/--seed, metadata/style spellings
  (--output-name (was --output, ambiguous)/
  --font-name/--subfamily/--italic/--bold/--oblique/
  --condensed/--expanded/--width-class/--weight-class/
  --vendor/--vendor-id/--author-name/--embedding/
  --panose/--unicode-range/--codepage/--code-page),
  --install/--uninstall/--preview/--render/--sample,
  glyph-set/order spellings (--glyph-order/--sort (was
  --format)/--order (was --mode)/--reorder/
  --rename-glyphs/--prefix (was --profile)/--suffix/
  --exclude/--exclude-glyphs/--include-glyphs/--only/
  --filter (was --profile)/--selection (was
  --selector-band)/--range/--subset-file/--unicodes/
  --text-file), layout spellings (--layout-features/
  --ligature/--substitution/--positioning/--anchors),
  and batch/JSON spellings (--batch/--recursive/--glob/
  --compress/--compression/--minify/--pretty/--indent/
  --sort-keys/--yaml).  Enum slips: --profile
  hint-font/hint-existing/patch-font/edit-font ->
  modify, synthesize-font/generate-new/create-new ->
  standalone; --format json-object -> json, text-plain
  -> text, plain-json/diagnostic(s) name both, nd-json
  is not json (was the json rename); --mode append-new/
  keep-existing/merge-in/append-merge -> keep-append,
  replace-existing/overwrite-existing/
  replace-instructions -> replace; --stab-host-time
  move-aside/shift-aside/allow-coexist/coexist-allow ->
  relocate, forbid-coexist/reject-coexist/
  error-on-coexist -> forbid.  --selector-band
  20deg/20rad/20s/20ms/20hz/20dpi/20fr name the unit
  (the number is not suggested back), and true/false/
  yes/no/on name the integer-or-none form.  Unrelated
  slips keep the stock message (--bogus, --format yaml,
  --mode preserve, --stab-host-time keep).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; skip_check/reproducible/sort/
  prefix/color_font were mis-suggested at top level,
  glyph_name/codepoint/list_glyphs/inspect/glyf/gpos/
  modified/condensed/order/compress in [modify]),
  component-mode/selector/stab/font-input/output-name
  spellings at both levels (gasp_mode/components_mode/
  host_time/glyphs_file/output_name were mis-suggested
  in [modify]), further [modify.components] tables with
  no component mode (cff/colr/sbix/svg/meta/stat/gdef/
  vhea/vmtx and kin), the enum slips above (component
  append-new/replace-existing included), and quoted
  "20deg"/"20hz" integers.
- Outline JSON slips: a rename is no longer suggested
  to a field already present (units beside unitsPerEm,
  outline/points/color beside contours, X beside x --
  the suggestion stays where the target is missing);
  top-level glyphNames (was the glyphs rename),
  metadata, kerning/anchors/layers/tables, and
  advanceWidth fields; item masters/height, a second
  outline field, presentation/editor/metadata/
  direction/phantom/hint fields; vertex w/depth (2D,
  as z), pressure/tilt/angle/radius, boolean kind
  fields in place of onCurve (tangent/endpoint/start/
  end/close/closed/sharp/round), boolean role fields
  (controlPoint/isControl/offPoint true name false,
  anchorPoint/isAnchor/onPoint/linePoint true name
  true, handle/curvePoint and false values name the
  explicit field), nodeType/ptype/role kind fields,
  closed/sharp/round/cusp/inflection/extreme/point/
  node/vertex/segment/path/contour kind words (type
  field and onCurve value; start/end likewise as the
  onCurve value, qcurve names true), coordinate
  strings "10deg"/"10hz" and kin, data/items/children/
  elements/geometry/commands contour wrappers (with
  closed), an SVG path string contour (d/pathData/svg),
  and array vertices [x, y, "start"] and kin ([x, y,
  "move"] names true).  Codes stay TH070.
- Performance, result unchanged: _reference_counts
  collects removable gids directly and skips the
  sorted(set(...)) for a categories list of at most
  one entry; _glyphs_snippet joins on the repeated
  header instead of building it per gid; _caret_line
  caches per-character cell widths (bounded);
  cli_config.load skips the whole-list glyph passes
  when the first entries already prove they must come
  up short, and converts a well-formed combined entry
  of a heterogeneous list directly.  Equivalence with
  the original algorithms is pinned below; measured
  values are in the compiler149 system-D report, this
  suite pins behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import hashlib
import json
import random
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def main():
    sys.path.insert(0, str(ROOT))
    import cli_config
    import outline_input
    import truesharp

    hello = str(ROOT / "examples" / "hello.tsharp")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # --- CLI hints -------------------------------------
        cli_cases = [
            (["--glyph-name", "A"], "[[modify.glyphs]]", None),
            (["--unicode", "65"], "[[modify.glyphs]]", None),
            (["--codepoint", "65"], "[[modify.glyphs]]", None),
            (["--gid", "3"], "[[modify.glyphs]]", None),
            (["--advance-width", "600"], "metrics()", None),
            (["--lsb", "10"], "metrics()", None),
            (["--line-gap", "100"], "set in the source", None),
            (["--baseline", "0"], "set in the source", None),
            (["--capheight", "700"], "metrics()", None),
            (["--fpgm"], "[modify.components] fpgm", None),
            (["--prep"], "[modify.components] prep", None),
            (["--cvt"], "[modify.components] cvt", None),
            (["--gasp-mode", "keep"],
             "[modify.components]", "did you mean --mode"),
            (["--component", "fpgm"],
             "[modify.components]", None),
            (["--hinting-mode", "keep"],
             "name the mode meant", None),
            (["--band-half-width", "20"],
             "--selector-band FUNITS", None),
            (["--host-time", "forbid"],
             "--stab-host-time forbid|relocate", None),
            (["--skip-check"],
             "there is no skip-check flag",
             "did you mean --check?"),
            (["--no-validate"],
             "validation cannot be turned off", None),
            (["--ignore-errors"],
             "diagnostics cannot be turned off", None),
            (["--list-glyphs"], "[[modify.glyphs]]", None),
            (["--dump"], "there is no dump option", None),
            (["--inspect"], "there is no inspect option", None),
            (["--info"], "--help prints the usage", None),
            (["--license"], "there is no license option", None),
            (["--os2"], "no OS/2 table option", None),
            (["--cmap"], "[[modify.glyphs]]", None),
            (["--glyf"], "glyph_instr", None),
            (["--gpos"], "no GPOS table option", None),
            (["--variable-font"], "static TrueType font", None),
            (["--axes"], "static TrueType font", None),
            (["--ufo"], ".tsharp/.trs", None),
            (["--opentype"], "always TrueType bytes", None),
            (["--cff"], "always TrueType bytes", None),
            (["--svg"], "always TrueType bytes", None),
            (["--color-font"], "static TrueType font", None),
            (["--glyphs-file", "x.json"],
             "name the outline input meant", None),
            (["--source-font", "x.ttf"],
             "name the font input meant",
             "did you mean --outline-font"),
            (["--target-font", "x.ttf"],
             "name the font input meant", None),
            (["--metrics-font", "x.ttf"], "outlines only", None),
            (["--copy-metrics"], "outlines only", None),
            (["--copy-kerning"], "kerning is not borrowed",
             None),
            (["--remove-hints"], "--mode replace", None),
            (["--clear-hints"], "--mode replace", None),
            (["--deterministic"],
             "there is no deterministic flag", None),
            (["--reproducible"],
             "there is no reproducible flag", None),
            (["--timestamp"], "there is no timestamp option",
             None),
            (["--modified"], "there is no modified option",
             "did you mean --mode"),
            (["--seed", "1"], "there is no seed option", None),
            (["--output-name", "X"],
             "no font-name option", "did you mean --output"),
            (["--font-name", "X"],
             "there is no font-name option", None),
            (["--italic"], "there is no italic option", None),
            (["--bold"], "there is no bold option", None),
            (["--weight-class", "700"],
             "there is no weight-class option", None),
            (["--vendor-id", "ABCD"],
             "there is no vendor-id option", None),
            (["--panose"], "there is no PANOSE option", None),
            (["--unicode-range", "U+0041"],
             "[[modify.glyphs]]", None),
            (["--install"], "there is no install option", None),
            (["--preview"], "there is no preview option", None),
            (["--glyph-order"], "there is no glyph-order option",
             None),
            (["--sort"], "there is no sort option",
             "did you mean --format"),
            (["--order"], "there is no order option",
             "did you mean --mode"),
            (["--prefix", "x"], "there is no prefix option",
             "did you mean --profile"),
            (["--exclude", "A"], "[[modify.glyphs]]", None),
            (["--only", "A"], "[[modify.glyphs]]", None),
            (["--filter", "A"], "[[modify.glyphs]]",
             "did you mean --profile"),
            (["--selection", "A"], "[[modify.glyphs]]",
             "did you mean --selector-band"),
            (["--range", "A-Z"], "[[modify.glyphs]]", None),
            (["--unicodes", "65"], "[[modify.glyphs]]", None),
            (["--layout-features", "kern"],
             "there is no layout-features option", None),
            (["--ligature"], "there is no ligature option",
             None),
            (["--anchors"], "there is no anchors option", None),
            (["--batch"], "exactly one source file", None),
            (["--recursive"], "exactly one source file", None),
            (["--compress"], "always TrueType bytes", None),
            (["--minify"], "indented JSON object", None),
            (["--pretty"], "indented JSON object", None),
            (["--yaml"], "there is no YAML option", None),
            (["--profile", "hint-font"],
             "did you mean 'modify'?", None),
            (["--profile", "hint-existing"],
             "did you mean 'modify'?", None),
            (["--profile", "synthesize-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "create-new"],
             "did you mean 'standalone'?", None),
            (["--format", "json-object"],
             "did you mean 'json'?", None),
            (["--format", "text-plain"],
             "did you mean 'text'?", None),
            (["--format", "plain-json"], "give one format",
             None),
            (["--format", "diagnostics"], "give one format",
             None),
            (["--format", "nd-json"], "no NDJSON format",
             "did you mean 'json'"),
            (["--mode", "append-new"],
             "did you mean 'keep-append'?", None),
            (["--mode", "keep-existing"],
             "did you mean 'keep-append'?", None),
            (["--mode", "merge-in"],
             "did you mean 'keep-append'?", None),
            (["--mode", "replace-existing"],
             "did you mean 'replace'?", None),
            (["--mode", "overwrite-existing"],
             "did you mean 'replace'?", None),
            (["--stab-host-time", "move-aside"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "allow-coexist"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "forbid-coexist"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "error-on-coexist"],
             "did you mean 'forbid'?", None),
            (["--selector-band", "20deg"],
             "not deg -- give an integer", None),
            (["--selector-band", "20hz"],
             "not hz -- give an integer", None),
            (["--selector-band", "20dpi"],
             "not dpi -- give an integer", None),
            (["--selector-band", "true"],
             "not a boolean", None),
            (["--selector-band", "yes"],
             "not a boolean", None),
        ]
        for args, want, unwanted in cli_cases:
            rc, _out, err = run(["--no-config", hello] + args)
            last = err.strip().splitlines()[-1] if err.strip() \
                else ""
            check(f"cli {' '.join(args)}",
                  rc == 2 and want in last
                  and (unwanted is None or unwanted not in last),
                  last)
        for args, suffix in (
                (["--bogus"],
                 "unrecognized arguments: --bogus"),
                (["--format", "yaml"],
                 "invalid choice: 'yaml' (choose from "
                 "'text', 'json')"),
                (["--mode", "preserve"],
                 "invalid choice: 'preserve' (choose from "
                 "'keep-append', 'replace')"),
                (["--stab-host-time", "keep"],
                 "invalid choice: 'keep' (choose from "
                 "'forbid', 'relocate')")):
            rc, _out, err = run(["--no-config", hello] + args)
            check(f"cli plain {' '.join(args)}",
                  rc == 2 and err.strip().splitlines()[-1]
                  .endswith(suffix),
                  err.strip().splitlines()[-1] if err.strip()
                  else "")

        # --- config hints ----------------------------------
        cfg = tmp / "truesharp.toml"

        def cfg_error(text):
            cfg.write_text(text, encoding="utf-8")
            try:
                cli_config.load(cfg)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        cfg_cases = [
            ('glyph_name = "A"\n', "[[modify.glyphs]]", None),
            ('[modify]\nglyph_name = "A"\n',
             "[[modify.glyphs]]", "did you mean 'glyphs'"),
            ('unicode = 65\n', "[[modify.glyphs]]", None),
            ('[modify]\ncodepoint = 65\n',
             "[[modify.glyphs]]",
             "did you mean 'components'"),
            ('gid = 3\n', "[[modify.glyphs]]", None),
            ('advance_width = 600\n', "metrics()", None),
            ('[modify]\nlsb = 10\n', "metrics()", None),
            ('line_gap = 100\n', "set in the source", None),
            ('capheight = 700\n', "metrics()", None),
            ('fpgm = "keep"\n', "[modify.components]", None),
            ('[modify]\nprep = "keep"\n',
             "[modify.components]", None),
            ('[modify]\ngasp_mode = "keep"\n',
             "[modify.components]", "did you mean 'mode'"),
            ('component = "fpgm"\n',
             "[modify.components]", None),
            ('hinting_mode = "keep"\n',
             "name the mode meant", None),
            ('band_half_width = 20\n',
             "'modify.selector_band'", None),
            ('[modify]\nband_half_width = 20\n',
             "'modify.selector_band'", None),
            ('host_time = "forbid"\n',
             "'modify.stab_host_time'", None),
            ('[modify]\nhost_time = "forbid"\n',
             "'modify.stab_host_time'", None),
            ('skip_check = true\n',
             "there is no skip-check setting",
             "did you mean 'check'"),
            ('no_validate = true\n',
             "validation cannot be turned off", None),
            ('ignore_errors = true\n',
             "diagnostics cannot be turned off", None),
            ('list_glyphs = true\n', "[[modify.glyphs]]",
             None),
            ('[modify]\ninspect = true\n',
             "there is no inspect setting",
             "did you mean 'input'"),
            ('license = "x"\n',
             "there is no license setting", None),
            ('os2 = true\n', "no OS/2 table setting", None),
            ('[modify]\nglyf = true\n',
             "glyph_instr", "did you mean 'glyphs'"),
            ('[modify]\ngpos = true\n',
             "no GPOS table setting",
             "did you mean 'glyphs'"),
            ('variable_font = true\n',
             "static TrueType font", None),
            ('ufo = "x.ufo"\n', ".tsharp/.trs", None),
            ('cff = true\n', "always TrueType bytes", None),
            ('color_font = true\n',
             "static TrueType font",
             "did you mean 'outline_font'"),
            ('source_font = "x.ttf"\n',
             "name the font input meant",
             "did you mean 'outline_font'"),
            ('[modify]\nsource_font = "x.ttf"\n',
             "'modify.input'", None),
            ('[modify]\nglyphs_file = "x.json"\n',
             "'modify.input'", "did you mean 'glyphs'"),
            ('metrics_font = "x.ttf"\n', "outlines only",
             None),
            ('copy_metrics = true\n', "outlines only", None),
            ('remove_hints = true\n', '"replace"', None),
            ('deterministic = true\n',
             "there is no deterministic setting", None),
            ('reproducible = true\n',
             "there is no reproducible setting",
             "did you mean 'profile'"),
            ('[modify]\nmodified = true\n',
             "there is no modified setting",
             "did you mean 'mode'"),
            ('output_name = "X"\n', "no font-name setting",
             "did you mean 'output'"),
            ('[modify]\noutput_name = "X"\n',
             "no font-name setting",
             "did you mean 'output'"),
            ('font_name = "X"\n',
             "there is no font-name setting", None),
            ('italic = true\n',
             "there is no italic setting", None),
            ('[modify]\ncondensed = true\n',
             "there is no condensed setting",
             "did you mean 'components'"),
            ('vendor_id = "ABCD"\n',
             "there is no vendor-id setting", None),
            ('unicode_range = "U+0041"\n',
             "[[modify.glyphs]]", None),
            ('install = true\n',
             "there is no install setting", None),
            ('glyph_order = []\n',
             "there is no glyph-order setting", None),
            ('sort = true\n', "there is no sort setting",
             "did you mean 'format'"),
            ('[modify]\norder = true\n',
             "there is no order setting",
             "did you mean 'mode'"),
            ('prefix = "x"\n', "there is no prefix setting",
             "did you mean 'profile'"),
            ('exclude = ["A"]\n', "[[modify.glyphs]]", None),
            ('only = ["A"]\n', "[[modify.glyphs]]", None),
            ('selection = ["A"]\n', "[[modify.glyphs]]",
             None),
            ('unicodes = [65]\n', "[[modify.glyphs]]", None),
            ('layout_features = ["kern"]\n',
             "there is no layout-features setting", None),
            ('anchors = true\n',
             "there is no anchors setting", None),
            ('batch = true\n', "exactly one source file",
             None),
            ('[modify]\ncompress = true\n',
             "always TrueType bytes",
             "did you mean 'components'"),
            ('pretty = true\n', "indented JSON object", None),
            ('yaml = true\n', "there is no YAML setting",
             None),
            ('[modify.components]\ncff = "keep"\n',
             "have component modes", None),
            ('[modify.components]\ncolr = "keep"\n',
             "have component modes", None),
            ('[modify.components]\nsvg = "keep"\n',
             "have component modes", None),
            ('[modify.components]\nvhea = "keep"\n',
             "have component modes", None),
            ('profile = "hint-font"\n',
             "hinting an existing font is 'modify'", None),
            ('profile = "synthesize-font"\n',
             "synthesizing a font is 'standalone'", None),
            ('format = "json-object"\n',
             "did you mean 'json'", None),
            ('format = "text-plain"\n',
             "did you mean 'text'", None),
            ('format = "plain-json"\n', "give one format",
             None),
            ('format = "nd-json"\n', "no NDJSON format",
             "did you mean 'json'"),
            ('[modify]\nmode = "append-new"\n',
             "did you mean 'keep-append'", None),
            ('[modify]\nmode = "replace-existing"\n',
             "did you mean 'replace'", None),
            ('[modify.components]\nfpgm = "append-new"\n',
             "did you mean 'keep-append'", None),
            ('[modify.components]\ngasp = '
             '"replace-existing"\n',
             "did you mean 'replace'", None),
            ('[modify]\nstab_host_time = "move-aside"\n',
             "allowing coexistence by relocating is "
             "'relocate'", None),
            ('[modify]\nstab_host_time = '
             '"forbid-coexist"\n',
             "did you mean 'forbid'", None),
            ('[modify]\nselector_band = "20deg"\n',
             "funits, not deg", None),
            ('[modify]\nselector_band = "20hz"\n',
             "funits, not hz", None),
        ]
        for text, want, unwanted in cfg_cases:
            msg = cfg_error(text)
            check(f"config {text.strip()!r}",
                  want in msg
                  and (unwanted is None or unwanted not in msg),
                  msg[-160:])
        check("config bogus plain",
              "unknown key 'bogus'; allowed:" in
              cfg_error("bogus = 1\n"))

        # --- outline hints ---------------------------------
        outline = tmp / "o.json"

        def outline_error(obj):
            outline.write_text(json.dumps(obj),
                               encoding="utf-8")
            try:
                outline_input.load_outline_json(outline)
            except outline_input.OutlineError as e:
                return e.code, str(e)
            return None, ""

        vertex = {"x": 0, "y": 0, "onCurve": True}

        def glyph(v):
            return {"unitsPerEm": 2048,
                    "glyphs": {"A": {"contours": [[v]]}}}

        def item(extra):
            it = {"contours": [[vertex]]}
            it.update(extra)
            return {"unitsPerEm": 2048, "glyphs": {"A": it}}

        def top(extra):
            obj = item({})
            obj.update(extra)
            return obj

        outline_cases = [
            (top({"glyphNames": ["A"]}),
             "glyphNames is a name list",
             "did you mean 'glyphs'"),
            (top({"units": 2048}), "unexpected: 'units'",
             "did you mean 'unitsPerEm'"),
            (top({"version": 1}), "exporter metadata", None),
            (top({"familyName": "X"}), "exporter metadata",
             None),
            (top({"kerning": {}}),
             "kerning/anchors/layers/tables", None),
            (top({"advanceWidth": 600}), "metrics()", None),
            (item({"masters": []}), "layers/masters", None),
            (item({"outline": []}),
             "already holds its contours",
             "did you mean 'contours'"),
            (item({"points": []}),
             "already holds its contours",
             "did you mean 'contours'"),
            (item({"color": "red"}), "presentation fields",
             "did you mean 'contours'"),
            (item({"height": 10}), "height is derived", None),
            (item({"visible": True}), "editor state", None),
            (item({"note": "x"}), "glyph metadata", None),
            (item({"direction": "ltr"}),
             "direction/origin/phantom", None),
            (item({"phantom": []}),
             "direction/origin/phantom", None),
            (item({"hints": []}),
             "hints/instructions come from the source",
             None),
            (glyph({**vertex, "w": 1}), "outlines are 2D",
             None),
            (glyph({**vertex, "depth": 1}),
             "outlines are 2D", None),
            (glyph({**vertex, "pressure": 1}),
             "'pressure' is not part", None),
            (glyph({"x": 0, "y": 0, "tangent": True}),
             "'tangent' does not say", None),
            (glyph({"x": 0, "y": 0, "endpoint": True}),
             "'endpoint' does not say", None),
            (glyph({"x": 0, "y": 0, "start": True}),
             "'start' does not say", None),
            (glyph({"x": 0, "y": 0, "closed": True}),
             "'closed' does not say", None),
            (glyph({"x": 0, "y": 0, "sharp": True}),
             "'sharp' does not say", None),
            (glyph({"x": 0, "y": 0, "controlPoint": True}),
             '"onCurve": false', None),
            (glyph({"x": 0, "y": 0, "isControl": True}),
             '"onCurve": false', None),
            (glyph({"x": 0, "y": 0, "anchorPoint": True}),
             '"onCurve": true', None),
            (glyph({"x": 0, "y": 0, "onPoint": True}),
             '"onCurve": true', None),
            (glyph({"x": 0, "y": 0, "handle": True}),
             "'handle' does not say", None),
            (glyph({"x": 0, "y": 0, "controlPoint": False}),
             "'controlPoint' does not say", None),
            (glyph({"x": 0, "y": 0, "nodeType": "line"}),
             '"onCurve": true', None),
            (glyph({"x": 0, "y": 0, "role": "offcurve"}),
             '"onCurve": false', None),
            (glyph({"x": 0, "y": 0, "type": "closed"}),
             "'closed' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "cusp"}),
             "'cusp' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "point"}),
             "'point' does not say", None),
            (glyph({"x": 0, "y": 0, "onCurve": "start"}),
             "'start' does not say", None),
            (glyph({"x": 0, "y": 0, "onCurve": "end"}),
             "'end' does not say", None),
            (glyph({"x": 0, "y": 0, "onCurve": "qcurve"}),
             "write true without quotes", None),
            (glyph({"x": "10deg", "y": 0, "onCurve": True}),
             "funits, not deg", None),
            (glyph({"x": "10hz", "y": 0, "onCurve": True}),
             "funits, not hz", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"data": [vertex]}]}}},
             "drop the 'data' wrapper", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"items": [vertex],
                            "closed": True}]}}},
             "drop the wrapper and its closed flag", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"d": "M0 0 L10 10 Z"}]}}},
             "SVG path string is not a contour", None),
            (glyph([0, 0, "start"]),
             "'start' does not say", None),
            (glyph([0, 0, "closed"]),
             "'closed' does not say", None),
            (glyph([0, 0, "move"]),
             '"onCurve": true} instead of an array', None),
            (glyph({**vertex, "X": 1}), "unexpected: 'X'",
             "did you mean 'x'"),
        ]
        for obj, want, unwanted in outline_cases:
            code, msg = outline_error(obj)
            check(f"outline {want[:40]}",
                  code == "TH070" and want in msg
                  and (unwanted is None or unwanted not in msg),
                  msg[-160:])
        # The rename suggestion stays where the target
        # field is missing.
        code, msg = outline_error(
            glyph({"X": 0, "y": 0, "onCurve": True}))
        check("outline X rename kept",
              code == "TH070" and "did you mean 'x'?" in msg,
              msg[-160:])
        code, msg = outline_error(
            {"unitsPerEm": 2048,
             "glyphs": {"A": {"points": [[vertex]]}}})
        check("outline points rename kept",
              code == "TH070"
              and "did you mean 'contours'?" in msg,
              msg[-160:])

        # --- performance equivalence -----------------------
        rng = random.Random(149)

        def old_counts(references, target_gids):
            removable = [r for r in references
                         if r.get("removable")]
            categories = {}
            for r in references:
                for cat in sorted(set(
                        r.get("categories") or [])):
                    categories[cat] = \
                        categories.get(cat, 0) + 1
            paste = sorted(
                set(target_gids or [])
                | {r["gid"] for r in removable}) \
                if removable else []
            return {
                "glyph_reference_count": sum(
                    1 for r in references
                    if r.get("kind") == "glyph"),
                "removable_reference_count": len(removable),
                "not_removable_reference_count":
                    len(references) - len(removable),
                "categories": categories,
                "pasteable_glyph_count": len(paste),
            }

        mismatches = 0
        total = 0
        for _ in range(500):
            refs = []
            for _i in range(rng.randrange(0, 30)):
                r = {"kind": rng.choice(
                        ["glyph", "prep", "fpgm"]),
                     "removable": rng.choice(
                        [True, False, 0, 1, None])}
                if rng.random() < 0.9:
                    r["gid"] = rng.randrange(0, 100)
                c = rng.random()
                r["categories"] = (
                    None if c < 0.1 else [] if c < 0.2 else
                    [rng.choice(["a", "b", "c"])]
                    if c < 0.5 else
                    [rng.choice(["a", "b", "c"])
                     for _ in range(rng.randrange(2, 5))]
                    if c < 0.9 else
                    tuple(rng.choice(["a", "b"])
                          for _ in range(2)))
                refs.append(r)
            tgt = rng.choice([None, [], [1, 2, 2, 5]])
            total += 1
            try:
                want = repr(old_counts(refs, tgt))
            except Exception as e:
                want = type(e).__name__
            try:
                got = repr(truesharp._reference_counts(
                    refs, tgt))
            except Exception as e:
                got = type(e).__name__
            if got != want:
                mismatches += 1
        check(f"reference counts equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        mismatches = 0
        for _ in range(300):
            gids = [rng.randrange(-5, 50)
                    for _ in range(rng.randrange(0, 30))]
            want = "\n".join(
                [f"[[modify.glyphs]]\ngid = {g}"
                 for g in sorted(set(gids))])
            if truesharp._glyphs_snippet(gids) != want:
                mismatches += 1
        check("glyphs snippet equivalence 300 cases",
              mismatches == 0, f"mismatches={mismatches}")

        def old_caret(text, col):
            prefix = text[:max(col - 1, 0)]
            if prefix.isascii() and "\t" not in prefix:
                return " " * (2 + len(prefix)) + "^"
            width = 2
            for ch in prefix:
                if ch == "\t":
                    width += 8 - (width % 8)
                elif unicodedata.combining(ch):
                    pass
                elif unicodedata.east_asian_width(ch) \
                        in ("W", "F"):
                    width += 2
                else:
                    width += 1
            return " " * width + "^"

        mismatches = 0
        total = 0
        for _ in range(200):
            src = "".join(rng.choice("ab\tあいうé\u0301xyz ")
                          for _ in range(rng.randrange(0, 300)))
            for col in (0, 1, 2, 5, 50, 1000):
                total += 1
                if truesharp._caret_line(src, col) != \
                        old_caret(src, col):
                    mismatches += 1
        check(f"caret equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # Config glyph lists: heterogeneous shapes load to
        # the canonical entries; a bad entry keeps its
        # established diagnostic and position.
        shapes = [
            ('unicode = {u}', lambda i: {"unicode": 65 + i}),
            ('name = "g{i}"', lambda i: {"name": f"g{i}"}),
            ('gid = {i}', lambda i: {"gid": i}),
            ('unicode = {u}\nname = "g{i}"',
             lambda i: {"unicode": 65 + i, "name": f"g{i}"}),
            ('name = "g{i}"\nunicode = {u}',
             lambda i: {"unicode": 65 + i, "name": f"g{i}"}),
            ('unicode = {u}\ngid = {i}',
             lambda i: {"unicode": 65 + i, "gid": i}),
            ('gid = {i}\nname = "g{i}"',
             lambda i: {"gid": i, "name": f"g{i}"}),
            ('unicode = {u}\ngid = {i}\nname = "g{i}"',
             lambda i: {"unicode": 65 + i, "gid": i,
                        "name": f"g{i}"}),
        ]
        mismatches = 0
        total = 0
        for _ in range(200):
            picks = [rng.randrange(len(shapes))
                     for _ in range(rng.randrange(1, 12))]
            text = "".join(
                "[[modify.glyphs]]\n"
                + shapes[p][0].format(u=65 + i, i=i) + "\n"
                for i, p in enumerate(picks))
            cfg.write_text(text, encoding="utf-8")
            total += 1
            try:
                got = cli_config.load(cfg)["modify"]["glyphs"]
            except Exception:
                got = None
            want = [shapes[p][1](i)
                    for i, p in enumerate(picks)]
            if repr(got) != repr(want):
                mismatches += 1
        check(f"config glyphs equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")
        msg = cfg_error(
            '[[modify.glyphs]]\nunicode = 65\nname = "A"\n'
            '[[modify.glyphs]]\nunicode = -1\nname = "B"\n')
        check("config hetero bad entry diagnostic",
              "modify.glyphs[1].unicode" in msg, msg[-160:])
        msg = cfg_error(
            '[[modify.glyphs]]\nunicode = 65\n'
            '[[modify.glyphs]]\nbogus = 1\nname = "B"\n')
        check("config hetero unknown key diagnostic",
              "modify.glyphs[1].bogus" in msg, msg[-160:])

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
        s = tmp / "empty.tsharp"
        s.write_text("", encoding="utf-8")
        out_path = tmp / "empty.ttf"
        rc, _out, _err = run(["--no-config", str(s),
                              "-o", str(out_path)])
        check("bytes pinned empty",
              rc == 0 and out_path.is_file()
              and hashlib.sha256(out_path.read_bytes())
              .hexdigest()
              == "424574b733d9d902fe6e1ee1fb0163e4809724e6"
                 "a09805abd4f5a2eddf54907f")

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler149_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
