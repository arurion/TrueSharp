#!/usr/bin/env python3
"""compiler150 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler149 name the fix:
  target-glyph spellings (--glyph-names/--glyph-id/--char/
  --character/--code-point/--char-code/
  --unicode-codepoint -> [[modify.glyphs]]), metrics
  spellings (--advance/--left-side-bearing/
  --typo-ascender/--win-ascent, set in the source;
  --width names both the advance width and the width
  class; --font-size/--point-size name the fixed
  unitsPerEm), table spellings (--hhea/--vhea/--gvar/
  --fvar/--stat/--meta/--gdef/--base/--jstf/--math (was
  --format)/--sbix/--cpal/--hdmx/--morx/--mort/--feat
  (was --format)/--dsig/--ebdt), variable-font and format
  spellings (--variation (was --version)/--variations/
  --named-instances/--instance/--eot/--ttc/--otc/
  --collection/--webfont/--svg-font), metadata/style
  spellings (--manufacturer/--designer/--description/
  --sample-text/--trademark/--unique-id/--font-version
  and --revision (were --version)/--created/--fs-type/
  --permissions (was --version)/--slant/--small-caps/
  --monospace/--serif/--language/--platform/--name-id),
  glyph-set/layout spellings (--keep-glyphs/
  --drop-glyphs/--remove-glyphs/--glyph-set/
  --character-set/--string/--all-glyphs/--hint-glyphs/
  --glyph-count/--glyph-index/--feature/
  --opentype-features/--alternates/--stylistic-sets),
  hinting-internal spellings (--instructions/--bytecode/
  --glyph-instructions/--control-values/--dpi/
  --gridfit/--stem/--blue-zones/--delta/--hinted/
  --cleartype/--subpixel), execution/output/input/config
  spellings (--interactive/--yes/--benchmark/--temp-dir/
  --cwd/--output-path/--result/--export/--export-font
  (was --input-font)/--save-as/--generate/--build/
  --compile/--create (name both profiles)/--inputs/
  --source-path/--script/--code (was --mode)/
  --hint-source/--cfg/--ini/--config-path/
  --ignore-config/--project/--manifest/--check-only/
  --test/--doctor/--lint-only/--dryrun/--inplace/
  --clobber/--no-clobber/--create-dirs/--mkdir/
  --copy/--move (was --mode)), diagnostic spellings
  (--show-warnings/--hide-warnings/
  --suppress-warnings/--warning-level/--max-warnings/
  --diagnostic-format/--output-json (was --output)/
  --json-diagnostics/--diag-format (was --format)/
  --sarif/--xml/--warnings-only/--summary/
  --detailed/--human-readable/--message/--stderr),
  reference/checksum/band/stab spellings (--references/
  --show-references/--referencing-glyphs (was
  --auto-remove-referencing-glyphs)/--unused-glyphs/
  --ignore-checksums (was --no-check)/--fix-checksum/
  --checksum-mismatch/--band-size/--host/--coexist/
  --relocate/--forbid), profile-as-flag spellings
  (--patch-font (was --input-font)/--edit-existing/
  --new-font (was --outline-font)/--from-scratch), and
  table-operation spellings (--table/--drop-table/
  --strip/--strip-hints/--prune/--normalize/
  --sort-glyphs/--sort-tables/--recalculate/
  --update-checksums/--fix/--repair).  Enum slips:
  --profile edit-existing -> modify, create-new-font/
  generate-new-font/synthesize-new -> standalone,
  automatic/auto-mode -> auto, default names auto,
  build-font/compile-font/make-font name both profiles,
  in-place names modify and the never-overwritten input,
  overwrite-font/replace-font/keep-font/append-font
  name the --mode distinction; --format json-document/
  json-output/machine-output/structured-json/object ->
  json, text-output/plain-output/human-output/
  console-output/structured-text -> text, both/all/
  readable name both formats, array/list/lines/
  line-delimited name the one-object framing,
  none/default/auto name the text default; --mode
  append-and-keep/merge-existing/append-to-existing/
  add-new/insert-new/combine/union -> keep-append,
  both/none/default/auto name the keep-append default,
  fresh/clean/reset/clear/drop/remove/delete/strip
  name both modes without picking one; --stab-host-time
  moving/shifting/move-host/shift-host/allow-host ->
  relocate, fail-on-coexist/error-if-coexist ->
  forbid, both/none/default/auto name the forbid
  default, drop/remove/delete/clear/reset name both
  modes.  --selector-band 20khz/20min/20sec/20kg/20m/
  20ft/20db/20rpm/20x name the unit (the number is not
  suggested back), 1/2 a fraction, 20-30 a range, 20:2
  a ratio, and zero writes 0.  Unrelated slips keep the
  stock message (--bogus, --format yaml, --mode
  preserve, --stab-host-time keep, --selector-band
  twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; math/mort/feat/diag_format/
  export_font/new_font/check_mode were mis-suggested at
  top level, glyph_names/glyph_id/code_point/code/move
  in [modify], remove_glyphs in [modify] keeps its
  earlier opt-in text), further [modify.components]
  tables with no component mode (morx/mort/feat/dsig/
  hvar/mvar), target-entry fields that belong elsewhere
  ([[modify.glyphs]] advance/width/lsb/kerning/
  components/color/hint/contours), the enum slips above
  (component append-and-keep and gasp append-new/
  merge-existing included; json-doc/automatic already
  drew the rename suggestion here), and quoted
  "20khz"/"20kg"/"1/2"/"20-30"/"zero" integers.
- Outline JSON slips: top-level counts (glyphCount/
  numGlyphs/contourCount/pointCount, derived), metrics
  (advanceWidths/ascender/descender/capHeight/xHeight/
  metrics), units/scale (emSize/ppem/dpi/resolution/
  scale/transform/matrix), hints (hinting/
  instructions), and further metadata/name-list fields
  (font/family/schema/description/designer/
  manufacturer/createdAt/sourceFont/inputFont/names/
  glyphIds/glyphMap/charMap, kerningPairs/ligatures/
  tables); item metrics (leftSideBearing/
  rightSideBearing/advanceHeight/ascender/capHeight),
  codePoint/char/character, boundingBox/xMin/xMax/
  yMin/yMax, composite/baseGlyph/references, and
  transform/winding fields (transform/matrix/scale/
  rotate/flip/mirror/reverse/winding/fillRule/closed/
  open/startPoint/endPoint/originX/phantomPoints);
  vertex boolean kind fields in place of onCurve
  (anchor/control/cusp/inflection/extreme/bezier/
  spline/implicit/explicit/phantom/interpolated/touch/
  hinted), kind words bezier/spline/arc/circle/
  ellipse/rect/polygon/polyline/lineto/curveto/
  quadto/moveto/closepath/horizontal/vertical/hline/
  vline/implicit/explicit/phantom/interpolated/touch/
  hinted (type field and onCurve value, and the array
  vertex for the subset that drew the generic text),
  coordinate strings "10khz"/"10kg"/"10m" and kin,
  "1/2"/"10-20"/"10:2"/"zero", and the paths/outlines/
  shapes/list/array/value/values/content/body/contours
  contour wrappers (with closed) plus an SVG path
  string under path/outline/commands/data.  Codes stay
  TH070.
- Performance, result unchanged: _references_hint
  collects its counts in one scan,
  _print_reference_listing collects removable gids in
  the body scan, _glyph_name_suggestions' unique_best
  is one pass, outline _fast_contour converts each
  non-canonical field order in its own comprehension,
  and cli_config._unknown / outline _field_detail hoist
  the loop-invariant normalized key.  Equivalence with
  the original algorithms is pinned below; measured
  values are in the compiler150 system-D report, this
  suite pins behavior, not timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import hashlib
import io
import json
import random
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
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
            (["--glyph-names", "A"], "[[modify.glyphs]]", None),
            (["--glyph-id", "3"], "[[modify.glyphs]]", None),
            (["--char", "A"], "[[modify.glyphs]]", None),
            (["--character", "A"], "[[modify.glyphs]]", None),
            (["--code-point", "65"], "[[modify.glyphs]]", None),
            (["--char-code", "65"], "[[modify.glyphs]]", None),
            (["--advance", "600"], "metrics()", None),
            (["--left-side-bearing", "10"], "metrics()", None),
            (["--typo-ascender", "800"], "metrics()", None),
            (["--win-ascent", "800"], "metrics()", None),
            (["--width", "600"], "width class", None),
            (["--font-size", "16"], "fixed at 2048", None),
            (["--hhea"], "no hhea table option", None),
            (["--gvar"], "no gvar table option", None),
            (["--stat"], "no stat table option", None),
            (["--math"], "no math table option",
             "did you mean --format"),
            (["--sbix"], "no sbix table option", None),
            (["--morx"], "no morx table option", None),
            (["--feat"], "no feat table option",
             "did you mean --format"),
            (["--variation"], "static TrueType font",
             "did you mean --version"),
            (["--named-instances"], "static TrueType font",
             None),
            (["--instance", "Bold"], "static TrueType font",
             None),
            (["--eot"], "always TrueType bytes", None),
            (["--ttc"], "always TrueType bytes", None),
            (["--collection"], "always TrueType bytes", None),
            (["--webfont"], "always TrueType bytes", None),
            (["--manufacturer", "X"],
             "there is no manufacturer option", None),
            (["--designer", "X"],
             "there is no designer option", None),
            (["--description", "X"],
             "there is no description option", None),
            (["--font-version", "1.0"],
             "font version is not configurable",
             "did you mean --version"),
            (["--revision", "1"],
             "font version is not configurable", None),
            (["--permissions"],
             "embedding permissions are not configurable",
             "did you mean --version"),
            (["--slant"], "there is no slant option", None),
            (["--small-caps"],
             "there is no small-caps option", None),
            (["--monospace"],
             "there is no monospace option", None),
            (["--language", "en"],
             "diagnostics are not localized", None),
            (["--platform", "3"],
             "there is no platform option", None),
            (["--keep-glyphs"], "[[modify.glyphs]]", None),
            (["--drop-glyphs"], "[[modify.glyphs]]", None),
            (["--remove-glyphs"],
             "--auto-remove-referencing-glyphs", None),
            (["--glyph-set", "A"], "[[modify.glyphs]]", None),
            (["--character-set", "A"], "[[modify.glyphs]]",
             None),
            (["--string", "ABC"], "[[modify.glyphs]]", None),
            (["--all-glyphs"], "[[modify.glyphs]]", None),
            (["--hint-glyphs"], "--profile modify", None),
            (["--glyph-count"], "glyph count comes from",
             None),
            (["--glyph-index", "3"], "gid entry", None),
            (["--feature", "kern"],
             "there is no feature option", None),
            (["--opentype-features", "kern"],
             "there is no opentype-features option", None),
            (["--alternates"],
             "there is no alternates option", None),
            (["--instructions"],
             "instructions come from the source", None),
            (["--bytecode"],
             "instructions come from the source", None),
            (["--glyph-instructions"], "glyph_instr", None),
            (["--control-values"], "[modify.components] cvt",
             None),
            (["--dpi", "96"], "there is no dpi option", None),
            (["--gridfit"], "there is no gridfit option",
             None),
            (["--stem"], "there is no stem option", None),
            (["--blue-zones"],
             "there is no blue-zones option", None),
            (["--delta"], "there is no delta option", None),
            (["--hinted"], "there is no hinted option", None),
            (["--cleartype"],
             "there is no cleartype option", None),
            (["--interactive"],
             "there is no interactive option", None),
            (["--yes"], "there is no yes option", None),
            (["--benchmark"],
             "there is no benchmark option", None),
            (["--temp-dir", "/tmp"],
             "there is no temp-dir option", None),
            (["--cwd", "/tmp"], "there is no cwd option",
             None),
            (["--output-path", "x.ttf"],
             "the output option is -o/--output", None),
            (["--result", "x.ttf"],
             "the output option is -o/--output", None),
            (["--export", "x.ttf"],
             "the output option is -o/--output", None),
            (["--export-font", "x.ttf"],
             "the output option is -o/--output",
             "did you mean --input-font"),
            (["--save-as", "x.ttf"],
             "the output option is -o/--output", None),
            (["--generate"], "--profile standalone", None),
            (["--build"], "--profile modify", None),
            (["--compile"], "--profile standalone", None),
            (["--inputs", "x"],
             "name the input meant",
             "did you mean --input-font"),
            (["--source-path", "x"],
             "positional argument", None),
            (["--script", "x"], "positional argument", None),
            (["--code", "x"], "positional argument",
             "did you mean --mode"),
            (["--hint-source", "x"], "positional argument",
             None),
            (["--cfg", "x.toml"], "--config PATH", None),
            (["--ini", "x.ini"], "config file is TOML", None),
            (["--config-path", "x.toml"], "--config PATH",
             None),
            (["--ignore-config"], "--no-config", None),
            (["--project", "x"],
             "there is no project option", None),
            (["--manifest", "x"],
             "there is no manifest option", None),
            (["--check-only"], "validate-only flag is --check",
             None),
            (["--test"], "there is no test flag", None),
            (["--doctor"], "there is no doctor flag", None),
            (["--lint-only"], "validate-only flag is --check",
             None),
            (["--dryrun"], "validate-only flag is --check",
             None),
            (["--inplace"], "never overwritten", None),
            (["--clobber"], "always replaced", None),
            (["--no-clobber"], "always replaced", None),
            (["--create-dirs"], "created as needed", None),
            (["--mkdir"], "created as needed", None),
            (["--copy"], "the output option is -o/--output",
             None),
            (["--move"], "the output option is -o/--output",
             "did you mean --mode"),
            (["--show-warnings"], "diagnostics always show",
             None),
            (["--hide-warnings"],
             "diagnostics cannot be turned off", None),
            (["--suppress-warnings"],
             "diagnostics cannot be turned off", None),
            (["--warning-level", "1"],
             "not capped or leveled", None),
            (["--max-warnings", "1"],
             "not capped or leveled", None),
            (["--diagnostic-format", "json"],
             "--format text|json", None),
            (["--output-json"], "--format json",
             "did you mean --output?"),
            (["--json-diagnostics"], "--format json", None),
            (["--diag-format", "json"], "--format text|json",
             "did you mean --format?"),
            (["--sarif"], "there is no sarif option", None),
            (["--xml"], "there is no xml option", None),
            (["--warnings-only"],
             "cannot be filtered by severity", None),
            (["--summary"], "summary follows --format", None),
            (["--detailed"], "there is no detailed option",
             None),
            (["--human-readable"], "--format text", None),
            (["--message"], "diagnostics follow --format",
             None),
            (["--stderr"], "diagnostics follow --format",
             None),
            (["--references"], "--list-references", None),
            (["--show-references"], "--list-references",
             None),
            (["--referencing-glyphs"],
             "name the flag meant", None),
            (["--unused-glyphs"], "[[modify.glyphs]]", None),
            (["--ignore-checksums"],
             "--allow-checksum-mismatch",
             "did you mean --no-check"),
            (["--fix-checksum"],
             "there is no fix-checksum option", None),
            (["--checksum-mismatch"],
             "--allow-checksum-mismatch", None),
            (["--band-size", "20"], "--selector-band FUNITS",
             None),
            (["--host"], "--stab-host-time", None),
            (["--coexist"], "--stab-host-time relocate",
             None),
            (["--relocate"], "--stab-host-time relocate",
             None),
            (["--forbid"], "--stab-host-time forbid", None),
            (["--patch-font"], "--profile modify",
             "did you mean --input-font"),
            (["--edit-existing"], "--profile modify", None),
            (["--new-font"], "--profile standalone",
             "did you mean --outline-font"),
            (["--from-scratch"], "--profile standalone", None),
            (["--table", "glyf"],
             "there is no table option", None),
            (["--drop-table", "glyf"],
             "there is no drop-table option", None),
            (["--strip"], "there is no strip option", None),
            (["--strip-hints"],
             "there is no strip-hints option", None),
            (["--prune"], "there is no prune option", None),
            (["--normalize"],
             "there is no normalize option", None),
            (["--sort-glyphs"],
             "there is no sort-glyphs option", None),
            (["--recalculate"],
             "there is no recalculate option", None),
            (["--update-checksums"],
             "there is no update-checksums option", None),
            (["--fix"], "there is no fix option", None),
            (["--repair"], "there is no repair option", None),
            (["--profile", "edit-existing"],
             "did you mean 'modify'?", None),
            (["--profile", "create-new-font"],
             "did you mean 'standalone'?", None),
            (["--profile", "synthesize-new"],
             "did you mean 'standalone'?", None),
            (["--profile", "automatic"],
             "did you mean 'auto'?", None),
            (["--profile", "default"],
             "did you mean 'auto' (the default)?", None),
            (["--profile", "build-font"],
             "there is no build-font profile", None),
            (["--profile", "make-font"],
             "there is no make-font profile", None),
            (["--profile", "in-place"],
             "never overwritten", None),
            (["--profile", "overwrite-font"],
             "--mode distinction", None),
            (["--profile", "keep-font"],
             "--mode distinction", None),
            (["--format", "json-document"],
             "did you mean 'json'?", None),
            (["--format", "json-output"],
             "did you mean 'json'?", None),
            (["--format", "machine-output"],
             "did you mean 'json'?", None),
            (["--format", "structured-json"],
             "did you mean 'json'?", None),
            (["--format", "object"],
             "did you mean 'json'?", None),
            (["--format", "text-output"],
             "did you mean 'text'?", None),
            (["--format", "plain-output"],
             "did you mean 'text'?", None),
            (["--format", "human-output"],
             "did you mean 'text'?", None),
            (["--format", "structured-text"],
             "did you mean 'text'?", None),
            (["--format", "both"], "give one format", None),
            (["--format", "all"], "give one format", None),
            (["--format", "readable"], "give one format",
             None),
            (["--format", "array"],
             "no array or line-delimited format", None),
            (["--format", "lines"],
             "no array or line-delimited format", None),
            (["--format", "none"],
             "default format is text", None),
            (["--format", "default"],
             "default format is text", None),
            (["--format", "auto"],
             "default format is text", None),
            (["--mode", "append-and-keep"],
             "did you mean 'keep-append'?", None),
            (["--mode", "merge-existing"],
             "did you mean 'keep-append'?", None),
            (["--mode", "append-to-existing"],
             "did you mean 'keep-append'?", None),
            (["--mode", "add-new"],
             "did you mean 'keep-append'?", None),
            (["--mode", "combine"],
             "did you mean 'keep-append'?", None),
            (["--mode", "union"],
             "did you mean 'keep-append'?", None),
            (["--mode", "both"],
             "default mode is keep-append", None),
            (["--mode", "default"],
             "default mode is keep-append", None),
            (["--mode", "fresh"], "does not pick a mode",
             None),
            (["--mode", "drop"], "does not pick a mode",
             None),
            (["--mode", "strip"], "does not pick a mode",
             None),
            (["--stab-host-time", "moving"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "move-host"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "allow-host"],
             "did you mean 'relocate'?", None),
            (["--stab-host-time", "fail-on-coexist"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "error-if-coexist"],
             "did you mean 'forbid'?", None),
            (["--stab-host-time", "both"],
             "default is forbid", None),
            (["--stab-host-time", "default"],
             "default is forbid", None),
            (["--stab-host-time", "drop"],
             "does not pick a stab host-time mode", None),
            (["--selector-band", "20khz"],
             "not khz -- give an integer", None),
            (["--selector-band", "20min"],
             "not min -- give an integer", None),
            (["--selector-band", "20kg"],
             "not kg -- give an integer", None),
            (["--selector-band", "20m"],
             "not m -- give an integer", None),
            (["--selector-band", "20x"],
             "not x -- give an integer", None),
            (["--selector-band", "1/2"], "not a fraction",
             None),
            (["--selector-band", "20-30"], "not a range",
             None),
            (["--selector-band", "20:2"], "not a ratio",
             None),
            (["--selector-band", "zero"],
             "write 0 for a zero-width band", None),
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
                (["--mode", "retain"],
                 "invalid choice: 'retain' (choose from "
                 "'keep-append', 'replace')"),
                (["--stab-host-time", "keep"],
                 "invalid choice: 'keep' (choose from "
                 "'forbid', 'relocate')"),
                (["--stab-host-time", "ignore"],
                 "invalid choice: 'ignore' (choose from "
                 "'forbid', 'relocate')"),
                (["--selector-band", "twenty"],
                 "selector-band must be an integer or "
                 "'none', got 'twenty'")):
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
            ('glyph_names = ["A"]\n', "[[modify.glyphs]]",
             None),
            ('[modify]\nglyph_names = ["A"]\n',
             "[[modify.glyphs]]", "did you mean 'glyphs'"),
            ('[modify]\nglyph_id = 3\n', "[[modify.glyphs]]",
             "did you mean 'glyphs'"),
            ('char = "A"\n', "[[modify.glyphs]]", None),
            ('[modify]\ncode_point = 65\n',
             "[[modify.glyphs]]",
             "did you mean 'components'"),
            ('advance = 600\n', "metrics()", None),
            ('[modify]\nleft_side_bearing = 10\n',
             "metrics()", None),
            ('typo_ascender = 800\n', "metrics()", None),
            ('width = 600\n', "width class", None),
            ('font_size = 16\n', "fixed at 2048", None),
            ('hhea = true\n', "no hhea table setting", None),
            ('[modify]\ngvar = true\n',
             "no gvar table setting", None),
            ('math = true\n', "no math table setting",
             "did you mean 'format'"),
            ('[modify]\nfeat = true\n',
             "no feat table setting", None),
            ('variation = true\n', "static TrueType font",
             None),
            ('named_instances = []\n',
             "static TrueType font", None),
            ('ttc = true\n', "always TrueType bytes", None),
            ('webfont = true\n', "always TrueType bytes",
             None),
            ('manufacturer = "X"\n',
             "there is no manufacturer setting", None),
            ('font_version = "1.0"\n',
             "font version is not configurable", None),
            ('permissions = true\n',
             "embedding permissions are not configurable",
             None),
            ('slant = true\n', "there is no slant setting",
             None),
            ('language = "en"\n',
             "diagnostics are not localized", None),
            ('keep_glyphs = []\n', "[[modify.glyphs]]",
             None),
            ('remove_glyphs = []\n', "[[modify.glyphs]]",
             None),
            ('[modify]\nremove_glyphs = true\n',
             "auto_remove_referencing_glyphs", None),
            ('glyph_set = []\n', "[[modify.glyphs]]", None),
            ('glyph_count = 3\n', "glyph count comes from",
             None),
            ('feature = "kern"\n',
             "there is no feature setting", None),
            ('instructions = true\n',
             "instructions come from the source", None),
            ('glyph_instructions = true\n', "glyph_instr",
             None),
            ('dpi = 96\n', "there is no dpi setting", None),
            ('interactive = true\n',
             "there is no interactive setting", None),
            ('yes = true\n', "there is no yes setting",
             None),
            ('temp_dir = "/tmp"\n',
             "there is no temp-dir setting", None),
            ('export_font = "x.ttf"\n',
             "the output path key is 'output'",
             "did you mean 'outline_font'"),
            ('generate = true\n', 'profile = "standalone"',
             None),
            ('inputs = []\n', "name the input meant", None),
            ('[modify]\ninputs = []\n',
             "name the input meant", "did you mean 'input'"),
            ('source_path = "x"\n',
             "CLI positional argument", None),
            ('[modify]\ncode = "x"\n',
             "CLI positional argument",
             "did you mean 'mode'"),
            ('cfg = "x.toml"\n', "--config PATH", None),
            ('ini = "x.ini"\n', "config file is TOML", None),
            ('ignore_config = true\n',
             "--no-config is a CLI flag", None),
            ('project = "x"\n',
             "there is no project setting", None),
            ('check_only = true\n',
             "validate-only setting is 'check'", None),
            ('check_mode = true\n',
             "validate-only setting is 'check'",
             "did you mean 'check'"),
            ('test = true\n', "there is no test setting",
             None),
            ('inplace = true\n', "never overwritten", None),
            ('create_dirs = true\n', "created as needed",
             None),
            ('[modify]\nmove = true\n',
             "the output path key is 'output'",
             "did you mean 'mode'"),
            ('show_warnings = true\n',
             "diagnostics always show", None),
            ('hide_warnings = true\n',
             "diagnostics cannot be turned off", None),
            ('diagnostic_format = "json"\n',
             "diagnostic format key is 'format'", None),
            ('output_json = true\n', 'format = "json"',
             None),
            ('diag_format = "json"\n',
             "diagnostic format key is 'format'",
             "did you mean 'format'"),
            ('sarif = true\n', "there is no sarif setting",
             None),
            ('summary = true\n', "summary follows", None),
            ('human_readable = true\n', 'format = "text"',
             None),
            ('show_references = true\n',
             "--list-references is a CLI flag", None),
            ('referencing_glyphs = true\n',
             "name the key meant", None),
            ('[modify]\nreferencing_glyphs = true\n',
             "name the key meant",
             "did you mean 'auto_remove"),
            ('ignore_checksums = true\n',
             "allow_checksum_mismatch", None),
            ('[modify]\nchecksum_mismatch = true\n',
             "allow_checksum_mismatch",
             "did you mean 'allow_checksum_mismatch'"),
            ('band_size = 20\n', "'modify.selector_band'",
             None),
            ('host = true\n', "'modify.stab_host_time'",
             None),
            ('coexist = true\n', '"relocate"', None),
            ('patch_font = true\n', 'profile = "modify"',
             None),
            ('new_font = true\n', 'profile = "standalone"',
             "did you mean 'outline_font'"),
            ('table = "glyf"\n',
             "there is no table setting", None),
            ('strip_hints = true\n',
             "there is no strip-hints setting", None),
            ('[modify.components]\nmorx = "keep"\n',
             "have component modes", None),
            ('[modify.components]\nfeat = "keep"\n',
             "have component modes", None),
            ('[modify.components]\nhvar = "keep"\n',
             "have component modes", None),
            ('[[modify.glyphs]]\nadvance = 600\n',
             "metrics are set in the source", None),
            ('[[modify.glyphs]]\nwidth = 600\n',
             "metrics are set in the source", None),
            ('[[modify.glyphs]]\nkerning = 1\n',
             "kerning/anchors are not part", None),
            ('[[modify.glyphs]]\ncomponents = []\n',
             "components/layers/masters", None),
            ('[[modify.glyphs]]\ncolor = "red"\n',
             "presentation/editor/metadata", None),
            ('[[modify.glyphs]]\nhint = true\n',
             "hints/instructions come from the source",
             None),
            ('[[modify.glyphs]]\ncontours = []\n',
             "outlines belong in the outline JSON", None),
            ('profile = "edit-existing"\n',
             "hinting an existing font is 'modify'", None),
            ('profile = "create-new-font"\n',
             "synthesizing a font is 'standalone'", None),
            ('profile = "build-font"\n',
             "there is no 'build-font' profile", None),
            ('profile = "in-place"\n',
             "never overwritten", None),
            ('profile = "overwrite-font"\n',
             "mode distinction", None),
            ('format = "json-document"\n',
             "did you mean 'json'?", None),
            ('format = "text-output"\n',
             "did you mean 'text'?", None),
            ('format = "both"\n', "give one format", None),
            ('format = "array"\n',
             "no array or line-delimited format", None),
            ('format = "default"\n',
             "default format is 'text'", None),
            ('[modify]\nmode = "append-and-keep"\n',
             "did you mean 'keep-append'?", None),
            ('[modify]\nmode = "merge-existing"\n',
             "did you mean 'keep-append'?", None),
            ('[modify]\nmode = "both"\n',
             "default mode is 'keep-append'", None),
            ('[modify]\nmode = "fresh"\n',
             "does not pick a mode", None),
            ('[modify.components]\nfpgm = '
             '"append-and-keep"\n',
             "did you mean 'keep-append'?", None),
            ('[modify.components]\ngasp = '
             '"append-new"\n',
             "gasp supports only keep/replace", None),
            ('[modify.components]\ngasp = '
             '"merge-existing"\n',
             "gasp supports only keep/replace", None),
            ('[modify.components]\ngasp = "fresh"\n',
             "gasp supports only 'keep' or 'replace'",
             None),
            ('[modify]\nstab_host_time = "moving"\n',
             "relocating is 'relocate'", None),
            ('[modify]\nstab_host_time = '
             '"fail-on-coexist"\n',
             "did you mean 'forbid'?", None),
            ('[modify]\nstab_host_time = "both"\n',
             "default is 'forbid'", None),
            ('[modify]\nstab_host_time = "drop"\n',
             "does not pick a stab host-time mode", None),
            ('[modify]\nselector_band = "20khz"\n',
             "funits, not khz", None),
            ('[modify]\nselector_band = "20kg"\n',
             "funits, not kg", None),
            ('[modify]\nselector_band = "1/2"\n',
             "not a fraction", None),
            ('[modify]\nselector_band = "20-30"\n',
             "not a range", None),
            ('[modify]\nselector_band = "zero"\n',
             "write 0 without quotes", None),
            ('[[modify.glyphs]]\ngid = "20khz"\n',
             "funits, not khz", None),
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
            (top({"glyphCount": 1}), "counts are derived",
             None),
            (top({"numGlyphs": 1}), "counts are derived",
             None),
            (top({"advanceWidths": {}}), "metrics()", None),
            (top({"ascender": 800}), "metrics()", None),
            (top({"capHeight": 700}), "metrics()", None),
            (top({"emSize": 2048}),
             "unitsPerEm is fixed at 2048", None),
            (top({"ppem": 16}),
             "unitsPerEm is fixed at 2048", None),
            (top({"scale": 2}),
             "coordinates are not rescaled", None),
            (top({"transform": []}),
             "coordinates are not rescaled", None),
            (top({"hinting": True}),
             "hints/instructions come from the source",
             None),
            (top({"font": "X"}), "exporter metadata", None),
            (top({"schema": "x"}), "exporter metadata",
             None),
            (top({"description": "x"}),
             "exporter metadata", None),
            (top({"designer": "x"}), "exporter metadata",
             None),
            (top({"createdAt": "x"}), "exporter metadata",
             None),
            (top({"sourceFont": "x.ttf"}),
             "exporter metadata", None),
            (top({"names": ["A"]}), "exporter metadata",
             None),
            (top({"glyphIds": [1]}), "exporter metadata",
             None),
            (top({"glyphMap": {}}), "exporter metadata",
             None),
            (top({"kerningPairs": []}),
             "kerning/anchors/layers/tables", None),
            (top({"ligatures": []}),
             "kerning/anchors/layers/tables", None),
            (item({"leftSideBearing": 10}), "metrics()",
             None),
            (item({"advanceHeight": 10}), "metrics()", None),
            (item({"ascender": 800}), "metrics()", None),
            (item({"codePoint": 65}),
             "unicode/anchors/kerning", None),
            (item({"char": "A"}),
             "unicode/anchors/kerning", None),
            (item({"boundingBox": []}),
             "bbox/bounds are derived", None),
            (item({"xMin": 0}), "bbox/bounds are derived",
             None),
            (item({"composite": True}),
             "defined by compose in the source", None),
            (item({"baseGlyph": "A"}),
             "defined by compose in the source", None),
            (item({"transform": []}),
             "transforms/winding", None),
            (item({"scale": 2}), "transforms/winding", None),
            (item({"rotate": 90}), "transforms/winding",
             None),
            (item({"winding": "cw"}), "transforms/winding",
             None),
            (item({"fillRule": "evenodd"}),
             "transforms/winding", None),
            (item({"closed": True}), "transforms/winding",
             None),
            (item({"startPoint": 0}), "transforms/winding",
             None),
            (item({"phantomPoints": []}),
             "transforms/winding", None),
            (glyph({"x": 0, "y": 0, "anchor": True}),
             "'anchor' does not say", None),
            (glyph({"x": 0, "y": 0, "control": True}),
             "'control' does not say", None),
            (glyph({"x": 0, "y": 0, "cusp": True}),
             "'cusp' does not say", None),
            (glyph({"x": 0, "y": 0, "bezier": True}),
             "'bezier' does not say", None),
            (glyph({"x": 0, "y": 0, "implicit": True}),
             "'implicit' does not say", None),
            (glyph({"x": 0, "y": 0, "phantom": True}),
             "'phantom' does not say", None),
            (glyph({"x": 0, "y": 0, "hinted": True}),
             "'hinted' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "bezier"}),
             "'bezier' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "arc"}),
             "'arc' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "lineto"}),
             "'lineto' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "moveto"}),
             "'moveto' does not say", None),
            (glyph({"x": 0, "y": 0, "type": "horizontal"}),
             "'horizontal' does not say", None),
            (glyph({"x": 0, "y": 0, "onCurve": "bezier"}),
             "'bezier' does not say", None),
            (glyph({"x": 0, "y": 0, "onCurve": "arc"}),
             "'arc' does not say", None),
            (glyph({"x": 0, "y": 0, "onCurve": "implicit"}),
             "'implicit' does not say", None),
            (glyph({"x": "10khz", "y": 0, "onCurve": True}),
             "funits, not khz", None),
            (glyph({"x": "10kg", "y": 0, "onCurve": True}),
             "funits, not kg", None),
            (glyph({"x": "10m", "y": 0, "onCurve": True}),
             "funits, not m", None),
            (glyph({"x": "1/2", "y": 0, "onCurve": True}),
             "not a fraction", None),
            (glyph({"x": "10-20", "y": 0, "onCurve": True}),
             "not a range", None),
            (glyph({"x": "zero", "y": 0, "onCurve": True}),
             "write 0 without quotes", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"paths": [vertex]}]}}},
             "drop the 'paths' wrapper", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"list": [vertex],
                            "closed": True}]}}},
             "drop the wrapper and its closed flag", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"contours": [vertex]}]}}},
             "drop the 'contours' wrapper", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"path": "M0 0 L10 10 Z"}]}}},
             "SVG path string is not a contour", None),
            ({"unitsPerEm": 2048, "glyphs": {"A":
             {"contours": [{"data": "M0 0 L10 10 Z"}]}}},
             "SVG path string is not a contour", None),
            (glyph([0, 0, "bezier"]),
             "'bezier' does not say", None),
            (glyph([0, 0, "vertex"]),
             "'vertex' does not say", None),
            (glyph([0, 0, "implicit"]),
             "'implicit' does not say", None),
        ]
        for obj, want, unwanted in outline_cases:
            code, msg = outline_error(obj)
            check(f"outline {want[:40]}",
                  code == "TH070" and want in msg
                  and (unwanted is None or unwanted not in msg),
                  msg[-160:])
        code, msg = outline_error(top({"bogus": 1}))
        check("outline bogus plain",
              code == "TH070"
              and "remove the extra field(s)" in msg,
              msg[-160:])

        # --- performance equivalence -----------------------
        rng = random.Random(150)

        def old_counts(references, target_gids):
            removable = [r["gid"] for r in references
                         if r.get("removable")]
            categories = {}
            for r in references:
                cats = r.get("categories") or []
                if type(cats) not in (list, tuple) \
                        or len(cats) > 1:
                    cats = sorted(set(cats))
                for cat in cats:
                    categories[cat] = \
                        categories.get(cat, 0) + 1
            paste = sorted(
                set(target_gids or []) | set(removable)) \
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

        def old_hint(references, target_gids):
            glyph_refs = [r for r in references
                          if r.get("kind") == "glyph"]
            removable = [r["gid"] for r in references
                         if r.get("removable")]
            unfixable = [r for r in references
                         if not r.get("removable")]
            head = (f"参照保持コード全{len(references)}件"
                    f"（参照グリフ{len(glyph_refs)}件）")
            if unfixable:
                kinds = "/".join(sorted(
                    {r["kind"] for r in unfixable}))
                head += (f"。うち{len(unfixable)}件（{kinds}）はグリフ除去では"
                         "解消できません（保持 prep/fpgm のモード変更か"
                         "keep-append が必要）")
            snippet_gids = sorted(
                set(target_gids or []) | set(removable))
            if removable and len(snippet_gids) <= 20:
                return (head + "。次の対象リスト（宣言グリフ＋参照グリフ）を"
                        "設定へ貼ると参照グリフの命令除去を明示できます:\n"
                        + truesharp._glyphs_snippet(snippet_gids)
                        + "\nまたは --auto-remove-referencing-glyphs で"
                          "自動除去を明示オプトインできます"
                          "（glyph_instr=replace 時のみ）。")
            return (head + "。--list-references で全件と "
                    "[[modify.glyphs]] へ貼れる対象リスト"
                    "（宣言グリフ＋参照グリフ）を出力できます。"
                    "自動除去を明示するなら "
                    "--auto-remove-referencing-glyphs"
                    "（glyph_instr=replace 時のみ、保持 prep/fpgm の参照は"
                    "解消しません）。")

        mismatches = 0
        total = 0
        for _ in range(500):
            refs = []
            for _i in range(rng.randrange(0, 30)):
                r = {"kind": rng.choice(
                        ["glyph", "prep", "fpgm"]),
                     "removable": rng.choice(
                        [True, False, 0, 1, None]),
                     "gid": rng.randrange(0, 100),
                     "label": f"g{_i}",
                     "reasons": [f"r{_i}"]
                     if rng.random() < 0.5 else []}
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
            if repr(truesharp._reference_counts(refs, tgt)) \
                    != repr(old_counts(refs, tgt)):
                mismatches += 1
            if truesharp._references_hint(refs, tgt) \
                    != old_hint(refs, tgt):
                mismatches += 1
            buf = io.StringIO()
            with redirect_stdout(buf):
                truesharp._print_reference_listing(refs, tgt)
            listing = buf.getvalue()
            counts = old_counts(refs, tgt)
            if f"pasteable target-list entries: " \
                    f"{counts['pasteable_glyph_count']}" \
                    not in listing:
                mismatches += 1
        check(f"reference counts/hint/listing equivalence "
              f"{total} cases", mismatches == 0,
              f"mismatches={mismatches}")

        # Glyph-name suggestions: mutual unique best only.
        check("suggestions case-only",
              truesharp._glyph_name_suggestions(
                  ["Space", "B"], ["space", "C"])
              == [{"ignored_glyph": "Space",
                   "missing_glyph": "space",
                   "match": "case-or-separator-only"}])
        check("suggestions tie stays unsuggested",
              truesharp._glyph_name_suggestions(
                  ["spac", "pace"], ["space"]) == [])
        check("suggestions digit-only stays unsuggested",
              truesharp._glyph_name_suggestions(
                  ["uni0041"], ["uni0042"]) == [])
        mismatches = 0
        for _ in range(200):
            pool = ["space", "Space", "spcae", "pace",
                    "A", "A-alt", "Aalt", "uni0041",
                    "uni0042", "glyph1", "glyph2", "B",
                    "bee", "beee"]
            ignored = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 8))]
            missing = [rng.choice(pool)
                       for _ in range(rng.randrange(0, 8))]
            got = truesharp._glyph_name_suggestions(
                ignored, missing)
            # Every suggestion is a mutual pair from the
            # two lists, with no name reused.
            if len({s["ignored_glyph"] for s in got}) \
                    != len(got) \
                    or len({s["missing_glyph"]
                            for s in got}) != len(got) \
                    or any(s["ignored_glyph"] not in ignored
                           or s["missing_glyph"]
                           not in missing for s in got):
                mismatches += 1
        check("suggestions invariants 200 cases",
              mismatches == 0, f"mismatches={mismatches}")

        # _fast_contour vs the generic column-index form.
        def old_fast(contour):
            obj = outline_input._Obj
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
            if not contour \
                    or type(contour[0]) is not obj \
                    or len(contour[0]) != 3:
                return None
            order = tuple(k for k, _v in contour[0])
            if sorted(order) != ["onCurve", "x", "y"] \
                    or order == ("x", "y", "onCurve"):
                return None
            ix, iy, io_ = (order.index("x"),
                           order.index("y"),
                           order.index("onCurve"))
            ka, kb, kc = order
            try:
                fast = [(v[ix], v[iy],
                         1 if v[io_] else 0)
                        for p in contour
                        if type(p) is obj
                        for (k1, va), (k2, vb), (k3, vc)
                        in (p,)
                        if k1 == ka and k2 == kb
                        and k3 == kc
                        for v in ((va, vb, vc),)
                        if type(v[ix]) is int
                        and type(v[iy]) is int
                        and type(v[io_]) is bool
                        and -32768 <= v[ix] <= 32767
                        and -32768 <= v[iy] <= 32767]
            except (TypeError, ValueError):
                return None
            return fast if len(fast) == len(contour) \
                else None

        orders = [("x", "y", "onCurve"),
                  ("y", "x", "onCurve"),
                  ("x", "onCurve", "y"),
                  ("y", "onCurve", "x"),
                  ("onCurve", "x", "y"),
                  ("onCurve", "y", "x")]
        mismatches = 0
        total = 0
        for _ in range(600):
            order = rng.choice(orders)
            contour = []
            for _i in range(rng.randrange(0, 12)):
                vals = {"x": rng.choice(
                            [0, 10, -32768, 32767, 32768,
                             "10", 1.5, True]),
                        "y": rng.choice([0, 20, -5, 40000]),
                        "onCurve": rng.choice(
                            [True, False, 1, "true"])}
                keys = order if rng.random() < 0.85 \
                    else rng.choice(orders)
                if rng.random() < 0.05:
                    contour.append([0, 0, True])
                elif rng.random() < 0.05:
                    contour.append(outline_input._Obj(
                        [("x", 0), ("y", 0)]))
                else:
                    contour.append(outline_input._Obj(
                        [(k, vals[k]) for k in keys]))
            total += 1
            if outline_input._fast_contour(contour) \
                    != old_fast(contour):
                mismatches += 1
        check(f"fast contour equivalence {total} cases",
              mismatches == 0, f"mismatches={mismatches}")

        # _unknown / _field_detail vs the original logic.
        mismatches = 0
        for _ in range(300):
            allowed = {"input", "mode", "selector_band",
                       "glyphs", "components"}
            key = rng.choice(
                ["input", "INPUT", "selectorBand",
                 "selector-band", "bogus", "mode2",
                 "glyph", "component", "stab_host_time"])
            try:
                cli_config._unknown(
                    Path("x.toml"), "modify.",
                    {key, "input"}, allowed)
                got = ""
            except cli_config.ConfigError as e:
                got = str(e)
            # Original: alias by normalized equality.
            exact = [n for n in allowed
                     if cli_config._normalized_key(n)
                     == cli_config._normalized_key(key)]
            if exact and len(exact) == 1 and key != exact[0]:
                if f"did you mean '{exact[0]}'" not in got:
                    mismatches += 1
            got_set = {"x", "y", "onCurve", key, "X",
                       "on_curve"}
            detail = outline_input._field_detail(
                got_set, {"x", "y", "onCurve"})
            if "unexpected: 'X'" not in detail:
                mismatches += 1
        check("unknown/field-detail equivalence 300 cases",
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
    print(f"test_compiler150_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
