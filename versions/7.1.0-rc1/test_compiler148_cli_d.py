#!/usr/bin/env python3
"""compiler148 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler147 name the fix:
  font-input spellings ambiguous between the two inputs
  (--host-font was mis-suggested as --outline-font;
  --base-font/--existing-font/--original-font/
  --template-font/--font-path drew the bare text),
  outline-input spellings (--outlines was --outline-json,
  --outline-file/--outline-path were --outline-font),
  --glyphs-json, --json-output (was --output),
  --error-format/--message-format/--plain/
  --machine-readable, diagnostic-control spellings
  (--verbosity was --verbose; --trace/--progress/--stats/
  --timing bare), error-handling spellings
  (--warnings-as-errors/--max-errors/
  --continue-on-error/--fail-fast), --parallel/--threads,
  --cache/--no-cache (were --check/--no-check), --options,
  metadata spellings (--family-name/--full-name/
  --postscript-name/--style/--weight; --version-name was
  --version), metrics spellings (--ascender/--descender/
  --cap-height/--x-height, set in the source),
  --kerning/--ligatures/--features, --include/--plugin/
  --extension (was --version)/--module (was --mode)/
  --map-file (was --profile)/--precision/--epsilon (were
  --version), glyph-set spellings (--glyph-list/
  --codepoints/--charset/--coverage ->
  [[modify.glyphs]]), --allow-missing/--ignore-missing/
  --fallback-font, --merge/--convert/--extract, and -d.
  Enum slips: --profile modify-existing/
  hinting-existing/patch-existing -> modify,
  create-font/generate-font -> standalone, build/compile
  name the distinction (both profiles build);
  --format machine-readable -> json, human-readable ->
  text, json-pretty -> json, plain-text-json names both,
  verbose/quiet are flags not formats; --mode append-keep
  -> keep-append, overwrite-all -> replace;
  --stab-host-time coexist/coexistence -> relocate,
  warn/warning name the absence of a warn-only mode.
  --selector-band 20fu names the plain integer and
  20vmin/20q/20cap name the unit.  Unrelated slips keep
  the stock message (--bogus, --format yaml, --mode
  preserve).
- Config TOML slips at the same level: the absent
  diagnostic-control/execution/metadata/operation
  settings at both levels (shared _absent_setting_hint;
  cache was mis-suggested as 'check' at top level,
  module as 'mode' and codepoints as 'components' in
  [modify]), font-input spellings at both levels
  (host_font/existing_font/original_font/template_font
  were mis-suggested as 'outline_font' at top level),
  outlines/glyphs_json/error_format/message_format/
  json_output/plain/machine_readable at both levels,
  [modify.components] stab/glyph/glyphs and further
  tables with no component mode (storage/twilight/cvar/
  fvar/gvar/avar/hdmx/bytecode), the enum slips above
  plus component overwrite -> replace (modify.mode
  already named it) and gasp merge (no keep-append mode
  to merge into), and quoted "20fu"/"20vmin" integers.
- Outline JSON slips: a z field beside x/y/onCurve
  (outlines are 2D), off/curve/corner/flag(s) in place of
  onCurve (off flips, as offCurve does; curve was
  mis-suggested as the onCurve rename), corner/smooth/
  tangent/endpoint/start/end/close kind words (type field
  and onCurve value; move as the onCurve value names
  true), coordinate strings "10fu"/"10vmin", item
  bbox/bounds/gid/layer fields (with and without
  contours), outline/contour/shape/coords/coordinates
  contour wrappers, a top-level glyphOrder (was
  mis-suggested as the glyphs rename), and array vertices
  [x, y, "corner"] and five-or-more elements.  Codes stay
  TH070.
- Performance, result unchanged: _font_glyph_contours
  zips coordinate/flag slices instead of indexing both
  per point (an out-of-range end point keeps the indexing
  loop and its IndexError); _summary_config_glyphs echoes
  a list with no unrenderable gid as a plain copy instead
  of calling the placeholder check per entry;
  load_outline_json converts a contour whose vertices
  uniformly use a permuted field order in the same
  whole-contour pass as canonical order (mixed orders and
  bad vertices fall through to the per-vertex loop, so
  messages and error precedence are unchanged).
  Equivalence with the original algorithms is pinned
  below; measured values are in the compiler148 system-D
  report, this suite pins behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import hashlib
import itertools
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
            (["--host-font", "x.ttf"],
             "name the font input meant",
             "did you mean --outline-font"),
            (["--base-font", "x.ttf"],
             "name the font input meant", None),
            (["--existing-font", "x.ttf"],
             "--input-font (Modify)", None),
            (["--template-font", "x.ttf"],
             "name the font input meant", None),
            (["--font-path", "x.ttf"],
             "name the font input meant", None),
            (["--outlines", "x.json"],
             "name the outline input meant",
             "did you mean --outline-json"),
            (["--outline-file", "x.json"],
             "name the outline input meant",
             "did you mean --outline-font"),
            (["--outline-path", "x.json"],
             "name the outline input meant",
             "did you mean --outline-font"),
            (["--glyphs-json", "x.json"],
             "the outline JSON option is --outline-json",
             None),
            (["--json-output"],
             "write --format json",
             "did you mean --output"),
            (["--error-format", "json"],
             "the diagnostic format option is --format",
             None),
            (["--message-format", "json"],
             "the diagnostic format option is --format",
             None),
            (["--plain"], "write --format text", None),
            (["--machine-readable"],
             "write --format json", None),
            (["--verbosity", "2"],
             "there is no verbosity level",
             "did you mean --verbose"),
            (["--trace"], "there is no trace option", None),
            (["--progress"],
             "there is no progress option", None),
            (["--stats"], "there is no stats option", None),
            (["--warnings-as-errors"],
             "there is no warnings-as-errors flag", None),
            (["--max-errors", "3"],
             "there is no max-errors option", None),
            (["--continue-on-error"],
             "there is no continue-on-error flag", None),
            (["--fail-fast"],
             "there is no fail-fast flag", None),
            (["--parallel", "4"], "single-process", None),
            (["--threads", "4"], "single-process", None),
            (["--cache"], "there is no cache option",
             "did you mean --check"),
            (["--no-cache"], "there is no cache to turn off",
             "did you mean --no-check"),
            (["--options", "x.toml"],
             "the config option is --config PATH", None),
            (["--family-name", "X"],
             "there is no family-name option", None),
            (["--postscript-name", "X"],
             "there is no postscript-name option", None),
            (["--version-name", "1.0"],
             "there is no version-name option",
             "did you mean --version"),
            (["--style", "Bold"],
             "there is no style option", None),
            (["--weight", "700"],
             "there is no weight option", None),
            (["--ascender", "800"], "metrics()", None),
            (["--cap-height", "700"], "metrics()", None),
            (["--kerning"], "there is no kerning option",
             None),
            (["--features", "kern"],
             "there is no features option", None),
            (["--include", "x"],
             "there is no include option", None),
            (["--plugin", "x"],
             "there is no plugin option", None),
            (["--extension", "x"],
             "there is no extension option",
             "did you mean --version"),
            (["--module", "x"],
             "there is no module option",
             "did you mean --mode"),
            (["--map-file", "x.map"],
             "there is no source-map option",
             "did you mean --profile"),
            (["--precision", "2"],
             "there is no precision option",
             "did you mean --version"),
            (["--glyph-list", "A"],
             "[[modify.glyphs]]", None),
            (["--codepoints", "65"],
             "[[modify.glyphs]]", None),
            (["--charset", "latin"],
             "[[modify.glyphs]]", None),
            (["--allow-missing"],
             "there is no allow-missing flag", None),
            (["--fallback-font", "x.ttf"],
             "there is no fallback font option", None),
            (["--merge"], "--mode keep-append", None),
            (["--convert", "otf"],
             "always TrueType bytes", None),
            (["-d"], "the debug flag is --verbose", None),
            (["--profile", "modify-existing"],
             "did you mean 'modify'?", None),
            (["--profile", "create-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "build"],
             "there is no build profile", None),
            (["--profile", "compile"],
             "there is no compile profile", None),
            (["--format", "machine-readable"],
             "did you mean 'json'?", None),
            (["--format", "human-readable"],
             "did you mean 'text'?", None),
            (["--format", "json-pretty"],
             "did you mean 'json'?", None),
            (["--format", "plain-text-json"],
             "give one format", None),
            (["--format", "verbose"],
             "verbose is a flag, not a format", None),
            (["--format", "quiet"],
             "quiet is a flag, not a format", None),
            (["--mode", "append-keep"],
             "did you mean 'keep-append'?", None),
            (["--mode", "overwrite-all"],
             "did you mean 'replace'?", None),
            (["--stab-host-time", "coexist"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "warn"],
             "there is no warn-only mode", None),
            (["--selector-band", "20fu"],
             "write 20 without the unit", None),
            (["--selector-band", "20vmin"],
             "not vmin -- give an integer", None),
            (["--selector-band", "20q"],
             "not q -- give an integer", None),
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
            ('host_font = "x.ttf"\n',
             "name the font input meant",
             "did you mean 'outline_font'"),
            ('existing_font = "x.ttf"\n',
             "name the font input meant",
             "did you mean 'outline_font'"),
            ('base_font = "x.ttf"\n',
             "name the font input meant", None),
            ('[modify]\nhost_font = "x.ttf"\n',
             "'modify.input'", None),
            ('[modify]\nfallback_font = "x.ttf"\n',
             "'modify.input'", None),
            ('outlines = "x.json"\n',
             "name the outline input meant",
             "did you mean 'outline_json'"),
            ('glyphs_json = "x.json"\n',
             "outline JSON key is 'outline_json'", None),
            ('[modify]\nglyphs_json = "x.json"\n',
             "top-level keys",
             "did you mean 'glyphs'"),
            ('[modify]\noutline_file = "x.json"\n',
             "top-level keys", None),
            ('error_format = "json"\n',
             "diagnostic format key is 'format'",
             "did you mean 'format'"),
            ('[modify]\nmessage_format = "json"\n',
             "'format' at top level", None),
            ('json_output = true\n',
             'format = "json"', None),
            ('[modify]\njson_output = true\n',
             'format = "json" at top level', None),
            ('plain = true\n', 'format = "text"', None),
            ('machine_readable = true\n',
             'format = "json"', None),
            ('[modify]\nplain = true\n',
             'format = "text" at top level', None),
            ('trace = true\n',
             "there is no trace setting", None),
            ('[modify]\nprogress = true\n',
             "there is no progress setting", None),
            ('warnings_as_errors = true\n',
             "there is no warnings-as-errors setting",
             None),
            ('max_errors = 3\n',
             "there is no max-errors setting", None),
            ('parallel = 4\n', "single-process", None),
            ('[modify]\nthreads = 4\n',
             "single-process", None),
            ('cache = true\n',
             "there is no cache setting",
             "did you mean 'check'"),
            ('options = "x"\n', "--config PATH", None),
            ('config_path = "x.toml"\n',
             "--config PATH", None),
            ('family_name = "X"\n',
             "there is no family-name setting", None),
            ('[modify]\nweight = 700\n',
             "there is no weight setting", None),
            ('ascender = 800\n', "metrics()", None),
            ('[modify]\ncap_height = 700\n',
             "metrics()", None),
            ('kerning = true\n',
             "there is no kerning setting", None),
            ('plugin = "x"\n',
             "there is no plugin setting", None),
            ('[modify]\nmodule = "x"\n',
             "there is no module setting",
             "did you mean 'mode'"),
            ('source_map = true\n',
             "there is no source-map setting", None),
            ('precision = 2\n',
             "there is no precision setting", None),
            ('glyph_list = ["A"]\n',
             "[[modify.glyphs]]", None),
            ('[modify]\ncodepoints = [65]\n',
             "[[modify.glyphs]]",
             "did you mean 'components'"),
            ('allow_missing = true\n',
             "there is no allow-missing setting", None),
            ('merge = true\n', "keep-append", None),
            ('convert = "otf"\n',
             "always TrueType bytes", None),
            ('[modify.components]\nstab = "keep"\n',
             "'modify.stab_host_time'", None),
            ('[modify.components]\nglyph = "keep"\n',
             "component is 'glyph_instr'", None),
            ('[modify.components]\nglyphs = "keep"\n',
             "component is 'glyph_instr'", None),
            ('[modify.components]\nstorage = "keep"\n',
             "only fpgm, prep, cvt, glyph_instr, and "
             "gasp have component modes", None),
            ('[modify.components]\nfvar = "keep"\n',
             "have component modes", None),
            ('profile = "modify-existing"\n',
             "hinting an existing font is 'modify'",
             None),
            ('profile = "generate-font"\n',
             "synthesizing a new font is 'standalone'",
             None),
            ('profile = "build"\n',
             "there is no 'build' profile", None),
            ('format = "machine-readable"\n',
             "machine-readable diagnostics are 'json'",
             None),
            ('format = "human-readable"\n',
             "did you mean 'text'", None),
            ('format = "json-pretty"\n',
             "did you mean 'json'", None),
            ('format = "plain-text-json"\n',
             "give one format", None),
            ('format = "verbose"\n',
             "boolean key, not a format", None),
            ('[modify]\nmode = "append-keep"\n',
             "did you mean 'keep-append'", None),
            ('[modify]\nmode = "overwrite-all"\n',
             "did you mean 'replace'", None),
            ('[modify.components]\nfpgm = "overwrite"\n',
             "did you mean 'replace'", None),
            ('[modify.components]\ngasp = "merge"\n',
             "gasp supports only keep/replace", None),
            ('[modify.components]\ncvt = "append-keep"\n',
             "did you mean 'keep-append'", None),
            ('[modify]\nstab_host_time = "coexist"\n',
             "allowing coexistence by relocating is "
             "'relocate'", None),
            ('[modify]\nstab_host_time = "warn"\n',
             "there is no warn-only mode", None),
            ('[modify]\nselector_band = "20fu"\n',
             "write 20 without the unit or quotes",
             None),
            ('[modify]\nselector_band = "20vmin"\n',
             "funits, not vmin", None),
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

        def glyph(vertex):
            return {"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [[vertex]]}}}

        def item(extra):
            return {"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [], **extra}}}

        outline_cases = [
            (glyph({"x": 0, "y": 0, "onCurve": True,
                    "z": 5}),
             "outlines are 2D"),
            (glyph({"x": 0, "y": 0, "off": False}),
             'write "onCurve": true instead of \'off\''),
            (glyph({"x": 0, "y": 0, "curve": True}),
             "'curve' does not say whether"),
            (glyph({"x": 0, "y": 0, "corner": True}),
             "'corner' does not say whether"),
            (glyph({"x": 0, "y": 0, "flags": 1}),
             "a flag/flags field is not onCurve"),
            (glyph({"x": 0, "y": 0, "type": "corner"}),
             "'corner' does not say whether"),
            (glyph({"x": 0, "y": 0, "type": "smooth"}),
             "'smooth' does not say whether"),
            (glyph({"x": 0, "y": 0, "kind": "endpoint"}),
             "'endpoint' does not say whether"),
            (glyph({"x": 0, "y": 0, "onCurve": "corner"}),
             "'corner' does not say whether"),
            (glyph({"x": 0, "y": 0, "onCurve": "smooth"}),
             "'smooth' does not say whether"),
            (glyph({"x": 0, "y": 0, "onCurve": "move"}),
             "write true without quotes"),
            (glyph({"x": "10fu", "y": 0, "onCurve": True}),
             "write 10 without the unit or quotes"),
            (glyph({"x": "10vmin", "y": 0,
                    "onCurve": True}),
             "coordinates are whole funits, not vmin"),
            (item({"bbox": [0, 0, 1, 1]}),
             "bbox/bounds are derived"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "bounds": [0, 0, 1, 1]}}},
             "bbox/bounds are derived"),
            (item({"gid": 3}), "a gid is not part of"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "gid": 3}}},
             "a gid is not part of"),
            (item({"layer": "base"}),
             "layers/masters are not part of"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"outline": [
                    {"x": 0, "y": 0, "onCurve": True}]}]}}},
             "drop the 'outline' wrapper"),
            ({"unitsPerEm": 2048, "glyphs": {"H": {
                "contours": [{"shape": [
                    {"x": 0, "y": 0, "onCurve": True}],
                    "closed": True}]}}},
             "drop the wrapper and its closed flag"),
            ({"unitsPerEm": 2048, "glyphs": {},
              "glyphOrder": ["H"]},
             "there is no glyphOrder field"),
            (glyph([10, 20, "corner"]),
             "'corner' does not say whether"),
            (glyph([10, 20, True, True, True]),
             "outlines are 2D"),
        ]
        for obj, want in outline_cases:
            code, msg = outline_error(obj)
            check(f"outline {want[:40]}",
                  code == "TH070" and want in msg
                  and "did you mean 'onCurve'" not in msg
                  and "did you mean 'glyphs'" not in msg,
                  msg[-160:])
        code, msg = outline_error(
            glyph({"x": 0, "y": 0, "onCurve": "wobbly"}))
        check("outline unknown onCurve plain",
              code == "TH070" and "without quotes" not in msg,
              msg[-160:])

        # --- contours equivalence --------------------------
        def reference_contours(font, gname):
            glyf = font["glyf"]
            if gname not in glyf:
                return None, False
            glyph_obj = glyf[gname]
            if glyph_obj.numberOfContours == 0:
                return None, False
            coords, end_pts, flags = \
                glyph_obj.getCoordinates(glyf)
            contours, start = [], 0
            for end in end_pts:
                contours.append(
                    [(int(coords[i][0]), int(coords[i][1]),
                      int(flags[i]) & 1)
                     for i in range(start, end + 1)])
                start = end + 1
            return contours, bool(glyph_obj.isComposite())

        class FakeGlyph:
            def __init__(self, coords, end_pts, flags,
                         composite=False):
                self._coords = coords
                self._end = end_pts
                self._flags = flags
                self.numberOfContours = len(end_pts)
                self._composite = composite

            def getCoordinates(self, glyf):
                return self._coords, self._end, self._flags

            def isComposite(self):
                return self._composite

        rng = random.Random(148000)
        total = mismatches = 0
        for _ in range(300):
            n = rng.randrange(0, 60)
            coords = [(rng.randrange(-2000, 2000),
                       rng.randrange(-2000, 2000))
                      for _ in range(n)]
            flags = bytearray(rng.randrange(0, 4)
                              for _ in range(n))
            cuts = sorted(rng.sample(range(n),
                                     min(n, rng.randrange(0, 4)))) \
                if n else []
            if n and (not cuts or cuts[-1] != n - 1):
                cuts.append(n - 1)
            font = {"glyf": {"H": FakeGlyph(
                coords, cuts, flags,
                composite=bool(rng.randrange(2)))}}
            total += 1
            if truesharp._font_glyph_contours(font, "H") != \
                    reference_contours(font, "H"):
                mismatches += 1
        # Missing / empty / out-of-range end point.
        font = {"glyf": {"H": FakeGlyph([], [], bytearray())}}
        total += 1
        if truesharp._font_glyph_contours(font, "ZZ") != \
                (None, False):
            mismatches += 1
        total += 1
        if truesharp._font_glyph_contours(font, "H") != \
                (None, False):
            mismatches += 1
        font = {"glyf": {"H": FakeGlyph(
            [(1, 2)], [5], bytearray([1]))}}
        for fn in (truesharp._font_glyph_contours,
                   reference_contours):
            total += 1
            try:
                fn(font, "H")
                mismatches += 1
            except IndexError:
                pass
        if DEJAVU.is_file():
            from fontTools.ttLib import TTFont
            real = TTFont(str(DEJAVU))
            for name in real.getGlyphOrder()[:500]:
                total += 1
                if truesharp._font_glyph_contours(
                        real, name) != \
                        reference_contours(real, name):
                    mismatches += 1
        check(f"contours equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # --- summary equivalence ---------------------------
        def reference_summary(entries):
            echoed = []
            for entry in entries:
                placeholder = \
                    truesharp._huge_int_placeholder(
                        entry.get("gid"))
                echoed.append(
                    entry if placeholder is None
                    else {**entry, "gid": placeholder})
            return echoed

        total = mismatches = 0
        huge = 10 ** 5000
        pools = [
            [], [{"unicode": 65}], [{"gid": 0}],
            [{"gid": huge}], [{"gid": -huge}],
            [{"gid": True}], [{"name": "A", "gid": huge}],
            [{"unicode": i} for i in range(100)],
            [{"gid": i} for i in range(100)],
            [{"gid": huge}, {"unicode": 65},
             {"gid": 3}],
        ]
        for _ in range(200):
            pools.append([
                rng.choice(({"unicode": rng.randrange(0, 9999)},
                            {"gid": rng.randrange(0, 9999)},
                            {"name": "g%d" % rng.randrange(99)}))
                for _ in range(rng.randrange(0, 30))])
        for entries in pools:
            total += 1
            if truesharp._summary_config_glyphs(entries) != \
                    reference_summary(entries):
                mismatches += 1
        check(f"summary equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # --- outline order equivalence ---------------------
        def outline_obj(order, n_glyph=5, n_pts=7,
                        n_contours=2, mutate=None):
            glyphs = {}
            for g in range(n_glyph):
                contours = []
                for _c in range(n_contours):
                    pts = []
                    for i in range(n_pts):
                        vals = {"x": i - 3, "y": i * 2,
                                "onCurve": i % 2 == 0}
                        pts.append({k: vals[k]
                                    for k in order})
                    contours.append(pts)
                glyphs[f"g{g}"] = {"contours": contours}
            obj = {"unitsPerEm": 2048, "glyphs": glyphs}
            if mutate:
                mutate(obj)
            return obj

        def outline_result(obj):
            outline.write_text(json.dumps(obj),
                               encoding="utf-8")
            try:
                return ("ok", outline_input.load_outline_json(
                    outline))
            except outline_input.OutlineError as e:
                return (e.code, str(e))

        total = mismatches = 0
        canonical = ("x", "y", "onCurve")
        mutations = [
            None,
            lambda o: o["glyphs"]["g4"]["contours"][-1]
            .__setitem__(-1, {"x": "bad", "y": 1,
                              "onCurve": True}),
            lambda o: o["glyphs"]["g0"]["contours"][0]
            .__setitem__(0, {"x": 40000, "y": 1,
                             "onCurve": True}),
            lambda o: o["glyphs"]["g0"]["contours"][0]
            .__setitem__(0, {"x": 40000, "y": 1,
                             "onCurve": "bad"}),
        ]
        for order in itertools.permutations(canonical):
            for mutate in mutations:
                for n_contours in (1, 2):
                    total += 1
                    got = outline_result(outline_obj(
                        order, n_contours=n_contours,
                        mutate=mutate))
                    want = outline_result(outline_obj(
                        canonical, n_contours=n_contours,
                        mutate=mutate))
                    if got != want:
                        mismatches += 1
        # Mixed orders within one contour still load.
        mixed = outline_obj(canonical)
        mixed["glyphs"]["g0"]["contours"][0][1] = {
            "y": 2, "x": -2, "onCurve": False}
        total += 1
        if outline_result(mixed)[0] != "ok":
            mismatches += 1
        check(f"outline order equivalence {total} cases",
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
    print(f"test_compiler148_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
