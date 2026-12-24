#!/usr/bin/env python3
"""Config file support for the TrueSharp 7.1.0-rc1 CLI.

Schema (TOML; [modify] keys follow spec section 5.7.2, the rest are
CLI-level extensions documented in README.md):

    profile = "auto"            # auto | standalone | modify
    output  = "out.ttf"         # default output path
    outline_json = "glyphs.json"  # standalone outline input (spec 1.1.2)
    outline_font = "base.ttf"     # standalone: borrow outlines (UPEM 2048)
    format  = "text"            # text | json
    check   = false
    quiet   = false
    verbose = false

    [modify]
    input  = "input.ttf"        # existing font (Modify profile)
    output = "output.ttf"       # wins over top-level output in Modify
    mode   = "keep-append"      # keep-append | replace
    stab_host_time = "forbid"   # forbid | relocate
    allow_checksum_mismatch = false
    selector_band = 20          # non-negative integer (funits)
    auto_remove_referencing_glyphs = false
                                # replace: opt-in removal of glyphs
                                # referencing replaced fpgm/cvt/Storage

    [modify.components]         # per-component mode overrides
    fpgm = "keep-append"        # keep | replace | keep-append
    gasp = "keep"               # keep | replace

[[modify.glyphs]] from spec 5.7.2/5.7.3 is supported: each entry
takes unicode / name / gid (combined entries must agree, TH072).
When present it is the target list: source declarations must be a
subset (else TH073), and listed glyphs without a declaration become
empty-operation targets (replace: explicit instruction removal;
keep-append: no-op). Duplicates are removed.

Precedence: CLI argument > config file > built-in default.
Relative input/output paths in the config resolve against the
config file's directory, not the process cwd.
Unknown keys, wrong types, and bad enum values are ConfigError
(the CLI reports them as usage errors, exit 2).

Parsing uses stdlib tomllib (Python 3.11+) or the tomli backport
(declared as a conditional dependency for Python < 3.11, same API).
If neither is importable, a present/specified config file is an
explicit ConfigError; running without any config works as before.

This is not a GA / freeze / completion declaration.
"""
from __future__ import annotations

import difflib
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11: tomli backport (same API)
    try:
        import tomli as tomllib  # type: ignore[no-redef]
    except ModuleNotFoundError:
        tomllib = None  # type: ignore[assignment]

CONFIG_NAME = "truesharp.toml"

_TOP_KEYS = {"profile", "output", "outline_json", "outline_font",
             "format", "check", "quiet", "verbose"}
_MODIFY_KEYS = {"input", "output", "mode", "stab_host_time",
                "allow_checksum_mismatch", "selector_band",
                "auto_remove_referencing_glyphs",
                "components", "glyphs"}
_COMPONENT_VALUES = {
    "fpgm": ("keep", "replace", "keep-append"),
    "prep": ("keep", "replace", "keep-append"),
    "cvt": ("keep", "replace", "keep-append"),
    "glyph_instr": ("keep", "replace", "keep-append"),
    "gasp": ("keep", "replace"),
}


class ConfigError(Exception):
    """Config file problem; CLI maps this to exit 2."""


def discover(*start_dirs: Path) -> Path | None:
    """First truesharp.toml searching upward from each start dir."""
    seen: set[Path] = set()
    for start in start_dirs:
        try:
            cur = start.resolve()
        except (OSError, RuntimeError):
            # RuntimeError: symlink loop in the start path
            # (compiler125); that start simply discovers nothing,
            # and the caller's own read of the path reports it.
            continue
        for directory in (cur, *cur.parents):
            if directory in seen:
                continue
            seen.add(directory)
            candidate = directory / CONFIG_NAME
            if candidate.is_file():
                return candidate
    return None


def _fail(path: Path, msg: str) -> ConfigError:
    return ConfigError(f"config {path}: {msg}")


def _unknown(path: Path, where: str, keys: set, allowed: set) -> None:
    for key in sorted(keys - allowed):
        close = difflib.get_close_matches(key, sorted(allowed), n=1)
        hint = f" (did you mean '{close[0]}'?)" if close else ""
        raise _fail(path, f"unknown key '{where}{key}'{hint}; "
                          f"allowed: {', '.join(sorted(allowed))}")


def _typename(value) -> str:
    if isinstance(value, bool):
        return "bool"
    return type(value).__name__


def _safe_repr(value) -> str:
    """repr(value) for an error message, never raising itself.

    Ordinary values keep their exact repr (existing messages are
    unchanged).  A config value can still defeat repr: a huge
    hex/octal/binary integer parses, but its decimal repr hits
    Python's int-string conversion limit, and a deeply nested
    table/array can exhaust recursion.  Formatting the config
    error must not replace it with a traceback (compiler125).
    """
    try:
        return repr(value)
    except Exception:
        if isinstance(value, int) and not isinstance(value, bool):
            return f"<int with {value.bit_length()} bits>"
        return f"<{_typename(value)} value>"


def _str(path, where, value, choices=None) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _fail(path, f"'{where}' must be a non-empty string, "
                          f"got {_typename(value)} {_safe_repr(value)}")
    if choices is not None and value not in choices:
        raise _fail(path, f"'{where}' must be one of "
                          f"{'|'.join(choices)}, got {_safe_repr(value)}")
    return value


def _bool(path, where, value) -> bool:
    if not isinstance(value, bool):
        raise _fail(path, f"'{where}' must be a boolean (true/false), "
                          f"got {_typename(value)} {_safe_repr(value)}")
    return value


def declared_format(path: Path, _tomllib=tomllib) -> str | None:
    """Top-level format declared by a TOML-parseable config, or None.

    This is only for shaping an error report, never for applying
    config values: a config that fails semantic validation
    (unknown key, wrong type or enum elsewhere, ...) still
    declares its format unambiguously when the document parses
    as TOML and the top-level value is exactly "text" or "json",
    so that declaration may shape the exit-2 report for the
    validation failure itself (compiler124).  Anything that
    leaves the declaration itself in doubt -- TOML syntax error
    (including a duplicate key), unreadable/non-UTF-8 file, no
    TOML parser, a missing/nested/non-string/out-of-enum format
    value -- returns None and shapes nothing.
    """
    if _tomllib is None:
        return None
    try:
        with path.open("rb") as f:
            raw = _tomllib.load(f)
    except Exception:
        return None
    if not isinstance(raw, dict):
        return None
    value = raw.get("format")
    return value if value in ("text", "json") else None


def load(path: Path, _tomllib=tomllib) -> dict:
    """Parse+validate config; return {'top': {...}, 'modify': {...}}.

    Path values (output/input) are returned as absolute strings
    resolved against the config file's directory.
    """
    if _tomllib is None:
        raise _fail(path, "reading a config file requires tomllib "
                          "(Python 3.11+) or the tomli package; install "
                          "tomli, rerun with --no-config, or use a newer "
                          "Python")
    try:
        with path.open("rb") as f:
            raw = _tomllib.load(f)
    except OSError as e:
        raise _fail(path, f"cannot read config file: {e}") from e
    except _tomllib.TOMLDecodeError as e:
        raise _fail(path, f"invalid TOML: {e}") from e
    except UnicodeDecodeError as e:
        # tomllib decodes UTF-8 itself and lets this escape
        # unwrapped; it is a config error (exit 2), not an
        # internal error (compiler125).
        raise _fail(path, f"config file is not valid UTF-8: {e}") from e
    except RecursionError:
        raise _fail(path, "invalid TOML: nesting too deep") from None
    except ValueError as e:
        # e.g. an integer literal past Python's int-string
        # conversion limit; same config-error class as above.
        raise _fail(path, f"invalid TOML: {e}") from e
    if not isinstance(raw, dict):  # tomllib always returns dict
        raise _fail(path, "top level must be a TOML table")

    try:
        base = path.resolve().parent
    except (OSError, RuntimeError, ValueError) as e:
        raise _fail(path, f"cannot resolve config path: {e}") from e

    def resolve(where: str, value: str) -> str:
        # A path value the filesystem cannot even name (embedded
        # NUL), whose ~user does not exist, or that resolves
        # through a symlink loop is a config error, wherever it
        # sits in the file; it must not escape as a traceback
        # from expanduser()/resolve() (compiler125).  Absolute
        # values keep their established spelling (only checked
        # for resolvability), relative ones resolve against the
        # config directory as before.
        try:
            if "\0" in value:
                raise ValueError("embedded null byte")
            p = Path(value).expanduser()
            if p.is_absolute():
                p.resolve()
                return str(p)
            return str((base / p).resolve())
        except (OSError, RuntimeError, ValueError) as e:
            raise _fail(path, f"'{where}' is not a usable path: {e}") \
                from e

    for key in sorted(set(raw) - {"modify"} - _TOP_KEYS):
        if key in _MODIFY_KEYS:
            raise _fail(path, f"unknown key '{key}'; it belongs in the "
                              f"[modify] table as 'modify.{key}'")
    _unknown(path, "", set(raw) - {"modify"}, _TOP_KEYS)
    top: dict = {}
    if "profile" in raw:
        top["profile"] = _str(path, "profile", raw["profile"],
                              ("auto", "standalone", "modify"))
    if "output" in raw:
        top["output"] = resolve("output",
                                _str(path, "output", raw["output"]))
    for key in ("outline_json", "outline_font"):
        if key in raw:
            top[key] = resolve(key, _str(path, key, raw[key]))
    if "format" in raw:
        top["format"] = _str(path, "format", raw["format"],
                             ("text", "json"))
    for key in ("check", "quiet", "verbose"):
        if key in raw:
            top[key] = _bool(path, key, raw[key])

    modify: dict = {}
    if "modify" in raw:
        section = raw["modify"]
        if not isinstance(section, dict):
            raise _fail(path, f"'modify' must be a table ([modify]), "
                              f"got {_typename(section)} {_safe_repr(section)}")
        _unknown(path, "modify.", set(section), _MODIFY_KEYS)
        if "glyphs" in section:
            glyphs = section["glyphs"]
            if not isinstance(glyphs, list) or not glyphs:
                raise _fail(path, "'modify.glyphs' must be a non-empty "
                                  "array of tables ([[modify.glyphs]])")
            parsed = []
            for i, entry in enumerate(glyphs):
                where = f"modify.glyphs[{i}]"
                if not isinstance(entry, dict) or not entry:
                    raise _fail(path, f"'{where}' must be a table with "
                                      "unicode, name, and/or gid")
                _unknown(path, where + ".", set(entry),
                         {"unicode", "name", "gid"})
                item = {}
                if "unicode" in entry:
                    v = entry["unicode"]
                    if isinstance(v, bool) or not isinstance(v, int) \
                            or not (0 <= v <= 0x10FFFF) \
                            or 0xD800 <= v <= 0xDFFF:
                        raise _fail(path, f"'{where}.unicode' must be a "
                                          f"valid code point, got {_safe_repr(v)}")
                    item["unicode"] = v
                if "gid" in entry:
                    v = entry["gid"]
                    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                        raise _fail(path, f"'{where}.gid' must be a "
                                          f"non-negative integer, got {_safe_repr(v)}")
                    item["gid"] = v
                if "name" in entry:
                    item["name"] = _str(path, f"{where}.name",
                                        entry["name"])
                parsed.append(item)
            modify["glyphs"] = parsed
        if "input" in section:
            modify["input"] = resolve(
                "modify.input",
                _str(path, "modify.input", section["input"]))
        if "output" in section:
            modify["output"] = resolve(
                "modify.output",
                _str(path, "modify.output", section["output"]))
        if "mode" in section:
            modify["mode"] = _str(path, "modify.mode", section["mode"],
                                  ("keep-append", "replace"))
        if "stab_host_time" in section:
            modify["stab_host_time"] = _str(
                path, "modify.stab_host_time", section["stab_host_time"],
                ("forbid", "relocate"))
        if "allow_checksum_mismatch" in section:
            modify["allow_checksum_mismatch"] = _bool(
                path, "modify.allow_checksum_mismatch",
                section["allow_checksum_mismatch"])
        if "auto_remove_referencing_glyphs" in section:
            modify["auto_remove_referencing_glyphs"] = _bool(
                path, "modify.auto_remove_referencing_glyphs",
                section["auto_remove_referencing_glyphs"])
        if "selector_band" in section:
            value = section["selector_band"]
            if isinstance(value, bool) or not isinstance(value, int) \
                    or value < 0:
                raise _fail(path, "'modify.selector_band' must be a "
                                  "non-negative integer, got "
                                  f"{_typename(value)} {_safe_repr(value)}")
            modify["selector_band"] = value
        if "components" in section:
            comps = section["components"]
            if not isinstance(comps, dict):
                raise _fail(path, "'modify.components' must be a table "
                                  "([modify.components]), got "
                                  f"{_typename(comps)} {_safe_repr(comps)}")
            _unknown(path, "modify.components.", set(comps),
                     set(_COMPONENT_VALUES))
            modify["components"] = {
                key: _str(path, f"modify.components.{key}", value,
                          _COMPONENT_VALUES[key])
                for key, value in comps.items()}
    return {"top": top, "modify": modify}


def merge(args, cfg: dict, cli_format) -> tuple[str, dict]:
    """Apply config under CLI values on argparse namespace `args`.
    Boolean CLI flags use BooleanOptionalAction with default None,
    so --no-check etc. explicitly override a true config value.

    CLI (non-None) > config > built-in default.  Returns
    (effective profile, modify components).  [modify] input/output
    are inert under an explicit standalone profile; a CLI
    --input-font with standalone is left in place so the caller
    reports it as a usage error, as before config support.
    """
    top, modify = cfg["top"], cfg["modify"]

    def pick(cli_value, cfg_value, default):
        if cli_value is not None:
            return cli_value
        return default if cfg_value is None else cfg_value

    args.format = pick(cli_format, top.get("format"), "text")
    args.profile = pick(args.profile, top.get("profile"), "auto")
    args.outline_json = pick(getattr(args, "outline_json", None),
                             top.get("outline_json"), None)
    args.outline_font = pick(getattr(args, "outline_font", None),
                             top.get("outline_font"), None)
    args.check = pick(args.check, top.get("check"), False)
    args.quiet = pick(args.quiet, top.get("quiet"), False)
    args.verbose = pick(args.verbose, top.get("verbose"), False)
    args.mode = pick(args.mode, modify.get("mode"), "keep-append")
    args.stab_host_time = pick(args.stab_host_time,
                               modify.get("stab_host_time"), "forbid")
    args.allow_checksum_mismatch = pick(
        args.allow_checksum_mismatch,
        modify.get("allow_checksum_mismatch"), False)
    args.selector_band = pick(args.selector_band,
                              modify.get("selector_band"), None)
    args.auto_remove_referencing_glyphs = pick(
        getattr(args, "auto_remove_referencing_glyphs", None),
        modify.get("auto_remove_referencing_glyphs"), False)

    cli_input = args.input_font
    if args.profile == "auto":
        profile = "modify" if (cli_input or modify.get("input")) \
            else "standalone"
    else:
        profile = args.profile
    args.input_font = cli_input if profile == "standalone" else \
        (cli_input or modify.get("input"))
    if not args.output:
        args.output = (modify.get("output")
                       if profile == "modify" else None) \
            or top.get("output")
    return profile, modify.get("components", {}), modify.get("glyphs", [])
