#!/usr/bin/env python3
"""TrueSharp 7.1.0-rc1 reference compiler CLI (unfrozen draft).

Convenience front end over the existing single entry point
kit/patched/fullpath.compile_entry:
  standalone: source -> synthesized .ttf (font_bytes)
  modify:     source + existing TrueType font -> modified .ttf

This is not a GA / freeze / completion declaration.  Known limits
(UNINTEGRATED 3 items, K04 performance, K05 unannotated direct-API
unit mismatch, K06 stab instruction cap, K08 unproven items) are
recorded in STATUS.md and are not hidden by this CLI.

Exit codes:
  0  success (warnings may have been printed)
  1  compile diagnostic (fatal THxxx) / Modify profile error
  2  usage or I/O error (missing file, bad option combination, ...)
  3  unexpected internal error (traceback suppressed unless --verbose)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PATCHED = ROOT / "kit" / "patched"
MODIFY = ROOT / "modify"
VERSION = "TrueSharp 7.1.0-rc1 (unfrozen draft, reference compiler)"


def _diag_names() -> dict[str, str]:
    """TH code -> name, extracted from the spec draft if present."""
    spec = ROOT / "spec" / "truesharp-spec-7.1.0-rc1-draft.md"
    names: dict[str, str] = {}
    try:
        text = spec.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return names
    for code, name in re.findall(r"(TH\d{3}):\s*([A-Za-z][A-Za-z0-9]*)", text):
        names.setdefault(code, name)
    # Codes whose spec mentions never use the THnnn: Name form.
    for code, name in {
        "TH067": "AmbiguousSelectorExtraction",
        "TH068": "ConstraintConflict",
        "TH069": "EmptyGlyphSideEffectDisallowed",
        "TH070": "UnsupportedFontProfile",
        "TH071": "GlyphMappingNotFound",
        "TH072": "AmbiguousGlyphMapping",
        "TH073": "ModifyProfileConflict",
        "TH074": "StaticPpemOutOfRange",
        "TH113": "ModifyOffsetOverflow",
        "TH115": "StackMergeMismatch",
        "TH116": "StorageWriteViolation",
        "TH238": "StabAllInstructionCapRisk",
    }.items():
        names.setdefault(code, name)
    return names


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


def _format_diag(src_name: str, src: str, d, names: dict[str, str]) -> str:
    sev = "warning" if getattr(d, "is_warning", False) else "error"
    name = names.get(d.code, "")
    label = f"{d.code} {name}".strip()
    line, col, text = _line_col(src, getattr(d, "pos", 0) or 0)
    out = [f"{src_name}:{line}:{col}: {sev}: {label} [{d.phase}]"]
    if text.strip():
        out.append(f"  {text.rstrip()}")
        out.append("  " + " " * (col - 1) + "^")
    return "\n".join(out)


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="truesharp",
        description=(
            "TrueSharp 7.1.0-rc1 reference compiler (unfrozen draft; "
            "not GA). Compile a .ts source to a TrueType font, either "
            "standalone (synthesized font) or modify (hint an existing "
            "TrueType font). See STATUS.md for known FAIL / limits."),
        epilog=(
            "examples:\n"
            "  truesharp.py examples/hello.ts -o hello.ttf\n"
            "  truesharp.py examples/hint-H.ts --input-font DejaVuSans.ttf"
            " -o DejaVuSans-hinted.ttf\n"
            "  truesharp.py examples/hint-H.ts --input-font DejaVuSans.ttf"
            " --check\n"
            "  cat prog.ts | truesharp.py - -o prog.ttf\n\n"
            "exit codes: 0 ok (warnings allowed), 1 compile diagnostic, "
            "2 usage/IO, 3 internal error"),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help="TrueSharp source file (.ts), or - for stdin")
    p.add_argument("-o", "--output",
                   help="output .ttf (default: <source-stem>.ttf; "
                        "required when source is -)")
    p.add_argument("--profile", choices=("auto", "standalone", "modify"),
                   default="auto",
                   help="auto (default): modify iff --input-font is given")
    p.add_argument("--input-font", metavar="FONT",
                   help="existing TrueType font to modify (Modify profile)")
    p.add_argument("--mode", choices=("keep-append", "replace"),
                   default="keep-append",
                   help="Modify: keep existing instructions and append "
                        "(default), or replace them")
    p.add_argument("--allow-checksum-mismatch", action="store_true",
                   help="Modify: continue despite table checksum mismatch "
                        "(structural corruption still fails)")
    p.add_argument("--selector-band", type=int, metavar="FUNITS",
                   help="Modify: Baseline/CapHeight band half-width "
                        "(default: UPEM-proportional)")
    p.add_argument("--stab-host-time", choices=("forbid", "relocate"),
                   default="forbid",
                   help="Modify: Storage[0]/stab host-time coexistence")
    p.add_argument("--check", action="store_true",
                   help="validate and generate, but write no output file")
    p.add_argument("--format", choices=("text", "json"), default="text",
                   help="diagnostic/summary format (json: one object on stdout)")
    p.add_argument("-q", "--quiet", action="store_true",
                   help="suppress the success summary (diagnostics still shown)")
    p.add_argument("--verbose", action="store_true",
                   help="show traceback on internal error")
    p.add_argument("--version", action="version", version=VERSION)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    names = _diag_names()
    summary: dict = {"version": VERSION, "ok": False, "diagnostics": []}

    def emit(code: int) -> int:
        if args.format == "json":
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        return code

    def usage_error(msg: str) -> int:
        summary["error"] = msg
        if args.format != "json":
            print(f"truesharp: error: {msg}", file=sys.stderr)
        return emit(2)

    # --- read source -------------------------------------------------
    if args.source == "-":
        src = sys.stdin.read()
        src_name = "<stdin>"
        if not args.output and not args.check:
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

    profile = args.profile
    if profile == "auto":
        profile = "modify" if args.input_font else "standalone"
    summary["profile"] = profile
    summary["source"] = src_name

    if profile == "standalone" and args.input_font:
        return usage_error("--input-font requires --profile modify (or auto)")
    if profile == "modify" and not args.input_font:
        return usage_error("--profile modify requires --input-font FONT")
    if args.selector_band is not None and args.selector_band < 0:
        return usage_error("--selector-band must be a non-negative integer")

    out_path: Path | None = None
    if not args.check:
        if args.output:
            out_path = Path(args.output)
        else:
            out_path = Path(args.source).with_suffix(".ttf")
        summary["output"] = str(out_path)
        if args.input_font and out_path.resolve() == Path(args.input_font).resolve():
            return usage_error("output must differ from --input-font "
                               "(input font is never overwritten)")
        if args.source != "-" and out_path.resolve() == Path(args.source).resolve():
            return usage_error("output must differ from the source file")

    for p in (str(PATCHED), str(MODIFY)):
        if p not in sys.path:
            sys.path.insert(0, p)

    try:
        from fullpath import compile_entry

        if profile == "standalone":
            result = compile_entry(src, profile="standalone")
            for d in result.diagnostics:
                summary["diagnostics"].append({
                    "code": d.code, "name": names.get(d.code, ""),
                    "severity": "warning" if d.is_warning else "error",
                    "phase": d.phase,
                    "line": _line_col(src, d.pos or 0)[0],
                    "column": _line_col(src, d.pos or 0)[1]})
                if args.format == "text":
                    print(_format_diag(src_name, src, d, names),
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
                "allow_checksum_mismatch": args.allow_checksum_mismatch,
                "selector_band": args.selector_band,
                "stab_host_time": args.stab_host_time,
            }
            summary["input_font"] = args.input_font
            summary["mode"] = args.mode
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
                    summary["diagnostics"].append({
                        "code": code, "name": names.get(code, ""),
                        "severity": "warning", "phase": "warning"})
                    if args.format == "text":
                        print(f"{src_name}: warning: "
                              f"{code} {names.get(code, '')}".rstrip(),
                              file=sys.stderr)
                summary["glyph_gids"] = {
                    str(k): v for k, v in
                    sorted((gen.glyph_gids or {}).items())}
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
            summary["diagnostics"].append({
                "code": code, "name": names.get(code, ""),
                "severity": "error", "message": msg})
            if args.format == "text":
                print(f"{src_name}: error: {code} "
                      f"{names.get(code, '')}: {msg}".rstrip(),
                      file=sys.stderr)
            return emit(1)
        if args.verbose:
            raise
        summary["error"] = f"internal error: {type(e).__name__}: {e}"
        if args.format == "text":
            print(f"truesharp: {summary['error']} "
                  f"(rerun with --verbose for traceback)", file=sys.stderr)
        return emit(3)

    summary["ok"] = True
    if args.format == "text" and not args.quiet:
        if args.check:
            print(f"ok: {src_name} ({profile}, check only, "
                  f"{summary.get('bytes', 0)} bytes would be written)")
        else:
            print(f"ok: {src_name} -> {out_path} "
                  f"({profile}, {summary.get('bytes', 0)} bytes)")
    return emit(0)


if __name__ == "__main__":
    raise SystemExit(main())
