#!/usr/bin/env python3
"""TrueSharp 7.1.0-beta2 reference compiler CLI (practical
beta, maintenance mode; unfrozen draft, not GA).

Convenience front end over the existing single entry point
kit/patched/fullpath.compile_entry:
  standalone: source -> synthesized .ttf (font_bytes); real glyph
              outlines come from --outline-json (spec 1.1.2) or
              --outline-font (borrowed, UPEM 2048), without which
              the reference-model placeholder contour is used
  modify:     source + existing TrueType font -> modified .ttf

This is not a GA / freeze / completion declaration.  Known limits
(UNINTEGRATED is now 0 items as of compiler127 -- type checking
closed on the safe side with documented limitations in spec 3.9,
the stab total-instruction cap documented as out of guarantee,
Modify table synthesis integrated into the single entry point --
while K04 performance, K05 unannotated direct-API unit mismatch,
K06 stab instruction cap and K08 unproven items remain as
documented limitations) are recorded in LIMITATIONS.md /
STATUS.md and are not hidden by this CLI.

Diagnostics print code + name + Japanese message body (extracted
from spec section 7.1) + a fix hint, in both text and JSON output
(see diag_catalog.py).  Options may come from a truesharp.toml
config file (--config PATH, discovered upward from cwd / source
dir, --no-config disables; CLI arguments win; see cli_config.py).

Exit codes:
  0  success (warnings may have been printed)
  1  compile diagnostic (fatal THxxx) / Modify profile error
  2  usage or I/O error (missing file, bad option combination,
     bad config file, ...)
  3  unexpected internal error (traceback suppressed unless --verbose)
"""
from __future__ import annotations

import argparse
import errno
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PATCHED = ROOT / "kit" / "patched"
MODIFY = ROOT / "modify"
VERSION = "TrueSharp 7.1.0-beta2 (practical beta, reference compiler; maintenance mode; not GA)"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import cli_config  # noqa: E402
import diag_catalog  # noqa: E402


def _catalog() -> diag_catalog.Catalog:
    return diag_catalog.Catalog(
        ROOT / "spec" / "truesharp-spec-7.1.0-rc1-draft.md")


def _glyphs_snippet(gids) -> str:
    lines = []
    for gid in sorted(set(gids)):
        lines.append("[[modify.glyphs]]")
        lines.append(f"gid = {gid}")
    return "\n".join(lines)


def _references_hint(references, target_gids) -> str:
    """Concrete next step for an orphan-reference TH073 (compiler7)."""
    glyph_refs = [r for r in references if r.get("kind") == "glyph"]
    removable = [r["gid"] for r in references if r.get("removable")]
    unfixable = [r for r in references if not r.get("removable")]
    head = (f"参照保持コード全{len(references)}件"
            f"（参照グリフ{len(glyph_refs)}件）")
    if unfixable:
        kinds = "/".join(sorted({r["kind"] for r in unfixable}))
        head += (f"。うち{len(unfixable)}件（{kinds}）はグリフ除去では"
                 "解消できません（保持 prep/fpgm のモード変更か"
                 "keep-append が必要）")
    snippet_gids = sorted(set(target_gids or []) | set(removable))
    if removable and len(snippet_gids) <= 20:
        return (head + "。次の対象リスト（宣言グリフ＋参照グリフ）を"
                "設定へ貼ると参照グリフの命令除去を明示できます:\n"
                + _glyphs_snippet(snippet_gids)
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


def _print_reference_listing(references, target_gids) -> None:
    """--list-references text output: every cause + pasteable list."""
    print(f"orphan references: {len(references)} retained chunk(s) "
          "would reference replaced fpgm/cvt/Storage or collide "
          "with new FDEFs")
    for r in references:
        cats = ",".join(r.get("categories") or [])
        removable = "removable" if r.get("removable") else "not-removable"
        print(f"- {r['label']} [{cats}] ({removable})")
        for reason in r.get("reasons") or []:
            print(f"    {reason}")
    removable = [r["gid"] for r in references if r.get("removable")]
    if removable:
        print("# paste into truesharp.toml (declared targets + "
              "referencing glyphs; listed glyphs without a source "
              "declaration become explicit instruction removal "
              "under replace):")
        print(_glyphs_snippet(list(target_gids or []) + removable))
    if any(not r.get("removable") for r in references):
        print("# note: not-removable chunks (retained prep/fpgm or "
              "keep/keep-append glyphs) are not fixed by the list "
              "above; change their component mode or use "
              "keep-append.")


def _explain(catalog, code: str, line_text: str = "",
             detail: str = "", references=None,
             target_gids=None, column=None, source: str = "",
             line=None) -> list[str]:
    """Message-body + hint lines (omitted when the code is unknown)."""
    info = catalog.describe(code)
    lines = []
    if info["message"]:
        lines.append(f"  説明: {info['message']}")
    if info["hint"]:
        lines.append(f"  修正提案: {info['hint']}")
    if references:
        lines.append("  具体策: "
                     + _references_hint(references, target_gids))
        return lines
    ctx = diag_catalog.contextual_hint(code, line_text, detail,
                                       column=column, source=source,
                                       line=line)
    if ctx:
        lines.append(f"  具体策: {ctx}")
    return lines


def _diag_entry(catalog, code: str, severity: str, phase=None,
                line=None, column=None, detail=None,
                line_text: str = "", references=None,
                target_gids=None, source: str = "") -> dict:
    info = catalog.describe(code)
    entry = {"code": code, "name": info["name"], "severity": severity}
    if phase is not None:
        entry["phase"] = phase
    if line is not None:
        entry["line"] = line
        entry["column"] = column
    entry["message"] = info["message"] or None
    entry["hint"] = info["hint"] or None
    if detail:
        entry["detail"] = detail
    if references:
        entry["references"] = references
        entry["reference_count"] = len(references)
        entry["target_gids"] = list(target_gids or [])
        removable = [r["gid"] for r in references if r.get("removable")]
        entry["glyphs_snippet"] = _glyphs_snippet(
            list(target_gids or []) + removable)
        entry["context_hint"] = _references_hint(
            references, target_gids)
        return entry
    ctx = diag_catalog.contextual_hint(code, line_text, detail or "",
                                       column=column, source=source,
                                       line=line)
    if ctx:
        entry["context_hint"] = ctx
    return entry


def _line_col(src: str, byte_pos: int) -> tuple[int, int, str]:
    """1-based line/col (col in characters) + source line for a byte offset."""
    raw = src.encode("utf-8", errors="replace")
    byte_pos = max(0, min(byte_pos, len(raw)))
    prefix = raw[:byte_pos].decode("utf-8", errors="replace")
    line = prefix.count("\n") + 1
    col = len(prefix) - (prefix.rfind("\n") + 1) + 1
    lines = src.splitlines()
    text = lines[line - 1] if 0 < line <= len(lines) else ""
    return line, col, text


def _caret_line(text: str, col: int) -> str:
    """Caret under column ``col`` of the indented source line.

    Column counts characters, but the terminal counts cells:
    a tab-indented line or a Japanese comment before the error
    used to shift the caret left of the token it points at
    (compiler131 real-use).  ASCII lines render byte-for-byte
    as before; the JSON line/column fields are unchanged.
    """
    import unicodedata
    width = 2  # the two-space indent of the source line
    for ch in text[:max(col - 1, 0)]:
        if ch == "\t":
            width += 8 - (width % 8)
        elif unicodedata.combining(ch):
            pass
        elif unicodedata.east_asian_width(ch) in ("W", "F"):
            width += 2
        else:
            width += 1
    return " " * width + "^"


def _format_diag(src_name: str, src: str, d, catalog) -> str:
    sev = "warning" if getattr(d, "is_warning", False) else "error"
    label = f"{d.code} {catalog.describe(d.code)['name']}".strip()
    line, col, text = _line_col(src, getattr(d, "pos", 0) or 0)
    out = [f"{src_name}:{line}:{col}: {sev}: {label} [{d.phase}]"]
    if text.strip():
        out.append(f"  {text.rstrip()}")
        out.append(_caret_line(text, col))
    out.extend(_explain(catalog, d.code, text, column=col,
                        source=src, line=line))
    return "\n".join(out)


_SOURCE_DIAG_RE = re.compile(r"^ソース診断 (TH\d{3}) \(pos=(\d+)\)$")


def _source_diag_pos(exc, code: str, msg: str) -> int | None:
    """Source byte offset carried by a Modify-route diagnostic.

    The Modify route collapses a source diagnostic (syntax, name,
    type, geometry, ...) into a ModifyError whose message is
    ``ソース診断 THxxx (pos=N)`` (modify/source.py); an explicit
    ``pos`` attribute, when present, wins.  Recovering N lets the
    CLI show the same file:line:column + caret + contextual hint
    as the standalone route instead of a bare byte offset the
    user has to count by hand (compiler130 real-use check: every
    Modify source error, from a selector typo to serif TH067,
    lost its position this way).  Anything else returns None and
    keeps the existing rendering byte-for-byte.
    """
    pos = getattr(exc, "pos", None)
    if isinstance(pos, int) and not isinstance(pos, bool) and pos >= 0:
        return pos
    m = _SOURCE_DIAG_RE.match(msg or "")
    if m and m.group(1) == code:
        return int(m.group(2))
    return None


def _output_rejection(path: Path) -> str | None:
    """Why an existing output path must not be replaced, or None.

    A directory or a special file (FIFO, socket, device) at the
    output path is a usage/IO error, never something the atomic
    replace may silently destroy (compiler116 residual A: -o on a
    directory used to surface as internal error exit 3, and -o on
    a FIFO/device was silently replaced).  A symbolic link is not
    rejected: os.replace replaces the link itself, which is the
    established behavior for links to directories and dangling
    links.  A missing path, and any lstat failure (parent is a
    regular file, name too long, ...), is left to the write
    itself, whose OSError the caller maps to exit 2.
    """
    try:
        mode = os.lstat(path).st_mode
    except OSError:
        return None
    if stat.S_ISLNK(mode) or stat.S_ISREG(mode):
        return None
    if stat.S_ISDIR(mode):
        return f"output path is a directory: {path}"
    return f"output path is not a regular file: {path}"


def _huge_int_placeholder(value) -> str | None:
    """Placeholder for an int too large to render, else None.

    A config [[modify.glyphs]] gid written in hex/octal/binary
    can parse yet exceed Python's int-string conversion limit,
    so neither repr() (the Modify TH071 message) nor json.dumps
    (the summary's config_glyphs echo) can render it
    (compiler125 residual, compiler126).  Ordinary ints return
    None and keep their exact existing rendering everywhere.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    try:
        str(value)
    except ValueError:
        return f"<int with {value.bit_length()} bits>"
    return None


def _summary_config_glyphs(config_glyphs) -> list:
    """config_glyphs as echoed in the JSON summary, never raising.

    Only an unrenderable gid (see _huge_int_placeholder) is
    replaced, by the same placeholder cli_config uses in config
    error messages; the list passed to Modify is untouched, and
    ordinary entries are echoed byte-for-byte as before.
    """
    echoed = []
    for entry in config_glyphs:
        placeholder = _huge_int_placeholder(entry.get("gid"))
        if placeholder is None:
            echoed.append(entry)
        else:
            echoed.append({**entry, "gid": placeholder})
    return echoed


def _summary_path(path: Path) -> str:
    """Resolved path for the JSON summary, never raising.

    The config file was found readable, so resolve() normally
    succeeds and the field is its absolute path as before; a
    path that stops resolving (symlink loop swapped in, ...)
    must not replace the report itself with a traceback
    (compiler125).
    """
    try:
        return str(path.resolve())
    except (OSError, RuntimeError, ValueError):
        return str(path)


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        # Re-check just before the replace: the path may have
        # become a directory/special file since the caller's
        # pre-check (the Modify route writes inside modify_proto
        # and has no such hook; see the compiler116 report).
        rejection = _output_rejection(path)
        if rejection is not None:
            raise OSError(errno.EISDIR
                          if os.path.isdir(path)
                          and not os.path.islink(path)
                          else errno.EINVAL,
                          rejection, str(path))
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _selector_band(text: str):
    """int, or False for 'none' (explicitly clear a config value)."""
    if text.lower() == "none":
        return False
    try:
        return int(text, 10)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"selector-band must be an integer or 'none', got {text!r}")


_NEGATIVE_NUMBER = re.compile(r"^-\d+$|^-\d*\.\d+$")


def _scan_argv(argv, parser) -> dict:
    """Best-effort mirror of argparse's view of raw argv.

    argparse reports usage errors (unknown flag, bad choice,
    missing value/source, ...) before main() can shape them, so
    the format in effect has to be read off the raw argv: the
    last CLI --format if one was attempted, else the config
    selection (--config / --no-config / discovery source).
    Abbreviated long options count when they resolve uniquely,
    because argparse accepts them (--form json parses as
    --format json; --c is ambiguous and resolves to nothing).
    Option values are consumed the way argparse consumes them
    (attached, "=", or the next token unless it looks like an
    option; "-" and negative numbers are values), so a value
    that happens to look like a path is not mistaken for the
    source.  Unknown options consume nothing, matching how
    argparse leaves the following token positional.  Tokens
    after "--" are positional.  The whole argv is scanned even
    past the token argparse will reject, as compiler122 did
    for --format (an unknown flag before --format json still
    gets a JSON error).
    """
    long_opts = {}
    short_opts = {}
    for action in parser._actions:
        takes_value = action.nargs != 0
        for opt in action.option_strings:
            if opt.startswith("--"):
                long_opts[opt[2:]] = takes_value
            elif opt.startswith("-") and len(opt) == 2:
                short_opts[opt[1]] = takes_value

    def resolve_long(name):
        if name in long_opts:
            return name
        matches = [key for key in long_opts if key.startswith(name)]
        return matches[0] if len(matches) == 1 else None

    def option_like(tok):
        return tok.startswith("-") and tok != "-" \
            and not _NEGATIVE_NUMBER.match(tok)

    scan = {"format_seen": False, "format": None,
            "config_seen": False, "config": None,
            "no_config": False, "source": None}
    i = 0
    positional_only = False
    while i < len(argv):
        tok = argv[i]
        i += 1
        if positional_only or not option_like(tok):
            if scan["source"] is None:
                scan["source"] = tok
            continue
        if tok == "--":
            positional_only = True
            continue
        if tok.startswith("--"):
            name, eq, val = tok[2:].partition("=")
            resolved = resolve_long(name) if name else None
            if resolved is None:
                continue
            value = None
            if long_opts[resolved]:
                if eq:
                    value = val
                elif i < len(argv) and not option_like(argv[i]):
                    value = argv[i]
                    i += 1
            if resolved == "format":
                scan["format_seen"] = True
                scan["format"] = value
            elif resolved == "config":
                scan["config_seen"] = True
                scan["config"] = value
            elif resolved == "no-config":
                scan["no_config"] = True
            continue
        # Short-option cluster: -q, -oFILE, -o FILE, -qoFILE.
        cluster = tok[1:]
        for j, ch in enumerate(cluster):
            if ch not in short_opts:
                break
            if not short_opts[ch]:
                continue
            rest = cluster[j + 1:]
            if rest.startswith("="):
                rest = rest[1:]
            if not rest and i < len(argv) \
                    and not option_like(argv[i]):
                i += 1  # the option's value, not the source
            break
    return scan


def _parse_error_shape(argv, parser) -> tuple[bool, str | None]:
    """(emit JSON?, config path for the summary) for a parse error.

    The format in effect follows the usual precedence (CLI >
    config > text default).  The config side is its declared
    format (cli_config.declared_format): a TOML-parseable file
    whose top-level format is exactly "json" shapes the error
    even when another key fails semantic validation, because
    the declaration itself is unambiguous and main() shapes
    that config-load error the same way (compiler124; before,
    compiler123 required the whole file to validate, so an
    unknown key beside format = "json" silently demoted both
    the parse error and the config error to text).  A file
    whose declaration is in doubt (TOML syntax error, invalid
    format value, nested format, unreadable) shapes nothing.
    A missing explicit --config, --no-config (alone or combined
    with --config, itself a usage error), and a CLI --format
    attempt of any value therefore keep the stock usage text,
    byte-for-byte.  This runs only when argparse actually
    reports an error, so normal runs and --help/--version never
    read a config file they would not otherwise read.
    """
    scan = _scan_argv(argv, parser)
    if scan["format_seen"]:
        return scan["format"] == "json", None
    if scan["no_config"]:
        return False, None
    try:
        if scan["config_seen"]:
            if not scan["config"]:
                return False, None
            cfg_path = Path(scan["config"])
            if not cfg_path.is_file():
                return False, None
        else:
            starts = [Path.cwd()]
            if scan["source"] and scan["source"] != "-":
                starts.append(Path(scan["source"]).resolve().parent)
            cfg_path = cli_config.discover(*starts)
            if cfg_path is None:
                return False, None
        if cli_config.declared_format(cfg_path) == "json":
            return True, str(cfg_path.resolve())
    except Exception:
        # Shaping must never replace the usage error (exit 2)
        # with an internal error: a config with no unambiguous
        # declaration simply does not shape it, and the real
        # config error surfaces on the next, parseable
        # invocation.
        return False, None
    return False, None


class _Parser(argparse.ArgumentParser):
    """ArgumentParser whose usage errors honor the format in effect.

    Post-parse usage errors already emit the JSON summary with an
    "error" field (docs/cli-reference.md: --format json is one
    object on stdout, error carries the usage-error reason), but
    argparse-level errors used to print usage to stderr even
    when json was in effect, so a machine consumer got no JSON
    at all for exactly the exit-2 class.  compiler122 fixed the
    CLI --format json case; compiler123 extends it to a valid
    config file's format = "json" (explicit --config or
    discovered), which post-parse errors already honored;
    compiler124 extends the config side to a TOML-parseable
    file whose other keys fail validation (its declared format
    still shapes the config-load error in main()).
    Text mode keeps the stock usage output byte-for-byte;
    --help/--version are not errors and stay text.
    """

    _argv: tuple = ()

    def parse_known_args(self, args=None, namespace=None):
        self._argv = tuple(sys.argv[1:] if args is None else args)
        return super().parse_known_args(args, namespace)

    def error(self, message):
        # Did-you-mean for a mistyped long option (--inputfont ->
        # --input-font): argparse only lists the full usage, which
        # buries the one-character fix.  Appended only when a close
        # option exists, so unrelated usage errors (and the JSON
        # "error" text for them) stay byte-for-byte as before.
        m = re.search(r"unrecognized arguments: (--[A-Za-z0-9_-]+)",
                      message)
        if m:
            import difflib
            known = [opt for action in self._actions
                     for opt in action.option_strings
                     if opt.startswith("--")]
            close = difflib.get_close_matches(m.group(1), known,
                                              n=1, cutoff=0.7)
            if close and close[0] != m.group(1):
                message += f" (did you mean {close[0]}?)"
        json_errors, config = _parse_error_shape(self._argv, self)
        if json_errors:
            print(json.dumps(
                {"version": VERSION, "ok": False, "diagnostics": [],
                 "config": config, "error": message},
                ensure_ascii=False, indent=2))
            self.exit(2)
        super().error(message)


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(
        prog="truesharp",
        description=(
            "TrueSharp 7.1.0-beta2 reference compiler (practical beta, "
            "maintenance mode; unfrozen draft; "
            "not GA). Compile a .tsharp / .trs source to a TrueType font, either "
            "standalone (synthesized font) or modify (hint an existing "
            "TrueType font). See STATUS.md for known FAIL / limits."),
        epilog=(
            "examples:\n"
            "  truesharp examples/hello.tsharp -o hello.ttf\n"
            "  truesharp examples/standalone-H.tsharp"
            " --outline-json examples/outline-H.json -o H.ttf\n"
            "  truesharp examples/standalone-H.tsharp"
            " --outline-font DejaVuSans.ttf -o H.ttf\n"
            "  truesharp examples/hint-H.tsharp --input-font DejaVuSans.ttf"
            " -o DejaVuSans-hinted.ttf\n"
            "  truesharp examples/hint-H.tsharp --input-font DejaVuSans.ttf"
            " --check\n"
            "  cat prog.trs | truesharp - -o prog.ttf\n\n"
            "config: truesharp.toml is discovered upward from the cwd "
            "and the source directory (--config PATH to specify, "
            "--no-config to disable). CLI arguments override config "
            "values. See examples/truesharp.toml.example.\n\n"
            "boolean flags accept --no-... to override a true config "
            "value (e.g. --no-check).\n\n"
            "exit codes: 0 ok (warnings allowed), 1 compile diagnostic, "
            "2 usage/IO/config, 3 internal error"),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help="TrueSharp source file (.tsharp or .trs), or - for stdin")
    p.add_argument("-o", "--output",
                   help="output .ttf (default: <source-stem>.ttf; "
                        "required when source is -)")
    # default=None marks "not given on CLI" so config values can
    # fill in; built-in defaults are applied after config merging.
    p.add_argument("--config", metavar="PATH",
                   help="config file (TOML; default: discover "
                        "truesharp.toml upward from cwd / source dir)")
    p.add_argument("--no-config", action="store_true",
                   help="do not read any config file")
    p.add_argument("--profile", choices=("auto", "standalone", "modify"),
                   help="auto (default): modify iff an input font is given")
    p.add_argument("--input-font", metavar="FONT",
                   help="existing TrueType font to modify (Modify profile)")
    p.add_argument("--outline-json", metavar="JSON",
                   help="Standalone: glyph outlines as canonical "
                        "JSON (spec 1.1.2, unitsPerEm 2048); without "
                        "outline input the placeholder contour is used")
    p.add_argument("--outline-font", metavar="FONT",
                   help="Standalone: borrow declared glyphs' outlines "
                        "from a UPEM-2048 TrueType font (outlines "
                        "only; metrics/kerning are not borrowed)")
    p.add_argument("--mode", choices=("keep-append", "replace"),
                   help="Modify: keep existing instructions and append "
                        "(default), or replace them")
    p.add_argument("--allow-checksum-mismatch",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="Modify: continue despite table checksum mismatch "
                        "(structural corruption still fails)")
    p.add_argument("--selector-band", type=_selector_band,
                   metavar="FUNITS|none",
                   help="Modify: Baseline/CapHeight band half-width "
                        "(default: UPEM-proportional; 'none' overrides "
                        "a config value back to the default)")
    p.add_argument("--stab-host-time", choices=("forbid", "relocate"),
                   help="Modify: Storage[0]/stab host-time coexistence "
                        "(default: forbid)")
    p.add_argument("--auto-remove-referencing-glyphs",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="Modify replace: explicitly opt in to removing "
                        "existing instructions of every glyph that "
                        "references replaced fpgm/cvt/Storage (only "
                        "when glyph_instr=replace and no retained "
                        "prep/fpgm reference blocks it; removed gids "
                        "are reported). Default: off (TH073 listing)")
    p.add_argument("--list-references", action="store_true",
                   help="Modify: write no output; list every retained "
                        "chunk that would orphan under replace, plus "
                        "a pasteable [[modify.glyphs]] target list. "
                        "Exit 1 if any reference remains, 0 if none")
    p.add_argument("--check", action=argparse.BooleanOptionalAction,
                   default=None,
                   help="validate and generate, but write no output file")
    p.add_argument("--format", choices=("text", "json"),
                   help="diagnostic/summary format (default: text; "
                        "json: one object on stdout)")
    p.add_argument("-q", "--quiet",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="suppress the success summary (diagnostics still shown)")
    p.add_argument("--verbose",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="show traceback on internal error")
    p.add_argument("--version", action="version", version=VERSION)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    catalog = _catalog()
    summary: dict = {"version": VERSION, "ok": False, "diagnostics": [],
                     "config": None}
    # Until config merging, only a CLI --format shapes errors
    # here, except the config-load error below, which a
    # TOML-parseable config's declared format = "json" also
    # shapes (compiler124; _Parser does the same for argparse
    # errors).  No other config value is applied before the
    # whole file validates.
    cli_format = args.format
    args.format = cli_format or "text"

    def emit(code: int) -> int:
        if args.format == "json":
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        return code

    def usage_error(msg: str) -> int:
        summary["error"] = msg
        if args.format != "json":
            print(f"truesharp: error: {msg}", file=sys.stderr)
        return emit(2)

    # --- config file: CLI > config > built-in default ----------------
    if args.config and args.no_config:
        return usage_error("--config and --no-config cannot be combined")
    cfg = {"top": {}, "modify": {}}
    cfg_path = None
    if not args.no_config:
        if args.config:
            cfg_path = Path(args.config)
            if not cfg_path.is_file():
                return usage_error(f"config file not found: {args.config}")
        else:
            # A start that cannot be resolved (deleted cwd,
            # symlink loop in the source path) discovers
            # nothing from that side instead of crashing before
            # the source read below can report it (compiler125);
            # the other side still searches as before.
            starts = []
            try:
                starts.append(Path.cwd())
            except OSError:
                pass
            if args.source != "-":
                try:
                    starts.append(Path(args.source).resolve().parent)
                except (OSError, RuntimeError, ValueError):
                    pass
            cfg_path = cli_config.discover(*starts)
        if cfg_path is not None:
            try:
                cfg = cli_config.load(cfg_path)
            except cli_config.ConfigError as e:
                # The config is the subject of this error, so
                # name it in the summary even though it did not
                # load; and unless the CLI already chose a
                # format, its declared format = "json" (when
                # unambiguous; see declared_format) shapes the
                # report, matching _Parser for argparse errors
                # under the same file.
                summary["config"] = _summary_path(cfg_path)
                if cli_format is None and \
                        cli_config.declared_format(cfg_path) == "json":
                    args.format = "json"
                return usage_error(str(e))
            summary["config"] = _summary_path(cfg_path)
    profile, components, config_glyphs = cli_config.merge(args, cfg, cli_format)
    if args.selector_band is False:  # --selector-band none
        args.selector_band = None

    # --- read source -------------------------------------------------
    if args.source == "-":
        src = sys.stdin.read()
        src_name = "<stdin>"
        if not args.output and not args.check \
                and not args.list_references:
            return usage_error("-o/--output is required when source is -")
    else:
        src_path = Path(args.source)
        src_name = str(src_path)
        try:
            src = src_path.read_text(encoding="utf-8")
        except OSError as e:
            return usage_error(f"cannot read source: {e}")
        except UnicodeDecodeError as e:
            return usage_error(f"source is not valid UTF-8: {e}")

    summary["profile"] = profile
    summary["source"] = src_name

    if profile == "standalone" and args.input_font:
        return usage_error("--input-font requires --profile modify (or auto)")
    if profile == "modify" and not args.input_font:
        return usage_error("--profile modify requires --input-font FONT")
    if args.list_references and profile != "modify":
        return usage_error("--list-references requires the modify "
                           "profile (--input-font FONT)")
    if args.list_references:
        summary["references"] = []
        summary["reference_count"] = 0
    if args.selector_band is not None and args.selector_band < 0:
        return usage_error("--selector-band must be a non-negative integer")
    outline_path = args.outline_json or args.outline_font
    if args.outline_json and args.outline_font:
        return usage_error("--outline-json and --outline-font "
                           "cannot be combined")
    if outline_path and profile != "standalone":
        return usage_error("--outline-json/--outline-font require "
                           "the standalone profile (Modify outlines "
                           "come from --input-font)")
    if outline_path and not Path(outline_path).is_file():
        return usage_error(f"outline input not found: {outline_path}")

    out_path: Path | None = None
    if not args.check and not args.list_references:
        if args.output:
            out_path = Path(args.output)
        else:
            out_path = Path(args.source).with_suffix(".ttf")
        summary["output"] = str(out_path)
        try:
            resolved_out = out_path.resolve()
            same_input = bool(args.input_font) and \
                resolved_out == Path(args.input_font).resolve()
            same_source = args.source != "-" and \
                resolved_out == Path(args.source).resolve()
            same_outline = bool(outline_path) and \
                resolved_out == Path(outline_path).resolve()
        except (OSError, RuntimeError, ValueError) as e:
            # Symlink loop (or embedded NUL from a config path
            # that predates validation) in the output/input
            # path: usage/IO error exit 2, not a traceback
            # (compiler125).  --check never reaches here and
            # keeps ignoring -o.
            return usage_error(f"cannot resolve path: {e}")
        if same_input:
            return usage_error("output must differ from --input-font "
                               "(input font is never overwritten)")
        if same_source:
            return usage_error("output must differ from the source file")
        if same_outline:
            return usage_error("output must differ from the outline "
                               "input (outline input is never "
                               "overwritten)")
        # Existing directory / special file as output: usage/IO
        # error before compiling (exit 2, not internal error 3).
        # --check / --list-references never reach here (out_path
        # is None), so they keep ignoring -o.
        rejection = _output_rejection(out_path)
        if rejection is not None:
            return usage_error(rejection)

    for p in (str(PATCHED), str(MODIFY)):
        if p not in sys.path:
            sys.path.insert(0, p)

    try:
        from fullpath import compile_entry

        if profile == "standalone":
            contours = None  # None: reference-model placeholder
            if outline_path:
                # OutlineError carries a TH code and is formatted
                # by the except handler below, like Modify errors.
                from outline_input import prepare_outline
                contours, summary["outline"] = prepare_outline(
                    src, json_path=args.outline_json,
                    font_path=args.outline_font)
            result = compile_entry(src, profile="standalone",
                                   contours=contours)
            for d in result.diagnostics:
                line, col, _ = _line_col(src, d.pos or 0)
                _ln, _cl, _txt = _line_col(src, d.pos or 0)
                summary["diagnostics"].append(_diag_entry(
                    catalog, d.code,
                    "warning" if d.is_warning else "error",
                    phase=d.phase, line=line, column=col,
                    line_text=_txt, source=src))
                if args.format == "text":
                    print(_format_diag(src_name, src, d, catalog),
                          file=sys.stderr)
            if not result.ok:
                return emit(1)
            if not result.font_bytes:
                summary["error"] = ("standalone synthesis produced no font "
                                    "bytes (known limit; see STATUS.md)")
                if args.format == "text":
                    print(f"truesharp: error: {summary['error']}",
                          file=sys.stderr)
                return emit(1)
            summary["glyphs"] = sorted(result.bytecode)
            summary["bytes"] = len(result.font_bytes)
            if out_path is not None:
                _atomic_write(out_path, result.font_bytes)
        else:
            if not Path(args.input_font).is_file():
                return usage_error(f"input font not found: {args.input_font}")
            config = {
                "mode": args.mode,
                "components": components,
                "allow_checksum_mismatch": args.allow_checksum_mismatch,
                "selector_band": args.selector_band,
                "stab_host_time": args.stab_host_time,
                "glyphs": config_glyphs,
                # --list-references is a diagnostic listing: it must
                # show the references, not silently auto-remove them.
                "auto_remove_referencing_glyphs":
                    bool(args.auto_remove_referencing_glyphs)
                    and not args.list_references,
            }
            summary["input_font"] = args.input_font
            summary["mode"] = args.mode
            if args.auto_remove_referencing_glyphs:
                summary["auto_remove_referencing_glyphs"] = True
            if components:
                summary["components"] = components
            if config_glyphs:
                summary["config_glyphs"] = \
                    _summary_config_glyphs(config_glyphs)
            # Modify route writes the file itself (atomic in modify_proto).
            # For --check, generate into a temp file and discard it, so
            # validation is the real generation path, not a weaker check.
            tmp_out = None
            target = out_path
            if target is None:
                fd, tmp_out = tempfile.mkstemp(suffix=".ttf")
                os.close(fd)
                target = Path(tmp_out)
            try:
                gen = compile_entry(src, profile="modify",
                                    input_path=args.input_font,
                                    output_path=str(target), config=config)
                for code in getattr(gen, "warnings", []) or []:
                    summary["diagnostics"].append(_diag_entry(
                        catalog, code, "warning", phase="warning"))
                    if args.format == "text":
                        label = f"{code} " \
                            f"{catalog.describe(code)['name']}".rstrip()
                        print("\n".join(
                            [f"{src_name}: warning: {label}"]
                            + _explain(catalog, code)), file=sys.stderr)
                summary["glyph_gids"] = {
                    str(k): v for k, v in
                    sorted((gen.glyph_gids or {}).items())}
                summary["target_gids"] = list(
                    getattr(gen, "target_gids", []) or [])
                auto_removed = list(
                    getattr(gen, "auto_removed_gids", []) or [])
                if auto_removed:
                    summary["auto_removed_gids"] = auto_removed
                    summary["auto_removed_count"] = len(auto_removed)
                summary["helpers"] = list(getattr(gen, "helpers", []) or [])
                summary["bytes"] = target.stat().st_size
                if out_path is not None:
                    os.chmod(out_path, 0o644)
            finally:
                if tmp_out is not None:
                    try:
                        os.unlink(tmp_out)
                    except OSError:
                        pass
    except Exception as e:  # ModifyError / GenerateError carry TH codes
        code = getattr(e, "code", None)
        if isinstance(code, str) and re.fullmatch(r"TH\d{3}", code):
            msg = getattr(e, "message", str(e))
            references = getattr(e, "references", None)
            target_gids = getattr(e, "target_gids", None)
            # Modify source diagnostics carry a byte offset (see
            # _source_diag_pos): surface line/column in JSON and
            # the source line as contextual-hint input, matching
            # the standalone route.  detail keeps the original
            # message unchanged for machine consumers.
            diag_pos = _source_diag_pos(e, code, msg)
            diag_line = diag_col = None
            diag_text = ""
            if diag_pos is not None:
                diag_line, diag_col, diag_text = _line_col(
                    src, diag_pos)
            summary["diagnostics"].append(_diag_entry(
                catalog, code, "error", line=diag_line,
                column=diag_col, detail=msg, line_text=diag_text,
                references=references, target_gids=target_gids,
                source=src))
            if references:
                summary["references"] = references
                summary["reference_count"] = len(references)
                removable = [r["gid"] for r in references
                             if r.get("removable")]
                summary["glyphs_snippet"] = _glyphs_snippet(
                    list(target_gids or []) + removable)
            if args.list_references and references:
                if args.format == "text":
                    _print_reference_listing(references, target_gids)
                return emit(1)
            if args.format == "text":
                label = f"{code} {catalog.describe(code)['name']}".strip()
                if diag_pos is not None:
                    # Same shape as a standalone diagnostic; the
                    # redundant "ソース診断 THxxx (pos=N)" detail
                    # is replaced by the position it encoded.
                    head = [f"{src_name}:{diag_line}:{diag_col}: "
                            f"error: {label}"]
                    if diag_text.strip():
                        head.append(f"  {diag_text.rstrip()}")
                        head.append(_caret_line(diag_text, diag_col))
                    print("\n".join(
                        head + _explain(catalog, code,
                                        line_text=diag_text,
                                        detail=msg,
                                        references=references,
                                        target_gids=target_gids,
                                        column=diag_col,
                                        source=src, line=diag_line)),
                        file=sys.stderr)
                else:
                    print("\n".join(
                        [f"{src_name}: error: {label}: {msg}"]
                        + _explain(catalog, code, detail=msg,
                                   references=references,
                                   target_gids=target_gids,
                                   source=src)),
                        file=sys.stderr)
            return emit(1)
        # A huge config gid reaches Modify's range check, but
        # formatting its TH071 message (gid={gid!r}) raises
        # ValueError from the int-string conversion limit before
        # the diagnostic exists (compiler126).  That is the
        # existing TH071 out-of-range diagnostic, not an internal
        # error: report it exactly as an ordinary out-of-range
        # gid, with the unrenderable value as a placeholder.
        # Mapping here, rather than pre-checking the gid before
        # compiling, keeps diagnostic precedence identical to an
        # ordinary out-of-range gid (a corrupt input font's
        # TH070 or a source diagnostic still comes first), and
        # standalone acceptance of the inert config entry is
        # untouched.  The first unrenderable gid is the one
        # Modify reached: earlier entries resolved or raised
        # their own TH-coded error above.
        if profile == "modify" and isinstance(e, ValueError) \
                and "integer string conversion" in str(e):
            placeholder = next(
                (p for entry in config_glyphs
                 if (p := _huge_int_placeholder(
                     entry.get("gid"))) is not None), None)
            if placeholder is not None:
                msg = f"gid={placeholder} が範囲外"
                summary["diagnostics"].append(_diag_entry(
                    catalog, "TH071", "error", detail=msg))
                if args.format == "text":
                    label = f"TH071 {catalog.describe('TH071')['name']}" \
                        .strip()
                    print("\n".join(
                        [f"{src_name}: error: {label}: {msg}"]
                        + _explain(catalog, "TH071", detail=msg)),
                        file=sys.stderr)
                return emit(1)
        if isinstance(e, OSError):
            # Write-time IO failure (race with the pre-check,
            # permission, capacity, name length, parent is a
            # regular file, ...): usage/IO error exit 2 per the
            # exit-code contract, not internal error exit 3.
            # TH-coded errors were handled above, so an OSError
            # carrying a TH code keeps its diagnostic exit 1.
            summary["error"] = f"I/O error: {e}"
            if args.format == "text":
                print(f"truesharp: error: {summary['error']}",
                      file=sys.stderr)
            return emit(2)
        if args.verbose:
            raise
        summary["error"] = f"internal error: {type(e).__name__}: {e}"
        if args.format == "text":
            print(f"truesharp: {summary['error']} "
                  f"(rerun with --verbose for traceback)", file=sys.stderr)
        return emit(3)

    summary["ok"] = True
    if args.format == "text" and not args.quiet:
        if args.list_references:
            print("orphan references: 0 (no retained chunk references "
                  "replaced fpgm/cvt/Storage)")
        elif args.check:
            print(f"ok: {src_name} ({profile}, check only, "
                  f"{summary.get('bytes', 0)} bytes would be written)")
        else:
            print(f"ok: {src_name} -> {out_path} "
                  f"({profile}, {summary.get('bytes', 0)} bytes)")
        if summary.get("auto_removed_count"):
            print(f"note: auto-removed existing instructions of "
                  f"{summary['auto_removed_count']} referencing "
                  "glyph(s) (--auto-remove-referencing-glyphs); "
                  "gids are in the JSON summary "
                  "(auto_removed_gids)")
    return emit(0)


if __name__ == "__main__":
    raise SystemExit(main())
