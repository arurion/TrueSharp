#!/usr/bin/env python3
"""compiler151 system D: diagnostics / CLI usability + performance
(beta2 maintenance).

Pinned here (no diagnostic code, semantics, exit-code, or
generated-byte change; normal-input bytes are pinned to the
pre-change SHA-256):

- CLI argument slips beyond compiler150 name the fix:
  metadata/style spellings (--random-seed/--date/--time/
  --version-string (was --version)/--font-family/--ps-name/
  --style-name/--underline/--strikeout/--superscript/
  --subscript/--smallcaps/--foundry/--designer-name/
  --manufacturer-name/--preview-text/--pangram), table/
  component spellings (--kern-table/--glyph-instr/
  --fpgm-mode/--prep-mode/--cvt-mode (were --mode)/
  --dump-tables/--list-tables/--show-tables/--table-info),
  glyph-set spellings (--subset-font (was --input-font)/
  --prune-glyphs/--retain-glyphs/--only-glyphs/
  --show-glyphs/--print-glyphs/--add-glyph(s)/
  --insert-glyph/--delete-glyph/--replace-glyph/
  --edit-glyph/--test-string/--character-map/--ranges/
  --code-points/--glyph-range/--subset-text/--corpus),
  format/compression spellings (--web/--woff2-output (was
  --output)/--brotli/--zopfli/--strip-names/--drop-names/
  --keep-names/--namespace/--embed/--installable/
  --editable/--sign), hinting/rendering spellings
  (--hinting-engine/--auto-hint/--ttfautohint/--freetype/
  --interpreter(-version)/--bytecode-version/--antialias/
  --anti-alias/--rasterize/--grid/--snap/--round/
  --rounding/--tolerance/--threshold/--iterations/
  --passes/--level/--optimization), execution/config
  spellings (--print/--proof (was --profile)/--specimen/
  --preview-image/--font-info/--metadata-only/
  --glyph-info/--checksum-only/--verify-checksum/
  --font-validator/--ots/--sanitize/--roundtrip/
  --decompile/--disassemble/--assemble/--source-map/
  --sourcemap/--debug-info/--symbols/--strip-debug/
  --profile-name (was --profile)/--preset/--template/
  --scaffold/--init/--new/--glyph-file/--contours/
  --points/--coordinates/--em/--workers/--cache-dir/
  --incremental/--rebuild/--clean/--dependencies/
  --response-file/--options-file/--env/--home/
  --completion/--print-config/--show-config/
  --dump-config (were --config/--no-config)/--defaults/
  --list-options/--capabilities/--selftest/--health (was
  --help)/--status/--changelog/--update/--publish/
  --package/--input-text (was --input-font)), and the
  one-letter forms -a/-b/-e/-g/-k/-r/-s/-u/-w/-x/-y/-z.
  Enum slips: --profile current/original -> modify,
  guess/infer/smart -> auto, outline names the outline
  inputs, none/both/either/any name the distinction;
  --format silent names --quiet; --stab-host-time
  preserve names both modes, relocate-host-time ->
  relocate.  --selector-band container/viewport units
  (20cqi/20dvh/20svmin), spelled-out units (20pixels/
  20seconds/20bytes), data sizes (20kb), count nouns
  (20glyphs), 20ppem/20dpcm name the unit (the number is
  not suggested back), and an incomplete radix literal
  (0x/0b2/0o8) names decimal (0x was misread as a
  multiplier).  Unrelated slips keep the stock message
  (--bogus, --format yaml, --mode preserve,
  --stab-host-time keep, --selector-band twenty).
- Config TOML slips at the same level: the absent
  settings above at both levels (shared
  _absent_setting_hint; proof was mis-suggested as
  'profile' at top level, completion/init/add_glyph/
  glyph_file/points/only_glyphs/retain_glyphs/
  prune_glyphs in [modify]), and the enum slips above.
- Outline JSON slips: top-level metadata/style
  (fontFamily/styleName/underline/strikeout/
  superscript/subscript/embed/specimen/foundry/
  designerName/manufacturerName/previewText/pangram/
  corpus/preset/template), table/glyph-set (kernTable/
  listTables/showTables/layers/masters/onlyGlyphs/
  retainGlyphs/pruneGlyphs/stripNames/brotli/zopfli),
  units (grid/snap/rounding/tolerance/threshold/level),
  and hinting (hintingEngine/interpreter/antialias/
  rasterize/proof) fields; the same categories at item
  level; vertex presentation/editor/metadata/transform
  fields beside x/y/onCurve (color/opacity/fill/stroke/
  visible/locked/selected/name/id/index/order/weight/
  group/tag/category/script/language/note/comment/
  fontFamily/styleName/underline/embed/transform/
  matrix/grid/snap/rounding/tolerance/level/
  hintingEngine/interpreter/antialias/rasterize/proof/
  preset/template/layers/masters); and kind words
  glyph/outline/shape/geometry/drawing/stroke/fill/
  color/colour/layer/master/component/composite/
  reference/handle/guide/metric/advance/bearing/
  kerning/ligature/feature/script/language/unicode/
  codepoint/name/id/index/order/weight/width/height/
  bbox/bounds/origin/hint/instruction/bytecode/grid/
  snap/transform/matrix/scale/rotate/flip/mirror/
  reverse/winding/open (type field and array vertex).
  Codes stay TH070.
- Performance, result unchanged: the CLI flag-hint,
  enum-hint, and config absent-setting tables are built
  once and cached (they were rebuilt as dict literals on
  every error; a single-shot CLI error still builds its
  table once, repeated in-process errors do not), and
  outline _fast_contour skips the canonical scan when
  the first vertex's first field is not x (that scan
  filtered out every vertex before the permuted-order
  scan re-walked the contour).  A shift-based int16
  range check measured slower and was not adopted.
  Equivalence with the original algorithms is pinned
  below; measured values are in the compiler151
  system-D report, this suite pins behavior, not
  timings.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion/performance-guarantee declaration.
"""
from __future__ import annotations
import copy
import hashlib
import io
import json
import random
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr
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

        # --- CLI hints (subprocess, representative) --------
        cli_cases = [
            (["--proof"], "no proof option", "did you mean --profile"),
            (["--version-string", "1.0"], "no version-string option",
             "did you mean --version?"),
            (["--subset-font"], "no subset-font option",
             "did you mean --input-font"),
            (["--woff2-output", "x"], "no woff2-output option",
             "did you mean --output?"),
            (["--profile-name", "x"], "no profile-name option",
             "did you mean --profile?"),
            (["--print-config"], "no print-config option",
             "did you mean --no-config"),
            (["--health"], "no health option", "did you mean --help"),
            (["--input-text", "ABC"], "no input-text option",
             "did you mean --input-font"),
            (["--fpgm-mode", "keep"], "[modify.components] fpgm",
             "did you mean --mode?"),
            (["--font-family", "X"], "no font-family option", None),
            (["--underline"], "no underline option", None),
            (["--kern-table"], "no kern-table option", None),
            (["--only-glyphs", "A"], "[[modify.glyphs]]", None),
            (["--brotli"], "always TrueType bytes", None),
            (["--auto-hint"], "instructions come from the source",
             None),
            (["--antialias"], "no antialias option", None),
            (["--specimen"], "no specimen option", None),
            (["--list-tables"], "no list-tables option", None),
            (["--checksum-only"], "--allow-checksum-mismatch", None),
            (["--decompile"], "no decompile option", None),
            (["--preset", "x"], "no preset option", None),
            (["--new"], "--profile standalone", None),
            (["--add-glyph", "A"], "[[modify.glyphs]]", None),
            (["--contours"], "--outline-json", None),
            (["--em", "2048"], "fixed at 2048", None),
            (["--grid"], "no grid option", None),
            (["--rounding"], "not rounded silently", None),
            (["--workers", "4"], "single-process", None),
            (["--completion"], "no completion option", None),
            (["--defaults"], "--help lists the defaults", None),
            (["--corpus", "x"], "[[modify.glyphs]]", None),
            (["-a"], "no -a", None),
            (["-s"], "--quiet", None),
            (["-y"], "never prompt", None),
            (["-z"], "always TrueType bytes", None),
            (["--profile", "current"], "did you mean 'modify'?", None),
            (["--profile", "original"], "did you mean 'modify'?", None),
            (["--profile", "guess"], "did you mean 'auto'?", None),
            (["--profile", "smart"], "did you mean 'auto'?", None),
            (["--profile", "outline"], "outline is an input", None),
            (["--profile", "both"], "give one profile", None),
            (["--profile", "any"], "give one profile", None),
            (["--format", "silent"], "--quiet suppresses", None),
            (["--stab-host-time", "preserve"],
             "preserve does not pick", None),
            (["--stab-host-time", "relocate-host-time"],
             "did you mean 'relocate'?", None),
            (["--selector-band", "20cqi"], "not cqi", None),
            (["--selector-band", "20dvh"], "not dvh", None),
            (["--selector-band", "20pixels"], "not pixels", None),
            (["--selector-band", "20seconds"], "not seconds", None),
            (["--selector-band", "20kb"], "not kb", None),
            (["--selector-band", "20glyphs"], "not glyphs", None),
            (["--selector-band", "20ppem"], "not ppem", None),
            (["--selector-band", "0x"], "write the band in decimal",
             "not x"),
            (["--selector-band", "0b2"], "write the band in decimal",
             None),
            (["--selector-band", "0o8"], "write the band in decimal",
             None),
        ]
        for args, want, unwanted in cli_cases:
            rc, _out, err = run(args + [hello])
            ok = rc == 2 and want in err and \
                (unwanted is None or unwanted not in err)
            check(f"cli {' '.join(args)}", ok, err.strip()[-160:])

        # Every new flag hint is in the cached table and the
        # table is the same object on a second call.
        hints = truesharp._unknown_flag_hints()
        check("flag hints cached identity",
              hints is truesharp._unknown_flag_hints())
        for flag in ("--random-seed", "--date", "--time",
                     "--ps-name", "--style-name", "--strikeout",
                     "--superscript", "--subscript",
                     "--smallcaps", "--glyph-instr",
                     "--prep-mode", "--cvt-mode",
                     "--prune-glyphs", "--retain-glyphs",
                     "--namespace", "--embed", "--installable",
                     "--editable", "--print", "--web",
                     "--zopfli", "--optimization",
                     "--strip-names", "--drop-names",
                     "--keep-names", "--hinting-engine",
                     "--ttfautohint", "--freetype",
                     "--interpreter", "--interpreter-version",
                     "--bytecode-version", "--anti-alias",
                     "--rasterize", "--preview-image",
                     "--dump-tables", "--font-info",
                     "--metadata-only", "--show-glyphs",
                     "--show-tables", "--print-glyphs",
                     "--glyph-info", "--table-info",
                     "--verify-checksum", "--font-validator",
                     "--ots", "--sanitize", "--roundtrip",
                     "--disassemble", "--assemble",
                     "--source-map", "--sourcemap",
                     "--debug-info", "--symbols",
                     "--strip-debug", "--template",
                     "--scaffold", "--init", "--add-glyphs",
                     "--insert-glyph", "--delete-glyph",
                     "--replace-glyph", "--edit-glyph",
                     "--glyph-file", "--points",
                     "--coordinates", "--snap", "--round",
                     "--tolerance", "--threshold",
                     "--iterations", "--passes", "--level",
                     "--cache-dir", "--incremental",
                     "--rebuild", "--clean", "--dependencies",
                     "--response-file", "--options-file",
                     "--env", "--home", "--show-config",
                     "--dump-config", "--list-options",
                     "--capabilities", "--selftest",
                     "--status", "--changelog", "--update",
                     "--publish", "--package", "--sign",
                     "--foundry", "--designer-name",
                     "--manufacturer-name", "--preview-text",
                     "--test-string", "--pangram",
                     "--character-map", "--ranges",
                     "--code-points", "--glyph-range",
                     "--subset-text"):
            if flag not in hints:
                check(f"flag hint present {flag}", False)
        check("flag hints all present", True)
        enum_hints = truesharp._enum_value_hints()
        check("enum hints cached identity",
              enum_hints is truesharp._enum_value_hints()
              and enum_hints[("--profile", "current")] == "modify"
              and enum_hints[("--stab-host-time",
                              "relocate-host-time")] == "relocate")

        # Stock messages stay stock.
        for args, want in (
                (["--bogus"], "unrecognized arguments: --bogus"),
                (["--format", "yaml"],
                 "invalid choice: 'yaml' (choose from "),
                (["--mode", "preserve"],
                 "invalid choice: 'preserve' (choose from "),
                (["--stab-host-time", "keep"],
                 "invalid choice: 'keep' (choose from "),
                (["--selector-band", "twenty"],
                 "'none', got 'twenty'")):
            rc, _out, err = run(args + [hello])
            tail = err.strip().splitlines()[-1]
            check(f"stock {' '.join(args)}",
                  rc == 2 and want in tail
                  and "(" not in tail.split(want, 1)[1]
                  if "choose from" not in want else
                  rc == 2 and tail.endswith(")"),
                  tail)

        # --- config hints ----------------------------------
        def cfg_error(text):
            p = tmp / "probe.toml"
            p.write_text(text, encoding="utf-8")
            try:
                cli_config.load(p)
            except cli_config.ConfigError as e:
                return str(e)
            return ""

        for key in ("proof", "font_family", "underline",
                    "kern_table", "only_glyphs", "brotli",
                    "auto_hint", "antialias", "specimen",
                    "list_tables", "checksum_only",
                    "decompile", "preset", "add_glyph",
                    "contours", "points", "grid", "rounding",
                    "workers", "completion", "defaults",
                    "corpus", "transform", "layers",
                    "masters", "memory", "random_seed",
                    "version_string", "ps_name",
                    "style_name", "strikeout",
                    "superscript", "subscript",
                    "smallcaps", "fpgm_mode", "prep_mode",
                    "cvt_mode", "glyph_instr_mode",
                    "subset_font", "prune_glyphs",
                    "retain_glyphs", "namespace", "embed",
                    "installable", "editable", "print",
                    "web", "zopfli", "optimization",
                    "strip_names", "hinting_engine",
                    "ttfautohint", "freetype",
                    "interpreter", "rasterize",
                    "preview_image", "dump_tables",
                    "font_info", "show_glyphs",
                    "show_tables", "glyph_info",
                    "table_info", "verify_checksum",
                    "font_validator", "ots", "sanitize",
                    "roundtrip", "disassemble",
                    "assemble", "debug_info", "symbols",
                    "strip_debug", "profile_name",
                    "template", "scaffold", "init", "new",
                    "add_glyphs", "insert_glyph",
                    "delete_glyph", "replace_glyph",
                    "edit_glyph", "glyph_file",
                    "coordinates", "em", "snap", "round",
                    "tolerance", "threshold",
                    "iterations", "passes", "level",
                    "cache_dir", "incremental", "rebuild",
                    "clean", "dependencies",
                    "response_file", "options_file", "env",
                    "home", "print_config", "show_config",
                    "dump_config", "list_options",
                    "capabilities", "selftest", "health",
                    "status", "changelog", "update",
                    "publish", "package", "sign",
                    "foundry", "designer_name",
                    "manufacturer_name", "preview_text",
                    "test_string", "pangram",
                    "character_map", "ranges",
                    "code_points", "glyph_range",
                    "subset_text", "input_text", "matrix",
                    "date", "time"):
            for where, text in (
                    ("top", f"{key} = true\n"),
                    ("modify", f"[modify]\n{key} = true\n")):
                msg = cfg_error(text)
                if "did you mean" in msg or \
                        "allowed:" in msg:
                    check(f"config {where} {key}", False, msg)
        check("config absent hints both levels", True)
        check("config proof not profile",
              "no proof setting" in cfg_error("proof = true\n"))
        check("config completion not components",
              "no completion setting" in cfg_error(
                  "[modify]\ncompletion = true\n"))
        for text, want in (
                ('profile = "current"\n', "'modify'"),
                ('profile = "original"\n', "'modify'"),
                ('profile = "outline"\n', "outline is an input"),
                ('profile = "guess"\n', "did you mean 'auto'?"),
                ('profile = "smart"\n', "did you mean 'auto'?"),
                ('profile = "both"\n', "give one profile"),
                ('profile = "any"\n', "give one profile"),
                ('format = "silent"\n', "silent is not a format"),
                ('[modify]\nstab_host_time = "preserve"\n',
                 "does not pick a stab")):
            check(f"config enum {text.strip()!r}",
                  want in cfg_error(text), cfg_error(text))
        check("absent hints cached identity",
              cli_config._absent_setting_hints()
              is cli_config._absent_setting_hints())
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

        for field in ("fontFamily", "styleName", "underline",
                      "strikeout", "superscript", "subscript",
                      "embed", "specimen", "foundry",
                      "designerName", "manufacturerName",
                      "previewText", "pangram", "corpus",
                      "preset", "template", "kernTable",
                      "listTables", "showTables", "layers",
                      "masters", "onlyGlyphs", "retainGlyphs",
                      "pruneGlyphs", "stripNames", "brotli",
                      "zopfli", "grid", "snap", "rounding",
                      "tolerance", "threshold", "level",
                      "hintingEngine", "interpreter",
                      "antialias", "rasterize", "proof"):
            doc = copy.deepcopy(base)
            doc[field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "remove the extra field(s) -- only" in msg:
                check(f"outline top {field}", False, msg)
        check("outline top hints", True)
        for field in ("fontFamily", "styleName", "underline",
                      "embed", "specimen", "foundry",
                      "previewText", "pangram", "selected",
                      "weight", "preset", "template",
                      "corpus", "hintingEngine",
                      "interpreter", "antialias",
                      "rasterize", "proof", "grid", "snap",
                      "rounding", "tolerance", "threshold",
                      "level"):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"][field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    "remove the extra field(s) -- an item" in msg:
                check(f"outline item {field}", False, msg)
        check("outline item hints", True)
        for field in ("color", "opacity", "fill", "stroke",
                      "visible", "locked", "selected",
                      "name", "id", "index", "order",
                      "weight", "group", "tag", "category",
                      "script", "language", "note",
                      "comment", "fontFamily", "styleName",
                      "underline", "embed", "transform",
                      "matrix", "grid", "snap", "rounding",
                      "tolerance", "level", "hintingEngine",
                      "interpreter", "antialias",
                      "rasterize", "proof", "preset",
                      "template", "layers", "masters"):
            doc = copy.deepcopy(base)
            doc["glyphs"]["H"]["contours"][0][0][field] = True
            code, msg = outline_error(doc)
            if code != "TH070" or \
                    f"{field!r} is not part of" not in msg:
                check(f"outline vertex {field}", False, msg)
        check("outline vertex hints", True)
        for word in ("glyph", "outline", "shape", "geometry",
                     "drawing", "stroke", "fill", "color",
                     "colour", "layer", "master",
                     "component", "composite", "reference",
                     "handle", "guide", "metric", "advance",
                     "bearing", "kerning", "ligature",
                     "feature", "script", "language",
                     "unicode", "codepoint", "name", "id",
                     "index", "order", "weight", "width",
                     "height", "bbox", "bounds", "origin",
                     "hint", "instruction", "bytecode",
                     "grid", "snap", "transform", "matrix",
                     "scale", "rotate", "flip", "mirror",
                     "reverse", "winding", "open"):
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
                check(f"outline array kind {word}", False, msg)
        check("outline kind-word hints", True)
        code, msg = outline_error({**base, "bogus": 1})
        check("outline bogus plain",
              code == "TH070" and "unexpected: 'bogus'" in msg)

        # --- _fast_contour equivalence ---------------------
        # Reference: the pre-compiler151 algorithm (canonical
        # scan first, then the permuted-order scan).
        def reference(contour):
            obj = outline_input._Obj
            try:
                fast = [(x, y, 1 if on else 0) for p in contour
                        if type(p) is obj
                        for (kx, x), (ky, y), (ko, on) in (p,)
                        if kx == "x" and ky == "y"
                        and ko == "onCurve"
                        and type(x) is int and type(y) is int
                        and type(on) is bool
                        and -32768 <= x <= 32767
                        and -32768 <= y <= 32767]
            except (TypeError, ValueError):
                fast = None
            if fast is not None and len(fast) == len(contour):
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

        rng = random.Random(151)
        orders = [("x", "y", "onCurve"), ("y", "x", "onCurve"),
                  ("x", "onCurve", "y"), ("y", "onCurve", "x"),
                  ("onCurve", "x", "y"), ("onCurve", "y", "x"),
                  ("x", "y", "z"), ("x", "x", "onCurve")]
        mismatches = 0
        for _ in range(600):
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
                if rng.random() < 0.1:
                    contour.append(rng.choice(
                        [None, [0, 0, True], "vertex", 3]))
                else:
                    contour.append(outline_input._Obj(
                        [(k, vals[k]) for k in order]))
            if outline_input._fast_contour(contour) \
                    != reference(contour):
                mismatches += 1
        check("fast-contour equivalence 600 cases",
              mismatches == 0, f"mismatches={mismatches}")
        # Malformed first entries keep the old path.
        for contour in ([], [None],
                        [outline_input._Obj([("x", 0)])],
                        [outline_input._Obj(
                            [("y", 0), ("x", 0),
                             ("onCurve", True)]),
                         None]):
            check(f"fast-contour malformed {contour!r:.40}",
                  outline_input._fast_contour(contour)
                  == reference(contour))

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
    print(f"test_compiler151_cli_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
