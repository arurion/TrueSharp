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
(the CLI reports them as usage errors, exit 2); the messages name
the likely intended key/value when a near miss is recognizable
(case, hyphen/underscore, a key in the wrong table, a quoted
boolean/integer, ...).  A single leading UTF-8 BOM is tolerated,
as in TrueSharp sources (Windows editors add one).

Parsing uses stdlib tomllib (Python 3.11+) or the tomli backport
(declared as a conditional dependency for Python < 3.11, same API).
If neither is importable, a present/specified config file is an
explicit ConfigError; running without any config works as before.

This is not a GA / freeze / completion declaration.
"""
from __future__ import annotations

import difflib
import functools
import re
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
_GLYPH_ENTRY_KEYS = {"unicode", "name", "gid"}
_GLYPH_ENTRY_ALIASES = {"codepoint": "unicode",
                        "code_point": "unicode",
                        "codePoint": "unicode",
                        "char": "unicode",
                        "character": "unicode",
                        "cp": "unicode",
                        "glyph": "name",
                        "glyph_name": "name",
                        "glyphName": "name",
                        "glyph_id": "gid",
                        "index": "gid"}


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


@functools.lru_cache(maxsize=512)
def _normalized_key(key: str) -> str:
    # Cached (compiler169): the function is pure, and
    # _unknown re-normalized every allowed name on each
    # unknown-key error (the allowed names repeat across
    # tables and loads).  The cache is bounded, so
    # arbitrary user keys cannot grow it without limit;
    # every returned spelling is the same computation
    # as before.
    # Suggestion-only normalization: case, hyphen/space, and
    # camelCase word boundaries all fold to the snake_case
    # spelling, so a camelCase key in the wrong table
    # (selectorBand at top level, outlineJson under [modify],
    # inputFont anywhere) still names its home table instead
    # of falling through to edit distance, which finds nothing
    # across tables (compiler136).  All-caps runs stay one
    # word (FPGM -> fpgm, outlineJSON -> outline_json).
    # Acceptance is unchanged: an unknown key still fails.
    text = key.strip()
    out = []
    for i, ch in enumerate(text):
        if ch.isupper() and i and (
                text[i - 1].islower() or text[i - 1].isdigit()
                or (text[i - 1].isupper() and i + 1 < len(text)
                    and text[i + 1].islower())):
            out.append("_")
        out.append(ch)
    return "".join(out).lower().replace("-", "_").replace(" ", "_")


def _unknown(path: Path, where: str, keys: set, allowed: set,
             aliases: dict | None = None) -> None:
    for key in sorted(keys - allowed):
        # A known alias (codepoint for unicode, ...) is a surer
        # suggestion than edit distance, which finds nothing for
        # exactly those renames a user guesses from other tools.
        # A case/separator/camelCase-only variant (FORMAT,
        # FPGM, NAME, outline-json, selectorBand) is just as
        # sure, and edit distance finds nothing for the short
        # all-caps spellings (compiler135/136).
        alias = (aliases or {}).get(key)
        if not alias:
            # The key's normalized form is loop-invariant
            # (compiler150); it was recomputed for every
            # allowed name.  The exact list is unchanged.
            norm_key = _normalized_key(key)
            exact = [name for name in allowed
                     if _normalized_key(name) == norm_key]
            alias = exact[0] if len(exact) == 1 else None
        close = [alias] if alias else \
            difflib.get_close_matches(key, sorted(allowed), n=1)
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


def _choice_hint(value, choices) -> str:
    """'; did you mean ...?' for a near-miss enum value, else ''.

    The misses seen in practice are case ("JSON"), the CLI-flag
    spelling with underscores for hyphens or the reverse
    ("keep_append"), stray spaces, a unique prefix ("keep" for
    keep-append in [modify] mode), and one-letter typos.  Only a
    recognizable near miss is suggested; anything else keeps the
    plain allowed-values message byte-for-byte.

    Memoized (compiler170) through a bounded cache: the
    computation is pure, the choice tuples repeat across
    tables and loads, and the edit-distance fallback is the
    expensive part.  A non-string value keeps the plain
    message without touching the cache, and the cache is
    bounded so arbitrary user values cannot grow it
    without limit; every returned spelling is the same
    computation as before.
    """
    if not isinstance(value, str):
        return ""
    return _choice_hint_cached(
        value, choices if type(choices) is tuple
        else tuple(choices))


@functools.lru_cache(maxsize=512)
def _choice_hint_cached(value: str, choices: tuple) -> str:
    norm = value.strip().lower().replace("_", "-")
    if not norm:
        return ""
    for choice in choices:
        if norm == choice.lower().replace("_", "-"):
            return f"; did you mean '{choice}'?"
    if len(norm) >= 3:
        prefix = [c for c in choices if c.startswith(norm)]
        if len(prefix) == 1:
            return f"; did you mean '{prefix[0]}'?"
    close = difflib.get_close_matches(value, list(choices), n=1)
    return f"; did you mean '{close[0]}'?" if close else ""


def _str(path, where, value, choices=None) -> str:
    if not isinstance(value, str) or not value.strip():
        if choices is not None:
            # A non-string enum (profile = true, fpgm = 1) and
            # an empty one (profile = "") are different slips
            # from a near-miss spelling: name the quoted form
            # / the remove-the-key way back (compiler139).
            # A table/array enum is usually a dotted key
            # (profile.standalone = true) or a one-element
            # list copied from another config format, where
            # "values are quoted strings" alone does not say
            # what to remove (compiler140).
            if isinstance(value, str):
                hint = ("; remove the key to use its default, "
                        "or give one of the values above")
            elif isinstance(value, dict):
                key = where.rsplit(".", 1)[-1]
                hint = (f'; it takes one value on one line, '
                        f'e.g. {key} = "{choices[0]}" -- not '
                        "a table or dotted key")
            elif isinstance(value, list):
                key = where.rsplit(".", 1)[-1]
                hint = (f'; it takes one value, not an array, '
                        f'e.g. {key} = "{choices[0]}"')
            else:
                key = where.rsplit(".", 1)[-1]
                hint = (f'; values are quoted strings, e.g. '
                        f'{key} = "{choices[0]}"')
            raise _fail(path, f"'{where}' must be one of "
                              f"{'|'.join(choices)}, got "
                              f"{_typename(value)} "
                              f"{_safe_repr(value)}{hint}")
        hint = ""
        if isinstance(value, dict):
            hint = "; it takes a plain string, not a table"
        elif isinstance(value, list):
            hint = "; it takes a plain string, not an array"
        elif isinstance(value, str):
            # Empty/blank path: the way back to the default
            # is removing the key, as with selector_band.
            # A glyph name has no default to fall back to.
            hint = ("; give the glyph name"
                    if where.endswith(".name") else
                    "; remove the key to use its default, "
                    "or give a path")
        elif _typename(value) in ("date", "time", "datetime"):
            # An unquoted TOML date/time where a path/name
            # belongs (output = 2026-01-01).
            hint = ("; a TOML date/time is not a string -- "
                    "quote it if that text was meant")
        elif isinstance(value, (int, float, bool)):
            # output = 123 / true: the plain type message
            # does not say the value belongs in quotes
            # (compiler140).
            key = where.rsplit(".", 1)[-1]
            example = {"name": "A", "input": "input.ttf",
                       "outline_json": "glyphs.json",
                       "outline_font": "base.ttf"}.get(
                           key, "out.ttf")
            hint = (f'; it takes a quoted string, e.g. '
                    f'{key} = "{example}"')
        raise _fail(path, f"'{where}' must be a non-empty string, "
                          f"got {_typename(value)} "
                          f"{_safe_repr(value)}{hint}")
    if choices is not None and value not in choices:
        norm = value.strip().lower().replace("_", "-")
        if where == "modify.components.gasp" and \
                norm in ("keep-append", "append",
                         "append-only"):
            hint = ("; gasp supports only keep/replace "
                    "(no keep-append mode)")
        elif (where, norm) in (
                ("profile", "hint"), ("profile", "hinting")):
            # Hinting an existing font is Modify; edit
            # distance reaches neither value (compiler141).
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input), "
                    "synthesizing one is 'standalone'")
        elif where == "format" and norm in (
                "human", "plain", "console", "terminal",
                "plain-text"):
            hint = "; did you mean 'text'?"
        elif where == "profile" and norm in (
                "generate", "synthesis", "synthesize",
                "create", "new"):
            # Synthesizing a font from source is Standalone;
            # edit distance reaches none of these spellings
            # (compiler142).
            hint = ("; synthesizing a font is 'standalone' "
                    "(hinting an existing one is 'modify')")
        elif where == "format" and norm == "machine":
            hint = ("; machine-readable diagnostics are "
                    "'json'")
        elif where == "modify.stab_host_time" and norm in (
                "move", "shift"):
            hint = ("; moving the stab host time aside is "
                    "'relocate'")
        elif where == "modify.stab_host_time" and norm in (
                "allow", "permit"):
            hint = ("; allowing coexistence by relocating "
                    "is 'relocate'")
        elif where == "modify.stab_host_time" and norm in (
                "deny", "block"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.mode" and norm == "overwrite":
            hint = "; did you mean 'replace'?"
        elif norm == "append-only" and \
                "keep-append" in choices:
            # append-only is keep-append (compiler144);
            # edit distance reached neither spelling.
            hint = "; did you mean 'keep-append'?"
        elif norm == "merge" and "keep-append" in choices:
            # Merging into the kept existing instructions
            # is keep-append, as on the CLI (compiler145).
            hint = ("; did you mean 'keep-append' "
                    "(existing instructions are kept and "
                    "the new ones appended)?")
        elif where == "profile" and norm in ("edit", "patch"):
            hint = ("; editing an existing font is 'modify' "
                    "(with [modify] input), synthesizing one "
                    "is 'standalone'")
        elif where == "profile" and norm in (
                "auto-detect", "detect"):
            hint = "; did you mean 'auto'?"
        elif where == "format" and norm in (
                "ndjson", "jsonl", "json-lines"):
            # Edit distance suggested 'json', but NDJSON
            # is a different framing (compiler144).
            hint = ('; there is no NDJSON format -- '
                    'format = "json" prints one JSON '
                    'object, format = "text" is the '
                    'human-readable form')
        elif where == "modify.stab_host_time" and norm in (
                "error", "fail", "reject"):
            hint = "; did you mean 'forbid'?"
        elif norm in ("none", "null"):
            # "none" clears a value on the CLI
            # (--selector-band none); in the config the way
            # back to the default is removing the key, as
            # with selector_band itself (compiler140).
            hint = ("; there is no 'none' value here -- "
                    "remove the key to use its default")
        elif where == "profile" and norm == "default":
            hint = "; did you mean 'auto' (the default)?"
        elif where == "profile" and norm in (
                "new-font", "from-scratch"):
            # A new font is Standalone, as on the CLI
            # (compiler146).
            hint = ("; synthesizing a new font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "profile" and norm in (
                "existing", "existing-font"):
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input), "
                    "synthesizing one is 'standalone'")
        elif where == "format" and norm == "pretty-json":
            hint = "; did you mean 'json'?"
        elif where == "profile" and norm in (
                "standard", "custom"):
            # Edit distance suggested 'standalone' for
            # standard and 'auto' for custom (compiler147);
            # neither word picks a profile.
            hint = (f"; there is no {norm!r} profile -- "
                    "'auto' picks by whether [modify] input "
                    "is given, 'standalone' synthesizes a "
                    "new font, 'modify' hints an existing "
                    "one")
        elif where == "format" and norm in (
                "text-json", "json-text"):
            # Edit distance suggested 'text' for a value
            # naming both formats (compiler147).
            hint = ('; give one format -- format = "text" '
                    'is the human-readable form, format = '
                    '"json" prints one JSON object')
        elif where == "format" and norm in (
                "compact", "minified"):
            hint = ('; there is no compact format -- '
                    'format = "json" prints one indented '
                    'JSON object, format = "text" is the '
                    'human-readable form')
        elif where == "format" and norm == "pretty-text":
            hint = "; did you mean 'text'?"
        elif where == "format" and norm == "structured":
            hint = ("; structured diagnostics are 'json' "
                    "(one JSON object)")
        elif where == "modify.stab_host_time" and \
                norm == "replace":
            # Edit distance suggested 'relocate'
            # (compiler147); replace is the mode value.
            hint = ("; 'replace' is a mode value -- "
                    "stab_host_time takes 'forbid' or "
                    "'relocate'")
        elif where == "format" and norm == "pretty":
            # Ambiguous between pretty text and pretty
            # JSON; name both (compiler146).
            hint = ('; there is no pretty format -- '
                    'format = "text" is the '
                    'human-readable form, format = '
                    '"json" prints one indented JSON '
                    'object')
        elif where == "profile" and norm in (
                "modify-existing", "hinting-existing",
                "patch-existing"):
            # The -existing compounds drew the bare
            # listing, as on the CLI (compiler148).
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input), "
                    "synthesizing one is 'standalone'")
        elif where == "profile" and norm in (
                "create-font", "generate-font"):
            hint = ("; synthesizing a new font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "profile" and norm in (
                "build", "compile"):
            # Both profiles build/compile; the word
            # does not pick one (compiler148).
            hint = (f"; there is no {norm!r} profile -- "
                    "'standalone' synthesizes a new font, "
                    "'modify' hints an existing one, "
                    "'auto' picks by whether [modify] "
                    "input is given")
        elif where == "format" and \
                norm == "machine-readable":
            hint = ("; machine-readable diagnostics are "
                    "'json'")
        elif where == "format" and \
                norm == "human-readable":
            hint = "; did you mean 'text'?"
        elif where == "format" and norm == "json-pretty":
            hint = "; did you mean 'json'?"
        elif where == "format" and \
                norm == "plain-text-json":
            hint = ('; give one format -- format = '
                    '"text" is the human-readable form, '
                    'format = "json" prints one JSON '
                    'object')
        elif where == "format" and norm in (
                "verbose", "quiet"):
            # Top-level boolean keys given as a format
            # value (compiler148).
            hint = (f"; {norm!r} is a boolean key, not "
                    "a format -- format takes 'text' "
                    "or 'json'")
        elif norm == "append-keep" and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.mode" and \
                norm == "overwrite-all":
            hint = "; did you mean 'replace'?"
        elif where.startswith("modify.components.") \
                and norm == "overwrite":
            # modify.mode already names overwrite ->
            # replace; the component modes drew the
            # bare listing (compiler148).
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm == "merge":
            # Merge is keep-append for the other
            # components; gasp has no such mode
            # (compiler148).
            hint = ("; gasp supports only keep/replace "
                    "(no keep-append mode to merge "
                    "into)")
        elif where == "modify.stab_host_time" and \
                norm in ("coexist", "coexistence"):
            hint = ("; allowing coexistence by "
                    "relocating is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("warn", "warning"):
            hint = ("; there is no warn-only mode -- "
                    "'forbid' rejects the coexistence, "
                    "'relocate' allows it by moving "
                    "the host time aside")
        elif where == "profile" and norm in (
                "hint-font", "hint-existing",
                "patch-font", "edit-font"):
            # The -font/-existing compounds drew the
            # bare listing, as on the CLI (compiler149).
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input), "
                    "synthesizing one is 'standalone'")
        elif where == "profile" and norm in (
                "synthesize-font", "generate-new",
                "create-new"):
            hint = ("; synthesizing a font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "format" and \
                norm == "json-object":
            hint = "; did you mean 'json'?"
        elif where == "format" and \
                norm == "text-plain":
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "plain-json", "diagnostic",
                "diagnostics"):
            # Names both formats / neither (compiler149,
            # bare listing before).
            hint = ('; give one format -- format = '
                    '"text" is the human-readable form, '
                    'format = "json" prints one JSON '
                    'object')
        elif where == "format" and norm == "nd-json":
            # Edit distance suggested 'json', but NDJSON
            # is a different framing (compiler149, as
            # ndjson in compiler144).
            hint = ('; there is no NDJSON format -- '
                    'format = "json" prints one JSON '
                    'object, format = "text" is the '
                    'human-readable form')
        elif norm in ("append-new", "keep-existing",
                      "merge-in", "append-merge") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif norm in ("replace-existing",
                      "overwrite-existing",
                      "replace-instructions") and \
                "replace" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.stab_host_time" and \
                norm in ("move-aside", "shift-aside",
                         "allow-coexist",
                         "coexist-allow"):
            hint = ("; allowing coexistence by "
                    "relocating is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("forbid-coexist",
                         "reject-coexist",
                         "error-on-coexist"):
            hint = "; did you mean 'forbid'?"
        # compiler150: the -existing/-new-font profile
        # compounds, the -output format compounds, the
        # append-*/add-*/combine mode spellings, and the
        # moving/-host stab spellings drew the bare
        # listing, as on the CLI.  json-doc/automatic/
        # auto-mode already drew the rename suggestion
        # here, and none already names removing the key.
        elif where == "profile" and norm == \
                "edit-existing":
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input), "
                    "synthesizing one is 'standalone'")
        elif where == "profile" and norm in (
                "create-new-font", "generate-new-font",
                "synthesize-new"):
            hint = ("; synthesizing a font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "profile" and norm in (
                "build-font", "compile-font",
                "make-font"):
            hint = (f"; there is no {norm!r} profile -- "
                    "'standalone' synthesizes a new font, "
                    "'modify' hints an existing one, "
                    "'auto' picks by whether [modify] "
                    "input is given")
        elif where == "profile" and norm in (
                "in-place", "inplace"):
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input); the "
                    "input font is never overwritten -- "
                    "the 'output' key gives the output "
                    "path")
        elif where == "profile" and norm in (
                "overwrite-font", "replace-font",
                "keep-font", "append-font"):
            hint = ("; that is a mode distinction, not "
                    "a profile -- profile = \"modify\" "
                    "hints an existing font, "
                    "modify.mode picks how its "
                    "instructions are treated")
        elif where == "format" and norm in (
                "json-document", "json-output",
                "json-result", "machine-output",
                "structured-json", "object"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "text-output", "plain-output",
                "human-output", "console-output",
                "terminal-output", "structured-text"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "both", "all", "readable"):
            hint = ('; give one format -- format = '
                    '"text" is the human-readable form, '
                    'format = "json" prints one JSON '
                    'object')
        elif where == "format" and norm in (
                "array", "list", "lines",
                "line-delimited"):
            hint = ('; there is no array or '
                    'line-delimited format -- format = '
                    '"json" prints one JSON object, '
                    'format = "text" is the '
                    'human-readable form')
        elif where == "format" and norm in (
                "default", "auto"):
            hint = ("; the default format is 'text' -- "
                    "remove the key, or give 'text' or "
                    "'json'")
        elif where == "modify.components.gasp" and \
                norm in ("append-and-keep",
                         "merge-existing",
                         "append-to-existing",
                         "add-new", "insert-new",
                         "combine", "union",
                         "append-new", "keep-existing",
                         "merge-in", "append-merge"):
            # The append-*/merge spellings are
            # keep-append for the other components;
            # gasp has no such mode (compiler150;
            # append-new and kin drew the bare listing
            # here, merge already named it).
            hint = ("; gasp supports only keep/replace "
                    "(no keep-append mode)")
        elif norm in ("append-and-keep",
                      "merge-existing",
                      "append-to-existing", "add-new",
                      "insert-new", "combine",
                      "union") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.mode" and norm in (
                "both", "default", "auto"):
            hint = ("; the default mode is "
                    "'keep-append' -- remove the key, "
                    "or give 'keep-append' or 'replace'")
        elif where.startswith("modify.components.") \
                and norm in ("both", "default", "auto"):
            hint = ("; remove the key to use its "
                    "default, or give one of the "
                    "values above")
        elif norm in ("fresh", "clean", "reset",
                      "clear", "drop", "remove",
                      "delete", "strip") and \
                "keep-append" in choices:
            # A fresh/clean/drop word does not pick a
            # mode (compiler150); name both, as on the
            # CLI.  preserve/retain stay unnamed.
            hint = (f"; {norm!r} does not pick a mode "
                    "-- 'keep-append' keeps existing "
                    "instructions and appends the new "
                    "ones, 'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("fresh", "clean", "reset",
                         "clear", "drop", "remove",
                         "delete", "strip"):
            hint = (f"; {norm!r} does not pick a mode "
                    "-- gasp supports only 'keep' or "
                    "'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("moving", "shifting",
                         "move-host", "shift-host",
                         "allow-host"):
            hint = ("; allowing coexistence by "
                    "relocating is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("fail-on-coexist",
                         "error-if-coexist"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("both", "default", "auto"):
            hint = ("; the default is 'forbid' -- "
                    "remove the key, or give 'forbid' "
                    "or 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("drop", "remove", "delete",
                         "clear", "reset"):
            hint = (f"; {norm!r} does not pick a stab "
                    "host-time mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' allows "
                    "it by moving the host time aside")
        # compiler151: current/original font, outline,
        # guess/infer/smart, both/either/any, silent, and
        # stab preserve drew the bare listing, as on the
        # CLI.  keep/preserve mode words stay unnamed.
        elif where == "profile" and norm in (
                "current", "original"):
            hint = ("; hinting an existing font is "
                    "'modify' (with [modify] input), "
                    "synthesizing one is 'standalone'")
        elif where == "profile" and norm == "outline":
            hint = ("; outline is an input, not a "
                    "profile -- 'outline_json'/"
                    "'outline_font' borrow outlines in "
                    "Standalone, profile = \"modify\" "
                    "hints an existing font")
        elif where == "profile" and norm in (
                "guess", "infer", "smart"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "both", "either", "any"):
            hint = ("; give one profile -- 'auto' picks "
                    "by whether [modify] input is given, "
                    "'standalone' synthesizes a new font, "
                    "'modify' hints an existing one")
        elif where == "format" and norm == "silent":
            hint = ("; silent is not a format -- 'quiet' "
                    "suppresses only the success summary "
                    "and format takes 'text' or 'json'")
        elif where == "modify.stab_host_time" and \
                norm == "preserve":
            hint = ("; 'preserve' does not pick a stab "
                    "host-time mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' allows "
                    "it by moving the host time aside")
        # compiler152: synthesized/fresh/scratch/
        # blank/empty profile, JSON5/JSONC and report/
        # tabular/document format, convert/rebuild
        # profile, and discard/wipe mode words drew the
        # bare listing, as on the CLI.  keep/preserve/
        # retain mode words and stab ignore stay unnamed
        # (compiler150 plain pin).
        elif where == "profile" and norm in (
                "synthesized", "fresh", "scratch",
                "blank", "empty"):
            hint = ("; synthesizing a font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "format" and norm in (
                "json5", "jsonc"):
            hint = ('; there is no JSON5/JSONC format '
                    '-- format = "json" prints one '
                    'strict-JSON object, format = '
                    '"text" is the human-readable form')
        elif where == "format" and norm in (
                "sarif", "junit", "tap"):
            hint = (f"; there is no {norm!r} report "
                    'format -- format = "json" prints '
                    'one JSON object, format = "text" '
                    'is the human-readable form')
        elif where == "format" and norm in (
                "csv", "tsv", "html", "markdown",
                "md", "xml", "toml", "ini"):
            hint = (f"; there is no {norm!r} format "
                    '-- format = "text" is the '
                    'human-readable form, format = '
                    '"json" prints one JSON object')
        elif where == "profile" and norm in (
                "convert", "transform", "rebuild",
                "regenerate", "recompile", "make"):
            hint = (f"; there is no {norm!r} profile "
                    "-- 'standalone' synthesizes a new "
                    "font, 'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given")
        elif norm in ("discard", "wipe", "purge",
                      "scrub") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick a mode "
                    "-- 'keep-append' keeps existing "
                    "instructions and appends the new "
                    "ones, 'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("discard", "wipe", "purge",
                         "scrub"):
            hint = (f"; {norm!r} does not pick a mode "
                    "-- gasp supports only 'keep' or "
                    "'replace'")
        # compiler153: author/design/draw profile
        # (author was mis-suggested as 'auto'),
        # update/upgrade profile, fix/repair profile,
        # font-container and verbosity format words,
        # insert/add mode words (gasp included), and
        # accept/separate/share stab words drew the
        # bare listing, as on the CLI.  keep/preserve/
        # retain mode words and stab ignore/tolerate
        # stay unnamed.
        elif where == "profile" and norm in (
                "author", "design", "draw"):
            hint = ("; authoring a font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "profile" and norm in (
                "update", "upgrade"):
            hint = ("; updating an existing font is "
                    "'modify' (synthesizing one is "
                    "'standalone')")
        elif where == "profile" and norm in (
                "fix", "repair"):
            hint = (f"; there is no {norm!r} profile "
                    "-- 'standalone' synthesizes a new "
                    "font, 'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given")
        elif where == "format" and norm in (
                "ttf", "otf", "woff", "woff2", "font",
                "binary"):
            hint = (f"; {norm!r} is not a diagnostic "
                    'format -- format = "text" or '
                    '"json" picks the diagnostic '
                    "format and the output is always "
                    "TrueType bytes")
        elif where == "format" and norm in (
                "detailed", "summary", "full", "short",
                "long", "errors", "warnings"):
            hint = (f"; {norm!r} is not a format -- "
                    'format = "text" or "json" picks '
                    "the diagnostic format, 'verbose'/"
                    "'quiet' adjust how much is shown")
        elif norm in ("insert", "add", "update",
                      "patch", "edit") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick a mode "
                    "-- 'keep-append' keeps existing "
                    "instructions and appends the new "
                    "ones, 'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("insert", "add", "update",
                         "patch", "edit"):
            hint = (f"; {norm!r} does not pick a mode "
                    "-- gasp supports only 'keep' or "
                    "'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("accept", "separate", "share"):
            hint = (f"; {norm!r} does not pick a stab "
                    "host-time mode -- 'forbid' "
                    "rejects the coexistence, "
                    "'relocate' allows it by moving "
                    "the host time aside")
        # compiler154: authoring/designing/drawing
        # profile (authoring was mis-suggested as
        # 'auto'), update/retouch profile,
        # compose/typeset/layout/shape profile
        # (layout was mis-suggested as 'auto'),
        # log/report and color/encoding format
        # words, substitute mode (gasp included),
        # swap/inject mode words (splice was
        # mis-suggested as 'replace'; gasp
        # included), and displace/bump stab words
        # drew the bare listing, as on the CLI.
        # keep/preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "authoring", "designing", "drawing"):
            hint = ("; authoring a font is "
                    "'standalone' (hinting an existing "
                    "one is 'modify')")
        elif where == "profile" and norm in (
                "update-existing", "upgrade-existing",
                "retouch", "revise"):
            hint = ("; updating an existing font is "
                    "'modify' (synthesizing one is "
                    "'standalone')")
        elif where == "profile" and norm in (
                "compose", "typeset", "layout",
                "shape"):
            hint = (f"; there is no {norm!r} profile "
                    "-- 'standalone' synthesizes a new "
                    "font, 'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given")
        elif where == "format" and norm in (
                "log", "report", "table", "tree",
                "graph"):
            hint = (f"; {norm!r} is not a diagnostic "
                    'format -- format = "text" or '
                    '"json" picks the diagnostic '
                    "format")
        elif where == "format" and norm in (
                "color", "colour", "ansi", "unicode",
                "utf8", "ascii"):
            hint = (f"; {norm!r} is not a format -- "
                    "diagnostics are plain text and "
                    'format = "text" or "json" picks '
                    "the diagnostic format")
        elif norm == "substitute" and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm == "substitute":
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' or "
                    "'replace')")
        elif norm in ("swap", "exchange", "inject",
                      "embed", "splice", "graft",
                      "layer", "stack") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick a mode "
                    "-- 'keep-append' keeps existing "
                    "instructions and appends the new "
                    "ones, 'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("swap", "exchange", "inject",
                         "embed", "splice", "graft",
                         "layer", "stack"):
            hint = (f"; {norm!r} does not pick a mode "
                    "-- gasp supports only 'keep' or "
                    "'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("displace", "evict", "bump",
                         "nudge", "move-time",
                         "shift-time",
                         "allow-host-time",
                         "coexist-ok"):
            hint = ("; moving the stab host time "
                    "aside is 'relocate'")
        # compiler155: hinting/automatic/detect/guess
        # -font profile compounds, render/rasterize/
        # subset/instantiate/compose-font profile,
        # stream and log-level format words, prepend/
        # overwrite-instructions/keep-all/append-
        # existing mode words (gasp included where it
        # applies; keep-all already suggested
        # 'keep-append'/'keep' by edit distance), and
        # prohibit/disallow/prevent/forbid-coexistence/
        # shift-host-time/move-host-time/yield/defer
        # stab words drew the bare listing, as on the
        # CLI.  keep/preserve/retain mode words and
        # stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm == \
                "hinting-font":
            hint = ("; hinting an existing font is "
                    "'modify' (synthesizing one is "
                    "'standalone')")
        elif where == "profile" and norm in (
                "automatic-font", "detect-font",
                "guess-font"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "render", "rasterize", "subset",
                "instantiate", "compose-font"):
            hint = (f"; there is no {norm!r} profile "
                    "-- 'standalone' synthesizes a new "
                    "font, 'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given")
        elif where == "format" and norm == "stream":
            hint = ("; 'stream' is not a diagnostic "
                    'format -- format = "text" or '
                    '"json" picks the diagnostic '
                    "format")
        elif where == "format" and norm in (
                "debug", "trace", "info", "warn",
                "error", "fatal"):
            hint = (f"; {norm!r} is not a format -- "
                    'format = "text" or "json" picks '
                    "the diagnostic format, 'verbose'/"
                    "'quiet' adjust how much is shown")
        elif norm == "prepend" and \
                "keep-append" in choices:
            hint = ("; 'prepend' does not pick a mode "
                    "-- 'keep-append' keeps existing "
                    "instructions and appends the new "
                    "ones, 'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm == "prepend":
            hint = ("; 'prepend' does not pick a mode "
                    "-- gasp supports only 'keep' or "
                    "'replace'")
        elif norm == "overwrite-instructions" and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm == "overwrite-instructions":
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' or "
                    "'replace')")
        elif norm == "append-existing" and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm == "append-existing":
            hint = ("; gasp supports only keep/replace "
                    "(no keep-append mode)")
        elif where == "modify.stab_host_time" and \
                norm in ("prohibit", "disallow",
                         "prevent",
                         "forbid-coexistence"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("shift-host-time",
                         "move-host-time"):
            hint = ("; moving the stab host time "
                    "aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("yield", "defer"):
            hint = (f"; {norm!r} does not pick a stab "
                    "host-time mode -- 'forbid' "
                    "rejects the coexistence, "
                    "'relocate' allows it by moving "
                    "the host time aside")
        # compiler156: the -font profile compounds,
        # human/diagnostic-text and machine/
        # diagnostic-json format, append-to-font /
        # substitute-instructions / overwrite-mode
        # mode words (gasp included where it
        # applies), ban/block/prohibit-coexistence
        # and displace/evict-host-time stab words,
        # and proof/preview/validate profile,
        # stream-json/preview/proof format, lock/
        # freeze mode, and alert/notify/warn-only
        # stab words drew the bare listing, as on
        # the CLI.  keep/preserve/retain mode
        # words and stab ignore/tolerate stay
        # unnamed.
        elif where == "profile" and norm in (
                "author-font", "design-font",
                "draw-font", "build-new-font",
                "make-new-font"):
            hint = ("; authoring a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "update-font", "upgrade-font",
                "retouch-font", "revise-font",
                "hint-existing-font"):
            hint = ("; updating an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "infer-font", "smart-font"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "proof", "preview", "validate",
                "check-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "human-text", "diagnostic-text"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "machine-json", "diagnostic-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and \
                norm == "stream-json":
            hint = ('; there is no stream-json '
                    'format -- format = "json" '
                    'prints one JSON object, '
                    'format = "text" is the '
                    'human-readable form')
        elif where == "format" and norm in (
                "preview", "proof"):
            hint = (f"; {norm!r} is not a "
                    'diagnostic format -- format '
                    '= "text" or "json" picks '
                    "the diagnostic format")
        elif norm == "append-to-font" and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm == "append-to-font":
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("substitute-instructions",
                      "overwrite-mode") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("substitute-instructions",
                         "overwrite-mode"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("lock", "freeze") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("lock", "freeze"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("ban-coexistence",
                         "block-coexistence",
                         "prohibit-coexistence"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("displace-host-time",
                         "evict-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("alert", "notify",
                         "warn-only"):
            hint = ("; there is no warn-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler157: the -font profile compounds,
        # readable/console-text and single/indented-
        # json format, append/supersede-instructions
        # mode words (gasp included where it
        # applies), reject/refuse-coexistence and
        # move/shift-host-time-aside stab words, and
        # inspect/audit/report profile, compact-json/
        # json-array format, merge-instructions/pin/
        # seal mode, and caution/log-only stab words
        # drew the bare listing, as on the CLI.
        # keep/preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "produce-font", "fresh-font",
                "craft-font", "compose-new-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "fix-font", "tweak-font",
                "adjust-font"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "choose-font", "decide-font",
                "auto-font"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "inspect", "audit", "inspect-font",
                "audit-font", "report-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "readable-text", "console-text"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "single-json", "indented-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "compact-json", "json-array"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm == "append-instructions" and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm == "append-instructions":
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm == "supersede-instructions" and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm == "supersede-instructions":
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("merge-instructions", "pin",
                      "seal") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("merge-instructions", "pin",
                         "seal"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("reject-coexistence",
                         "refuse-coexistence"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("move-host-time-aside",
                         "shift-host-time-aside"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("caution", "log-only"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler158: the -font/-existing profile
        # compounds, the -diagnostics/single-object
        # format words, add/insert/append-all and
        # swap/discard-existing mode words (gasp
        # included where it applies), bar/veto/
        # prevent-coexistence and bump/nudge/yield-
        # host-time stab words, and examine/analyze/
        # report/verify profile, minified-json/
        # array-json/json-list format, combine-
        # instructions/consolidate/guard/protect
        # mode, and note/record/flag-only stab words
        # drew the bare listing, as on the CLI.
        # keep/preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "craft-new-font", "produce-new-font",
                "create-fresh-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "fix-existing-font", "tweak-existing",
                "adjust-existing", "repair-font",
                "mend-font"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "pick-font", "select-font",
                "choose-profile", "auto-select",
                "auto-pick"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "examine", "examine-font", "analyze",
                "analyze-font", "report",
                "verify-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "readable-diagnostics",
                "human-diagnostics",
                "text-diagnostics"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "json-diagnostics", "single-object"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "minified-json", "array-json",
                "json-list"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("add-instructions",
                      "insert-instructions",
                      "append-all") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("add-instructions",
                         "insert-instructions",
                         "append-all"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("swap-instructions",
                      "discard-existing") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("swap-instructions",
                         "discard-existing"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("combine-instructions",
                      "consolidate", "guard",
                      "protect") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("combine-instructions",
                         "consolidate", "guard",
                         "protect"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("bar-coexistence",
                         "veto-coexistence",
                         "prevent-coexistence"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("bump-host-time",
                         "nudge-host-time",
                         "yield-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("note-only", "record-only",
                         "flag-only"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler159: the -fresh/-existing/-profile
        # compounds, the plain/console/terminal-
        # diagnostics and structured-diagnostics/
        # object-json format words, add-new/insert-
        # all/append-everything and overwrite/
        # substitute-everything/all mode words (gasp
        # included where it applies), exclude/
        # disallow-coexistence, reject-host-time and
        # push/slide/pull-host-time stab words, and
        # review/diagnose/validate/check-only
        # profile, newline-json/json-stream/
        # streaming-json format, merge-all/
        # consolidate-instructions/shield/safeguard
        # mode, and trace/report/log-only stab words
        # drew the bare listing, as on the CLI.
        # keep/preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "make-fresh-font", "build-fresh-font",
                "compose-fresh-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "mend-existing", "repair-existing",
                "restore-font"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "select-profile", "pick-profile",
                "decide-profile", "detect-profile"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "review", "review-font", "diagnose",
                "diagnose-font", "validate-font",
                "check-only"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "plain-diagnostics",
                "console-diagnostics",
                "terminal-diagnostics"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "structured-diagnostics", "object-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "newline-json", "json-stream",
                "streaming-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("add-new-instructions",
                      "insert-all",
                      "append-everything") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("add-new-instructions",
                         "insert-all",
                         "append-everything"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("overwrite-everything",
                      "substitute-all") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("overwrite-everything",
                         "substitute-all"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("merge-all",
                      "consolidate-instructions",
                      "shield", "safeguard") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("merge-all",
                         "consolidate-instructions",
                         "shield", "safeguard"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("exclude-coexistence",
                         "disallow-coexistence",
                         "reject-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("push-host-time",
                         "slide-host-time",
                         "pull-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("trace-only", "report-only",
                         "log-coexistence"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler160: the assemble/fabricate/
        # originate, refurbish/overhaul/rework, and
        # resolve/determine/infer-profile compounds,
        # the narrative/prose/written-diagnostics and
        # payload/record/document-json format words,
        # add-fresh/insert-fresh/append-fresh and
        # overwrite-all-instructions/substitute-
        # everything/displace mode words (gasp
        # included where it applies), exclude/
        # disallow/bar-host-time and defer/postpone/
        # reschedule-host-time stab words, and
        # verify/scrutinize/appraise/assess profile,
        # json-per-line/streamed/chunked-json format,
        # unify/fuse/amalgamate/blend mode, and
        # observe/watch/monitor-only stab words drew
        # the bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "assemble-fresh-font", "fabricate-font",
                "originate-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "refurbish-existing", "overhaul-font",
                "rework-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "resolve-profile", "determine-profile",
                "infer-profile"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "verify", "scrutinize",
                "scrutinize-font", "appraise",
                "appraise-font", "assess"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "narrative-diagnostics",
                "prose-diagnostics",
                "written-diagnostics"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "payload-json", "record-json",
                "document-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "json-per-line", "streamed-json",
                "chunked-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("add-fresh-instructions",
                      "insert-fresh",
                      "append-fresh-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("add-fresh-instructions",
                         "insert-fresh",
                         "append-fresh-instructions"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("overwrite-all-instructions",
                      "substitute-everything",
                      "displace-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("overwrite-all-instructions",
                         "substitute-everything",
                         "displace-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("unify-instructions",
                      "fuse-instructions",
                      "amalgamate-instructions",
                      "blend-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("unify-instructions",
                         "fuse-instructions",
                         "amalgamate-instructions",
                         "blend-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("exclude-host-time",
                         "disallow-host-time",
                         "bar-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("defer-host-time",
                         "postpone-host-time",
                         "reschedule-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("observe-only", "watch-only",
                         "monitor-coexistence"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler161: the construct/fashion/devise,
        # touch-up/fix/revamp-existing, and deduce/
        # guess/sniff-profile compounds, the summary/
        # report/display-diagnostics and summary/
        # result/output-json format words, append-new/
        # insert-new/add-extra and replace-all-
        # instructions/swap-all/clear-and-replace mode
        # words (gasp included where it applies),
        # prevent/prohibit/veto-host-time and transfer/
        # carry/haul-host-time stab words, and
        # evaluate/rate/grade/judge-font profile,
        # line-delimited/batched/paginated-json format,
        # meld/join/knit/weave mode, and log-host-time/
        # alert/notify-only stab words drew the bare
        # listing, as on the CLI.  preserve/retain mode
        # words and stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "construct-font", "fashion-font",
                "devise-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "touch-up-existing", "fix-existing",
                "revamp-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "deduce-profile", "guess-profile",
                "sniff-profile"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "evaluate-font", "rate-font",
                "grade-font", "judge-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "summary-diagnostics",
                "report-diagnostics",
                "display-diagnostics"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "summary-json", "result-json",
                "output-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "line-delimited-json", "batched-json",
                "paginated-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-new-instructions",
                      "insert-new-instructions",
                      "add-extra-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-new-instructions",
                         "insert-new-instructions",
                         "add-extra-instructions"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("replace-all-instructions",
                      "swap-all-instructions",
                      "clear-and-replace") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("replace-all-instructions",
                         "swap-all-instructions",
                         "clear-and-replace"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("meld-instructions",
                      "join-instructions",
                      "knit-instructions",
                      "weave-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("meld-instructions",
                         "join-instructions",
                         "knit-instructions",
                         "weave-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("prevent-host-time",
                         "prohibit-host-time",
                         "veto-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("transfer-host-time",
                         "carry-host-time",
                         "haul-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("log-host-time", "alert-only",
                         "notify-only"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler162: the synthesize-new/draft/
        # prototype-font, polish/refine/improve-
        # existing, and determine/infer/guess-mode
        # compounds, the textual-diagnostics/prose/
        # narrative-report and machine-readable-
        # json/structured-output/json-report format
        # words, retain-and-append/add-to-existing/
        # insert-into-existing and discard-and-
        # replace/substitute/swap-existing mode
        # words (gasp included where it applies),
        # ban/block/stop-host-time and offset/
        # reposition/sidestep-host-time stab words,
        # and analyse/test/score/rank-font profile,
        # incremental/framed/enveloped-json format,
        # merge-all/combine-all/unite/coalesce mode,
        # and warn/report/record-host-time stab
        # words drew the bare listing, as on the
        # CLI.  preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "synthesize-new-font", "draft-font",
                "prototype-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "polish-existing", "refine-existing",
                "improve-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "determine-mode", "infer-mode",
                "guess-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "analyse-font", "test-font",
                "score-font", "rank-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "textual-diagnostics", "prose-report",
                "narrative-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "machine-readable-json",
                "structured-output", "json-report"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "incremental-json", "framed-json",
                "enveloped-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("retain-and-append",
                      "add-to-existing",
                      "insert-into-existing") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("retain-and-append",
                         "add-to-existing",
                         "insert-into-existing"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("discard-and-replace",
                      "substitute-existing",
                      "swap-existing") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("discard-and-replace",
                         "substitute-existing",
                         "swap-existing"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("merge-all-instructions",
                      "combine-all-instructions",
                      "unite-instructions",
                      "coalesce-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("merge-all-instructions",
                         "combine-all-instructions",
                         "unite-instructions",
                         "coalesce-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("ban-host-time",
                         "block-host-time",
                         "stop-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("offset-host-time",
                         "reposition-host-time",
                         "sidestep-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("warn-host-time",
                         "report-host-time",
                         "record-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler163: the original/virgin/pristine-
        # font, enhance/better/strengthen-existing,
        # and choose/pick/resolve-mode compounds, the
        # textual/readable/sentence-report and
        # structured-report/encoded/serialized-json
        # format words, preserve-and-append/keep-and-
        # add/append-to-keep and drop-and-replace/
        # supplant-existing/purge-and-replace mode
        # words (gasp included where it applies),
        # outlaw/refuse/criminalize-host-time and
        # transport/shuttle/ferry-host-time stab
        # words, and survey/vet/assess/gauge-font
        # profile, buffered/windowed/segmented-json
        # format, homogenize/intermix/commingle/
        # intermingle mode, and note/trace/audit-
        # host-time stab words drew the bare listing,
        # as on the CLI.  preserve/retain mode words
        # and stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "original-font", "virgin-font",
                "pristine-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "enhance-existing", "better-existing",
                "strengthen-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "choose-mode", "pick-mode",
                "resolve-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "survey-font", "vet-font",
                "assess-font", "gauge-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "textual-report", "readable-report",
                "sentence-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "structured-report", "encoded-json",
                "serialized-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "buffered-json", "windowed-json",
                "segmented-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("preserve-and-append",
                      "keep-and-add",
                      "append-to-keep") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("preserve-and-append",
                         "keep-and-add",
                         "append-to-keep"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("drop-and-replace",
                      "supplant-existing",
                      "purge-and-replace") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("drop-and-replace",
                         "supplant-existing",
                         "purge-and-replace"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("homogenize-instructions",
                      "intermix-instructions",
                      "commingle-instructions",
                      "intermingle-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("homogenize-instructions",
                         "intermix-instructions",
                         "commingle-instructions",
                         "intermingle-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("outlaw-host-time",
                         "refuse-host-time",
                         "criminalize-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("transport-host-time",
                         "shuttle-host-time",
                         "ferry-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("note-host-time",
                         "trace-host-time",
                         "audit-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler164: the untouched/raw/
        # unmodified-font, revise/retouch/amend-
        # existing, and elect/select/decide-mode
        # compounds, the plain/human/human-
        # readable-report and computer-readable-
        # json/encoded-report/machine-readable-
        # report format words, add-and-keep/
        # append-keeping/hold-and-append and
        # erase/remove/delete-and-replace mode
        # words (gasp included where it applies),
        # proscribe/interdict/embargo-host-time
        # and deport/exile/banish-host-time stab
        # words, and probe/scan/study/peruse-font
        # profile, paged/entry/ndjson-json
        # format, harmonize/synthesize/
        # interweave/entwine mode, and flag/mark/
        # annotate-host-time stab words drew the
        # bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "untouched-font", "raw-font",
                "unmodified-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "revise-existing", "retouch-existing",
                "amend-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "elect-mode", "select-mode",
                "decide-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "probe-font", "scan-font",
                "study-font", "peruse-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "plain-report", "human-report",
                "human-readable-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "computer-readable-json",
                "encoded-report",
                "machine-readable-report"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "paged-json", "entry-json",
                "ndjson-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("add-and-keep",
                      "append-keeping",
                      "hold-and-append") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("add-and-keep",
                         "append-keeping",
                         "hold-and-append"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("erase-and-replace",
                      "remove-and-replace",
                      "delete-and-replace") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("erase-and-replace",
                         "remove-and-replace",
                         "delete-and-replace"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("harmonize-instructions",
                      "synthesize-instructions",
                      "interweave-instructions",
                      "entwine-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("harmonize-instructions",
                         "synthesize-instructions",
                         "interweave-instructions",
                         "entwine-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("proscribe-host-time",
                         "interdict-host-time",
                         "embargo-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("deport-host-time",
                         "exile-host-time",
                         "banish-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("flag-host-time",
                         "mark-host-time",
                         "annotate-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler165: the blank/scratch/empty-
        # font, alter/transform/adapt-existing,
        # and automatic/default/chosen-mode
        # compounds, the plain-text/written/
        # verbal-report and parseable/coded-json/
        # serialized-report format words, append-
        # preserving/append-without-removing/add-
        # without-deleting and overwrite-and-
        # replace/overwrite-existing-instructions/
        # substitute-new-instructions mode words
        # (gasp included where it applies),
        # enjoin/restrain/suppress-host-time and
        # rehome/resettle/transplant-host-time
        # stab words, and peek/glance/browse/view-
        # font profile, chunk/batch/packet-json
        # format, reconcile/integrate/intertwine/
        # braid mode, and catalog/register/
        # document-host-time stab words drew the
        # bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "blank-font", "scratch-font",
                "empty-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "alter-existing", "transform-existing",
                "adapt-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "automatic-mode", "default-mode",
                "chosen-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "peek-font", "glance-font",
                "browse-font", "view-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "plain-text-report", "written-report",
                "verbal-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "parseable-json", "coded-json",
                "serialized-report"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "chunk-json", "batch-json",
                "packet-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-preserving",
                      "append-without-removing",
                      "add-without-deleting") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-preserving",
                         "append-without-removing",
                         "add-without-deleting"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("overwrite-and-replace",
                      "overwrite-existing-instructions",
                      "substitute-new-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("overwrite-and-replace",
                         "overwrite-existing-instructions",
                         "substitute-new-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("reconcile-instructions",
                      "integrate-instructions",
                      "intertwine-instructions",
                      "braid-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("reconcile-instructions",
                         "integrate-instructions",
                         "intertwine-instructions",
                         "braid-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("enjoin-host-time",
                         "restrain-host-time",
                         "suppress-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("rehome-host-time",
                         "resettle-host-time",
                         "transplant-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("catalog-host-time",
                         "register-host-time",
                         "document-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler166: the initial/newborn/seed-
        # font, overhaul/retool/renovate-existing,
        # and inferred/deduced/detected-mode
        # compounds, the paragraph/document/story-
        # report and nested/field/schema-json
        # format words, append-and-preserve/
        # preserve-then-append/guard-and-append
        # and swap-out/exchange/eject-instructions
        # mode words (gasp included where it
        # applies), deny/decline/shun-host-time
        # and convey/deliver/dispatch-host-time
        # stab words, and look/watch/observe/
        # preview-font profile, sequence/frame/
        # segment-json format, link/connect/
        # attach/bind mode, and track/observe/
        # watch-host-time stab words drew the
        # bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "initial-font", "newborn-font",
                "seed-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "overhaul-existing", "retool-existing",
                "renovate-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "inferred-mode", "deduced-mode",
                "detected-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "look-font", "watch-font",
                "observe-font", "preview-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "paragraph-report", "document-report",
                "story-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "nested-json", "field-json",
                "schema-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "sequence-json", "frame-json",
                "segment-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-preserve",
                      "preserve-then-append",
                      "guard-and-append") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-preserve",
                         "preserve-then-append",
                         "guard-and-append"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("swap-out-instructions",
                      "exchange-instructions",
                      "eject-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("swap-out-instructions",
                         "exchange-instructions",
                         "eject-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("link-instructions",
                      "connect-instructions",
                      "attach-instructions",
                      "bind-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("link-instructions",
                         "connect-instructions",
                         "attach-instructions",
                         "bind-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("deny-host-time",
                         "decline-host-time",
                         "shun-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("convey-host-time",
                         "deliver-host-time",
                         "dispatch-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("track-host-time",
                         "observe-host-time",
                         "watch-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler167: the debut/maiden/premiere-
        # font, restore/rejuvenate/modernize-
        # existing, and presumed/supposed/assumed-
        # mode compounds, the essay/memoir/
        # chronicle-report and braced/curly/
        # quoted-json format words, append-and-
        # retain/retain-then-append/safeguard-
        # and-append and supplant/oust/evict-
        # instructions mode words (gasp included
        # where it applies), preclude/thwart/
        # forestall-host-time and oust/dislodge/
        # uproot-host-time stab words, and
        # behold/witness/regard/contemplate-font
        # profile, parcel/bundle/crate-json
        # format, weld/splice/graft/stitch mode,
        # and monitor/tally/ledger-host-time
        # stab words drew the bare listing, as
        # on the CLI.  preserve/retain mode
        # words and stab ignore/tolerate stay
        # unnamed.
        elif where == "profile" and norm in (
                "debut-font", "maiden-font",
                "premiere-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "restore-existing", "rejuvenate-existing",
                "modernize-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "presumed-mode", "supposed-mode",
                "assumed-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "behold-font", "witness-font",
                "regard-font", "contemplate-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "essay-report", "memoir-report",
                "chronicle-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "braced-json", "curly-json",
                "quoted-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "parcel-json", "bundle-json",
                "crate-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-retain",
                      "retain-then-append",
                      "safeguard-and-append") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-retain",
                         "retain-then-append",
                         "safeguard-and-append"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("supplant-instructions",
                      "oust-instructions",
                      "evict-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("supplant-instructions",
                         "oust-instructions",
                         "evict-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("weld-instructions",
                      "splice-instructions",
                      "graft-instructions",
                      "stitch-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("weld-instructions",
                         "splice-instructions",
                         "graft-instructions",
                         "stitch-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("preclude-host-time",
                         "thwart-host-time",
                         "forestall-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("oust-host-time",
                         "dislodge-host-time",
                         "uproot-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("monitor-host-time",
                         "tally-host-time",
                         "ledger-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler168: the inaugural/opening/
        # launching-font, remodel/refresh/renew-
        # existing, and conjectured/hypothesized/
        # surmised-mode compounds, the diary/
        # logbook/journal-report and bracketed/
        # enclosed/delimited-json format words,
        # append-and-hold/hold-then-append/shield-
        # and-append and banish/expel/override-
        # instructions mode words (gasp included
        # where it applies), hinder/impede/
        # obstruct-host-time and budge/drag/lift-
        # host-time stab words, and gaze/stare/
        # peer/squint-font profile, package/carton/
        # trunk-json format, couple/fasten/rivet/
        # bolt mode, and inspect/review/archive-
        # host-time stab words drew the bare
        # listing, as on the CLI.  preserve/retain
        # mode words and stab ignore/tolerate stay
        # unnamed.
        elif where == "profile" and norm in (
                "inaugural-font", "opening-font",
                "launching-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "remodel-existing", "refresh-existing",
                "renew-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "conjectured-mode", "hypothesized-mode",
                "surmised-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "gaze-font", "stare-font",
                "peer-font", "squint-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "diary-report", "logbook-report",
                "journal-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "bracketed-json", "enclosed-json",
                "delimited-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "package-json", "carton-json",
                "trunk-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-hold",
                      "hold-then-append",
                      "shield-and-append") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-hold",
                         "hold-then-append",
                         "shield-and-append"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("banish-instructions",
                      "expel-instructions",
                      "override-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("banish-instructions",
                         "expel-instructions",
                         "override-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("couple-instructions",
                      "fasten-instructions",
                      "rivet-instructions",
                      "bolt-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("couple-instructions",
                         "fasten-instructions",
                         "rivet-instructions",
                         "bolt-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("hinder-host-time",
                         "impede-host-time",
                         "obstruct-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("budge-host-time",
                         "drag-host-time",
                         "lift-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("inspect-host-time",
                         "review-host-time",
                         "archive-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler169: the founding/originating/
        # nascent-font, refashion/reshape/reconfigure-
        # existing, and reckoned/deemed/judged-mode
        # compounds, the bulletin/gazette/newsletter-
        # report and sheathed/cased/boxed-json format
        # words, append-and-carry/carry-then-append/
        # escort-and-append and unseat/dethrone/depose-
        # instructions mode words (gasp included
        # where it applies), quash/stifle/muzzle-
        # host-time and cart/tote/lug-host-time stab
        # words, and glimpse/blink/wink/gawk-font
        # profile, satchel/valise/hamper-json format,
        # clasp/latch/hook/pin mode, and survey/
        # census/inventory-host-time stab words drew
        # the bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "founding-font", "originating-font",
                "nascent-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "refashion-existing", "reshape-existing",
                "reconfigure-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "reckoned-mode", "deemed-mode",
                "judged-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "glimpse-font", "blink-font",
                "wink-font", "gawk-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "bulletin-report", "gazette-report",
                "newsletter-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "sheathed-json", "cased-json",
                "boxed-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "satchel-json", "valise-json",
                "hamper-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-carry",
                      "carry-then-append",
                      "escort-and-append") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-carry",
                         "carry-then-append",
                         "escort-and-append"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("unseat-instructions",
                      "dethrone-instructions",
                      "depose-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("unseat-instructions",
                         "dethrone-instructions",
                         "depose-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("clasp-instructions",
                      "latch-instructions",
                      "hook-instructions",
                      "pin-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("clasp-instructions",
                         "latch-instructions",
                         "hook-instructions",
                         "pin-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("quash-host-time",
                         "stifle-host-time",
                         "muzzle-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("cart-host-time",
                         "tote-host-time",
                         "lug-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("survey-host-time",
                         "census-host-time",
                         "inventory-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler170: the establishing/instituting/
        # commencing-font, retrofit/recondition/
        # repurpose-existing, and guessed/estimating/
        # approximating-mode compounds, the annals/
        # digest/ledger-report and wrapped/packaged/
        # sleeved-json format words, append-and-grip/
        # grip-then-append/append-and-clutch and
        # exile/deport/remove-instructions mode words
        # (gasp included where it applies), crush/
        # squash/smother-host-time and wheel/roll/
        # trundle-host-time stab words, and peep/
        # ogle/gape/leer-font profile, pouch/duffel/
        # rucksack-json format, buckle/staple/screw/
        # nail mode, and recount/examine/peruse-
        # host-time stab words drew the bare listing,
        # as on the CLI.  preserve/retain mode words
        # and stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "establishing-font", "instituting-font",
                "commencing-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "retrofit-existing",
                "recondition-existing",
                "repurpose-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "guessed-mode", "estimating-mode",
                "approximating-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "peep-font", "ogle-font",
                "gape-font", "leer-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "annals-report", "digest-report",
                "ledger-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "wrapped-json", "packaged-json",
                "sleeved-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "pouch-json", "duffel-json",
                "rucksack-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-grip",
                      "grip-then-append",
                      "append-and-clutch") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-grip",
                         "grip-then-append",
                         "append-and-clutch"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("exile-instructions",
                      "deport-instructions",
                      "remove-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("exile-instructions",
                         "deport-instructions",
                         "remove-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("buckle-instructions",
                      "staple-instructions",
                      "screw-instructions",
                      "nail-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("buckle-instructions",
                         "staple-instructions",
                         "screw-instructions",
                         "nail-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("crush-host-time",
                         "squash-host-time",
                         "smother-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("wheel-host-time",
                         "roll-host-time",
                         "trundle-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("recount-host-time",
                         "examine-host-time",
                         "peruse-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler171: the inaugurating/debuting/
        # unveiling-font, recalibrate/realign/
        # readjust-existing, and postulated/
        # theorized/speculated-mode compounds, the
        # almanac/yearbook/scrapbook-report and
        # bundled/encased/crated-json format words,
        # append-and-secure/append-and-anchor/
        # append-and-tether and dislodge/uproot/
        # expunge-instructions mode words (gasp
        # included where it applies), quell/subdue/
        # squelch-host-time and tow/heave/portage-
        # host-time stab words, and eyeball/admire/
        # spot/sight-font profile, basket/bucket/
        # suitcase-json format, glue/tape/sew/paste
        # mode, and journal/chronicle/diary-host-
        # time stab words drew the bare listing, as
        # on the CLI.  preserve/retain mode words
        # and stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "inaugurating-font", "debuting-font",
                "unveiling-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "recalibrate-existing",
                "realign-existing",
                "readjust-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "postulated-mode", "theorized-mode",
                "speculated-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "eyeball-font", "admire-font",
                "spot-font", "sight-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "almanac-report", "yearbook-report",
                "scrapbook-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "bundled-json", "encased-json",
                "crated-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "basket-json", "bucket-json",
                "suitcase-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-secure",
                      "append-and-anchor",
                      "append-and-tether") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-secure",
                         "append-and-anchor",
                         "append-and-tether"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("dislodge-instructions",
                      "uproot-instructions",
                      "expunge-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("dislodge-instructions",
                         "uproot-instructions",
                         "expunge-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("glue-instructions",
                      "tape-instructions",
                      "sew-instructions",
                      "paste-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("glue-instructions",
                         "tape-instructions",
                         "sew-instructions",
                         "paste-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("quell-host-time",
                         "subdue-host-time",
                         "squelch-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("tow-host-time",
                         "heave-host-time",
                         "portage-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("journal-host-time",
                         "chronicle-host-time",
                         "diary-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler172: the kickstarting/introducing/
        # premiering-font, spruce/groom/tune-up-
        # existing, and extrapolated/projected/
        # anticipated-mode compounds, the pamphlet/
        # leaflet/flyer-report and sealed/shrink-
        # wrapped/vacuum-sealed-json format words,
        # append-and-lock/append-and-bolt/append-
        # and-rivet and vacate/flush/sweep-
        # instructions mode words (gasp included
        # where it applies), foil/stymie/baffle-
        # host-time and hoist/winch/crane-host-time
        # stab words, and listen/hear/smell/taste-
        # font profile, lunchbox/toolbox/briefcase-
        # json format, solder/caulk/grout/cement
        # mode, and logbook/catalogue/index-host-
        # time stab words drew the bare listing, as
        # on the CLI.  preserve/retain mode words
        # and stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "kickstarting-font", "introducing-font",
                "premiering-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "spruce-existing",
                "groom-existing",
                "tune-up-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "extrapolated-mode", "projected-mode",
                "anticipated-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "listen-font", "hear-font",
                "smell-font", "taste-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "pamphlet-report", "leaflet-report",
                "flyer-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "sealed-json", "shrink-wrapped-json",
                "vacuum-sealed-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "lunchbox-json", "toolbox-json",
                "briefcase-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-lock",
                      "append-and-bolt",
                      "append-and-rivet") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-lock",
                         "append-and-bolt",
                         "append-and-rivet"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("vacate-instructions",
                      "flush-instructions",
                      "sweep-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("vacate-instructions",
                         "flush-instructions",
                         "sweep-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("solder-instructions",
                      "caulk-instructions",
                      "grout-instructions",
                      "cement-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("solder-instructions",
                         "caulk-instructions",
                         "grout-instructions",
                         "cement-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("foil-host-time",
                         "stymie-host-time",
                         "baffle-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("hoist-host-time",
                         "winch-host-time",
                         "crane-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("logbook-host-time",
                         "catalogue-host-time",
                         "index-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler173: the birthing/spawning/
        # minting-font, refit/revive/reanimate-
        # existing, and derived/divined/intuited-
        # mode compounds, the booklet/brochure/
        # circular-report and cartoned/bagged/
        # sacked-json format words, append-and-
        # seal/append-and-weld/append-and-clamp
        # and purge/raze/demolish-instructions
        # mode words (gasp included where it
        # applies), rebuff/repulse/ward-host-time
        # and barge/raft/sled-host-time stab
        # words, and touch/grip/sniff/lick-font
        # profile, backpack/knapsack/haversack-
        # json format, clamp/seal/braze/wax mode,
        # and annals/memoir/scrapbook-host-time
        # stab words drew the bare listing, as on
        # the CLI.  preserve/retain mode words
        # and stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "birthing-font", "spawning-font",
                "minting-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "refit-existing",
                "revive-existing",
                "reanimate-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "derived-mode", "divined-mode",
                "intuited-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "touch-font", "grip-font",
                "sniff-font", "lick-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "booklet-report", "brochure-report",
                "circular-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "cartoned-json", "bagged-json",
                "sacked-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "backpack-json", "knapsack-json",
                "haversack-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-seal",
                      "append-and-weld",
                      "append-and-clamp") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-seal",
                         "append-and-weld",
                         "append-and-clamp"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("purge-instructions",
                      "raze-instructions",
                      "demolish-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("purge-instructions",
                         "raze-instructions",
                         "demolish-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("clamp-instructions",
                      "seal-instructions",
                      "braze-instructions",
                      "wax-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("clamp-instructions",
                         "seal-instructions",
                         "braze-instructions",
                         "wax-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("rebuff-host-time",
                         "repulse-host-time",
                         "ward-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("barge-host-time",
                         "raft-host-time",
                         "sled-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("annals-host-time",
                         "memoir-host-time",
                         "scrapbook-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler174: the incubating/
        # germinating/sprouting-font, reforge/
        # rehammer/resculpt-existing, and
        # foreseen/envisaged/envisioned-mode
        # compounds, the handbill/poster/placard-
        # report and jarred/bottled/canned-json
        # format words, append-and-pin/append-and-
        # tape/append-and-staple and wipe/scour/
        # scrub-instructions mode words (gasp
        # included where it applies), nix/kibosh/
        # blackball-host-time and toboggan/
        # wheelbarrow/handcart-host-time stab
        # words, and kiss/hug/pat/tickle-font
        # profile, wallet/purse/clutch-json
        # format, lace/knot/loop/zip mode, and
        # album/folio/binder-host-time stab words
        # drew the bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "incubating-font",
                "germinating-font",
                "sprouting-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "reforge-existing",
                "rehammer-existing",
                "resculpt-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "foreseen-mode", "envisaged-mode",
                "envisioned-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "kiss-font", "hug-font",
                "pat-font", "tickle-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "handbill-report", "poster-report",
                "placard-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "jarred-json", "bottled-json",
                "canned-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "wallet-json", "purse-json",
                "clutch-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-pin",
                      "append-and-tape",
                      "append-and-staple") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-pin",
                         "append-and-tape",
                         "append-and-staple"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("wipe-instructions",
                      "scour-instructions",
                      "scrub-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("wipe-instructions",
                         "scour-instructions",
                         "scrub-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("lace-instructions",
                      "knot-instructions",
                      "loop-instructions",
                      "zip-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("lace-instructions",
                         "knot-instructions",
                         "loop-instructions",
                         "zip-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("nix-host-time",
                         "kibosh-host-time",
                         "blackball-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("toboggan-host-time",
                         "wheelbarrow-host-time",
                         "handcart-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("album-host-time",
                         "folio-host-time",
                         "binder-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler175: the hatching/budding/
        # blossoming-font, recast/remake/rebuild-
        # existing, and predicted/forecast/
        # foretold-mode compounds, the broadsheet/
        # tabloid/notebook-report and tubbed/
        # potted/vatted-json format words,
        # append-and-glue/append-and-paste/append-
        # and-screw and rinse/sponge/hose-
        # instructions mode words (gasp included
        # where it applies), boycott/spurn/snub-
        # host-time and dolly/trolley/wagon-host-
        # time stab words, and cuddle/snuggle/
        # nuzzle/smooch-font profile, daypack/
        # portmanteau/carryall-json format, plait/
        # crochet/darn/hem mode, and vault/cabinet/
        # strongbox-host-time stab words drew the
        # bare listing, as on the CLI.
        # preserve/retain mode words and stab
        # ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "hatching-font",
                "budding-font",
                "blossoming-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "recast-existing",
                "remake-existing",
                "rebuild-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "predicted-mode", "forecast-mode",
                "foretold-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "cuddle-font", "snuggle-font",
                "nuzzle-font", "smooch-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "broadsheet-report", "tabloid-report",
                "notebook-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "tubbed-json", "potted-json",
                "vatted-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "daypack-json",
                "portmanteau-json",
                "carryall-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-glue",
                      "append-and-paste",
                      "append-and-screw") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-glue",
                         "append-and-paste",
                         "append-and-screw"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("rinse-instructions",
                      "sponge-instructions",
                      "hose-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("rinse-instructions",
                         "sponge-instructions",
                         "hose-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("plait-instructions",
                      "crochet-instructions",
                      "darn-instructions",
                      "hem-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("plait-instructions",
                         "crochet-instructions",
                         "darn-instructions",
                         "hem-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("boycott-host-time",
                         "spurn-host-time",
                         "snub-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("dolly-host-time",
                         "trolley-host-time",
                         "wagon-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("vault-host-time",
                         "cabinet-host-time",
                         "strongbox-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        # compiler176: the rooting/leafing/
        # flowering-font, recarve/reengrave/
        # rechisel-existing, and prophesied/
        # augured/expected-mode compounds, the
        # herald/tribune/courier-report and
        # casked/kegged/barrelled-json format
        # words, append-and-nail/append-and-clip/
        # append-and-hook and mop/vacuum/launder-
        # instructions mode words (gasp included
        # where it applies), repel/repudiate/
        # ostracize-host-time and sleigh/pram/
        # buggy-host-time stab words, and embrace/
        # caress/stroke/pet-font profile,
        # tacklebox/shoebox/hatbox-json format,
        # embroider/quilt/macrame/applique mode,
        # and safe/locker/drawer-host-time stab
        # words drew the bare listing, as on the
        # CLI.  preserve/retain mode words and
        # stab ignore/tolerate stay unnamed.
        elif where == "profile" and norm in (
                "rooting-font",
                "leafing-font",
                "flowering-font"):
            hint = ("; producing a new font is "
                    "'standalone' (hinting an "
                    "existing one is 'modify')")
        elif where == "profile" and norm in (
                "recarve-existing",
                "reengrave-existing",
                "rechisel-existing"):
            hint = ("; fixing an existing font "
                    "is 'modify' (synthesizing one "
                    "is 'standalone')")
        elif where == "profile" and norm in (
                "prophesied-mode", "augured-mode",
                "expected-mode"):
            hint = "; did you mean 'auto'?"
        elif where == "profile" and norm in (
                "embrace-font", "caress-font",
                "stroke-font", "pet-font"):
            hint = (f"; there is no {norm!r} "
                    "profile -- 'standalone' "
                    "synthesizes a new font, "
                    "'modify' hints an existing "
                    "one, 'auto' picks by whether "
                    "[modify] input is given, and "
                    "'check' validates without "
                    "writing output")
        elif where == "format" and norm in (
                "herald-report", "tribune-report",
                "courier-report"):
            hint = "; did you mean 'text'?"
        elif where == "format" and norm in (
                "casked-json", "kegged-json",
                "barrelled-json"):
            hint = "; did you mean 'json'?"
        elif where == "format" and norm in (
                "tacklebox-json",
                "shoebox-json",
                "hatbox-json"):
            hint = (f"; there is no {norm} "
                    'format -- format = "json" '
                    'prints one indented JSON '
                    'object, format = "text" is '
                    'the human-readable form')
        elif norm in ("append-and-nail",
                      "append-and-clip",
                      "append-and-hook") and \
                "keep-append" in choices:
            hint = "; did you mean 'keep-append'?"
        elif where == "modify.components.gasp" and \
                norm in ("append-and-nail",
                         "append-and-clip",
                         "append-and-hook"):
            hint = ("; gasp supports only "
                    "keep/replace (no keep-append "
                    "mode)")
        elif norm in ("mop-instructions",
                      "vacuum-instructions",
                      "launder-instructions") and \
                "keep-append" in choices:
            hint = "; did you mean 'replace'?"
        elif where == "modify.components.gasp" and \
                norm in ("mop-instructions",
                         "vacuum-instructions",
                         "launder-instructions"):
            hint = ("; did you mean 'replace'? "
                    "(gasp supports only 'keep' "
                    "or 'replace')")
        elif norm in ("embroider-instructions",
                      "quilt-instructions",
                      "macrame-instructions",
                      "applique-instructions") and \
                "keep-append" in choices:
            hint = (f"; {norm!r} does not pick "
                    "a mode -- 'keep-append' "
                    "keeps existing instructions "
                    "and appends the new ones, "
                    "'replace' replaces them")
        elif where == "modify.components.gasp" and \
                norm in ("embroider-instructions",
                         "quilt-instructions",
                         "macrame-instructions",
                         "applique-instructions"):
            hint = (f"; {norm!r} does not pick "
                    "a mode -- gasp supports only "
                    "'keep' or 'replace'")
        elif where == "modify.stab_host_time" and \
                norm in ("repel-host-time",
                         "repudiate-host-time",
                         "ostracize-host-time"):
            hint = "; did you mean 'forbid'?"
        elif where == "modify.stab_host_time" and \
                norm in ("sleigh-host-time",
                         "pram-host-time",
                         "buggy-host-time"):
            hint = ("; moving the stab host "
                    "time aside is 'relocate'")
        elif where == "modify.stab_host_time" and \
                norm in ("safe-host-time",
                         "locker-host-time",
                         "drawer-host-time"):
            hint = ("; there is no log-only "
                    "mode -- 'forbid' rejects "
                    "the coexistence, 'relocate' "
                    "allows it by moving the "
                    "host time aside")
        else:
            hint = _choice_hint(value, choices)
        raise _fail(path, f"'{where}' must be one of "
                          f"{'|'.join(choices)}, got "
                          f"{_safe_repr(value)}{hint}")
    return value


def _bool(path, where, value) -> bool:
    if not isinstance(value, bool):
        hint = ""
        if isinstance(value, str):
            word = value.strip().lower()
            if word in ("true", "false"):
                hint = f"; write {word} without quotes"
            elif word in ("1", "0"):
                hint = (f"; write "
                        f"{'true' if word == '1' else 'false'} "
                        "without quotes")
            elif word in ("enabled", "disabled"):
                hint = (f"; write "
                        f"{'true' if word == 'enabled' else 'false'} "
                        "without quotes")
            elif word in ("y", "n", "t", "f"):
                # One-letter spellings other config
                # formats accept (compiler145).
                hint = (f"; write "
                        f"{'true' if word in ('y', 't') else 'false'} "
                        "without quotes")
            # yes/no/on/off keep the plain message: it already
            # names true/false, and that exact wording is pinned
            # by test_compiler125_residual_c.
        elif isinstance(value, int) and value in (0, 1):
            hint = f"; write {'true' if value else 'false'}"
        elif isinstance(value, float) and value in (0.0, 1.0):
            hint = f"; write {'true' if value else 'false'}"
        elif isinstance(value, (int, float)):
            hint = "; there is no numeric truthiness here"
        elif isinstance(value, dict):
            # [check] enabled = true: name the one-line
            # form instead of the bare type sentence
            # (compiler141).
            key = where.rsplit(".", 1)[-1]
            hint = (f"; write {key} = true or {key} = false "
                    "on one line, not a table")
        elif isinstance(value, list):
            hint = "; it takes a single true/false"
        raise _fail(path, f"'{where}' must be a boolean (true/false), "
                          f"got {_typename(value)} "
                          f"{_safe_repr(value)}{hint}")
    return value


def _int_hint_uncached(value) -> str:
    """Concrete fix for a quoted/float/bool integer, else ''.

    Every caller takes a non-negative integer, so a negative
    spelling is never suggested back (compiler139: "-5" and
    -5.0 used to be told to write -5, still invalid).  The
    quoted spellings other tools emit -- a unit ("20px",
    "20 funits"), a hex prefix ("0x14"), a decimal point
    ("20.0"), digit separators ("2_0") -- name the plain
    integer instead.
    """
    if isinstance(value, bool):
        return "; true/false is not an integer"
    if isinstance(value, str):
        text = value.strip()
        digits = text[1:] if text[:1] in "+-" else text
        if digits.isdigit():
            if int(text) < 0:
                return "; it must not be negative"
            return f"; write {int(text)} without quotes"
        match = re.fullmatch(
            r"(\d+)\s*(?:px|pt|funits?|units?|fu"
            r"|font-units?|design-units?)", text,
            re.IGNORECASE)
        if match:
            # font-units/design-units are funits under
            # another name (compiler152), as on the CLI.
            return (f"; write {int(match.group(1))} "
                    "without the unit or quotes")
        match = re.fullmatch(r"0[xX]([0-9A-Fa-f]+)", text)
        if match:
            return (f"; write {int(match.group(1), 16)} "
                    "in decimal, without quotes")
        match = re.fullmatch(r"0[bB]([01]+)|0[oO]([0-7]+)", text)
        if match:
            # Binary/octal quoted spellings, as the CLI
            # selector-band already names (compiler145).
            value = int(match.group(1), 2) if match.group(1) \
                else int(match.group(2), 8)
            return (f"; write {value} in decimal, "
                    "without quotes")
        if re.fullmatch(r"\d+%", text):
            return ("; give a plain integer, not a "
                    "percentage")
        match = re.fullmatch(
            r"\d+\s*(em|rem|ex|ch|mm|cm|in|pc|vh|vw"
            r"|vmin|vmax|svw|svh|q|cap|ic|lh|rlh"
            r"|deg|rad|grad|turn|s|ms|hz|dpi|dppx|fr"
            r"|khz|mhz|ghz|min|sec|msec|us|ns|kg|lb|oz"
            r"|km|ft|yd|mi|ml|db|rpm|fps|h|g|m|l|x"
            # compiler152: the container/viewport,
            # spelled-out, data-size, and count-noun
            # units the CLI selector-band names
            # (compiler151), plus the logical-viewport,
            # permil/ppm, typographic, and upem units,
            # drew no hint here.
            r"|cqi|cqw|cqh|dvh|dvw|lvh|lvw|svmin|svmax"
            r"|lvmin|lvmax|dvmin|dvmax|pixels?|points?"
            r"|seconds?|minutes?|hours?|bytes?|bits?"
            r"|kb|mb|gb|tb|ppem|dpcm|chars?|glyphs?"
            r"|contours?|cqmin|cqmax|svb|svi|dvb|dvi"
            r"|lvb|lvi|permil|ppm|pica|cicero|didot"
            # compiler153: vb/vi, cqb, rcap/rch/rex/
            # ric, and binary data sizes, as on the
            # CLI selector-band.
            r"|twip|emu|upem|units-per-em|vb|vi|cqb"
            r"|rcap|rch|rex|ric|kib|mib|gib|tib"
            # compiler154: larger data sizes, angle
            # and typographic units, as on the CLI
            # selector-band.
            r"|pb|eb|pib|eib|kbit|mbit|gbit|gon"
            r"|arcmin|arcsec|agate|ligne|en"
            # compiler155: larger data sizes and
            # ratio/length/volume/temperature/
            # electrical units drew the bare
            # message.
            r"|zb|yb|zib|yib|tbit|pbit|ppb|ppt|nm|um|angstrom|micron|gal|pint|quart|celsius|kelvin|volt|amp|watt|joule|newton|pascal|hertz|cps|wpm|rev"
            # compiler156: spelled-out and
            # further data/ratio/length/area/
            # volume/temperature/electrical/
            # mass/time/angle units likewise.
            r"|ebit|zbit|ybit|permille|bps|fermi|parsec|lightyear|furlong|league|thou|acre|hectare|liter|fahrenheit|rankine|ohm|farad|tesla|lumen|lux|candela|tonne|fortnight|decade|radian|degree|kilogram|pound|ounce|microsecond|nanosecond|arcminute|arcsecond|steradian"
            # compiler157: binary-data,
            # spelled-out data/rate/length/
            # volume/mass/electrical/time/
            # angle/frequency units likewise.
            r"|kibibit|mebibit|gibibit|tebibit|pebibit|exbibit|kilobyte|megabyte|gigabyte|terabyte|petabyte|exabyte|kbps|mbps|gbps|nanometer|micrometer|millimeter|centimeter|decimeter|kilometer|picometer|milliliter|centiliter|deciliter|kiloliter|milligram|microgram|millivolt|kilovolt|milliamp|kilowatt|megawatt|picosecond|femtosecond|milliradian|kilohertz"
            # compiler158: further binary/spelled-out
            # data, length, volume, mass, electrical,
            # time, and frequency units likewise.
            r"|zebibit|yobibit|kilobit|megabit|gigabit|terabit|petabit|exabit|femtometer|attometer|megameter|gigameter|microliter|nanoliter|picoliter|megaliter|nanogram|picogram|megagram|centigram|decigram|nanovolt|microvolt|megavolt|microamp|nanoamp|milliwatt|microwatt|gigawatt|millisecond|centisecond|decisecond|megahertz|gigahertz|millihertz|microhertz"
            # compiler159: further binary-data,
            # rate, length, volume, mass,
            # electrical, time, and frequency
            # units likewise.
            r"|zebibyte|yobibyte|exbibyte|pebibyte|tebibyte|gibibyte|mebibyte|kibibyte|tbps|pbps|zeptometer|yoctometer|terameter|petameter|hectoliter|decaliter|zeptoliter|yoctoliter|hectogram|decagram|femtogram|attogram|gigavolt|teravolt|picoamp|kiloamp|megaamp|kiloohm|megaohm|milliohm|attosecond|zeptosecond|terahertz|petahertz|nanohertz|picohertz"
            # compiler160: further spelled-out
            # data, rate, length, volume, mass,
            # electrical, time, and frequency
            # units likewise.
            r"|zettabyte|yottabyte|ronnabyte|quettabyte|zettabit|yottabit|ronnabit|quettabit|ebps|zbps|exameter|zettameter|yottameter|decameter|hectometer|exaliter|zettaliter|yottaliter|exagram|zettagram|yottagram|exavolt|zettavolt|yottavolt|femtoamp|attoamp|gigaamp|teraamp|gigaohm|teraohm|exasecond|zettasecond|yottasecond|exahertz|zettahertz|yottahertz"
            # compiler161: further data, rate,
            # mass, power, time, frequency,
            # volume, energy, pressure, amount,
            # electrical, and speed units
            # likewise.
            r"|nibble|baud|ybps|qbps|rbps|gigagram|picowatt|nanowatt|terawatt|kilosecond|megasecond|gigasecond|femtohertz|femtoliter|gallon|stone|calorie|kilocalorie|kilojoule|kilopascal|mole|microfarad|nanofarad|picofarad|henry|millihenry|weber|siemens|becquerel|sievert|katal|ampere|decibel|diopter|kph|knot"
            # compiler162: further length, volume,
            # energy, viscosity, magnetic, radiation,
            # luminance, power, mass, area, and time
            # units likewise.
            r"|fathom|chain|rod|cubit|barrel|bushel|peck|tablespoon|teaspoon|hogshead|erg|dyne|poise|stokes|gauss|maxwell|oersted|curie|roentgen|stilb|lambert|horsepower|therm|carat|grain|dram|scruple|slug|quintal|barn|dunam|rood|lustrum|millennium|century|shake"
            # compiler163: further length, volume,
            # mass, and area units likewise.
            r"|ell|span|hand|digit|palm|pace|verst|arshin|sazhen|firkin|kilderkin|puncheon|tierce|minim|drachm|pennyweight|pood|zolotnik|oka|tola|seer|maund|catty|tael|picul|momme|kwan|donum|feddan|jerib|stremma|plethron|tsubo|cho|tan|bu"
            # compiler164: further length, volume,
            # mass, area, and time units likewise.
            r"|parasang|schoenus|stadion|orgyia|daktylos|amphora|metretes|choinix|cotyla|cyathus|sextarius|congius|modius|artaba|ephah|seah|omer|kor|lethek|talent|shekel|gerah|bekah|pim|obol|stater|aroura|iugerum|actus|clima|indiction|olympiad|saeculum|aeon|yuga|kalpa"
            # compiler165: further length, volume,
            # mass, area, and coin units likewise.
            r"|shaku|ken|jo|ri|rin|go|sho|to|koku|monme|cun|chi|zhang|jin|liang|mu|qing|angula|hasta|yojana|kos|gaz|bigha|katha|wa|sen|yot|rai|ngan|mina|drachma|denarius|solidus|ducat|florin|thaler"
            # compiler166: further coin, mass,
            # and length units likewise.
            r"|guilder|peseta|lira|tetradrachm|aureus|sestertius|quadrans|dupondius|follis|hyperpyron|asper|akce|piastre|sequin|doubloon|escudo|ruble|kopek|groschen|kreuzer|heller|pfennig|farthing|guinea|shilling|sovereign|mithqal|dirham|dinar|qirat|ratl|farsakh|klafter|toise|vara|legua"
            # compiler167/168/169/170/171/172: further currency
            # units likewise.
            r"|franc|mark|krone|krona|zloty|forint|lev|leu|kuna|tolar|litas|lats|kroon|lek|denar|som|tenge|manat|lari|riel|kip|kyat|taka|rupee|peso|sol|bolivar|guarani|quetzal|lempira|cordoba|balboa|dong|baht|ringgit|rupiah|dollar|euro|yen|yuan|won|cent|penny|pence|hryvnia|rial|riyal|agora|haler|filler|bani|stotinka|lipa|para|deni|qindar|tetri|tyiyn|somoni|afghani|ngultrum|paisa|poisha|satang|centavo|centimo|centime|rappen|ore|eyrir|aurar|tugrik|grosz|pesewa|tambala|ngwee|thebe|lisente|butut|khoums|millime|kurus|qapik|luma|tiyn|tiyin|diram|pul|pya|att|hao|xu|fen|jiao|jeon|mongo|kopiyka|chetrum|centesimo|ban|halala|fils|baisa|kobo|senti|santim|penni|santims|chhertum|iraimbilanja|avo|avos|qirsh|millieme|chon|kopeyka|grosze|agorot|qindarka|dena|lepta|lepton|fening|stotinki|centavos|centimos|centimes|paisas|satangs|fillers|lipe|pare|tetrebi|qapiks|lumas|dirams|pyas|fens|jeons|kopiykas|chetrums|centesimos|halalas|kobos|francs|zlotys|forints|leva|lei|kunas|tolars|lati|krooni|denari|soms|manats|riels|kyats|takas|rupees|pesos|soles|guaranis|lempiras|cordobas|balboas|dongs|bahts|ringgits|rupiahs|dollars|euros|yuans|wons|cents|pennies|hryvnias|rials|riyals|quetzales|marks|kroner|kronor|leke|denars|kips|laris|tugriks|ngultrums|afghanis|somonis|drams|bitcoins|satoshis|ethers|gwei|wei|lamports|dogecoins|litecoins|dinars|dirhams|shillings|pounds|rubles|kopecks|guilders|pesetas|liras|florins|ducats|thalers|escudos|doubloons|sequins|piastres|groats|farthings|halfpennies|sovereigns|guineas|crowns|nobles|testons|kreuzers|hellers|pfennigs|batzen|millibits|microbits|finneys|lovelaces|stroops|plancks|solanas|cardanos|ripples|algos|drops|motes|shannons|szabos|gweis|satoshi|bitcoin|ether|litecoin|dogecoin|kopeck|angels|ducatoons|moidores|obols|drachmae|tetradrachms|denarii|sestertii|aurei|solidi|tremisses|sceattas|groat|halfpenny|crown|noble|teston|millibit|microbit|finney|lovelace|stroop|planck|solana|cardano|ripple|drop|mote|shannon|szabo|angel|quadrantes|dupondii|folles|hyperpyra|aspers|akces|mithqals|qirats|tremissis|sceat|daric|siglos|cistophorus|victoriatus|quinarius|semissis|siliqua|miliaresion|histamenon|aspron|basilicon|stavraton|tornese|gigliato|carlino|augustalis|genovino|zecchino|scudo|doppia|pistole|napoleon|marengo|vreneli|krugerrand|britannia|libertad|onza|condor|talents|shekels|staters|drachmas|gerahs|bezant|nomisma|tetarteron|trachy|miliarense|nummus|semis|triens|sextans|uncia|antoninianus|argenteus|croeseid|denier|gros|blanc|liard|maille|obole|ryal|merk|bodle|plack|bawbee|turner|fiorino|ducato|soldo|denaro|quattrino|baiocco|paolo|giulio|testone|real|doblon)",
            text, re.IGNORECASE)
        if match:
            # A relative/physical/viewport unit is not a
            # funit count, so name the unit instead of
            # suggesting the number (compiler146 em;
            # compiler147 the other CSS units, as the CLI
            # selector-band; compiler148 vmin/vmax/q/
            # cap/lh and kin, and fu above; compiler149
            # the angle/time/frequency/resolution units,
            # as the CLI selector-band; compiler150 the
            # prefixed/longer and mass/length/volume
            # spellings, as the CLI selector-band).
            return ("; give a plain integer count of "
                    f"funits, not {match.group(1)}")
        if re.fullmatch(r"\d+\s*/\s*\d+", text):
            # A quoted fraction/range/ratio (compiler150)
            # drew no hint; the value is one integer and
            # the quotient is not suggested back.
            return ("; give one plain integer, not a "
                    "fraction")
        if re.fullmatch(r"\d+\s*-\s*\d+", text):
            return ("; give one plain integer, not a "
                    "range")
        if re.fullmatch(r"\d+\s*:\s*\d+", text):
            return ("; give one plain integer, not a "
                    "ratio")
        if text.lower() == "zero":
            return "; write 0 without quotes"
        if re.fullmatch(r"[+-]?\d+[eE][+-]?\d+", text):
            # Scientific notation (compiler147), as the
            # CLI selector-band.
            value = float(text)
            if value.is_integer() and abs(value) < 1e15 \
                    and value >= 0:
                return (f"; write {int(value)} without an "
                        "exponent or quotes")
            return "; it must be a whole number, without quotes"
        match = re.fullmatch(r"(\d+)\.0+", text)
        if match:
            return (f"; write {int(match.group(1))} "
                    "without a decimal point or quotes")
        if re.fullmatch(r"\d(?:_?\d)+", text):
            return (f"; write {int(text.replace('_', ''))} "
                    "without separators or quotes")
        if re.fullmatch(r"\d{1,3}(?:,\d{3})+", text):
            return (f"; write {int(text.replace(',', ''))} "
                    "without separators or quotes")
        if re.fullmatch(r"[+-]?\d+\.\d+", text):
            # "20.5": a fractional spelling is not rounded
            # to a suggested integer (compiler140).
            return "; it must be a whole number, without quotes"
        if re.fullmatch(
                r"[+-]?\d+\.\d+\s*(?:px|pt|em|rem|%|"
                r"funits?|units?|fu|vh|vw|vmin|vmax|mm"
                r"|cm|in|pc|ex|ch|q|cap|ic|lh|rlh|svw"
                r"|svh|vb|vi"
                # compiler154: a decimal with a
                # container/root/data/angle/time
                # unit, as on the CLI selector-band.
                r"|cqi|cqw|cqh|cqb|cqmin|cqmax|rcap"
                r"|rch|rex|ric|kib|mib|gib|tib|svmin"
                r"|svmax|deg|rad|s|ms"
                # compiler155: a decimal with one of
                # the units above likewise.
                r"|zb|yb|zib|yib|tbit|pbit|ppb|ppt|nm|um|angstrom|micron|gal|pint|quart|celsius|kelvin|volt|amp|watt|joule|newton|pascal|hertz|cps|wpm|rev"
                # compiler156: spelled-out and
                # further data/ratio/length/area/
                # volume/temperature/electrical/
                # mass/time/angle units likewise.
                r"|ebit|zbit|ybit|permille|bps|fermi|parsec|lightyear|furlong|league|thou|acre|hectare|liter|fahrenheit|rankine|ohm|farad|tesla|lumen|lux|candela|tonne|fortnight|decade|radian|degree|kilogram|pound|ounce|microsecond|nanosecond|arcminute|arcsecond|steradian"
                # compiler157: binary-data,
                # spelled-out data/rate/length/
                # volume/mass/electrical/time/
                # angle/frequency units likewise.
                r"|kibibit|mebibit|gibibit|tebibit|pebibit|exbibit|kilobyte|megabyte|gigabyte|terabyte|petabyte|exabyte|kbps|mbps|gbps|nanometer|micrometer|millimeter|centimeter|decimeter|kilometer|picometer|milliliter|centiliter|deciliter|kiloliter|milligram|microgram|millivolt|kilovolt|milliamp|kilowatt|megawatt|picosecond|femtosecond|milliradian|kilohertz"
                # compiler158: further binary/spelled-out
                # data, length, volume, mass, electrical,
                # time, and frequency units likewise.
                r"|zebibit|yobibit|kilobit|megabit|gigabit|terabit|petabit|exabit|femtometer|attometer|megameter|gigameter|microliter|nanoliter|picoliter|megaliter|nanogram|picogram|megagram|centigram|decigram|nanovolt|microvolt|megavolt|microamp|nanoamp|milliwatt|microwatt|gigawatt|millisecond|centisecond|decisecond|megahertz|gigahertz|millihertz|microhertz"
                # compiler159: further binary-data,
                # rate, length, volume, mass,
                # electrical, time, and frequency
                # units likewise.
                r"|zebibyte|yobibyte|exbibyte|pebibyte|tebibyte|gibibyte|mebibyte|kibibyte|tbps|pbps|zeptometer|yoctometer|terameter|petameter|hectoliter|decaliter|zeptoliter|yoctoliter|hectogram|decagram|femtogram|attogram|gigavolt|teravolt|picoamp|kiloamp|megaamp|kiloohm|megaohm|milliohm|attosecond|zeptosecond|terahertz|petahertz|nanohertz|picohertz"
            # compiler160: further spelled-out
            # data, rate, length, volume, mass,
            # electrical, time, and frequency
            # units likewise.
            r"|zettabyte|yottabyte|ronnabyte|quettabyte|zettabit|yottabit|ronnabit|quettabit|ebps|zbps|exameter|zettameter|yottameter|decameter|hectometer|exaliter|zettaliter|yottaliter|exagram|zettagram|yottagram|exavolt|zettavolt|yottavolt|femtoamp|attoamp|gigaamp|teraamp|gigaohm|teraohm|exasecond|zettasecond|yottasecond|exahertz|zettahertz|yottahertz"
            # compiler161: further data, rate,
            # mass, power, time, frequency,
            # volume, energy, pressure, amount,
            # electrical, and speed units
            # likewise.
            r"|nibble|baud|ybps|qbps|rbps|gigagram|picowatt|nanowatt|terawatt|kilosecond|megasecond|gigasecond|femtohertz|femtoliter|gallon|stone|calorie|kilocalorie|kilojoule|kilopascal|mole|microfarad|nanofarad|picofarad|henry|millihenry|weber|siemens|becquerel|sievert|katal|ampere|decibel|diopter|kph|knot"
            # compiler162: further length, volume,
            # energy, viscosity, magnetic, radiation,
            # luminance, power, mass, area, and time
            # units likewise.
            r"|fathom|chain|rod|cubit|barrel|bushel|peck|tablespoon|teaspoon|hogshead|erg|dyne|poise|stokes|gauss|maxwell|oersted|curie|roentgen|stilb|lambert|horsepower|therm|carat|grain|dram|scruple|slug|quintal|barn|dunam|rood|lustrum|millennium|century|shake"
            # compiler163: further length, volume,
            # mass, and area units likewise.
            r"|ell|span|hand|digit|palm|pace|verst|arshin|sazhen|firkin|kilderkin|puncheon|tierce|minim|drachm|pennyweight|pood|zolotnik|oka|tola|seer|maund|catty|tael|picul|momme|kwan|donum|feddan|jerib|stremma|plethron|tsubo|cho|tan|bu"
            # compiler164: further length, volume,
            # mass, area, and time units likewise.
            r"|parasang|schoenus|stadion|orgyia|daktylos|amphora|metretes|choinix|cotyla|cyathus|sextarius|congius|modius|artaba|ephah|seah|omer|kor|lethek|talent|shekel|gerah|bekah|pim|obol|stater|aroura|iugerum|actus|clima|indiction|olympiad|saeculum|aeon|yuga|kalpa"
            # compiler165: further length, volume,
            # mass, area, and coin units likewise.
            r"|shaku|ken|jo|ri|rin|go|sho|to|koku|monme|cun|chi|zhang|jin|liang|mu|qing|angula|hasta|yojana|kos|gaz|bigha|katha|wa|sen|yot|rai|ngan|mina|drachma|denarius|solidus|ducat|florin|thaler"
            # compiler166: further coin, mass,
            # and length units likewise.
            r"|guilder|peseta|lira|tetradrachm|aureus|sestertius|quadrans|dupondius|follis|hyperpyron|asper|akce|piastre|sequin|doubloon|escudo|ruble|kopek|groschen|kreuzer|heller|pfennig|farthing|guinea|shilling|sovereign|mithqal|dirham|dinar|qirat|ratl|farsakh|klafter|toise|vara|legua"
            # compiler167/168/169/170/171/172: further currency
            # units likewise.
            r"|franc|mark|krone|krona|zloty|forint|lev|leu|kuna|tolar|litas|lats|kroon|lek|denar|som|tenge|manat|lari|riel|kip|kyat|taka|rupee|peso|sol|bolivar|guarani|quetzal|lempira|cordoba|balboa|dong|baht|ringgit|rupiah|dollar|euro|yen|yuan|won|cent|penny|pence|hryvnia|rial|riyal|agora|haler|filler|bani|stotinka|lipa|para|deni|qindar|tetri|tyiyn|somoni|afghani|ngultrum|paisa|poisha|satang|centavo|centimo|centime|rappen|ore|eyrir|aurar|tugrik|grosz|pesewa|tambala|ngwee|thebe|lisente|butut|khoums|millime|kurus|qapik|luma|tiyn|tiyin|diram|pul|pya|att|hao|xu|fen|jiao|jeon|mongo|kopiyka|chetrum|centesimo|ban|halala|fils|baisa|kobo|senti|santim|penni|santims|chhertum|iraimbilanja|avo|avos|qirsh|millieme|chon|kopeyka|grosze|agorot|qindarka|dena|lepta|lepton|fening|stotinki|centavos|centimos|centimes|paisas|satangs|fillers|lipe|pare|tetrebi|qapiks|lumas|dirams|pyas|fens|jeons|kopiykas|chetrums|centesimos|halalas|kobos|francs|zlotys|forints|leva|lei|kunas|tolars|lati|krooni|denari|soms|manats|riels|kyats|takas|rupees|pesos|soles|guaranis|lempiras|cordobas|balboas|dongs|bahts|ringgits|rupiahs|dollars|euros|yuans|wons|cents|pennies|hryvnias|rials|riyals|quetzales|marks|kroner|kronor|leke|denars|kips|laris|tugriks|ngultrums|afghanis|somonis|drams|bitcoins|satoshis|ethers|gwei|wei|lamports|dogecoins|litecoins|dinars|dirhams|shillings|pounds|rubles|kopecks|guilders|pesetas|liras|florins|ducats|thalers|escudos|doubloons|sequins|piastres|groats|farthings|halfpennies|sovereigns|guineas|crowns|nobles|testons|kreuzers|hellers|pfennigs|batzen|millibits|microbits|finneys|lovelaces|stroops|plancks|solanas|cardanos|ripples|algos|drops|motes|shannons|szabos|gweis|satoshi|bitcoin|ether|litecoin|dogecoin|kopeck|angels|ducatoons|moidores|obols|drachmae|tetradrachms|denarii|sestertii|aurei|solidi|tremisses|sceattas|groat|halfpenny|crown|noble|teston|millibit|microbit|finney|lovelace|stroop|planck|solana|cardano|ripple|drop|mote|shannon|szabo|angel|quadrantes|dupondii|folles|hyperpyra|aspers|akces|mithqals|qirats|tremissis|sceat|daric|siglos|cistophorus|victoriatus|quinarius|semissis|siliqua|miliaresion|histamenon|aspron|basilicon|stavraton|tornese|gigliato|carlino|augustalis|genovino|zecchino|scudo|doppia|pistole|napoleon|marengo|vreneli|krugerrand|britannia|libertad|onza|condor|talents|shekels|staters|drachmas|gerahs|bezant|nomisma|tetarteron|trachy|miliarense|nummus|semis|triens|sextans|uncia|antoninianus|argenteus|croeseid|denier|gros|blanc|liard|maille|obole|ryal|merk|bodle|plack|bawbee|turner|fiorino|ducato|soldo|denaro|quattrino|baiocco|paolo|giulio|testone|real|doblon)", text,
                re.IGNORECASE):
            # A decimal with a unit (compiler152;
            # 20.5vh and kin, compiler153), as on
            # the CLI selector-band.
            return ("; it must be a whole number, "
                    "without a unit or quotes")
        match = re.fullmatch(r"(\d+)\.", text)
        if match:
            return (f"; write {int(match.group(1))} "
                    "without a decimal point or quotes")
        if re.fullmatch(r"\d+\s*[‰‱°′″]", text):
            return ("; give a plain integer count of "
                    "funits, not a symbol unit")
        if re.fullmatch(r"\d+\s*~\s*\d+", text):
            return ("; give one plain integer, not a "
                    "range")
        if re.fullmatch(r"\d{1,3}(?: \d{3})+", text):
            return (f"; write "
                    f"{int(text.replace(' ', ''))} "
                    "without separators or quotes")
        if re.fullmatch(r"\d+,\d{1,2}", text):
            # Misplaced comma: neither separator nor
            # whole number; digits not suggested back.
            return ("; it must be a whole number, "
                    "without separators or quotes")
        match = re.fullmatch(
            r"[\(\[\{]\s*(\d+)\s*[\)\]\}]", text)
        if match:
            # A bracketed number (compiler153), as on
            # the CLI selector-band.
            return (f"; write {int(match.group(1))} "
                    "without brackets or quotes")
        match = re.fullmatch(r"""['"](\d+)['"]""", text)
        if match:
            return (f"; write {int(match.group(1))} "
                    "without quotes")
    if isinstance(value, float):
        if value.is_integer() and abs(value) < 1e15:
            if value < 0:
                return "; it must not be negative"
            return f"; write {int(value)} without a decimal point"
        return "; it must be a whole number"
    if isinstance(value, (list, dict)):
        return "; it takes a single integer"
    if _typename(value) in ("date", "time", "datetime"):
        return "; a TOML date/time is not an integer"
    return ""



def _int_hint(value) -> str:
    """_int_hint_uncached, memoized for string values.

    Memoized (compiler171) through a bounded cache:
    the computation is pure, the same quoted spelling
    repeats across integer settings and loads, and
    the unit-alternation regexes are the expensive
    part.  A non-string value (bool/float/list/dict/
    date) keeps the plain computation without
    touching the cache, and the cache is bounded so
    arbitrary user values cannot grow it without
    limit; every returned spelling is the same
    computation as before.
    """
    if isinstance(value, str):
        return _int_hint_cached(value)
    return _int_hint_uncached(value)


@functools.lru_cache(maxsize=512)
def _int_hint_cached(value: str) -> str:
    return _int_hint_uncached(value)


def _unicode_hint(value) -> str:
    """_unicode_hint_uncached, memoized for strings.

    Memoized (compiler172) through a bounded cache:
    the computation is pure, the same quoted spelling
    repeats across glyph entries and loads, and its
    regexes are the expensive part.  A non-string
    value keeps the plain computation without
    touching the cache, and the cache is bounded so
    arbitrary user values cannot grow it without
    limit; every returned spelling is the same
    computation as before.
    """
    if isinstance(value, str):
        return _unicode_hint_cached(value)
    return _unicode_hint_uncached(value)


@functools.lru_cache(maxsize=512)
def _unicode_hint_cached(value: str) -> str:
    return _unicode_hint_uncached(value)


def _unicode_hint_uncached(value) -> str:
    """Concrete fix for a character/U+XXXX code point, else ''."""
    if isinstance(value, int) and not isinstance(value, bool):
        return ("; code points run 0..0x10FFFF, excluding "
                "surrogates 0xD800..0xDFFF")
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return ("; give a code point, or remove the "
                    "unicode key from this entry")
        # Glyph-name and HTML-entity spellings of a code
        # point (compiler139): uni0041 / u0041 / &#65; /
        # &#x41; name the integer instead of falling through
        # to the plain message.  The short/uppercase forms
        # (uni41, U0041) and an entity missing its ';'
        # (&#65) are the same slip, and used to be
        # mis-suggested as a glyph name (compiler140).
        match = re.fullmatch(
            r"(?:uni([0-9A-Fa-f]{2,6})|[uU]([0-9A-Fa-f]{4,6})"
            r"|&#(\d+);?|&#[xX]([0-9A-Fa-f]+);?)", text)
        if match:
            cp = int(match.group(1) or match.group(2)
                     or match.group(4), 16) \
                if match.group(3) is None \
                else int(match.group(3))
            if cp <= 0x10FFFF and not 0xD800 <= cp <= 0xDFFF:
                return (f"; write unicode = {cp} "
                        f"(0x{cp:X}) without quotes")
            return ("; code points run 0..0x10FFFF, excluding "
                    "surrogates 0xD800..0xDFFF")
        if len(text) == 1:
            return (f"; for the character {text!r} write "
                    f"unicode = {ord(text)} (0x{ord(text):X})")
        if re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.]+", text) \
                and text[:2].lower() not in ("u+", "0x"):
            # A word under unicode is usually the glyph name
            # meant, under the other key (compiler139).
            return (f"; one code point per entry -- for the "
                    f"glyph name write name = {text!r} instead")
        if text[:2].lower() in ("u+", "0x"):
            body = text[2:]
            if body and all(c in "0123456789abcdefABCDEF"
                            for c in body):
                cp = int(body, 16)
                if cp <= 0x10FFFF and not 0xD800 <= cp <= 0xDFFF:
                    return (f"; write unicode = {cp} "
                            f"(0x{cp:X}) without quotes")
                return ("; code points run 0..0x10FFFF, excluding "
                        "surrogates 0xD800..0xDFFF")
    return _int_hint(value)


def _parse_toml(path: Path, _tomllib):
    """TOML document at path, tolerating one leading UTF-8 BOM.

    tomllib itself rejects a BOM as an invalid statement at
    line 1 column 1, which tells a Windows-editor user nothing;
    TrueSharp sources already tolerate a single BOM, so the
    config does too.  A second BOM still fails as before, and
    every other error (syntax, duplicate key, non-UTF-8) keeps
    its established message.
    """
    data = path.read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    return _tomllib.loads(data.decode("utf-8"))


_TOML_POS = re.compile(r"\(at line (\d+), column (\d+)\)\s*$")
_BARE_WORD = re.compile(r"[A-Za-z][A-Za-z0-9_-]*")


def _toml_syntax_hint(path: Path, error: Exception) -> str:
    """'; ...' fix for the hand-edit slips behind a bare
    TOMLDecodeError position (compiler137): an unquoted string
    or path, Python True/False/None, a Windows path pasted
    into a basic string (where \\U is a unicode escape), a
    duplicate key/table, JSON or // comments, a colon or
    semicolon, a trailing comma in an inline table, and a
    missing value/closing bracket/quote.  tomllib's message
    ("Invalid value") names none of these.  Anything
    unrecognized keeps the plain message; acceptance and the
    exit-2 mapping are unchanged."""
    message = str(error)
    match = _TOML_POS.search(message)
    try:
        data = path.read_bytes()
    except OSError:
        return ""
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    try:
        lines = data.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return ""
    if match:
        lineno, column = int(match.group(1)), int(match.group(2))
        line = lines[lineno - 1] if 1 <= lineno <= len(lines) else ""
    else:
        # "(at end of document)": the last non-empty line is
        # where the slip is (a bare key, an unclosed string
        # or array); column past its end keeps the branches
        # below reading an empty rest, as before.
        line = next((ln for ln in reversed(lines) if ln.strip()),
                    "")
        column = len(line) + 1
    stripped = line.strip()
    char = line[column - 1:column]
    if message.startswith("Unterminated string"):
        return "; a quoted string is not closed on this line"
    if message.startswith("Unclosed array"):
        return ("; separate array elements with commas and "
                "close the array with ']'")
    if message.startswith("Expected '=' after a key"):
        if char == ":":
            return "; TOML uses key = value, not key: value"
        # selector band = 20 / profile "standalone" / a bare
        # profile at end of file (compiler139).
        words = stripped.split()
        if len(words) >= 2:
            joined = "_".join(words[:2]).lower()
            if joined in _TOP_KEYS | _MODIFY_KEYS:
                return (f"; keys have no spaces: write "
                        f"{joined} = ...")
            return ("; write key = value -- an '=' belongs "
                    "between the key and its value")
        return ("; write key = value, or remove the line to "
                "use its default")
    if message.startswith("Invalid initial character") \
            and char in "].":
        return ("; a table header names its table, e.g. "
                "[modify] or [[modify.glyphs]], and a dotted "
                "key needs a name after each '.'")
    if stripped.startswith("//") or stripped.startswith("/*"):
        return "; TOML comments start with #, not //"
    if stripped.startswith("{"):
        return ('; this looks like JSON; the config is TOML, '
                'e.g. profile = "standalone" under no header, '
                "or [modify] for Modify settings")
    if message.startswith(("Cannot overwrite a value",
                           "Cannot declare")):
        return ("; a key or table is defined twice; keep one "
                "definition and remove or merge the other")
    if "\\" in line and message.startswith(
            ("Unescaped", "Invalid escape", "Invalid hex")):
        return ("; if this is a Windows path, write it in "
                "single quotes (a literal string), with forward "
                "slashes, or with doubled backslashes -- in a "
                "double-quoted TOML string \\U and friends are "
                "escape sequences")
    if char == ";":
        return ("; TOML statements end at the newline and "
                "comments start with #; remove the ';'")
    if char == ":" and "Expected '='" in message:
        return "; TOML uses key = value, not key: value"
    if char == "}" and line[:column - 1].rstrip().endswith(","):
        return ("; inline tables allow no trailing comma "
                "(arrays do); remove the comma before '}'")
    if char == "=" and "Invalid value" in message:
        return "; write a single '=' between the key and value"
    if "Expected ']]'" in message:
        return ("; close the array-of-tables header with ']]', "
                "e.g. [[modify.glyphs]]")
    if message.startswith("Expected newline"):
        # Junk after a complete statement (compiler138): a
        # trailing comma or second assignment copied from
        # JSON/other config formats, a // comment, or one
        # bracket too many on a header.  tomllib's "Expected
        # newline or end of document" names none of these.
        rest = line[column - 1:].strip()
        if stripped.startswith("[") and \
                re.match(r"[A-Za-z][A-Za-z0-9_-]*\s*=", rest):
            # [modify] input = "x.ttf" (compiler139): the
            # generic second-assignment wording below reads
            # as if a first assignment preceded it.
            return ("; a table header stands alone on its "
                    "line; put the settings on the following "
                    "lines")
        if rest[:1].isdigit() and \
                re.search(r"(?<![0-9A-Za-z_.])0$", line[:column - 1]):
            # selector_band = 020: tomllib reads the 0 and
            # stops at the next digit (compiler139).
            whole = "0" + re.match(r"[0-9]+", rest).group(0)
            return (f"; TOML integers have no leading zero; "
                    f"write {int(whole)}")
        bool_word = re.search(r"(true|false)$", line[:column - 1])
        if bool_word and rest[:1].isalpha():
            # check = truee: tomllib reads true and stops
            # (compiler139).
            whole = bool_word.group(1) + \
                _BARE_WORD.match(rest).group(0)
            return (f"; write {bool_word.group(1)}, "
                    f"not {whole}")
        if rest.startswith(("//", "/*")):
            return "; TOML comments start with #, not //"
        if rest.startswith(","):
            return ("; remove the trailing comma -- one "
                    "key = value per line (commas belong "
                    "inside arrays and inline tables)")
        if rest.startswith("]") and stripped.startswith("["):
            return ("; one ']' too many -- table headers are "
                    "[modify] and array-of-tables headers are "
                    "[[modify.glyphs]]")
        if _BARE_WORD.match(rest) and \
                re.match(r"[A-Za-z][A-Za-z0-9_-]*\s*=", rest):
            return ("; one key = value per line; put the "
                    "second assignment on its own line")
        if "=" in line[:column - 1] and (
                rest[:1] in "\"'"
                or re.fullmatch(r"true|false", rest.split()[0]
                                if rest.split() else "")):
            # check = true false / output = "a" "b": a
            # second value, not just trailing junk
            # (compiler140).
            return ("; one value per line; remove the "
                    "second value (or comment it out with #)")
        return ("; nothing may follow the value on this line "
                "except a # comment; remove the trailing text")
    if "Expected ']'" in message and stripped.startswith("["):
        return "; close the table header, e.g. [modify]"
    if ("Illegal character" in message
            and line.count('"') % 2 == 1) or \
            message.startswith('Expected "\'"'):
        return "; a quoted string is not closed on this line"
    if "Invalid value" in message:
        rest = line[column - 1:]
        word_match = _BARE_WORD.match(rest)
        if word_match:
            word = word_match.group(0)
            if word.lower() in ("true", "false"):
                return (f"; TOML booleans are lowercase: write "
                        f"{word.lower()}, not {word}")
            if word.lower() in ("none", "null"):
                return ("; TOML has no null/None value; remove "
                        "the key to use its default, or give it "
                        "a value")
            # YAML-style booleans (compiler138): only where
            # the key actually takes a boolean, so
            # profile = yes still gets the quoting advice.
            key = line[:column - 1].rsplit("=", 1)[0].strip() \
                .strip("\"'").rsplit(".", 1)[-1].strip()
            bool_keys = ("check", "quiet", "verbose",
                         "allow_checksum_mismatch",
                         "auto_remove_referencing_glyphs")
            if key in bool_keys:
                # check = tru: quoting advice would be wrong
                # for a boolean key (compiler139).
                close = difflib.get_close_matches(
                    word.lower(), ["true", "false"], n=1)
                if close:
                    return (f"; TOML booleans are true/false: "
                            f"write {close[0]}, not {word}")
            enum_choices = {
                "profile": ("auto", "standalone", "modify"),
                "format": ("text", "json"),
                "mode": ("keep-append", "replace"),
                "stab_host_time": ("forbid", "relocate"),
                **_COMPONENT_VALUES}
            if key in enum_choices:
                # profile = standalon / format = json: the
                # intended quoted value, not just "add
                # quotes" around the typo (compiler139).
                hint = _choice_hint(word, enum_choices[key])
                if hint:
                    choice = hint.rsplit("'", 2)[-2]
                    return (f'; strings need quotes: write '
                            f'"{choice}"')
            if word.lower() in ("yes", "no", "on", "off") and \
                    key in ("check", "quiet", "verbose",
                            "allow_checksum_mismatch",
                            "auto_remove_referencing_glyphs"):
                value = "true" if word.lower() in ("yes", "on") \
                    else "false"
                return (f"; TOML booleans are true/false: "
                        f"write {value}, not {word}")
            # A bare path (compiler138): the bare word alone
            # truncates out.ttf to "out" and C:\out.ttf to
            # "C", which reads as a different value.
            token = rest.split()[0].rstrip(",}]") \
                if rest.split() else word
            if any(c in token for c in "./\\:"):
                if "\\" in token:
                    return ("; paths need quotes: write "
                            f"'{token}' in single quotes (a "
                            "literal string, so backslashes "
                            "need no escaping)")
                return f'; paths need quotes: write "{token}"'
            return (f'; strings need quotes: write "{word}"')
        if rest.startswith(("~", "/", ".")):
            token = rest.split()[0].rstrip(",}]") if rest.split() \
                else rest
            return f'; paths need quotes: write "{token}"'
        if not rest.strip() or rest.lstrip().startswith("#"):
            if stripped.endswith("["):
                return ("; the array is not closed -- add its "
                        "elements and a closing ']', or remove "
                        "the line")
            if stripped.endswith("{"):
                return ("; the inline table is not closed -- "
                        "add its entries and a closing '}', or "
                        "remove the line")
            return ("; give the key a value after '=', or "
                    "remove the line to use its default")
    return ""


def _file_kind_hint(path: Path) -> str:
    """'; ...' naming a non-TOML file passed as --config
    (compiler140): a UTF-16/32 config saved by a Windows
    editor, or a ZIP/PDF/PNG/font binary picked by mistake.
    The bare decode/TOML position names none of these, and
    a ZIP's bytes even drew a misleading key = value hint.
    Error path only; acceptance and exit 2 are unchanged."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(16)
    except OSError:
        return ""
    if head.startswith((b"\xff\xfe", b"\xfe\xff",
                        b"\xff\xfe\x00\x00",
                        b"\x00\x00\xfe\xff")):
        return ("; this looks like UTF-16/32 text -- "
                "re-save the config as UTF-8")
    if head.startswith(b"PK\x03\x04"):
        return ("; this file is a ZIP archive, not a TOML "
                "config -- extract truesharp.toml and pass "
                "that file to --config")
    if head.startswith(b"%PDF-"):
        return "; this file is a PDF, not a TOML config"
    if head.startswith(b"\x89PNG"):
        return "; this file is a PNG image, not a TOML config"
    # An alphabetic magic can also start a bare TOML key
    # (true = ..., MZ = ...); only call it a binary when
    # the next byte cannot continue a key/value line.
    def _magic(magic: bytes) -> bool:
        if not head.startswith(magic):
            return False
        nxt = head[len(magic):len(magic) + 1]
        return not (nxt.isalnum() or nxt in b"_ \t=")
    if head[:4] in (b"\x00\x01\x00\x00", b"OTTO",
                    b"ttcf", b"wOFF", b"wOF2") or any(
            _magic(tag) for tag in (b"true", b"typ1")):
        return ("; this file looks like a font binary, not "
                "a TOML config -- a font goes to "
                "--input-font/--outline-font")
    # Further wrong-file picks (compiler141): other image /
    # archive / executable kinds drew a misleading syntax
    # hint from their bytes, or a bare decode error.
    for magic, kind in (
            (b"\xff\xd8\xff", "a JPEG image"),
            (b"GIF87a", "a GIF image"),
            (b"GIF89a", "a GIF image"),
            (b"\x1f\x8b", "a gzip archive"),
            (b"7z\xbc\xaf\x27\x1c", "a 7z archive"),
            (b"Rar!", "a RAR archive"),
            (b"\x7fELF", "an ELF executable"),
            (b"MZ", "a Windows executable")):
        if _magic(magic):
            return (f"; this file is {kind}, not a TOML "
                    "config")
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return ("; this file is a WebP image, not a TOML "
                "config")
    if head.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] == b"<":
        return ("; this file looks like HTML/XML text, "
                "not a TOML config")
    return ""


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
        raw = _parse_toml(path, _tomllib)
    except Exception:
        return None
    if not isinstance(raw, dict):
        return None
    value = raw.get("format")
    return value if value in ("text", "json") else None


_ABSENT_SETTING_HINTS = None


def _absent_setting_hints():
    """The hint table, built once (compiler151).

    It used to be rebuilt as a dict literal on
    every error; the contents are unchanged.
    """
    global _ABSENT_SETTING_HINTS
    if _ABSENT_SETTING_HINTS is None:
        _ABSENT_SETTING_HINTS = {
        "force": "there is no force setting -- the "
                 "output file is always replaced",
        "overwrite": "there is no overwrite setting -- "
                     "the output file is always replaced",
        "watch": "there is no watch setting -- rerun "
                 "to recompile",
        "jobs": "there is no jobs setting -- runs are "
                "single-process",
        "optimize": "there is no optimize setting",
        "optimise": "there is no optimise setting",
        "subset": "there is no subset setting -- target "
                  "glyphs are [[modify.glyphs]] entries",
        "config_file": "the config file itself is "
                       "chosen with --config PATH, not "
                       "a key inside it",
        "upem": "there is no UPEM setting -- the "
                "Standalone unitsPerEm is fixed at 2048",
        "units_per_em": "there is no units-per-em "
                        "setting -- the Standalone "
                        "unitsPerEm is fixed at 2048",
        "family": "there is no family setting",
        "name": "there is no name setting",
        "in_place": "there is no in-place setting -- "
                    "the input font and source are "
                    "never overwritten; give the output "
                    "path with the output key",
        "references": "--list-references is a CLI flag, "
                      "not a config key",
        # compiler147: font-format/log/autohint/metadata
        # settings other tools have, at both levels
        # (font_format was mis-suggested as 'format',
        # units as 'quiet', log_file as 'profile', errors
        # as 'verbose'; the rest drew the bare allowed
        # list, although the CLI side names several).
        "font_format": "there is no font-format setting "
                       "-- the output is always TrueType "
                       "bytes ('format' is the diagnostic "
                       "format)",
        "output_type": "there is no output-type setting "
                       "-- the output is always TrueType "
                       "bytes",
        "flavor": "there is no flavor setting -- the "
                  "output is always TrueType bytes",
        "flavour": "there is no flavour setting -- the "
                   "output is always TrueType bytes",
        "ttf": "there is no ttf setting -- the output "
               "is always TrueType bytes",
        "otf": "there is no otf setting -- the output "
               "is always TrueType bytes (an .otf "
               "output name still gets TrueType bytes "
               "and warns)",
        "woff": "there is no woff setting -- the output "
                "is always TrueType bytes (a .woff "
                "output name still gets TrueType bytes "
                "and warns)",
        "woff2": "there is no woff2 setting -- the "
                 "output is always TrueType bytes (a "
                 ".woff2 output name still gets "
                 "TrueType bytes and warns)",
        "variable": "there is no variable-font setting "
                    "-- the output is a static TrueType "
                    "font",
        "units": "there is no units setting -- the "
                 "Standalone unitsPerEm is fixed at "
                 "2048 and the selector band is "
                 "modify.selector_band (funits)",
        "log": "there is no log setting -- diagnostics "
               "follow the 'format' key and 'quiet' "
               "suppresses only the success summary",
        "log_file": "there is no log-file setting -- "
                    "diagnostics follow the 'format' key",
        "report": "there is no report setting -- the "
                  "summary follows the 'format' key",
        "diagnostics": "there is no diagnostics setting "
                       "-- the diagnostic format is "
                       "the 'format' key",
        "errors": "there is no errors setting -- "
                  "diagnostics follow the 'format' key "
                  "and cannot be turned off",
        "autohint": "there is no autohint setting -- "
                    "instructions come from the source",
        "hinting": "there is no hinting setting -- "
                   "hinting an existing font is "
                   "profile = \"modify\" with [modify] "
                   "input, and modify.mode picks how "
                   "existing instructions are treated",
        "gasp": "the gasp component mode goes under "
                "[modify.components] as gasp = "
                "\"keep\"|\"replace\"",
        "ppem": "there is no ppem setting -- the "
                "Standalone unitsPerEm is fixed at 2048",
        "size": "there is no size setting -- the "
                "Standalone unitsPerEm is fixed at 2048",
        "scale": "there is no scale setting -- "
                 "coordinates are never rescaled "
                 "silently",
        "rename": "there is no rename setting",
        "copyright": "there is no copyright setting",
        "author": "there is no author setting",
        "encoding": "there is no encoding setting -- "
                    "the source, config, and outline "
                    "JSON are UTF-8",
        "locale": "there is no locale setting -- "
                  "diagnostics are not localized",
        "lang": "there is no language setting -- "
                "diagnostics are not localized",
        "timeout": "there is no timeout setting -- "
                   "runs are single-process and not "
                   "time-limited",
        # compiler148: diagnostic-control, execution,
        # metadata, and operation settings other tools
        # have, at both levels (cache was mis-suggested
        # as 'check' at top level, module as 'mode' in
        # [modify], codepoints as 'components' in
        # [modify]; the rest drew the bare allowed
        # list, although the CLI side now names them).
        "trace": "there is no trace setting -- "
                 "'verbose' shows a traceback on "
                 "internal error",
        "progress": "there is no progress setting -- "
                    "the summary follows the 'format' "
                    "key",
        "stats": "there is no stats setting -- the "
                 "summary follows the 'format' key",
        "timing": "there is no timing setting",
        "warnings_as_errors":
            "there is no warnings-as-errors setting -- "
            "warnings keep exit code 0 and diagnostics "
            "cannot be turned off",
        "max_errors": "there is no max-errors setting "
                      "-- diagnostics are not capped "
                      "by a setting",
        "continue_on_error":
            "there is no continue-on-error setting",
        "fail_fast": "there is no fail-fast setting",
        "parallel": "there is no parallel setting -- "
                    "runs are single-process",
        "threads": "there is no threads setting -- "
                   "runs are single-process",
        "cache": "there is no cache setting -- "
                 "'check' validates without writing "
                 "output",
        "options": "the config file itself is chosen "
                   "with --config PATH, not a key "
                   "inside it",
        "config_path": "the config file itself is "
                       "chosen with --config PATH, "
                       "not a key inside it",
        "family_name": "there is no family-name "
                       "setting",
        "full_name": "there is no full-name setting",
        "postscript_name":
            "there is no postscript-name setting",
        "version_name": "there is no version-name "
                        "setting",
        "style": "there is no style setting",
        "weight": "there is no weight setting",
        "ascender": "there is no ascender setting -- "
                    "metrics are set in the source "
                    "(metrics())",
        "descender": "there is no descender setting "
                     "-- metrics are set in the "
                     "source (metrics())",
        "cap_height": "there is no cap-height setting "
                      "-- metrics are set in the "
                      "source (metrics())",
        "x_height": "there is no x-height setting -- "
                    "metrics are set in the source "
                    "(metrics())",
        "kerning": "there is no kerning setting",
        "ligatures": "there is no ligatures setting",
        "features": "there is no features setting",
        "include": "there is no include setting",
        "plugin": "there is no plugin setting",
        "extension": "there is no extension setting",
        "module": "there is no module setting -- "
                  "modify.mode picks how existing "
                  "instructions are treated",
        "map_file": "there is no source-map setting",
        "source_map": "there is no source-map setting",
        "precision": "there is no precision setting "
                     "-- coordinates are whole funits "
                     "and are not rounded silently",
        "epsilon": "there is no epsilon setting",
        "glyph_list": "there is no glyph-list setting "
                      "-- target glyphs are "
                      "[[modify.glyphs]] entries",
        "codepoints": "there is no codepoints setting "
                      "-- target glyphs are "
                      "[[modify.glyphs]] entries",
        "charset": "there is no charset setting -- "
                   "target glyphs are "
                   "[[modify.glyphs]] entries",
        "coverage": "there is no coverage setting -- "
                    "target glyphs are "
                    "[[modify.glyphs]] entries",
        "allow_missing": "there is no allow-missing "
                         "setting",
        "ignore_missing": "there is no ignore-missing "
                          "setting",
        "merge": "there is no merge setting -- "
                 "modify.mode = \"keep-append\" keeps "
                 "existing instructions and appends "
                 "the new ones",
        "convert": "there is no convert setting -- "
                   "the output is always TrueType "
                   "bytes",
        "extract": "there is no extract setting",
        # compiler149: target-glyph, metrics, table,
        # variable-font, metadata/style, glyph-set,
        # layout, and batch settings other tools have,
        # at both levels (skip_check/reproducible/sort/
        # prefix/color_font were mis-suggested at top
        # level, glyph_name/codepoint/gasp_mode/
        # list_glyphs/inspect/glyf/gpos/modified/
        # condensed/order/compress in [modify]; the
        # rest drew the bare allowed list, although the
        # CLI side now names them).  Component-mode,
        # selector/stab, font-input, and output-name
        # spellings are level-specific below.
        "glyph_name": "there is no glyph-name setting "
                      "-- target glyphs are "
                      "[[modify.glyphs]] entries",
        "unicode": "there is no unicode setting -- "
                   "target glyphs are "
                   "[[modify.glyphs]] entries",
        "codepoint": "there is no codepoint setting "
                     "-- target glyphs are "
                     "[[modify.glyphs]] entries",
        "gid": "there is no gid setting -- target "
               "glyphs are [[modify.glyphs]] entries",
        "advance_width": "there is no advance-width "
                         "setting -- metrics are set "
                         "in the source (metrics())",
        "lsb": "there is no lsb setting -- metrics "
               "are set in the source (metrics())",
        "rsb": "there is no rsb setting -- metrics "
               "are set in the source (metrics())",
        "line_gap": "there is no line-gap setting -- "
                    "metrics are set in the source",
        "line_height": "there is no line-height "
                       "setting -- metrics are set "
                       "in the source",
        "baseline": "there is no baseline setting -- "
                    "metrics are set in the source",
        "capheight": "there is no capheight setting "
                     "-- metrics are set in the "
                     "source (metrics())",
        "xheight": "there is no xheight setting -- "
                   "metrics are set in the source "
                   "(metrics())",
        "hinting_mode": "name the mode meant: "
                        "modify.mode "
                        "(keep-append|replace, glyph "
                        "instructions) or "
                        "[modify.components] entries "
                        "(per component)",
        "instruction_mode": "name the mode meant: "
                            "modify.mode "
                            "(keep-append|replace, "
                            "glyph instructions) or "
                            "[modify.components] "
                            "entries (per component)",
        "skip_check": "there is no skip-check setting "
                      "-- 'check' validates without "
                      "writing output",
        "no_validate": "there is no no-validate "
                       "setting -- validation cannot "
                       "be turned off ('check' "
                       "validates without writing "
                       "output)",
        "validate_font": "the validate-only setting "
                         "is 'check'",
        "ignore_errors": "there is no ignore-errors "
                         "setting -- diagnostics "
                         "cannot be turned off",
        "list_glyphs": "there is no list-glyphs "
                       "setting -- target glyphs are "
                       "[[modify.glyphs]] entries "
                       "(--list-references is a CLI "
                       "flag)",
        "dump": "there is no dump setting -- the "
                "summary follows the 'format' key",
        "inspect": "there is no inspect setting -- "
                   "the summary follows the 'format' "
                   "key",
        "info": "there is no info setting",
        "about": "there is no about setting",
        "license": "there is no license setting",
        "os2": "there is no OS/2 table setting -- "
               "only fpgm, prep, cvt, glyph_instr, "
               "and gasp have component modes "
               "([modify.components])",
        "head": "there is no head table setting -- "
                "only fpgm, prep, cvt, glyph_instr, "
                "and gasp have component modes "
                "([modify.components])",
        "name_table": "there is no name table setting",
        "post": "there is no post table setting",
        "cmap": "there is no cmap table setting -- "
                "target glyphs are "
                "[[modify.glyphs]] entries",
        "maxp": "there is no maxp table setting",
        "hmtx": "there is no hmtx table setting -- "
                "metrics are set in the source "
                "(metrics())",
        "glyf": "there is no glyf table setting -- "
                "the glyph-instruction component "
                "mode is [modify.components] "
                "glyph_instr",
        "loca": "there is no loca table setting",
        "kern": "there is no kern table setting",
        "gpos": "there is no GPOS table setting",
        "gsub": "there is no GSUB table setting",
        "variable_font": "there is no variable-font "
                         "setting -- the output is a "
                         "static TrueType font",
        "instances": "there is no instances setting "
                     "-- the output is a static "
                     "TrueType font",
        "axes": "there is no axes setting -- the "
                "output is a static TrueType font",
        "axis": "there is no axis setting -- the "
                "output is a static TrueType font",
        "designspace": "there is no designspace "
                       "setting -- the source is a "
                       ".tsharp/.trs file",
        "ufo": "there is no UFO setting -- the "
               "source is a .tsharp/.trs file and "
               "outlines come from 'outline_json'/"
               "'outline_font'",
        "opentype": "there is no OpenType setting -- "
                    "the output is always TrueType "
                    "bytes",
        "truetype": "there is no TrueType setting -- "
                    "the output is always TrueType "
                    "bytes",
        "cff": "there is no CFF setting -- the "
               "output is always TrueType bytes",
        "type1": "there is no Type 1 setting -- the "
                 "output is always TrueType bytes",
        "postscript": "there is no PostScript setting "
                      "-- the output is always "
                      "TrueType bytes",
        "svg": "there is no SVG setting -- the output "
               "is always TrueType bytes",
        "colr": "there is no COLR setting -- the "
                "output is a static TrueType font",
        "bitmap": "there is no bitmap setting -- the "
                  "output is a static TrueType font",
        "color_font": "there is no color-font setting "
                      "-- the output is a static "
                      "TrueType font",
        "emoji": "there is no emoji setting -- the "
                 "output is a static TrueType font",
        "copy_metrics": "there is no copy-metrics "
                        "setting -- 'outline_font' "
                        "borrows outlines only, "
                        "metrics are set in the "
                        "source (metrics())",
        "copy_kerning": "there is no copy-kerning "
                        "setting -- kerning is not "
                        "borrowed",
        "remove_hints": "there is no remove-hints "
                        "setting -- modify.mode = "
                        "\"replace\" replaces "
                        "existing instructions",
        "clear_hints": "there is no clear-hints "
                       "setting -- modify.mode = "
                       "\"replace\" replaces "
                       "existing instructions",
        "deterministic": "there is no deterministic "
                         "setting",
        "reproducible": "there is no reproducible "
                        "setting",
        "timestamp": "there is no timestamp setting",
        "modified": "there is no modified setting -- "
                    "modify.mode picks how existing "
                    "instructions are treated",
        "seed": "there is no seed setting",
        "font_name": "there is no font-name setting",
        "subfamily": "there is no subfamily setting",
        "italic": "there is no italic setting",
        "bold": "there is no bold setting",
        "oblique": "there is no oblique setting",
        "condensed": "there is no condensed setting",
        "expanded": "there is no expanded setting",
        "width_class": "there is no width-class "
                       "setting",
        "weight_class": "there is no weight-class "
                        "setting",
        "vendor": "there is no vendor setting",
        "vendor_id": "there is no vendor-id setting",
        "author_name": "there is no author-name "
                       "setting",
        "embedding": "there is no embedding setting",
        "panose": "there is no PANOSE setting",
        "unicode_range": "there is no unicode-range "
                         "setting -- target glyphs "
                         "are [[modify.glyphs]] "
                         "entries",
        "codepage": "there is no codepage setting",
        "code_page": "there is no code-page setting",
        "install": "there is no install setting -- "
                   "the 'output' key gives the font "
                   "file path",
        "uninstall": "there is no uninstall setting",
        "preview": "there is no preview setting",
        "render": "there is no render setting",
        "sample": "there is no sample setting",
        "glyph_order": "there is no glyph-order "
                       "setting",
        "sort": "there is no sort setting -- "
                "'format' is the diagnostic format",
        "order": "there is no order setting -- "
                 "modify.mode picks how existing "
                 "instructions are treated",
        "reorder": "there is no reorder setting",
        "rename_glyphs": "there is no rename-glyphs "
                         "setting",
        "prefix": "there is no prefix setting -- "
                  "'profile' picks the profile",
        "suffix": "there is no suffix setting",
        "exclude": "there is no exclude setting -- "
                   "target glyphs are "
                   "[[modify.glyphs]] entries",
        "exclude_glyphs": "there is no "
                          "exclude-glyphs setting -- "
                          "target glyphs are "
                          "[[modify.glyphs]] entries",
        "include_glyphs": "there is no "
                          "include-glyphs setting -- "
                          "target glyphs are "
                          "[[modify.glyphs]] entries",
        "only": "there is no only setting -- target "
                "glyphs are [[modify.glyphs]] "
                "entries",
        "filter": "there is no filter setting -- "
                  "target glyphs are "
                  "[[modify.glyphs]] entries",
        "selection": "there is no selection setting "
                     "-- target glyphs are "
                     "[[modify.glyphs]] entries "
                     "(modify.selector_band is the "
                     "band half-width)",
        "range": "there is no range setting -- "
                 "target glyphs are "
                 "[[modify.glyphs]] entries",
        "subset_file": "there is no subset-file "
                       "setting -- target glyphs "
                       "are [[modify.glyphs]] "
                       "entries",
        "unicodes": "there is no unicodes setting -- "
                    "target glyphs are "
                    "[[modify.glyphs]] entries",
        "text_file": "there is no text-file setting "
                     "-- target glyphs are "
                     "[[modify.glyphs]] entries",
        "layout_features": "there is no "
                           "layout-features setting",
        "ligature": "there is no ligature setting",
        "substitution": "there is no substitution "
                        "setting",
        "positioning": "there is no positioning "
                       "setting",
        "anchors": "there is no anchors setting",
        "batch": "there is no batch setting -- "
                 "exactly one source file is taken",
        "recursive": "there is no recursive setting "
                     "-- exactly one source file is "
                     "taken",
        "glob": "there is no glob setting -- exactly "
                "one source file is taken",
        "compress": "there is no compress setting -- "
                    "the output is always TrueType "
                    "bytes",
        "compression": "there is no compression "
                       "setting -- the output is "
                       "always TrueType bytes",
        "minify": "there is no minify setting -- "
                  'format = "json" prints one '
                  "indented JSON object",
        "pretty": "there is no pretty setting -- "
                  'format = "json" prints one '
                  'indented JSON object, format = '
                  '"text" is the human-readable '
                  "form",
        "indent": "there is no indent setting -- "
                  'format = "json" prints one '
                  "indented JSON object",
        "sort_keys": "there is no sort-keys setting",
        "yaml": "there is no YAML setting -- the "
                "diagnostic format is the 'format' "
                "key and the config file is TOML",
        # compiler150: target-glyph, metrics, table,
        # variable-font/format, metadata/style,
        # glyph-set/layout, hinting-internal,
        # execution/output/input/config, diagnostic,
        # reference/checksum/band/stab, and profile
        # spellings at both levels (math/mort/feat
        # were mis-suggested as 'format' at top
        # level, export_font/new_font as
        # 'outline_font', diag_format as 'format',
        # check_mode as 'check', glyph_names/
        # glyph_id/glyph_ids as 'glyphs' and
        # code_point as 'components' in [modify],
        # referencing_glyphs/checksum_mismatch as
        # the opt-in/checksum keys, code/move as
        # 'mode' in [modify]; the rest drew the
        # bare allowed list, although the CLI side
        # now names them).  remove_glyphs in
        # [modify] keeps its earlier opt-in text.
        "glyph_names": "there is no glyph-names setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "glyph_id": "there is no glyph-id setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "glyph_ids": "there is no glyph-ids setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "char": "there is no char setting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "character": "there is no character setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "characters": "there is no characters setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "chars": "there is no chars setting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "code_point": "there is no code-point setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "char_code": "there is no char-code setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "unicode_codepoint": "there is no unicode-codepoint setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "advance": "there is no advance setting -- metrics are "
                 "set in the source (metrics())",
        "left_side_bearing": "there is no left-side-bearing setting -- "
                 "metrics are set in the source (metrics())",
        "right_side_bearing": "there is no right-side-bearing setting -- "
                 "metrics are set in the source (metrics())",
        "typo_ascender": "there is no typo-ascender setting -- metrics "
                 "are set in the source (metrics())",
        "typo_descender": "there is no typo-descender setting -- "
                 "metrics are set in the source (metrics())",
        "win_ascent": "there is no win-ascent setting -- metrics "
                 "are set in the source (metrics())",
        "win_descent": "there is no win-descent setting -- metrics "
                 "are set in the source (metrics())",
        "width": "there is no width setting -- the advance "
                 "width is set in the source (metrics()) and "
                 "the width class is not configurable",
        "height": "there is no height setting -- metrics are "
                 "set in the source (metrics())",
        "font_size": "there is no font-size setting -- the "
                 "Standalone unitsPerEm is fixed at 2048",
        "point_size": "there is no point-size setting -- the "
                 "Standalone unitsPerEm is fixed at 2048",
        "em_size": "there is no em-size setting -- the "
                 "Standalone unitsPerEm is fixed at 2048",
        "hhea": "there is no hhea table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "vhea": "there is no vhea table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "vmtx": "there is no vmtx table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "gvar": "there is no gvar table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "fvar": "there is no fvar table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "avar": "there is no avar table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "hvar": "there is no hvar table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "mvar": "there is no mvar table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "stat": "there is no stat table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "meta": "there is no meta table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "gdef": "there is no gdef table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "base": "there is no base table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "jstf": "there is no jstf table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "math": "there is no math table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "sbix": "there is no sbix table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "cbdt": "there is no cbdt table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "cpal": "there is no cpal table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "hdmx": "there is no hdmx table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "ltsh": "there is no ltsh table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "vdmx": "there is no vdmx table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "morx": "there is no morx table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "mort": "there is no mort table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "feat": "there is no feat table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "dsig": "there is no dsig table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "ebdt": "there is no ebdt table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "eblc": "there is no eblc table setting -- only fpgm, "
                 "prep, cvt, glyph_instr, and gasp have "
                 "component modes ([modify.components])",
        "variation": "there is no variation setting -- the output "
                 "is a static TrueType font",
        "variations": "there is no variations setting -- the output "
                 "is a static TrueType font",
        "named_instances": "there is no named-instances setting -- the "
                 "output is a static TrueType font",
        "instance": "there is no instance setting -- the output "
                 "is a static TrueType font",
        "eot": "there is no eot setting -- the output is "
                 "always TrueType bytes",
        "pfa": "there is no pfa setting -- the output is "
                 "always TrueType bytes",
        "pfb": "there is no pfb setting -- the output is "
                 "always TrueType bytes",
        "ttc": "there is no ttc setting -- the output is "
                 "always TrueType bytes",
        "otc": "there is no otc setting -- the output is "
                 "always TrueType bytes",
        "collection": "there is no collection setting -- the output "
                 "is always TrueType bytes",
        "font_collection": "there is no font-collection setting -- the "
                 "output is always TrueType bytes",
        "webfont": "there is no webfont setting -- the output is "
                 "always TrueType bytes",
        "svg_font": "there is no svg-font setting -- the output "
                 "is always TrueType bytes",
        "manufacturer": "there is no manufacturer setting",
        "designer": "there is no designer setting",
        "description": "there is no description setting",
        "sample_text": "there is no sample-text setting",
        "trademark": "there is no trademark setting",
        "unique_id": "there is no unique-id setting",
        "created": "there is no created setting",
        "creation_date": "there is no creation-date setting",
        "fs_type": "there is no fs-type setting",
        "slant": "there is no slant setting",
        "small_caps": "there is no small-caps setting",
        "all_caps": "there is no all-caps setting",
        "monospace": "there is no monospace setting",
        "serif": "there is no serif setting",
        "sans_serif": "there is no sans-serif setting",
        "platform": "there is no platform setting",
        "name_id": "there is no name-id setting",
        "language_id": "there is no language-id setting",
        "script_tag": "there is no script-tag setting",
        "feature_tag": "there is no feature-tag setting",
        "font_version": "there is no font-version setting -- the font "
                 "version is not configurable",
        "revision": "there is no revision setting -- the font "
                 "version is not configurable",
        "permissions": "there is no permissions setting -- embedding "
                 "permissions are not configurable",
        "language": "there is no language setting -- diagnostics "
                 "are not localized and name-table languages "
                 "are not configurable",
        "keep_glyphs": "there is no keep-glyphs setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "drop_glyphs": "there is no drop-glyphs setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "glyph_set": "there is no glyph-set setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "character_set": "there is no character-set setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "string": "there is no string setting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "all_glyphs": "there is no all-glyphs setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "unused_glyphs": "there is no unused-glyphs setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "unused": "there is no unused setting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "remove_glyphs": "there is no remove-glyphs setting -- target "
                 "glyphs are [[modify.glyphs]] entries, and "
                 "the referencing-glyph opt-in is "
                 "'modify.auto_remove_referencing_glyphs'",
        "delete_glyphs": "there is no delete-glyphs setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "hint_glyphs": "there is no hint-glyphs setting -- hinting "
                 "an existing font is profile = \"modify\" with "
                 "[modify] input, target glyphs are "
                 "[[modify.glyphs]] entries",
        "glyph_count": "there is no glyph-count setting -- the glyph "
                 "count comes from the source and the input "
                 "font",
        "num_glyphs": "there is no num-glyphs setting -- the glyph "
                 "count comes from the source and the input "
                 "font",
        "glyph_index": "there is no glyph-index setting -- a glyph "
                 "id target is a [[modify.glyphs]] gid entry",
        "index": "there is no index setting -- a glyph id "
                 "target is a [[modify.glyphs]] gid entry",
        "feature": "there is no feature setting",
        "opentype_features": "there is no opentype-features setting",
        "alternates": "there is no alternates setting",
        "stylistic_sets": "there is no stylistic-sets setting",
        "instructions": "there is no instructions setting -- "
                 "instructions come from the source, and "
                 "modify.mode picks how existing ones are "
                 "treated",
        "instruction": "there is no instruction setting -- "
                 "instructions come from the source, and "
                 "modify.mode picks how existing ones are "
                 "treated",
        "bytecode": "there is no bytecode setting -- instructions "
                 "come from the source",
        "glyph_instructions": "there is no glyph-instructions setting -- "
                 "the glyph-instruction component mode is "
                 "[modify.components] glyph_instr",
        "control_values": "there is no control-values setting -- the "
                 "cvt component mode is [modify.components] "
                 "cvt",
        "dpi": "there is no dpi setting",
        "resolution": "there is no resolution setting",
        "gridfit": "there is no gridfit setting",
        "grid_fitting": "there is no grid-fitting setting",
        "stem": "there is no stem setting",
        "stems": "there is no stems setting",
        "blue_zones": "there is no blue-zones setting",
        "zones": "there is no zones setting",
        "delta": "there is no delta setting",
        "hinted": "there is no hinted setting",
        "unhinted": "there is no unhinted setting",
        "autohinted": "there is no autohinted setting",
        "manual_hinting": "there is no manual-hinting setting",
        "cleartype": "there is no cleartype setting",
        "clear_type": "there is no clear-type setting",
        "grayscale": "there is no grayscale setting",
        "subpixel": "there is no subpixel setting",
        "rendering": "there is no rendering setting",
        "interactive": "there is no interactive setting",
        "prompt": "there is no prompt setting",
        "yes": "there is no yes setting",
        "assume_yes": "there is no assume-yes setting",
        "non_interactive": "there is no non-interactive setting",
        "benchmark": "there is no benchmark setting",
        "temp_dir": "there is no temp-dir setting",
        "tmp_dir": "there is no tmp-dir setting",
        "work_dir": "there is no work-dir setting",
        "cwd": "there is no cwd setting",
        "chdir": "there is no chdir setting",
        "out_path": "the output path key is 'output' (or "
                 "'modify.output' in [modify])",
        "result": "the output path key is 'output' (or "
                 "'modify.output' in [modify])",
        "export": "the output path key is 'output' (or "
                 "'modify.output' in [modify])",
        "export_font": "the output path key is 'output' (a font "
                 "input is 'modify.input' for Modify or "
                 "'outline_font' for Standalone)",
        "save": "the output path key is 'output' (or "
                 "'modify.output' in [modify])",
        "save_as": "the output path key is 'output' (or "
                 "'modify.output' in [modify])",
        "write": "the output path key is 'output' ('check' "
                 "writes no output)",
        "generate": "there is no generate setting -- the source "
                 "file is the CLI positional argument, profile "
                 "= \"standalone\" synthesizes a new font and "
                 "profile = \"modify\" hints an existing one",
        "build": "there is no build setting -- the source file "
                 "is the CLI positional argument, profile = "
                 "\"standalone\" synthesizes a new font and "
                 "profile = \"modify\" hints an existing one",
        "compile": "there is no compile setting -- the source "
                 "file is the CLI positional argument, profile "
                 "= \"standalone\" synthesizes a new font and "
                 "profile = \"modify\" hints an existing one",
        "create": "there is no create setting -- the source "
                 "file is the CLI positional argument, profile "
                 "= \"standalone\" synthesizes a new font and "
                 "profile = \"modify\" hints an existing one",
        "inputs": "name the input meant: the source file is the "
                 "CLI positional argument, the Modify input "
                 "font is 'modify.input'",
        "source_path": "the source file is the CLI positional "
                 "argument, not a config key",
        "script": "the source file is the CLI positional "
                 "argument, not a config key",
        "code": "the source file is the CLI positional "
                 "argument, not a config key (modify.mode is "
                 "keep-append|replace)",
        "hint_source": "the source file is the CLI positional "
                 "argument, not a config key",
        "cfg": "the config file itself is chosen with "
                 "--config PATH, not a key inside it",
        "conf": "the config file itself is chosen with "
                 "--config PATH, not a key inside it",
        "ini": "there is no ini setting -- the config file "
                 "is TOML, chosen with --config PATH",
        "ignore_config": "--no-config is a CLI flag, not a config key",
        "project": "there is no project setting",
        "manifest": "there is no manifest setting",
        "check_only": "the validate-only setting is 'check'",
        "check_mode": "the validate-only setting is 'check'",
        "test": "there is no test setting -- 'check' "
                 "validates without writing output",
        "self_test": "there is no self-test setting -- 'check' "
                 "validates without writing output",
        "doctor": "there is no doctor setting -- 'check' "
                 "validates without writing output",
        "lint_only": "the validate-only setting is 'check'",
        "dryrun": "the validate-only setting is 'check'",
        "inplace": "there is no inplace setting -- the input "
                 "font and source are never overwritten; give "
                 "the output path with the output key",
        "force_overwrite": "there is no force-overwrite setting -- the "
                 "output file is always replaced",
        "clobber": "there is no clobber setting -- the output "
                 "file is always replaced",
        "no_clobber": "there is no no-clobber setting -- the output "
                 "file is always replaced",
        "create_dirs": "there is no create-dirs setting -- the "
                 "'output' key gives the full output path and "
                 "its directory is created as needed",
        "mkdir": "there is no mkdir setting -- the 'output' "
                 "key gives the full output path and its "
                 "directory is created as needed",
        "parents": "there is no parents setting -- the 'output' "
                 "key gives the full output path and its "
                 "directory is created as needed",
        "copy": "there is no copy setting -- the output path "
                 "key is 'output'",
        "move": "there is no move setting -- the output path "
                 "key is 'output' (modify.mode is "
                 "keep-append|replace)",
        "show_warnings": "there is no show-warnings setting -- "
                 "diagnostics always show ('quiet' suppresses "
                 "only the success summary)",
        "hide_warnings": "there is no hide-warnings setting -- "
                 "diagnostics cannot be turned off ('quiet' "
                 "suppresses only the success summary)",
        "suppress_warnings": "there is no suppress-warnings setting -- "
                 "diagnostics cannot be turned off ('quiet' "
                 "suppresses only the success summary)",
        "warning_level": "there is no warning-level setting -- "
                 "diagnostics are not capped or leveled by a "
                 "setting",
        "max_warnings": "there is no max-warnings setting -- "
                 "diagnostics are not capped or leveled by a "
                 "setting",
        "diagnostic_format": "the diagnostic format key is 'format'",
        "output_json": "for JSON diagnostics write format = \"json\" "
                 "('output' is the output path)",
        "json_diagnostics": "for JSON diagnostics write format = \"json\"",
        "diagnostics_json": "for JSON diagnostics write format = \"json\"",
        "diag_format": "the diagnostic format key is 'format'",
        "sarif": "there is no sarif setting -- the diagnostic "
                 "format is the 'format' key",
        "xml": "there is no xml setting -- the diagnostic "
                 "format is the 'format' key",
        "warnings_only": "there is no warnings-only setting -- "
                 "diagnostics follow the 'format' key and "
                 "cannot be filtered by severity",
        "errors_only": "there is no errors-only setting -- "
                 "diagnostics follow the 'format' key and "
                 "cannot be filtered by severity",
        "summary": "there is no summary setting -- the summary "
                 "follows the 'format' key",
        "summary_only": "there is no summary-only setting -- 'check' "
                 "validates without writing output and the "
                 "summary follows the 'format' key",
        "detailed": "there is no detailed setting -- 'verbose' "
                 "shows a traceback on internal error and "
                 "'quiet' suppresses only the success summary",
        "brief": "there is no brief setting -- 'verbose' shows "
                 "a traceback on internal error and 'quiet' "
                 "suppresses only the success summary",
        "human_readable": "for human-readable diagnostics write format "
                 "= \"text\" (format = \"json\" is the "
                 "machine-readable form)",
        "message": "there is no message setting -- diagnostics "
                 "follow the 'format' key",
        "messages": "there is no messages setting -- diagnostics "
                 "follow the 'format' key",
        "stderr": "there is no stderr setting -- diagnostics "
                 "follow the 'format' key",
        "show_references": "--list-references is a CLI flag, not a "
                 "config key",
        "referencing_glyphs": "name the key meant: --list-references is a "
                 "CLI flag, the opt-in key is "
                 "'modify.auto_remove_referencing_glyphs'",
        "ignore_checksums": "the checksum key is "
                 "'modify.allow_checksum_mismatch'",
        "fix_checksum": "there is no fix-checksum setting -- "
                 "'modify.allow_checksum_mismatch' tolerates a "
                 "table checksum mismatch",
        "checksum_mismatch": "the checksum key is "
                 "'modify.allow_checksum_mismatch'",
        "band_size": "the selector band belongs in the [modify] "
                 "table as 'modify.selector_band'",
        "host": "there is no host setting -- the stab setting "
                 "is 'modify.stab_host_time'",
        "coexist": "there is no coexist setting -- "
                 "modify.stab_host_time = \"relocate\" allows "
                 "stab host-time coexistence",
        "relocate": "the stab setting is modify.stab_host_time = "
                 "\"relocate\"",
        "forbid": "the stab setting is modify.stab_host_time = "
                 "\"forbid\"",
        "patch_font": "hinting an existing font is profile = "
                 "\"modify\" with [modify] input",
        "edit_existing": "hinting an existing font is profile = "
                 "\"modify\" with [modify] input",
        "new_font": "synthesizing a new font is profile = "
                 "\"standalone\" (a font input is 'modify.input' "
                 "for Modify or 'outline_font' for Standalone)",
        "from_scratch": "synthesizing a new font is profile = "
                 "\"standalone\"",
        "table": "there is no table setting",
        "tables": "there is no tables setting",
        "table_tag": "there is no table-tag setting",
        "drop_table": "there is no drop-table setting",
        "keep_table": "there is no keep-table setting",
        "remove_table": "there is no remove-table setting",
        "strip": "there is no strip setting",
        "strip_hints": "there is no strip-hints setting",
        "strip_tables": "there is no strip-tables setting",
        "prune": "there is no prune setting",
        "normalize": "there is no normalize setting",
        "sort_glyphs": "there is no sort-glyphs setting",
        "sort_tables": "there is no sort-tables setting",
        "table_order": "there is no table-order setting",
        "recalculate": "there is no recalculate setting",
        "update_checksums": "there is no update-checksums setting",
        "fix": "there is no fix setting",
        "repair": "there is no repair setting",
        # compiler151: the absent settings above at
        # both levels (proof was mis-suggested as
        # 'profile' at top level, completion/init/
        # add_glyph/glyph_file/points/only_glyphs/
        # retain_glyphs/prune_glyphs in [modify]; the
        # rest drew the bare allowed list, although the
        # CLI side now names them).
        "random_seed": "there is no random-seed setting",
        "date": "there is no date setting",
        "time": "there is no time setting",
        "version_string": "there is no version-string setting",
        "font_family": "there is no font-family setting",
        "ps_name": "there is no ps-name setting",
        "style_name": "there is no style-name setting",
        "underline": "there is no underline setting",
        "strikeout": "there is no strikeout setting",
        "superscript": "there is no superscript setting",
        "subscript": "there is no subscript setting",
        "smallcaps": "there is no smallcaps setting",
        "kern_table": "there is no kern-table setting",
        "glyph_instr_mode": "the glyph-instruction component "
                 "mode goes under [modify.components] as "
                 "glyph_instr",
        "fpgm_mode": "the fpgm component mode goes under "
                 "[modify.components] as fpgm",
        "prep_mode": "the prep component mode goes under "
                 "[modify.components] as prep",
        "cvt_mode": "the cvt component mode goes under "
                 "[modify.components] as cvt",
        "subset_font": "there is no subset-font setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "prune_glyphs": "there is no prune-glyphs setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "retain_glyphs": "there is no retain-glyphs setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "only_glyphs": "there is no only-glyphs setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "namespace": "there is no namespace setting",
        "embed": "there is no embed setting",
        "installable": "there is no installable setting",
        "editable": "there is no editable setting",
        "print": "there is no print setting -- 'check' "
                 "validates without writing output",
        "web": "there is no web setting -- the output is "
                 "always TrueType bytes",
        "brotli": "there is no brotli setting -- the output "
                 "is always TrueType bytes",
        "zopfli": "there is no zopfli setting -- the output "
                 "is always TrueType bytes",
        "optimization": "there is no optimization setting",
        "strip_names": "there is no strip-names setting",
        "drop_names": "there is no drop-names setting",
        "keep_names": "there is no keep-names setting",
        "hinting_engine": "there is no hinting-engine setting "
                 "-- instructions come from the source",
        "auto_hint": "there is no auto-hint setting -- "
                 "instructions come from the source",
        "ttfautohint": "there is no ttfautohint setting -- "
                 "instructions come from the source",
        "freetype": "there is no freetype setting",
        "interpreter": "there is no interpreter setting",
        "antialias": "there is no antialias setting",
        "rasterize": "there is no rasterize setting",
        "preview_image": "there is no preview-image setting",
        "specimen": "there is no specimen setting",
        "proof": "there is no proof setting -- 'check' "
                 "validates without writing output",
        "dump_tables": "there is no dump-tables setting",
        "font_info": "there is no font-info setting",
        "list_tables": "there is no list-tables setting",
        "show_glyphs": "there is no show-glyphs setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "show_tables": "there is no show-tables setting",
        "glyph_info": "there is no glyph-info setting",
        "table_info": "there is no table-info setting",
        "checksum_only": "there is no checksum-only setting "
                 "-- the checksum key is "
                 "modify.allow_checksum_mismatch",
        "verify_checksum": "there is no verify-checksum "
                 "setting -- the checksum key is "
                 "modify.allow_checksum_mismatch",
        "font_validator": "the validate-only setting is 'check'",
        "ots": "there is no ots setting -- the validate-only "
                 "setting is 'check'",
        "sanitize": "there is no sanitize setting",
        "roundtrip": "there is no roundtrip setting",
        "decompile": "there is no decompile setting",
        "disassemble": "there is no disassemble setting",
        "assemble": "there is no assemble setting -- the "
                 "source file is the CLI positional argument",
        "source_map": "there is no source-map setting",
        "debug_info": "there is no debug-info setting -- "
                 "'verbose' shows a traceback on internal error",
        "symbols": "there is no symbols setting",
        "strip_debug": "there is no strip-debug setting",
        "profile_name": "there is no profile-name setting -- "
                 "the profile key is 'profile'",
        "preset": "there is no preset setting",
        "template": "there is no template setting",
        "scaffold": "there is no scaffold setting",
        "init": "there is no init setting",
        "new": "synthesizing a new font is profile = "
                 "\"standalone\"",
        "add_glyph": "there is no add-glyph setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "add_glyphs": "there is no add-glyphs setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "insert_glyph": "there is no insert-glyph setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "delete_glyph": "there is no delete-glyph setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "replace_glyph": "there is no replace-glyph setting "
                 "-- target glyphs are [[modify.glyphs]] "
                 "entries",
        "edit_glyph": "there is no edit-glyph setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "glyph_file": "there is no glyph-file setting -- "
                 "outlines come from 'outline_json'/"
                 "'outline_font'",
        "contours": "there is no contours setting -- "
                 "outlines come from 'outline_json'/"
                 "'outline_font'",
        "points": "there is no points setting -- outlines "
                 "come from 'outline_json'/'outline_font'",
        "coordinates": "there is no coordinates setting -- "
                 "outlines come from 'outline_json'/"
                 "'outline_font'",
        "em": "there is no em setting -- the Standalone "
                 "unitsPerEm is fixed at 2048",
        "grid": "there is no grid setting",
        "snap": "there is no snap setting",
        "round": "there is no round setting -- coordinates "
                 "are whole funits and are not rounded "
                 "silently",
        "rounding": "there is no rounding setting -- "
                 "coordinates are whole funits and are not "
                 "rounded silently",
        "tolerance": "there is no tolerance setting",
        "threshold": "there is no threshold setting -- the "
                 "selector band is modify.selector_band",
        "iterations": "there is no iterations setting",
        "passes": "there is no passes setting",
        "level": "there is no level setting",
        "workers": "there is no workers setting -- runs are "
                 "single-process",
        "cache_dir": "there is no cache-dir setting",
        "incremental": "there is no incremental setting -- "
                 "rerun to recompile",
        "rebuild": "there is no rebuild setting -- rerun to "
                 "recompile",
        "clean": "there is no clean setting",
        "dependencies": "there is no dependencies setting",
        "response_file": "there is no response-file setting",
        "options_file": "the config file itself is chosen "
                 "with --config PATH, not a key inside it",
        "env": "there is no env setting",
        "home": "there is no home setting",
        "completion": "there is no completion setting",
        "print_config": "there is no print-config setting",
        "show_config": "there is no show-config setting",
        "dump_config": "there is no dump-config setting",
        "defaults": "there is no defaults setting",
        "list_options": "there is no list-options setting",
        "capabilities": "there is no capabilities setting",
        "selftest": "there is no selftest setting -- 'check' "
                 "validates without writing output",
        "health": "there is no health setting -- 'check' "
                 "validates without writing output",
        "status": "there is no status setting",
        "changelog": "there is no changelog setting",
        "update": "there is no update setting",
        "publish": "there is no publish setting",
        "package": "there is no package setting",
        "sign": "there is no sign setting",
        "foundry": "there is no foundry setting",
        "designer_name": "there is no designer-name setting",
        "manufacturer_name": "there is no manufacturer-name "
                 "setting",
        "preview_text": "there is no preview-text setting",
        "test_string": "there is no test-string setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "pangram": "there is no pangram setting",
        "character_map": "there is no character-map setting "
                 "-- target glyphs are [[modify.glyphs]] "
                 "entries",
        "ranges": "there is no ranges setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "code_points": "there is no code-points setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "glyph_range": "there is no glyph-range setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "subset_text": "there is no subset-text setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "input_text": "there is no input-text setting -- "
                 "target glyphs are [[modify.glyphs]] entries",
        "corpus": "there is no corpus setting -- target "
                 "glyphs are [[modify.glyphs]] entries",
        "transform": "there is no transform setting -- "
                 "coordinates are never rescaled silently",
        "matrix": "there is no matrix setting -- coordinates "
                 "are never rescaled silently",
        "layers": "there is no layers setting",
        "masters": "there is no masters setting",
        "memory": "there is no memory setting",
        # compiler152: the rendering/subset/metadata/feature-file settings above at both
        # levels drew the bare allowed list, although the CLI side now names them.
        "gamma": "there is no gamma setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "contrast": "there is no contrast setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "lcd": "there is no lcd setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "subpixel_rendering": "there is no subpixel-rendering setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "grayscale_rendering": "there is no grayscale-rendering setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "cleartype_rendering": "there is no cleartype-rendering setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "font_smoothing": "there is no font-smoothing setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "text_rendering": "there is no text-rendering setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "stem_darkening": "there is no stem-darkening setting -- "
                 "rendering is the rasterizer's job -- "
                 "this compiler does not render",
        "retain_gids": "there is no retain-gids setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "legacy_cmap": "there is no legacy-cmap setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "symbol_cmap": "there is no symbol-cmap setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "unicode_cmap": "there is no unicode-cmap setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "name_ids": "there is no name-ids setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "name_legacy": "there is no name-legacy setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "name_languages": "there is no name-languages setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "layout_scripts": "there is no layout-scripts setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "notdef_glyph": "there is no notdef-glyph setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "recommended_glyphs": "there is no recommended-glyphs setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "no_layout_closure": "there is no no-layout-closure setting -- "
                 "there is no subsetting -- target glyphs "
                 "are [[modify.glyphs]] entries",
        "passthrough_tables": "there is no passthrough-tables setting -- "
                 "tables are not selectable in the config",
        "drop_tables": "there is no drop-tables setting -- "
                 "tables are not selectable in the config",
        "head_flags": "there is no head-flags setting -- "
                 "font metadata is not set in the config",
        "mac_style": "there is no mac-style setting -- "
                 "font metadata is not set in the config",
        "fs_selection": "there is no fs-selection setting -- "
                 "font metadata is not set in the config",
        "italic_angle": "there is no italic-angle setting -- "
                 "font metadata is not set in the config",
        "underline_position": "there is no underline-position setting -- "
                 "font metadata is not set in the config",
        "underline_thickness": "there is no underline-thickness setting -- "
                 "font metadata is not set in the config",
        "strikeout_position": "there is no strikeout-position setting -- "
                 "font metadata is not set in the config",
        "strikeout_size": "there is no strikeout-size setting -- "
                 "font metadata is not set in the config",
        "typo_metrics": "there is no typo-metrics setting -- "
                 "metrics are set in the source "
                 "(metrics()), not in the config",
        "use_typo_metrics": "there is no use-typo-metrics setting -- "
                 "metrics are set in the source "
                 "(metrics()), not in the config",
        "win_metrics": "there is no win-metrics setting -- "
                 "metrics are set in the source "
                 "(metrics()), not in the config",
        "average_width": "there is no average-width setting -- "
                 "metrics are set in the source "
                 "(metrics()), not in the config",
        "avg_width": "there is no avg-width setting -- "
                 "metrics are set in the source "
                 "(metrics()), not in the config",
        "kerning_pairs": "there is no kerning-pairs setting -- "
                 "kerning is not set in the config",
        "kerning_table": "there is no kerning-table setting -- "
                 "kerning is not set in the config",
        "gpos_kerning": "there is no gpos-kerning setting -- "
                 "kerning is not set in the config",
        "feature_file": "there is no feature-file setting -- "
                 "feature files are not an input -- the "
                 "source file is the CLI positional "
                 "argument",
        "fea": "there is no fea setting -- "
                 "feature files are not an input -- the "
                 "source file is the CLI positional "
                 "argument",
        "fea_file": "there is no fea-file setting -- "
                 "feature files are not an input -- the "
                 "source file is the CLI positional "
                 "argument",
        "features_file": "there is no features-file setting -- "
                 "feature files are not an input -- the "
                 "source file is the CLI positional "
                 "argument",
        "lookups": "there is no lookups setting -- "
                 "feature files are not an input -- the "
                 "source file is the CLI positional "
                 "argument",
        "mark_classes": "there is no mark-classes setting -- "
                 "feature files are not an input -- the "
                 "source file is the CLI positional "
                 "argument",
        "embolden": "there is no embolden setting -- "
                 "glyph shapes are not emboldened -- "
                 "modify.mode picks how existing "
                 "instructions are treated",
        "hinting_level": "there is no hinting-level setting -- "
                 "instructions come from the source",
        "desubroutinize": "there is no desubroutinize setting -- "
                 "the output is always TrueType bytes (no "
                 "CFF subroutines)",
        "notdef_outline": "there is no notdef-outline setting -- "
                 "outlines come from "
                 "'outline_json'/'outline_font'",
        "cmap_format": "there is no cmap-format setting -- "
                 "'format' is the diagnostic format, not "
                 "a table format",
        "post_format": "there is no post-format setting -- "
                 "'format' is the diagnostic format, not "
                 "a table format",
        "recalc_bounds": "there is no recalc-bounds setting -- "
                 "glyph bounds come from the outlines",
        "recalc_timestamp": "there is no recalc-timestamp setting -- "
                 "head timestamps are not set in the "
                 "config",
        "no_recalc_timestamp": "there is no no-recalc-timestamp setting -- "
                 "head timestamps are not set in the "
                 "config",
        "kern_feature": "there is no kern-feature setting -- "
                 "OpenType features are not enabled in "
                 "the config",
        "frac": "there is no frac setting -- "
                 "OpenType feature tags are not enabled "
                 "in the config ('format' is the "
                 "diagnostic format)",
        "glyph_classes": "there is no glyph-classes setting -- "
                 "feature files are not an input -- "
                 "target glyphs are [[modify.glyphs]] "
                 "entries",
        # compiler153: the feature-tag/CSS/axis/script
        # settings above at both levels drew the bare
        # allowed list (cherokee was mis-suggested as
        # 'check' at top level), although the CLI side
        # now names them.
        "liga": "there is no liga setting -- OpenType feature tags are "
                  "not enabled in the config",
        "dlig": "there is no dlig setting -- OpenType feature tags are "
                  "not enabled in the config",
        "clig": "there is no clig setting -- OpenType feature tags are "
                  "not enabled in the config",
        "hlig": "there is no hlig setting -- OpenType feature tags are "
                  "not enabled in the config",
        "smcp": "there is no smcp setting -- OpenType feature tags are "
                  "not enabled in the config",
        "c2sc": "there is no c2sc setting -- OpenType feature tags are "
                  "not enabled in the config",
        "onum": "there is no onum setting -- OpenType feature tags are "
                  "not enabled in the config",
        "lnum": "there is no lnum setting -- OpenType feature tags are "
                  "not enabled in the config",
        "tnum": "there is no tnum setting -- OpenType feature tags are "
                  "not enabled in the config",
        "pnum": "there is no pnum setting -- OpenType feature tags are "
                  "not enabled in the config",
        "salt": "there is no salt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "ss01": "there is no ss01 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "cv01": "there is no cv01 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "zero": "there is no zero setting -- OpenType feature tags are "
                  "not enabled in the config",
        "ordn": "there is no ordn setting -- OpenType feature tags are "
                  "not enabled in the config",
        "sups": "there is no sups setting -- OpenType feature tags are "
                  "not enabled in the config",
        "subs": "there is no subs setting -- OpenType feature tags are "
                  "not enabled in the config",
        "sinf": "there is no sinf setting -- OpenType feature tags are "
                  "not enabled in the config",
        "numr": "there is no numr setting -- OpenType feature tags are "
                  "not enabled in the config",
        "dnom": "there is no dnom setting -- OpenType feature tags are "
                  "not enabled in the config",
        "calt": "there is no calt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "locl": "there is no locl setting -- OpenType feature tags are "
                  "not enabled in the config",
        "ccmp": "there is no ccmp setting -- OpenType feature tags are "
                  "not enabled in the config",
        "mark": "there is no mark setting -- OpenType feature tags are "
                  "not enabled in the config",
        "mkmk": "there is no mkmk setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vert": "there is no vert setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vrt2": "there is no vrt2 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "fwid": "there is no fwid setting -- OpenType feature tags are "
                  "not enabled in the config",
        "hwid": "there is no hwid setting -- OpenType feature tags are "
                  "not enabled in the config",
        "palt": "there is no palt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "font_feature_settings": "there is no font-feature-settings "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_variation_settings": "there is no font-variation-settings "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_optical_sizing": "there is no font-optical-sizing setting "
                  "-- CSS font properties are not set in the config; "
                  "this compiler does not lay out text",
        "font_kerning": "there is no font-kerning setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "font_variant": "there is no font-variant setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "font_variant_ligatures": "there is no font-variant-ligatures "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_variant_numeric": "there is no font-variant-numeric "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_variant_caps": "there is no font-variant-caps setting -- "
                  "CSS font properties are not set in the config; this "
                  "compiler does not lay out text",
        "font_variant_position": "there is no font-variant-position "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_variant_east_asian": "there is no font-variant-east-asian "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_stretch": "there is no font-stretch setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "font_weight": "there is no font-weight setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "font_style": "there is no font-style setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "font_display": "there is no font-display setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "font_synthesis": "there is no font-synthesis setting -- CSS "
                  "font properties are not set in the config; this "
                  "compiler does not lay out text",
        "font_language_override": "there is no font-language-override "
                  "setting -- CSS font properties are not set in the "
                  "config; this compiler does not lay out text",
        "font_palette": "there is no font-palette setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "letter_spacing": "there is no letter-spacing setting -- CSS "
                  "font properties are not set in the config; this "
                  "compiler does not lay out text",
        "word_spacing": "there is no word-spacing setting -- CSS font "
                  "properties are not set in the config; this compiler "
                  "does not lay out text",
        "text_transform": "there is no text-transform setting -- CSS "
                  "font properties are not set in the config; this "
                  "compiler does not lay out text",
        "wght": "there is no wght setting -- variation axes are not "
                  "selected in the config",
        "wdth": "there is no wdth setting -- variation axes are not "
                  "selected in the config",
        "opsz": "there is no opsz setting -- variation axes are not "
                  "selected in the config",
        "slnt": "there is no slnt setting -- variation axes are not "
                  "selected in the config",
        "ital": "there is no ital setting -- variation axes are not "
                  "selected in the config",
        "grad": "there is no grad setting -- variation axes are not "
                  "selected in the config",
        "greek": "there is no greek setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "cyrillic": "there is no cyrillic setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "arabic": "there is no arabic setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "hebrew": "there is no hebrew setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "devanagari": "there is no devanagari setting -- there is no "
                  "script selection; glyphs are declared in the source",
        "thai": "there is no thai setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "hangul": "there is no hangul setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "kana": "there is no kana setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "han": "there is no han setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "latin": "there is no latin setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "armenian": "there is no armenian setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "georgian": "there is no georgian setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "ethiopic": "there is no ethiopic setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "cherokee": "there is no cherokee setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "bengali": "there is no bengali setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "tamil": "there is no tamil setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "telugu": "there is no telugu setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "kannada": "there is no kannada setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "malayalam": "there is no malayalam setting -- there is no "
                  "script selection; glyphs are declared in the source",
        "gujarati": "there is no gujarati setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "gurmukhi": "there is no gurmukhi setting -- there is no script "
                  "selection; glyphs are declared in the source",
        # compiler154: the feature-tag/axis/
        # language/coverage/CSS text-layout
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "aalt": "there is no aalt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "abvf": "there is no abvf setting -- OpenType feature tags are "
                  "not enabled in the config",
        "abvs": "there is no abvs setting -- OpenType feature tags are "
                  "not enabled in the config",
        "afrc": "there is no afrc setting -- OpenType feature tags are "
                  "not enabled in the config",
        "akhn": "there is no akhn setting -- OpenType feature tags are "
                  "not enabled in the config",
        "blwf": "there is no blwf setting -- OpenType feature tags are "
                  "not enabled in the config",
        "blws": "there is no blws setting -- OpenType feature tags are "
                  "not enabled in the config",
        "case": "there is no case setting -- OpenType feature tags are "
                  "not enabled in the config",
        "chws": "there is no chws setting -- OpenType feature tags are "
                  "not enabled in the config",
        "cjct": "there is no cjct setting -- OpenType feature tags are "
                  "not enabled in the config",
        "cpct": "there is no cpct setting -- OpenType feature tags are "
                  "not enabled in the config",
        "cpsp": "there is no cpsp setting -- OpenType feature tags are "
                  "not enabled in the config",
        "dist": "there is no dist setting -- OpenType feature tags are "
                  "not enabled in the config",
        "drcs": "there is no drcs setting -- OpenType feature tags are "
                  "not enabled in the config",
        "expt": "there is no expt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "haln": "there is no haln setting -- OpenType feature tags are "
                  "not enabled in the config",
        "halt": "there is no halt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "hist": "there is no hist setting -- OpenType feature tags are "
                  "not enabled in the config",
        "hojo": "there is no hojo setting -- OpenType feature tags are "
                  "not enabled in the config",
        "jalt": "there is no jalt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "jp04": "there is no jp04 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "jp78": "there is no jp78 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "jp83": "there is no jp83 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "jp90": "there is no jp90 setting -- OpenType feature tags are "
                  "not enabled in the config",
        "ljmo": "there is no ljmo setting -- OpenType feature tags are "
                  "not enabled in the config",
        "nalt": "there is no nalt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "nlck": "there is no nlck setting -- OpenType feature tags are "
                  "not enabled in the config",
        "nukt": "there is no nukt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "pref": "there is no pref setting -- OpenType feature tags are "
                  "not enabled in the config",
        "pres": "there is no pres setting -- OpenType feature tags are "
                  "not enabled in the config",
        "pstf": "there is no pstf setting -- OpenType feature tags are "
                  "not enabled in the config",
        "pwid": "there is no pwid setting -- OpenType feature tags are "
                  "not enabled in the config",
        "qwid": "there is no qwid setting -- OpenType feature tags are "
                  "not enabled in the config",
        "rand": "there is no rand setting -- OpenType feature tags are "
                  "not enabled in the config",
        "rphf": "there is no rphf setting -- OpenType feature tags are "
                  "not enabled in the config",
        "tjmo": "there is no tjmo setting -- OpenType feature tags are "
                  "not enabled in the config",
        "twid": "there is no twid setting -- OpenType feature tags are "
                  "not enabled in the config",
        "unic": "there is no unic setting -- OpenType feature tags are "
                  "not enabled in the config",
        "valt": "there is no valt setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vatu": "there is no vatu setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vchw": "there is no vchw setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vhal": "there is no vhal setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vjmo": "there is no vjmo setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vkrn": "there is no vkrn setting -- OpenType feature tags are "
                  "not enabled in the config",
        "vpal": "there is no vpal setting -- OpenType feature tags are "
                  "not enabled in the config",
        "xtra": "there is no xtra setting -- variation axes are not "
                  "selected in the config",
        "xopq": "there is no xopq setting -- variation axes are not "
                  "selected in the config",
        "yopq": "there is no yopq setting -- variation axes are not "
                  "selected in the config",
        "ytlc": "there is no ytlc setting -- variation axes are not "
                  "selected in the config",
        "ytuc": "there is no ytuc setting -- variation axes are not "
                  "selected in the config",
        "ytas": "there is no ytas setting -- variation axes are not "
                  "selected in the config",
        "ytde": "there is no ytde setting -- variation axes are not "
                  "selected in the config",
        "ytfi": "there is no ytfi setting -- variation axes are not "
                  "selected in the config",
        "en": "there is no en setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "ja": "there is no ja setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "zh": "there is no zh setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "ko": "there is no ko setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "de": "there is no de setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "fr": "there is no fr setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "es": "there is no es setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "it": "there is no it setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "pt": "there is no pt setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "ru": "there is no ru setting -- there is no language "
                  "selection; glyphs are declared in the source",
        "hiragana": "there is no hiragana setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "katakana": "there is no katakana setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "kanji": "there is no kanji setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "cjk": "there is no cjk setting -- there is no script "
                  "selection; glyphs are declared in the source",
        "digits": "there is no digits setting -- there is no coverage "
                  "selection; glyphs are declared in the source",
        "letters": "there is no letters setting -- there is no coverage "
                  "selection; glyphs are declared in the source",
        "punctuation": "there is no punctuation setting -- there is no "
                  "coverage selection; glyphs are declared in "
                  "the source",
        "direction": "there is no direction setting -- CSS text-layout "
                  "properties are not set in the config; this "
                  "compiler does not lay out text",
        "writing_mode": "there is no writing-mode setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        "hyphens": "there is no hyphens setting -- CSS text-layout "
                  "properties are not set in the config; this "
                  "compiler does not lay out text",
        "tab_size": "there is no tab-size setting -- CSS text-layout "
                  "properties are not set in the config; this "
                  "compiler does not lay out text",
        "text_align": "there is no text-align setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        "vertical_align": "there is no vertical-align setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        "overflow_wrap": "there is no overflow-wrap setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        "word_break": "there is no word-break setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        "line_break": "there is no line-break setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        "ruby_position": "there is no ruby-position setting -- CSS "
                  "text-layout properties are not set in the "
                  "config; this compiler does not lay out text",
        # compiler155: the script-tag/feature-tag/
        # CSS/coverage/axis settings above at both
        # levels drew the bare allowed list (cher
        # was mis-suggested as 'check', orya as
        # 'format'), although the CLI side now
        # names them.
        "latn": "there is no latn setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cyrl": "there is no cyrl setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "grek": "there is no grek setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "arab": "there is no arab setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "hebr": "there is no hebr setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "hani": "there is no hani setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "hira": "there is no hira setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "hang": "there is no hang setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "deva": "there is no deva setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "beng": "there is no beng setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "taml": "there is no taml setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "telu": "there is no telu setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "knda": "there is no knda setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "mlym": "there is no mlym setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "gujr": "there is no gujr setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "guru": "there is no guru setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "armn": "there is no armn setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "geor": "there is no geor setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cher": "there is no cher setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "ethi": "there is no ethi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "laoo": "there is no laoo setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "khmr": "there is no khmr setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "mymr": "there is no mymr setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "sinh": "there is no sinh setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "orya": "there is no orya setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "mong": "there is no mong setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "tibt": "there is no tibt setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "yiii": "there is no yiii setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "bopo": "there is no bopo setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "zyyy": "there is no zyyy setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "zinh": "there is no zinh setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "abvm": "there is no abvm setting -- OpenType feature tags are "
                          "not enabled in the config",
        "blwm": "there is no blwm setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cswh": "there is no cswh setting -- OpenType feature tags are "
                          "not enabled in the config",
        "curs": "there is no curs setting -- OpenType feature tags are "
                          "not enabled in the config",
        "dtls": "there is no dtls setting -- OpenType feature tags are "
                          "not enabled in the config",
        "flac": "there is no flac setting -- OpenType feature tags are "
                          "not enabled in the config",
        "half": "there is no half setting -- OpenType feature tags are "
                          "not enabled in the config",
        "isol": "there is no isol setting -- OpenType feature tags are "
                          "not enabled in the config",
        "medi": "there is no medi setting -- OpenType feature tags are "
                          "not enabled in the config",
        "fina": "there is no fina setting -- OpenType feature tags are "
                          "not enabled in the config",
        "med2": "there is no med2 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "fin2": "there is no fin2 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "fin3": "there is no fin3 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "rclt": "there is no rclt setting -- OpenType feature tags are "
                          "not enabled in the config",
        "rlig": "there is no rlig setting -- OpenType feature tags are "
                          "not enabled in the config",
        "rtla": "there is no rtla setting -- OpenType feature tags are "
                          "not enabled in the config",
        "rtlm": "there is no rtlm setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ssty": "there is no ssty setting -- OpenType feature tags are "
                          "not enabled in the config",
        "stch": "there is no stch setting -- OpenType feature tags are "
                          "not enabled in the config",
        "titl": "there is no titl setting -- OpenType feature tags are "
                          "not enabled in the config",
        "trad": "there is no trad setting -- OpenType feature tags are "
                          "not enabled in the config",
        "rvrn": "there is no rvrn setting -- OpenType feature tags are "
                          "not enabled in the config",
        "text_indent": "there is no text-indent setting -- CSS "
                          "text-layout properties are not set in the config; "
                          "this compiler does not lay out text",
        "text_overflow": "there is no text-overflow setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "white_space": "there is no white-space setting -- CSS "
                          "text-layout properties are not set in the config; "
                          "this compiler does not lay out text",
        "text_decoration": "there is no text-decoration setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "text_shadow": "there is no text-shadow setting -- CSS "
                          "text-layout properties are not set in the config; "
                          "this compiler does not lay out text",
        "text_justify": "there is no text-justify setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "text_orientation": "there is no text-orientation setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "unicode_bidi": "there is no unicode-bidi setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "initial_letter": "there is no initial-letter setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "hanging_punctuation": "there is no hanging-punctuation setting "
                          "-- CSS text-layout properties are not set "
                          "in the config; this compiler does not lay "
                          "out text",
        "text_spacing_trim": "there is no text-spacing-trim setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "overflow": "there is no overflow setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "basic_latin": "there is no basic-latin setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "latin_1": "there is no latin-1 setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "latin_extended": "there is no latin-extended setting -- there is "
                          "no coverage selection; glyphs are declared in "
                          "the source",
        "general_punctuation": "there is no general-punctuation setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "currency_symbols": "there is no currency-symbols setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "mathematical_operators": "there is no mathematical-operators "
                          "setting -- there is no coverage "
                          "selection; glyphs are declared in the "
                          "source",
        "arrows": "there is no arrows setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "dingbats": "there is no dingbats setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "emoticons": "there is no emoticons setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "pictographs": "there is no pictographs setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "soft": "there is no soft setting -- variation axes are not "
                          "selected in the config",
        "wonk": "there is no wonk setting -- variation axes are not "
                          "selected in the config",
        "casl": "there is no casl setting -- variation axes are not "
                          "selected in the config",
        "crsv": "there is no crsv setting -- variation axes are not "
                          "selected in the config",
        "mono": "there is no mono setting -- variation axes are not "
                          "selected in the config",
        # compiler156: the script-tag/feature-tag/
        # CSS/coverage/axis settings above at both
        # levels drew the bare allowed list (falt
        # and ornm were mis-suggested as 'format'),
        # although the CLI side now names them.
        "adlm": "there is no adlm setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "aghb": "there is no aghb setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "ahom": "there is no ahom setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "armi": "there is no armi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "avst": "there is no avst setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "bali": "there is no bali setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "bamu": "there is no bamu setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "bass": "there is no bass setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "batk": "there is no batk setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "bhks": "there is no bhks setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "brah": "there is no brah setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "brai": "there is no brai setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "bugi": "there is no bugi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "buhd": "there is no buhd setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cakm": "there is no cakm setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cans": "there is no cans setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cari": "there is no cari setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cham": "there is no cham setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "chrs": "there is no chrs setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "copt": "there is no copt setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cpmn": "there is no cpmn setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "cprt": "there is no cprt setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "diak": "there is no diak setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "dogr": "there is no dogr setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "dsrt": "there is no dsrt setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "dupl": "there is no dupl setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "egyp": "there is no egyp setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "elba": "there is no elba setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "elym": "there is no elym setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "glag": "there is no glag setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "gong": "there is no gong setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "gonm": "there is no gonm setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "goth": "there is no goth setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "gran": "there is no gran setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "hano": "there is no hano setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "hatr": "there is no hatr setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in the "
                          "source",
        "c2pc": "there is no c2pc setting -- OpenType feature tags are not "
                          "enabled in the config",
        "falt": "there is no falt setting -- OpenType feature tags are not "
                          "enabled in the config",
        "hkna": "there is no hkna setting -- OpenType feature tags are not "
                          "enabled in the config",
        "lfbd": "there is no lfbd setting -- OpenType feature tags are not "
                          "enabled in the config",
        "ltra": "there is no ltra setting -- OpenType feature tags are not "
                          "enabled in the config",
        "ltrm": "there is no ltrm setting -- OpenType feature tags are not "
                          "enabled in the config",
        "mset": "there is no mset setting -- OpenType feature tags are not "
                          "enabled in the config",
        "opbd": "there is no opbd setting -- OpenType feature tags are not "
                          "enabled in the config",
        "ornm": "there is no ornm setting -- OpenType feature tags are not "
                          "enabled in the config",
        "pcap": "there is no pcap setting -- OpenType feature tags are not "
                          "enabled in the config",
        "rkrf": "there is no rkrf setting -- OpenType feature tags are not "
                          "enabled in the config",
        "rtbd": "there is no rtbd setting -- OpenType feature tags are not "
                          "enabled in the config",
        "ruby": "there is no ruby setting -- OpenType feature tags are not "
                          "enabled in the config",
        "swsh": "there is no swsh setting -- OpenType feature tags are not "
                          "enabled in the config",
        "tnam": "there is no tnam setting -- OpenType feature tags are not "
                          "enabled in the config",
        "vkna": "there is no vkna setting -- OpenType feature tags are not "
                          "enabled in the config",
        "line_clamp": "there is no line-clamp setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_wrap": "there is no text-wrap setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_wrap_mode": "there is no text-wrap-mode setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_wrap_style": "there is no text-wrap-style setting -- CSS "
                          "text-layout properties are not set in the config; "
                          "this compiler does not lay out text",
        "text_size_adjust": "there is no text-size-adjust setting -- CSS "
                          "text-layout properties are not set in the config; "
                          "this compiler does not lay out text",
        "text_autospace": "there is no text-autospace setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_box": "there is no text-box setting -- CSS text-layout properties "
                          "are not set in the config; this compiler does not lay "
                          "out text",
        "text_box_trim": "there is no text-box-trim setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_box_edge": "there is no text-box-edge setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_emphasis": "there is no text-emphasis setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "ruby_align": "there is no ruby-align setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_spacing": "there is no text-spacing setting -- CSS text-layout "
                          "properties are not set in the config; this compiler "
                          "does not lay out text",
        "text_underline_offset": "there is no text-underline-offset setting -- "
                          "CSS text-layout properties are not set in the config; "
                          "this compiler does not lay out text",
        "letterlike_symbols": "there is no letterlike-symbols setting -- there "
                          "is no coverage selection; glyphs are declared in the "
                          "source",
        "number_forms": "there is no number-forms setting -- there is no "
                          "coverage selection; glyphs are declared in the source",
        "miscellaneous_symbols": "there is no miscellaneous-symbols setting -- "
                          "there is no coverage selection; glyphs are declared "
                          "in the source",
        "miscellaneous_technical": "there is no miscellaneous-technical setting "
                          "-- there is no coverage selection; glyphs are "
                          "declared in the source",
        "control_pictures": "there is no control-pictures setting -- there is no "
                          "coverage selection; glyphs are declared in the source",
        "enclosed_alphanumerics": "there is no enclosed-alphanumerics setting -- "
                          "there is no coverage selection; glyphs are declared "
                          "in the source",
        "box_drawing": "there is no box-drawing setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "block_elements": "there is no block-elements setting -- there is no "
                          "coverage selection; glyphs are declared in the source",
        "geometric_shapes": "there is no geometric-shapes setting -- there is no "
                          "coverage selection; glyphs are declared in the source",
        "braille_patterns": "there is no braille-patterns setting -- there is no "
                          "coverage selection; glyphs are declared in the source",
        "fill": "there is no fill setting -- variation axes are not selected in "
                          "the config",
        "rond": "there is no rond setting -- variation axes are not selected in "
                          "the config",
        "bnce": "there is no bnce setting -- variation axes are not selected in "
                          "the config",
        "infm": "there is no infm setting -- variation axes are not selected in "
                          "the config",
        "spac": "there is no spac setting -- variation axes are not selected in "
                          "the config",
        # compiler157: the script-tag/feature-tag/
        # CSS/coverage/axis settings above at both
        # levels drew the bare allowed list (modi
        # in [modify] was mis-suggested as 'mode'),
        # although the CLI side now names them.
        "hluw": "there is no hluw setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "hmng": "there is no hmng setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "hmnp": "there is no hmnp setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "hrkt": "there is no hrkt setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "hung": "there is no hung setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "java": "there is no java setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "kali": "there is no kali setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "khar": "there is no khar setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "khoj": "there is no khoj setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "kits": "there is no kits setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "kthi": "there is no kthi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "lana": "there is no lana setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "lepc": "there is no lepc setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "limb": "there is no limb setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "lina": "there is no lina setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "linb": "there is no linb setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "lisu": "there is no lisu setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "lyci": "there is no lyci setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "lydi": "there is no lydi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mahj": "there is no mahj setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "maka": "there is no maka setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mand": "there is no mand setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mani": "there is no mani setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "marc": "there is no marc setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mend": "there is no mend setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "merc": "there is no merc setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mero": "there is no mero setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "modi": "there is no modi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mroo": "there is no mroo setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mtei": "there is no mtei setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mult": "there is no mult setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "narb": "there is no narb setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "nbat": "there is no nbat setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "nkoo": "there is no nkoo setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "nshu": "there is no nshu setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "ogam": "there is no ogam setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mgrk": "there is no mgrk setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss02": "there is no ss02 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss03": "there is no ss03 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss04": "there is no ss04 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss05": "there is no ss05 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss06": "there is no ss06 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss07": "there is no ss07 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss08": "there is no ss08 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss09": "there is no ss09 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "ss10": "there is no ss10 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv02": "there is no cv02 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv03": "there is no cv03 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv04": "there is no cv04 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv05": "there is no cv05 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv06": "there is no cv06 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv07": "there is no cv07 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "text_decoration_line": "there is no text-decoration-line setting "
                          "-- CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "text_decoration_color": "there is no text-decoration-color "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "text_decoration_style": "there is no text-decoration-style "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "text_decoration_thickness": "there is no "
                          "text-decoration-thickness setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "text_underline_position": "there is no text-underline-position "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "text_emphasis_position": "there is no text-emphasis-position "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "text_emphasis_color": "there is no text-emphasis-color setting "
                          "-- CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "text_emphasis_style": "there is no text-emphasis-style setting "
                          "-- CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "ruby_overhang": "there is no ruby-overhang setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "overflow_x": "there is no overflow-x setting -- CSS text-layout "
                          "properties are not set in the config; this "
                          "compiler does not lay out text",
        "overflow_y": "there is no overflow-y setting -- CSS text-layout "
                          "properties are not set in the config; this "
                          "compiler does not lay out text",
        "word_wrap": "there is no word-wrap setting -- CSS text-layout "
                          "properties are not set in the config; this "
                          "compiler does not lay out text",
        "text_align_last": "there is no text-align-last setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "lao": "there is no lao setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tibetan": "there is no tibetan setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "myanmar": "there is no myanmar setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "bopomofo": "there is no bopomofo setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "kanbun": "there is no kanbun setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "enclosed_cjk": "there is no enclosed-cjk setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "cjk_symbols": "there is no cjk-symbols setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "halfwidth_forms": "there is no halfwidth-forms setting -- there "
                          "is no coverage selection; glyphs are declared "
                          "in the source",
        "fullwidth_forms": "there is no fullwidth-forms setting -- there "
                          "is no coverage selection; glyphs are declared "
                          "in the source",
        "vertical_forms": "there is no vertical-forms setting -- there is "
                          "no coverage selection; glyphs are declared in "
                          "the source",
        "hexp": "there is no hexp setting -- variation axes are not "
                          "selected in the config",
        "sere": "there is no sere setting -- variation axes are not "
                          "selected in the config",
        "serf": "there is no serf setting -- variation axes are not "
                          "selected in the config",
        "srif": "there is no srif setting -- variation axes are not "
                          "selected in the config",
        "vrot": "there is no vrot setting -- variation axes are not "
                          "selected in the config",
        # compiler158: the script-tag/feature-tag/
        # CSS/coverage/axis settings above at both
        # levels drew the bare allowed list,
        # although the CLI side now names them.
        "geok": "there is no geok setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "newa": "there is no newa setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "olch": "there is no olch setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "orkh": "there is no orkh setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "osge": "there is no osge setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "osma": "there is no osma setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "palm": "there is no palm setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "pauc": "there is no pauc setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "perm": "there is no perm setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "phag": "there is no phag setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "phlp": "there is no phlp setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "phnx": "there is no phnx setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "plrd": "there is no plrd setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "prti": "there is no prti setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "rjng": "there is no rjng setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "runr": "there is no runr setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "samr": "there is no samr setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "sarb": "there is no sarb setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "saur": "there is no saur setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "sgnw": "there is no sgnw setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "shaw": "there is no shaw setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "sind": "there is no sind setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "sora": "there is no sora setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "sund": "there is no sund setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "sylo": "there is no sylo setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "syrc": "there is no syrc setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tagb": "there is no tagb setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tale": "there is no tale setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "talu": "there is no talu setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tang": "there is no tang setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tavt": "there is no tavt setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tfng": "there is no tfng setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "thaa": "there is no thaa setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tirh": "there is no tirh setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "tnsa": "there is no tnsa setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "ugaa": "there is no ugaa setting -- OpenType script "
                          "tags are not selected in the config; glyphs "
                          "are declared in the source",
        "ss11": "there is no ss11 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss12": "there is no ss12 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss13": "there is no ss13 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss14": "there is no ss14 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss15": "there is no ss15 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss16": "there is no ss16 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss17": "there is no ss17 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "ss18": "there is no ss18 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv08": "there is no cv08 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv09": "there is no cv09 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv10": "there is no cv10 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv11": "there is no cv11 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv12": "there is no cv12 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv13": "there is no cv13 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv14": "there is no cv14 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "cv15": "there is no cv15 setting -- OpenType feature "
                          "tags are not enabled in the config",
        "text_underline": "there is no text-underline setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "text_emphasis_skip": "there is no text-emphasis-skip setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "text_emphasis_skip_ink": "there is no text-emphasis-skip-ink setting "
                          "-- CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "overflow_anchor": "there is no overflow-anchor setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "overflow_block": "there is no overflow-block setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "overflow_inline": "there is no overflow-inline setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "hyphenate_character": "there is no hyphenate-character setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "white_space_collapse": "there is no white-space-collapse setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "text_combine_upright": "there is no text-combine-upright setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "ruby_merge": "there is no ruby-merge setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "font_variant_alternates": "there is no font-variant-alternates setting "
                          "-- CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "mongolian": "there is no mongolian setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "sinhala": "there is no sinhala setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "oriya": "there is no oriya setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "cjk_unified": "there is no cjk-unified setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "combining_diacritical": "there is no combining-diacritical setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "superscripts": "there is no superscripts setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "subscripts": "there is no subscripts setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "small_form_variants": "there is no small-form-variants setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "arabic_presentation": "there is no arabic-presentation setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "runic": "there is no runic setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "edpt": "there is no edpt setting -- variation axes "
                          "are not selected in the config",
        "ehlt": "there is no ehlt setting -- variation axes "
                          "are not selected in the config",
        "xrot": "there is no xrot setting -- variation axes "
                          "are not selected in the config",
        "yrot": "there is no yrot setting -- variation axes "
                          "are not selected in the config",
        "zrot": "there is no zrot setting -- variation axes "
                          "are not selected in the config",
        "bled": "there is no bled setting -- variation axes "
                          "are not selected in the config",
        "scan": "there is no scan setting -- variation axes "
                          "are not selected in the config",
        # compiler159: the script-tag/feature-tag/
        # CSS/coverage settings above at both
        # levels drew the bare allowed list,
        # although the CLI side now names them.
        "vith": "there is no vith setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "wara": "there is no wara setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "wcho": "there is no wcho setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "xpeo": "there is no xpeo setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "xsux": "there is no xsux setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "zanb": "there is no zanb setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "zzzz": "there is no zzzz setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "olck": "there is no olck setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "tglg": "there is no tglg setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "vaii": "there is no vaii setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "byzm": "there is no byzm setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "dev2": "there is no dev2 setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "mym2": "there is no mym2 setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "syre": "there is no syre setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "syrj": "there is no syrj setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "syrn": "there is no syrn setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "kawi": "there is no kawi setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "nagm": "there is no nagm setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared in "
                          "the source",
        "ss19": "there is no ss19 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "ss20": "there is no ss20 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv16": "there is no cv16 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv17": "there is no cv17 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv18": "there is no cv18 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv19": "there is no cv19 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv20": "there is no cv20 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv21": "there is no cv21 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv22": "there is no cv22 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv23": "there is no cv23 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv24": "there is no cv24 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv25": "there is no cv25 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv26": "there is no cv26 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv27": "there is no cv27 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv28": "there is no cv28 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv29": "there is no cv29 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cfar": "there is no cfar setting -- OpenType feature tags are not "
                          "enabled in the config",
        "psts": "there is no psts setting -- OpenType feature tags are not "
                          "enabled in the config",
        "rjmo": "there is no rjmo setting -- OpenType feature tags are not "
                          "enabled in the config",
        "text_kashida_space": "there is no text-kashida-space setting -- "
                          "CSS text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "font_variant_emoji": "there is no font-variant-emoji setting -- "
                          "CSS text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "font_width": "there is no font-width setting -- CSS text-layout "
                          "properties are not set in the config; this "
                          "compiler does not lay out text",
        "text_decoration_skip": "there is no text-decoration-skip setting "
                          "-- CSS text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "text_decoration_skip_ink": "there is no text-decoration-skip-ink "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "text_justify_trim": "there is no text-justify-trim setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "font_synthesis_weight": "there is no font-synthesis-weight setting "
                          "-- CSS text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "font_synthesis_style": "there is no font-synthesis-style setting "
                          "-- CSS text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "font_synthesis_small_caps": "there is no font-synthesis-small-caps "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "font_synthesis_position": "there is no font-synthesis-position "
                          "setting -- CSS text-layout properties are not "
                          "set in the config; this compiler does not lay "
                          "out text",
        "hyphenate_limit_chars": "there is no hyphenate-limit-chars setting "
                          "-- CSS text-layout properties are not set in the "
                          "config; this compiler does not lay out text",
        "canadian_syllabics": "there is no canadian-syllabics setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "ogham": "there is no ogham setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "hanunoo": "there is no hanunoo setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "buhid": "there is no buhid setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tagbanwa": "there is no tagbanwa setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "khmer": "there is no khmer setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "limbu": "there is no limbu setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tai_le": "there is no tai-le setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "linear_b": "there is no linear-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "ugaritic": "there is no ugaritic setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "shavian": "there is no shavian setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "osmanya": "there is no osmanya setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cypriot": "there is no cypriot setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "braille": "there is no braille setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "buginese": "there is no buginese setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "coptic": "there is no coptic setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "glagolitic": "there is no glagolitic setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "tifinagh": "there is no tifinagh setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "syloti_nagari": "there is no syloti-nagari setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "old_persian": "there is no old-persian setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "kharoshthi": "there is no kharoshthi setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "balinese": "there is no balinese setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cuneiform": "there is no cuneiform setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "phoenician": "there is no phoenician setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "phags_pa": "there is no phags-pa setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "linear_a": "there is no linear-a setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "egyptian_hieroglyphs": "there is no egyptian-hieroglyphs setting "
                          "-- there is no coverage selection; glyphs are "
                          "declared in the source",
        "anatolian_hieroglyphs": "there is no anatolian-hieroglyphs setting "
                          "-- there is no coverage selection; glyphs are "
                          "declared in the source",
        "imperial_aramaic": "there is no imperial-aramaic setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "palmyrene": "there is no palmyrene setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "nabataean": "there is no nabataean setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "hatran": "there is no hatran setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        # compiler160: the script-tag/feature-tag/
        # CSS/coverage settings above at both
        # levels drew the bare allowed list,
        # although the CLI side now names them.
        "aran": "there is no aran setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "cyrs": "there is no cyrs setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "dolo": "there is no dolo setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "mro": "there is no mro setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared "
                          "in the source",
        "nko": "there is no nko setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared "
                          "in the source",
        "phlv": "there is no phlv setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "qaac": "there is no qaac setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "qaai": "there is no qaai setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "rohg": "there is no rohg setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "shui": "there is no shui setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "soyo": "there is no soyo setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "tagl": "there is no tagl setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "takr": "there is no takr setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "toto": "there is no toto setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "ugar": "there is no ugar setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "vai": "there is no vai setting -- OpenType script tags are not "
                          "selected in the config; glyphs are declared "
                          "in the source",
        "zmth": "there is no zmth setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "zsym": "there is no zsym setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "hngl": "there is no hngl setting -- OpenType feature tags are "
                          "not enabled in the config",
        "pkna": "there is no pkna setting -- OpenType feature tags are "
                          "not enabled in the config",
        "smpl": "there is no smpl setting -- OpenType feature tags are "
                          "not enabled in the config",
        "vrtr": "there is no vrtr setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv30": "there is no cv30 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv31": "there is no cv31 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv32": "there is no cv32 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv33": "there is no cv33 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv34": "there is no cv34 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv35": "there is no cv35 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv36": "there is no cv36 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv37": "there is no cv37 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv38": "there is no cv38 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv39": "there is no cv39 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv40": "there is no cv40 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv41": "there is no cv41 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv42": "there is no cv42 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv43": "there is no cv43 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv44": "there is no cv44 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv45": "there is no cv45 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "hyphenate_limit_zone": "there is no hyphenate-limit-zone "
                          "setting -- CSS text-layout properties are "
                          "not set in the config; this compiler does "
                          "not lay out text",
        "hyphenate_limit_lines": "there is no hyphenate-limit-lines "
                          "setting -- CSS text-layout properties are "
                          "not set in the config; this compiler does "
                          "not lay out text",
        "hyphenate_limit_last": "there is no hyphenate-limit-last "
                          "setting -- CSS text-layout properties are "
                          "not set in the config; this compiler does "
                          "not lay out text",
        "font_size_adjust": "there is no font-size-adjust setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "samaritan": "there is no samaritan setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "mandaic": "there is no mandaic setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "syriac": "there is no syriac setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "thaana": "there is no thaana setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tagalog": "there is no tagalog setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cypriot_syllabary": "there is no cypriot-syllabary setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "old_italic": "there is no old-italic setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "gothic": "there is no gothic setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "deseret": "there is no deseret setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "avestan": "there is no avestan setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "inscriptional_pahlavi": "there is no inscriptional-pahlavi "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "inscriptional_parthian": "there is no inscriptional-parthian "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "javanese": "there is no javanese setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "kaithi": "there is no kaithi setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "lepcha": "there is no lepcha setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "ol_chiki": "there is no ol-chiki setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "rejang": "there is no rejang setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "saurashtra": "there is no saurashtra setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "sundanese": "there is no sundanese setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "tai_tham": "there is no tai-tham setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "tai_viet": "there is no tai-viet setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "batak": "there is no batak setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "brahmi": "there is no brahmi setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "chakma": "there is no chakma setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "meroitic_cursive": "there is no meroitic-cursive setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "meroitic_hieroglyphs": "there is no meroitic-hieroglyphs "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "miao": "there is no miao setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "sharada": "there is no sharada setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "sora_sompeng": "there is no sora-sompeng setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "bamum": "there is no bamum setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "bassa_vah": "there is no bassa-vah setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "caucasian_albanian": "there is no caucasian-albanian setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "duployan": "there is no duployan setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "elbasan": "there is no elbasan setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "grantha": "there is no grantha setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "pahaw_hmong": "there is no pahaw-hmong setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "pau_cin_hau": "there is no pau-cin-hau setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "psalter_pahlavi": "there is no psalter-pahlavi setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        # compiler161: the script-tag/feature-tag/
        # CSS/coverage settings above at both
        # levels drew the bare allowed list,
        # although the CLI side now names them.
        "bng2": "there is no bng2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "diac": "there is no diac setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "gujr2": "there is no gujr2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "han2": "there is no han2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "lao2": "there is no lao2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "mcre": "there is no mcre setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "mly2": "there is no mly2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "mro2": "there is no mro2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "nko2": "there is no nko2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "shrd": "there is no shrd setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "vai2": "there is no vai2 setting -- OpenType "
                          "script tags are not selected in the "
                          "config; glyphs are declared in the source",
        "cv46": "there is no cv46 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv47": "there is no cv47 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv48": "there is no cv48 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv49": "there is no cv49 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv50": "there is no cv50 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv51": "there is no cv51 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv52": "there is no cv52 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv53": "there is no cv53 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv54": "there is no cv54 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv55": "there is no cv55 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv56": "there is no cv56 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv57": "there is no cv57 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv58": "there is no cv58 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv59": "there is no cv59 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv60": "there is no cv60 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "cv61": "there is no cv61 setting -- OpenType "
                          "feature tags are not enabled in the config",
        "font_variant_math": "there is no font-variant-math setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "text_anchor": "there is no text-anchor setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out "
                          "text",
        "dominant_baseline": "there is no dominant-baseline setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "alignment_baseline": "there is no alignment-baseline setting -- "
                          "CSS text-layout properties are not set in "
                          "the config; this compiler does not lay out "
                          "text",
        "baseline_shift": "there is no baseline-shift setting -- CSS "
                          "text-layout properties are not set in the "
                          "config; this compiler does not lay out "
                          "text",
        "glyph_orientation_horizontal": "there is no glyph-orientation-horizontal "
                          "setting -- CSS text-layout properties are "
                          "not set in the config; this compiler does "
                          "not lay out text",
        "glyph_orientation_vertical": "there is no glyph-orientation-vertical "
                          "setting -- CSS text-layout properties are "
                          "not set in the config; this compiler does "
                          "not lay out text",
        "linear_b_syllabary": "there is no linear-b-syllabary setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "linear_b_ideograms": "there is no linear-b-ideograms setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "aegean_numbers": "there is no aegean-numbers setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "ancient_greek_numbers": "there is no ancient-greek-numbers setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "ancient_symbols": "there is no ancient-symbols setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "phaistos_disc": "there is no phaistos-disc setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "lycian": "there is no lycian setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "lydian": "there is no lydian setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "carian": "there is no carian setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "old_south_arabian": "there is no old-south-arabian setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "old_north_arabian": "there is no old-north-arabian setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "manichaean": "there is no manichaean setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "old_turkic": "there is no old-turkic setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "old_hungarian": "there is no old-hungarian setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "hanifi_rohingya": "there is no hanifi-rohingya setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "rumi_numeral_symbols": "there is no rumi-numeral-symbols setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "yezidi": "there is no yezidi setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "arabic_extended_b": "there is no arabic-extended-b setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "devanagari_extended_a": "there is no devanagari-extended-a setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "znamenny_musical_notation": "there is no znamenny-musical-notation "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "cypro_minoan": "there is no cypro-minoan setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "old_uyghur": "there is no old-uyghur setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "tangut": "there is no tangut setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "tangut_components": "there is no tangut-components setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "khitan_small_script": "there is no khitan-small-script setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "nushu": "there is no nushu setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "shorthand_format_controls": "there is no shorthand-format-controls "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "znamenny": "there is no znamenny setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "musical_symbols": "there is no musical-symbols setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "ancient_greek_musical_notation": "there is no ancient-greek-musical-notation "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "byzantine_musical_symbols": "there is no byzantine-musical-symbols "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "counting_rod_numerals": "there is no counting-rod-numerals setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "mathematical_alphanumeric_symbols": "there is no "
                          "mathematical-alphanumeric-symbols setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "mahjong_tiles": "there is no mahjong-tiles setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "domino_tiles": "there is no domino-tiles setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "playing_cards": "there is no playing-cards setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "enclosed_alphanumeric_supplement": "there is no "
                          "enclosed-alphanumeric-supplement setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "enclosed_ideographic_supplement": "there is no "
                          "enclosed-ideographic-supplement setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "miscellaneous_symbols_and_pictographs": "there is no "
                          "miscellaneous-symbols-and-pictographs "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "transport_and_map_symbols": "there is no transport-and-map-symbols "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "alchemical_symbols": "there is no alchemical-symbols setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "geometric_shapes_extended": "there is no geometric-shapes-extended "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "supplemental_arrows_c": "there is no supplemental-arrows-c setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "supplemental_symbols_and_pictographs": "there is no "
                          "supplemental-symbols-and-pictographs "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "chess_symbols": "there is no chess-symbols setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "symbols_and_pictographs_extended_a": "there is no "
                          "symbols-and-pictographs-extended-a setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        # compiler162: the script-tag/feature-tag/
        # coverage settings above at both levels
        # drew the bare allowed list, although
        # the CLI side now names them.
        "latf": "there is no latf setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "latg": "there is no latg setting -- OpenType script tags are "
                          "not selected in the config; glyphs are "
                          "declared in the source",
        "cv62": "there is no cv62 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv63": "there is no cv63 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv64": "there is no cv64 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv65": "there is no cv65 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv66": "there is no cv66 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv67": "there is no cv67 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv68": "there is no cv68 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv69": "there is no cv69 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv70": "there is no cv70 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv71": "there is no cv71 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv72": "there is no cv72 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv73": "there is no cv73 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv74": "there is no cv74 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv75": "there is no cv75 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv76": "there is no cv76 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "cv77": "there is no cv77 setting -- OpenType feature tags are "
                          "not enabled in the config",
        "latin_1_supplement": "there is no latin-1-supplement setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "latin_extended_a": "there is no latin-extended-a setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "latin_extended_b": "there is no latin-extended-b setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "ipa_extensions": "there is no ipa-extensions setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "spacing_modifier_letters": "there is no "
                          "spacing-modifier-letters setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "combining_diacritical_marks": "there is no "
                          "combining-diacritical-marks setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "greek_and_coptic": "there is no greek-and-coptic setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "cyrillic_supplement": "there is no cyrillic-supplement "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "arabic_supplement": "there is no arabic-supplement setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "syriac_supplement": "there is no syriac-supplement setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "arabic_extended_a": "there is no arabic-extended-a setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "hangul_jamo": "there is no hangul-jamo setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "ethiopic_supplement": "there is no ethiopic-supplement "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "canadian_aboriginal_syllabics": "there is no "
                          "canadian-aboriginal-syllabics setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "new_tai_lue": "there is no new-tai-lue setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "combining_diacritical_marks_extended": "there is no "
                          "combining-diacritical-marks-extended "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "cyrillic_extended_b": "there is no cyrillic-extended-b "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "georgian_extended": "there is no georgian-extended setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "sundanese_supplement": "there is no sundanese-supplement "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "vedic_extensions": "there is no vedic-extensions setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "phonetic_extensions": "there is no phonetic-extensions "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "phonetic_extensions_supplement": "there is no "
                          "phonetic-extensions-supplement setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "combining_diacritical_marks_supplement": "there is no "
                          "combining-diacritical-marks-supplement "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "latin_extended_additional": "there is no "
                          "latin-extended-additional setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "greek_extended": "there is no greek-extended setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "superscripts_and_subscripts": "there is no "
                          "superscripts-and-subscripts setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "combining_diacritical_marks_for_symbols": "there is no "
                          "combining-diacritical-marks-for-symbols "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "optical_character_recognition": "there is no "
                          "optical-character-recognition setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "miscellaneous_mathematical_symbols_a": "there is no "
                          "miscellaneous-mathematical-symbols-a "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "supplemental_arrows_a": "there is no supplemental-arrows-a "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "supplemental_arrows_b": "there is no supplemental-arrows-b "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "miscellaneous_mathematical_symbols_b": "there is no "
                          "miscellaneous-mathematical-symbols-b "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "supplemental_mathematical_operators": "there is no "
                          "supplemental-mathematical-operators setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "miscellaneous_symbols_and_arrows": "there is no "
                          "miscellaneous-symbols-and-arrows setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "latin_extended_c": "there is no latin-extended-c setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "georgian_supplement": "there is no georgian-supplement "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "ethiopic_extended": "there is no ethiopic-extended setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "cyrillic_extended_a": "there is no cyrillic-extended-a "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "supplemental_punctuation": "there is no "
                          "supplemental-punctuation setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "cjk_radicals_supplement": "there is no "
                          "cjk-radicals-supplement setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "kangxi_radicals": "there is no kangxi-radicals setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "ideographic_description_characters": "there is no "
                          "ideographic-description-characters setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "cjk_symbols_and_punctuation": "there is no "
                          "cjk-symbols-and-punctuation setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "hangul_compatibility_jamo": "there is no "
                          "hangul-compatibility-jamo setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "bopomofo_extended": "there is no bopomofo-extended setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "cjk_strokes": "there is no cjk-strokes setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "katakana_phonetic_extensions": "there is no "
                          "katakana-phonetic-extensions setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "enclosed_cjk_letters_and_months": "there is no "
                          "enclosed-cjk-letters-and-months setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "cjk_compatibility": "there is no cjk-compatibility setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "cjk_unified_ideographs_extension_a": "there is no "
                          "cjk-unified-ideographs-extension-a setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "yijing_hexagram_symbols": "there is no "
                          "yijing-hexagram-symbols setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "cjk_unified_ideographs": "there is no cjk-unified-ideographs "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "yi_syllables": "there is no yi-syllables setting -- there is "
                          "no coverage selection; glyphs are declared "
                          "in the source",
        "yi_radicals": "there is no yi-radicals setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "modifier_tone_letters": "there is no modifier-tone-letters "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "latin_extended_d": "there is no latin-extended-d setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "common_indic_number_forms": "there is no "
                          "common-indic-number-forms setting -- there "
                          "is no coverage selection; glyphs are "
                          "declared in the source",
        "devanagari_extended": "there is no devanagari-extended "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "kayah_li": "there is no kayah-li setting -- there is no "
                          "coverage selection; glyphs are declared in "
                          "the source",
        "hangul_jamo_extended_a": "there is no hangul-jamo-extended-a "
                          "setting -- there is no coverage selection; "
                          "glyphs are declared in the source",
        "myanmar_extended_b": "there is no myanmar-extended-b setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        "myanmar_extended_a": "there is no myanmar-extended-a setting "
                          "-- there is no coverage selection; glyphs "
                          "are declared in the source",
        # compiler163: the feature-tag/coverage
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "cv78": "there is no cv78 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv79": "there is no cv79 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv80": "there is no cv80 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv81": "there is no cv81 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv82": "there is no cv82 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv83": "there is no cv83 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv84": "there is no cv84 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv85": "there is no cv85 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv86": "there is no cv86 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv87": "there is no cv87 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv88": "there is no cv88 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv89": "there is no cv89 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv90": "there is no cv90 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv91": "there is no cv91 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv92": "there is no cv92 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv93": "there is no cv93 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv94": "there is no cv94 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv95": "there is no cv95 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv96": "there is no cv96 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv97": "there is no cv97 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv98": "there is no cv98 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "cv99": "there is no cv99 setting -- OpenType feature tags are not "
                          "enabled in the config",
        "latin_extended_e": "there is no latin-extended-e setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "cherokee_supplement": "there is no cherokee-supplement setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "meetei_mayek": "there is no meetei-mayek setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "hangul_syllables": "there is no hangul-syllables setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "hangul_jamo_extended_b": "there is no hangul-jamo-extended-b "
                          "setting -- there is no coverage selection; glyphs "
                          "are declared in the source",
        "high_surrogates": "there is no high-surrogates setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "high_private_use_surrogates": "there is no "
                          "high-private-use-surrogates setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "low_surrogates": "there is no low-surrogates setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "private_use_area": "there is no private-use-area setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "cjk_compatibility_ideographs": "there is no "
                          "cjk-compatibility-ideographs setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "alphabetic_presentation_forms": "there is no "
                          "alphabetic-presentation-forms setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "arabic_presentation_forms_a": "there is no "
                          "arabic-presentation-forms-a setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "variation_selectors": "there is no variation-selectors setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "combining_half_marks": "there is no combining-half-marks setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "cjk_compatibility_forms": "there is no cjk-compatibility-forms "
                          "setting -- there is no coverage selection; glyphs "
                          "are declared in the source",
        "arabic_presentation_forms_b": "there is no "
                          "arabic-presentation-forms-b setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "halfwidth_and_fullwidth_forms": "there is no "
                          "halfwidth-and-fullwidth-forms setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "specials": "there is no specials setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "coptic_epact_numbers": "there is no coptic-epact-numbers setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "old_permic": "there is no old-permic setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "osage": "there is no osage setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "vithkuqi": "there is no vithkuqi setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "latin_extended_f": "there is no latin-extended-f setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "latin_extended_g": "there is no latin-extended-g setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "sidetic": "there is no sidetic setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "arabic_extended_c": "there is no arabic-extended-c setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "old_sogdian": "there is no old-sogdian setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "sogdian": "there is no sogdian setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "elymaic": "there is no elymaic setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "mahajani": "there is no mahajani setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "sinhala_archaic_numbers": "there is no sinhala-archaic-numbers "
                          "setting -- there is no coverage selection; glyphs "
                          "are declared in the source",
        "khojki": "there is no khojki setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "multani": "there is no multani setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "khudawadi": "there is no khudawadi setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tirhuta": "there is no tirhuta setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "siddham": "there is no siddham setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "mongolian_supplement": "there is no mongolian-supplement setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "takri": "there is no takri setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "myanmar_extended_c": "there is no myanmar-extended-c setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "dogra": "there is no dogra setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "warang_citi": "there is no warang-citi setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "dives_akuru": "there is no dives-akuru setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "nandinagari": "there is no nandinagari setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "zanabazar_square": "there is no zanabazar-square setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "soyombo": "there is no soyombo setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "canadian_aboriginal_syllabics_extended_a": "there is no "
                          "canadian-aboriginal-syllabics-extended-a setting "
                          "-- there is no coverage selection; glyphs are "
                          "declared in the source",
        "masaram_gondi": "there is no masaram-gondi setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "gunjala_gondi": "there is no gunjala-gondi setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "makasar": "there is no makasar setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "kaktovik_numerals": "there is no kaktovik-numerals setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "lisu_supplement": "there is no lisu-supplement setting -- there is "
                          "no coverage selection; glyphs are declared in the "
                          "source",
        "tamil_supplement": "there is no tamil-supplement setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "cuneiform_numbers_and_punctuation": "there is no "
                          "cuneiform-numbers-and-punctuation setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        "early_dynastic_cuneiform": "there is no early-dynastic-cuneiform "
                          "setting -- there is no coverage selection; glyphs "
                          "are declared in the source",
        "bamum_supplement": "there is no bamum-supplement setting -- there "
                          "is no coverage selection; glyphs are declared in "
                          "the source",
        "tangsa": "there is no tangsa setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "medefaidrin": "there is no medefaidrin setting -- there is no "
                          "coverage selection; glyphs are declared in the "
                          "source",
        "ideographic_symbols_and_punctuation": "there is no "
                          "ideographic-symbols-and-punctuation setting -- "
                          "there is no coverage selection; glyphs are "
                          "declared in the source",
        # compiler164: the script-tag/coverage
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "gara": "there is no gara setting -- OpenType script tags are not "
                          "selected in the config",
        "gukh": "there is no gukh setting -- OpenType script tags are not "
                          "selected in the config",
        "krai": "there is no krai setting -- OpenType script tags are not "
                          "selected in the config",
        "onao": "there is no onao setting -- OpenType script tags are not "
                          "selected in the config",
        "sunw": "there is no sunw setting -- OpenType script tags are not "
                          "selected in the config",
        "todr": "there is no todr setting -- OpenType script tags are not "
                          "selected in the config",
        "tutg": "there is no tutg setting -- OpenType script tags are not "
                          "selected in the config",
        "sidt": "there is no sidt setting -- OpenType script tags are not "
                          "selected in the config",
        "bhaiksuki": "there is no bhaiksuki setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "marchen": "there is no marchen setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "khmer_symbols": "there is no khmer-symbols setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "ethiopic_extended_a": "there is no ethiopic-extended-a setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "meetei_mayek_extensions": "there is no meetei-mayek-extensions setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_b": "there is no cjk-unified-ideographs-extension-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_c": "there is no cjk-unified-ideographs-extension-c setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_d": "there is no cjk-unified-ideographs-extension-d setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_e": "there is no cjk-unified-ideographs-extension-e setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_f": "there is no cjk-unified-ideographs-extension-f setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_g": "there is no cjk-unified-ideographs-extension-g setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_h": "there is no cjk-unified-ideographs-extension-h setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_i": "there is no cjk-unified-ideographs-extension-i setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_compatibility_ideographs_supplement": "there is no cjk-compatibility-ideographs-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tags": "there is no tags setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "variation_selectors_supplement": "there is no variation-selectors-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "supplementary_private_use_area_a": "there is no supplementary-private-use-area-a setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "supplementary_private_use_area_b": "there is no supplementary-private-use-area-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "symbols_for_legacy_computing": "there is no symbols-for-legacy-computing setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "symbols_for_legacy_computing_supplement": "there is no symbols-for-legacy-computing-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "ornamental_dingbats": "there is no ornamental-dingbats setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "nag_mundari": "there is no nag-mundari setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "kirat_rai": "there is no kirat-rai setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "gurung_khema": "there is no gurung-khema setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "ol_onal": "there is no ol-onal setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "sunuwar": "there is no sunuwar setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "todhri": "there is no todhri setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "garay": "there is no garay setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tulu_tigalari": "there is no tulu-tigalari setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "egyptian_hieroglyphs_format_controls": "there is no egyptian-hieroglyphs-format-controls setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "kana_supplement": "there is no kana-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "kana_extended_a": "there is no kana-extended-a setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "kana_extended_b": "there is no kana-extended-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "small_kana_extension": "there is no small-kana-extension setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cyrillic_extended_c": "there is no cyrillic-extended-c setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "arabic_mathematical_alphabetic_symbols": "there is no arabic-mathematical-alphabetic-symbols setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "wancho": "there is no wancho setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "mende_kikakui": "there is no mende-kikakui setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "adlam": "there is no adlam setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "chorasmian": "there is no chorasmian setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "signwriting": "there is no signwriting setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "latin_extended_h": "there is no latin-extended-h setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cyrillic_extended_d": "there is no cyrillic-extended-d setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "arabic_extended_d": "there is no arabic-extended-d setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "devanagari_extended_b": "there is no devanagari-extended-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "myanmar_extended_d": "there is no myanmar-extended-d setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cjk_unified_ideographs_extension_j": "there is no cjk-unified-ideographs-extension-j setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tangut_supplement": "there is no tangut-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "nushu_supplement": "there is no nushu-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "miscellaneous_symbols_supplement": "there is no miscellaneous-symbols-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "geometric_shapes_supplement": "there is no geometric-shapes-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "supplemental_arrows_d": "there is no supplemental-arrows-d setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "miscellaneous_mathematical_symbols_c": "there is no miscellaneous-mathematical-symbols-c setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "combining_diacritical_marks_extended_b": "there is no combining-diacritical-marks-extended-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "canadian_aboriginal_syllabics_extended_b": "there is no canadian-aboriginal-syllabics-extended-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "runic_supplement": "there is no runic-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "ogham_supplement": "there is no ogham-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "tifinagh_supplement": "there is no tifinagh-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "coptic_supplement": "there is no coptic-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "glagolitic_supplement": "there is no glagolitic-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cuneiform_supplement": "there is no cuneiform-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "egyptian_hieroglyphs_supplement": "there is no egyptian-hieroglyphs-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "linear_a_supplement": "there is no linear-a-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "braille_patterns_supplement": "there is no braille-patterns-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "musical_symbols_supplement": "there is no musical-symbols-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "chess_supplement": "there is no chess-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "hiragana_extended": "there is no hiragana-extended setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "katakana_extended": "there is no katakana-extended setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "bopomofo_extended_b": "there is no bopomofo-extended-b setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "yi_syllables_supplement": "there is no yi-syllables-supplement setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "vai_extended": "there is no vai-extended setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        "cham_extended": "there is no cham-extended setting -- there is no coverage "
                          "selection; glyphs are declared in the source",
        # compiler165: the language-code
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "jpn": "there is no jpn setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kor": "there is no kor setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "zho": "there is no zho setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ara": "there is no ara setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "urd": "there is no urd setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "fas": "there is no fas setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hin": "there is no hin setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ben": "there is no ben setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tam": "there is no tam setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kan": "there is no kan setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "mal": "there is no mal setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "guj": "there is no guj setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "pan": "there is no pan setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ori": "there is no ori setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "asm": "there is no asm setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "mar": "there is no mar setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "mya": "there is no mya setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "khm": "there is no khm setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tha": "there is no tha setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "vie": "there is no vie setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ind": "there is no ind setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "msa": "there is no msa setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "spa": "there is no spa setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ita": "there is no ita setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "por": "there is no por setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "nld": "there is no nld setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "rus": "there is no rus setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ukr": "there is no ukr setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "bul": "there is no bul setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "srp": "there is no srp setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hrv": "there is no hrv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "slv": "there is no slv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ces": "there is no ces setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "slk": "there is no slk setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hun": "there is no hun setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tur": "there is no tur setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "yid": "there is no yid setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "amh": "there is no amh setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tir": "there is no tir setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "som": "there is no som setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hau": "there is no hau setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "yor": "there is no yor setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ibo": "there is no ibo setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "swa": "there is no swa setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "zul": "there is no zul setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "xho": "there is no xho setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "afr": "there is no afr setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "eus": "there is no eus setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "cat": "there is no cat setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "glg": "there is no glg setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "cym": "there is no cym setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "gle": "there is no gle setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "isl": "there is no isl setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "est": "there is no est setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "lav": "there is no lav setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "lit": "there is no lit setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "fin": "there is no fin setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "swe": "there is no swe setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "dan": "there is no dan setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "nor": "there is no nor setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "fao": "there is no fao setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "mlt": "there is no mlt setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "sqi": "there is no sqi setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kaz": "there is no kaz setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kir": "there is no kir setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tgk": "there is no tgk setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "uzb": "there is no uzb setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tuk": "there is no tuk setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "aze": "there is no aze setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tat": "there is no tat setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "bak": "there is no bak setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ava": "there is no ava setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "lez": "there is no lez setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "dar": "there is no dar setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "inh": "there is no inh setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kbd": "there is no kbd setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ady": "there is no ady setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "abk": "there is no abk setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "oss": "there is no oss setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "tgl": "there is no tgl setting -- there is no language "
                          "selection; glyphs are declared in the source",
        # compiler166: the locale-code
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "en_us": "there is no en-us setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "en_gb": "there is no en-gb setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ja_jp": "there is no ja-jp setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ko_kr": "there is no ko-kr setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "zh_cn": "there is no zh-cn setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "zh_tw": "there is no zh-tw setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ar_eg": "there is no ar-eg setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ar_sa": "there is no ar-sa setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ur_pk": "there is no ur-pk setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "fa_ir": "there is no fa-ir setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "hi_in": "there is no hi-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "bn_in": "there is no bn-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ta_in": "there is no ta-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "te_in": "there is no te-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "kn_in": "there is no kn-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ml_in": "there is no ml-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "gu_in": "there is no gu-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "pa_in": "there is no pa-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "mr_in": "there is no mr-in setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "my_mm": "there is no my-mm setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "km_kh": "there is no km-kh setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "th_th": "there is no th-th setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "vi_vn": "there is no vi-vn setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "id_id": "there is no id-id setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ms_my": "there is no ms-my setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "es_es": "there is no es-es setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "es_mx": "there is no es-mx setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "it_it": "there is no it-it setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "pt_pt": "there is no pt-pt setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "pt_br": "there is no pt-br setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "nl_nl": "there is no nl-nl setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ru_ru": "there is no ru-ru setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "uk_ua": "there is no uk-ua setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "bg_bg": "there is no bg-bg setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "sr_rs": "there is no sr-rs setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "hr_hr": "there is no hr-hr setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "sl_si": "there is no sl-si setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "cs_cz": "there is no cs-cz setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "sk_sk": "there is no sk-sk setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "hu_hu": "there is no hu-hu setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "tr_tr": "there is no tr-tr setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "am_et": "there is no am-et setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "so_so": "there is no so-so setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ha_ng": "there is no ha-ng setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "yo_ng": "there is no yo-ng setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ig_ng": "there is no ig-ng setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "sw_ke": "there is no sw-ke setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "zu_za": "there is no zu-za setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "xh_za": "there is no xh-za setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "af_za": "there is no af-za setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "eu_es": "there is no eu-es setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ca_es": "there is no ca-es setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "gl_es": "there is no gl-es setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "cy_gb": "there is no cy-gb setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ga_ie": "there is no ga-ie setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "is_is": "there is no is-is setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "et_ee": "there is no et-ee setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "lv_lv": "there is no lv-lv setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "lt_lt": "there is no lt-lt setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "fi_fi": "there is no fi-fi setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "sv_se": "there is no sv-se setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "da_dk": "there is no da-dk setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "nb_no": "there is no nb-no setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "nn_no": "there is no nn-no setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "fo_fo": "there is no fo-fo setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "mt_mt": "there is no mt-mt setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "sq_al": "there is no sq-al setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "kk_kz": "there is no kk-kz setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ky_kg": "there is no ky-kg setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "tg_tj": "there is no tg-tj setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "uz_uz": "there is no uz-uz setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "tk_tm": "there is no tk-tm setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "az_az": "there is no az-az setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "tt_ru": "there is no tt-ru setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "fil_ph": "there is no fil-ph setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "el_gr": "there is no el-gr setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "pl_pl": "there is no pl-pl setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "ro_ro": "there is no ro-ro setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "de_de": "there is no de-de setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        "fr_fr": "there is no fr-fr setting -- there is no locale "
                          "selection; glyphs are declared in the source",
        # compiler167: the country-code
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "jp": "there is no jp setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kr": "there is no kr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cn": "there is no cn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tw": "there is no tw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "hk": "there is no hk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sg": "there is no sg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "my": "there is no my setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ua": "there is no ua setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "th": "there is no th setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "vn": "there is no vn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ph": "there is no ph setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mm": "there is no mm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kh": "there is no kh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "la": "there is no la setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mn": "there is no mn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "np": "there is no np setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bt": "there is no bt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bd": "there is no bd setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pk": "there is no pk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lk": "there is no lk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "af": "there is no af setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ir": "there is no ir setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "iq": "there is no iq setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tr": "there is no tr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "eg": "there is no eg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ng": "there is no ng setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ke": "there is no ke setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "et": "there is no et setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gh": "there is no gh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ma": "there is no ma setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "dz": "there is no dz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tn": "there is no tn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sd": "there is no sd setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ao": "there is no ao setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "zm": "there is no zm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "zw": "there is no zw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mz": "there is no mz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cm": "there is no cm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ug": "there is no ug setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tz": "there is no tz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sn": "there is no sn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ml": "there is no ml setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bf": "there is no bf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ne": "there is no ne setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "td": "there is no td setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "so": "there is no so setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "er": "there is no er setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "dj": "there is no dj setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mr": "there is no mr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ga": "there is no ga setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cg": "there is no cg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bw": "there is no bw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "na": "there is no na setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ls": "there is no ls setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sz": "there is no sz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "il": "there is no il setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sa": "there is no sa setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ae": "there is no ae setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "qa": "there is no qa setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kw": "there is no kw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "om": "there is no om setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bh": "there is no bh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "jo": "there is no jo setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lb": "there is no lb setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sy": "there is no sy setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ye": "there is no ye setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ps": "there is no ps setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "uz": "there is no uz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kz": "there is no kz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kg": "there is no kg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tj": "there is no tj setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tm": "there is no tm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "az": "there is no az setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ge": "there is no ge setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "am": "there is no am setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "by": "there is no by setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "md": "there is no md setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "rs": "there is no rs setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "hr": "there is no hr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ba": "there is no ba setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        # compiler168: the further country-code
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "us": "there is no us setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gb": "there is no gb setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ca": "there is no ca setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nz": "there is no nz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mx": "there is no mx setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "br": "there is no br setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ar": "there is no ar setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cl": "there is no cl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pe": "there is no pe setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bo": "there is no bo setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "py": "there is no py setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "uy": "there is no uy setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gt": "there is no gt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cu": "there is no cu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "do": "there is no do setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pa": "there is no pa setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cr": "there is no cr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sv": "there is no sv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ni": "there is no ni setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "hn": "there is no hn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "jm": "there is no jm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ht": "there is no ht setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tt": "there is no tt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bs": "there is no bs setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bz": "there is no bz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gy": "there is no gy setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sr": "there is no sr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "at": "there is no at setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "be": "there is no be setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bg": "there is no bg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cy": "there is no cy setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cz": "there is no cz setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "dk": "there is no dk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ee": "there is no ee setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "fi": "there is no fi setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gr": "there is no gr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "hu": "there is no hu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lv": "there is no lv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lt": "there is no lt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lu": "there is no lu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mt": "there is no mt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nl": "there is no nl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pl": "there is no pl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ro": "there is no ro setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sk": "there is no sk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "si": "there is no si setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ag": "there is no ag setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "dm": "there is no dm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gd": "there is no gd setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "is": "there is no is setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kn": "there is no kn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mk": "there is no mk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ad": "there is no ad setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mc": "there is no mc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lc": "there is no lc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sm": "there is no sm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "va": "there is no va setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "vc": "there is no vc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gi": "there is no gi setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "je": "there is no je setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gg": "there is no gg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "im": "there is no im setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ax": "there is no ax setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sj": "there is no sj setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gl": "there is no gl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bb": "there is no bb setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "vi": "there is no vi setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gu": "there is no gu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mp": "there is no mp setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "as": "there is no as setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "um": "there is no um setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "fk": "there is no fk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "vg": "there is no vg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ky": "there is no ky setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tc": "there is no tc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bm": "there is no bm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ai": "there is no ai setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "aw": "there is no aw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cw": "there is no cw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sx": "there is no sx setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        # compiler169: the remaining country-code
        # settings above at both levels drew
        # the bare allowed list, although the
        # CLI side now names them.
        "aq": "there is no aq setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bi": "there is no bi setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bj": "there is no bj setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bl": "there is no bl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bn": "there is no bn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bq": "there is no bq setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bv": "there is no bv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cd": "there is no cd setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cf": "there is no cf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ci": "there is no ci setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cv": "there is no cv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cx": "there is no cx setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "eh": "there is no eh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "fj": "there is no fj setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "fm": "there is no fm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gf": "there is no gf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gm": "there is no gm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gn": "there is no gn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gp": "there is no gp setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gq": "there is no gq setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gs": "there is no gs setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "gw": "there is no gw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "hm": "there is no hm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "id": "there is no id setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "io": "there is no io setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ki": "there is no ki setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "km": "there is no km setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "kp": "there is no kp setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "lr": "there is no lr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ly": "there is no ly setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mf": "there is no mf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mg": "there is no mg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mh": "there is no mh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mq": "there is no mq setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ms": "there is no ms setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mu": "there is no mu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mv": "there is no mv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "mw": "there is no mw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nc": "there is no nc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nf": "there is no nf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nr": "there is no nr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nu": "there is no nu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pf": "there is no pf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pg": "there is no pg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pm": "there is no pm setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pn": "there is no pn setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pw": "there is no pw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "re": "there is no re setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "rw": "there is no rw setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sb": "there is no sb setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sc": "there is no sc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sh": "there is no sh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "sl": "there is no sl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ss": "there is no ss setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tf": "there is no tf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tg": "there is no tg setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tk": "there is no tk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tl": "there is no tl setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "to": "there is no to setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tv": "there is no tv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "vu": "there is no vu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "wf": "there is no wf setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "ws": "there is no ws setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "yt": "there is no yt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "za": "there is no za setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "uk": "there is no uk setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "eu": "there is no eu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "su": "there is no su setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "tp": "there is no tp setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "yu": "there is no yu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "cs": "there is no cs setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "dd": "there is no dd setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "fx": "there is no fx setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "an": "there is no an setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "zr": "there is no zr setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "bu": "there is no bu setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "hv": "there is no hv setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "rh": "there is no rh setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "nt": "there is no nt setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        "pc": "there is no pc setting -- there is no country/region "
                          "selection; glyphs are declared in the source",
        # compiler170: the remaining language-code
        # and major currency-code settings drew the
        # bare allowed list at both levels, although
        # the CLI side now names them.
        "aa": "there is no aa setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ab": "there is no ab setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ak": "there is no ak setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "av": "there is no av setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ay": "there is no ay setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "da": "there is no da setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "dv": "there is no dv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "eo": "there is no eo setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "fa": "there is no fa setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ff": "there is no ff setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "fy": "there is no fy setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "gv": "there is no gv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ha": "there is no ha setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hi": "there is no hi setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ho": "there is no ho setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hy": "there is no hy setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "hz": "there is no hz setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ia": "there is no ia setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ig": "there is no ig setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ii": "there is no ii setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ik": "there is no ik setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "iu": "there is no iu setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "jv": "there is no jv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ka": "there is no ka setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kj": "there is no kj setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kk": "there is no kk setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kl": "there is no kl setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ks": "there is no ks setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ku": "there is no ku setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "kv": "there is no kv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "lg": "there is no lg setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ln": "there is no ln setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "lo": "there is no lo setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "mi": "there is no mi setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "nb": "there is no nb setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "nd": "there is no nd setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "nn": "there is no nn setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "nv": "there is no nv setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ny": "there is no ny setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "oc": "there is no oc setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "oj": "there is no oj setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "or": "there is no or setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "os": "there is no os setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "pi": "there is no pi setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "rm": "there is no rm setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "rn": "there is no rn setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "sq": "there is no sq setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "sw": "there is no sw setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ta": "there is no ta setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "te": "there is no te setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ti": "there is no ti setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ts": "there is no ts setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ty": "there is no ty setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "ur": "there is no ur setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "vo": "there is no vo setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "wa": "there is no wa setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "wo": "there is no wo setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "xh": "there is no xh setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "yi": "there is no yi setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "yo": "there is no yo setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "zu": "there is no zu setting -- there is no language "
                          "selection; glyphs are declared in the source",
        "usd": "there is no usd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "eur": "there is no eur setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "jpy": "there is no jpy setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gbp": "there is no gbp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aud": "there is no aud setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cad": "there is no cad setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "chf": "there is no chf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cny": "there is no cny setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "hkd": "there is no hkd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nzd": "there is no nzd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sek": "there is no sek setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "krw": "there is no krw setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sgd": "there is no sgd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nok": "there is no nok setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mxn": "there is no mxn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "inr": "there is no inr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rub": "there is no rub setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "brl": "there is no brl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zar": "there is no zar setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        # compiler171: further currency-code
        # settings drew the bare allowed list at
        # both levels, although the CLI side now
        # names them.
        "aed": "there is no aed setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "afn": "there is no afn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ang": "there is no ang setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aoa": "there is no aoa setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ars": "there is no ars setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "awg": "there is no awg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "azn": "there is no azn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bam": "there is no bam setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bbd": "there is no bbd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bdt": "there is no bdt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bgn": "there is no bgn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bhd": "there is no bhd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bif": "there is no bif setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bnd": "there is no bnd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bob": "there is no bob setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bsd": "there is no bsd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "btn": "there is no btn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bwp": "there is no bwp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "byn": "there is no byn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bzd": "there is no bzd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cdf": "there is no cdf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "clf": "there is no clf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cop": "there is no cop setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "crc": "there is no crc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cup": "there is no cup setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cve": "there is no cve setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "czk": "there is no czk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "djf": "there is no djf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dkk": "there is no dkk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dop": "there is no dop setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dzd": "there is no dzd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "etb": "there is no etb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fjd": "there is no fjd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fkp": "there is no fkp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ghs": "there is no ghs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gip": "there is no gip setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gnf": "there is no gnf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gtq": "there is no gtq setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gyd": "there is no gyd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "htg": "there is no htg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "huf": "there is no huf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "idr": "there is no idr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ils": "there is no ils setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "iqd": "there is no iqd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "irr": "there is no irr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "isk": "there is no isk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kes": "there is no kes setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kgs": "there is no kgs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "khr": "there is no khr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kmf": "there is no kmf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kpw": "there is no kpw setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kwd": "there is no kwd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kyd": "there is no kyd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kzt": "there is no kzt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lak": "there is no lak setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lkr": "there is no lkr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lrd": "there is no lrd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lsl": "there is no lsl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lyd": "there is no lyd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mga": "there is no mga setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mmk": "there is no mmk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mnt": "there is no mnt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mru": "there is no mru setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mur": "there is no mur setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mvr": "there is no mvr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mwk": "there is no mwk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "myr": "there is no myr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mzn": "there is no mzn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nad": "there is no nad setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ngn": "there is no ngn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nio": "there is no nio setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "npr": "there is no npr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "omr": "there is no omr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pab": "there is no pab setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pen": "there is no pen setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pgk": "there is no pgk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pkr": "there is no pkr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pln": "there is no pln setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pyg": "there is no pyg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "qar": "there is no qar setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        # compiler172: the remaining currency-code
        # settings and cryptocurrency tickers drew
        # the bare allowed list at both levels,
        # although the CLI side now names them.
        "rsd": "there is no rsd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rwf": "there is no rwf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sar": "there is no sar setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sbd": "there is no sbd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "scr": "there is no scr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sdg": "there is no sdg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sle": "there is no sle setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sll": "there is no sll setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sos": "there is no sos setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "srd": "there is no srd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ssp": "there is no ssp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "stn": "there is no stn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "syp": "there is no syp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "szl": "there is no szl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "thb": "there is no thb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tjs": "there is no tjs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tmt": "there is no tmt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tnd": "there is no tnd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "top": "there is no top setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "try": "there is no try setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ttd": "there is no ttd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "twd": "there is no twd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tzs": "there is no tzs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "uah": "there is no uah setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ugx": "there is no ugx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "uyu": "there is no uyu setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "uzs": "there is no uzs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vnd": "there is no vnd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vuv": "there is no vuv setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wst": "there is no wst setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xaf": "there is no xaf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xcd": "there is no xcd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xof": "there is no xof setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xpf": "there is no xpf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "yer": "there is no yer setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zmw": "there is no zmw setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zwg": "there is no zwg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zwl": "there is no zwl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "btc": "there is no btc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "eth": "there is no eth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xrp": "there is no xrp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ada": "there is no ada setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "doge": "there is no doge setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dot": "there is no dot setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "matic": "there is no matic setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ltc": "there is no ltc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bch": "there is no bch setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xlm": "there is no xlm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "algo": "there is no algo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vet": "there is no vet setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sol": "there is no sol setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "trx": "there is no trx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "etc": "there is no etc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xmr": "there is no xmr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "comp": "there is no comp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aave": "there is no aave setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "atom": "there is no atom setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "neo": "there is no neo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xtz": "there is no xtz setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cake": "there is no cake setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "uni": "there is no uni setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "link": "there is no link setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "avax": "there is no avax setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "near": "there is no near setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ftm": "there is no ftm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sand": "there is no sand setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mana": "there is no mana setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gala": "there is no gala setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ape": "there is no ape setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "shib": "there is no shib setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cro": "there is no cro setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "hbar": "there is no hbar setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "theta": "there is no theta setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kcs": "there is no kcs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "okb": "there is no okb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "leo": "there is no leo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "qnt": "there is no qnt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "icp": "there is no icp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "grt": "there is no grt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "snx": "there is no snx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        # compiler173: further cryptocurrency
        # ticker settings drew the bare allowed
        # list at both levels, although the CLI
        # side now names them.
        "bnb": "there is no bnb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "usdt": "there is no usdt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "usdc": "there is no usdc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dai": "there is no dai setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "busd": "there is no busd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wbtc": "there is no wbtc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "steth": "there is no steth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ton": "there is no ton setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sui": "there is no sui setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "apt": "there is no apt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "arb": "there is no arb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "op": "there is no op setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "inj": "there is no inj setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sei": "there is no sei setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tia": "there is no tia setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "jup": "there is no jup setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pyth": "there is no pyth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wld": "there is no wld setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pepe": "there is no pepe setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "floki": "there is no floki setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bonk": "there is no bonk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wif": "there is no wif setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rndr": "there is no rndr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fet": "there is no fet setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "agix": "there is no agix setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ocean": "there is no ocean setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gmx": "there is no gmx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dydx": "there is no dydx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ldo": "there is no ldo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rpl": "there is no rpl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "crv": "there is no crv setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cvx": "there is no cvx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bal": "there is no bal setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sushi": "there is no sushi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "yfi": "there is no yfi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zrx": "there is no zrx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bat": "there is no bat setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "enj": "there is no enj setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "chz": "there is no chz setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "hot": "there is no hot setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zil": "there is no zil setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "icx": "there is no icx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ont": "there is no ont setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "qtum": "there is no qtum setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "waves": "there is no waves setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dash": "there is no dash setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zec": "there is no zec setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dcr": "there is no dcr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ksm": "there is no ksm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mina": "there is no mina setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "flow": "there is no flow setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "egld": "there is no egld setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "klay": "there is no klay setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kaia": "there is no kaia setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "hnt": "there is no hnt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "stx": "there is no stx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "imx": "there is no imx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "axs": "there is no axs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gmt": "there is no gmt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "blur": "there is no blur setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lrc": "there is no lrc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "omg": "there is no omg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "knc": "there is no knc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ren": "there is no ren setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "uma": "there is no uma setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "storj": "there is no storj setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "audio": "there is no audio setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tfuel": "there is no tfuel setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "iota": "there is no iota setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "miota": "there is no miota setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nano": "there is no nano setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xno": "there is no xno setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ban": "there is no ban setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "iost": "there is no iost setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "harmony": "there is no harmony setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "celo": "there is no celo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kava": "there is no kava setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "scrt": "there is no scrt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "secret": "there is no secret setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "osmo": "there is no osmo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "popcat": "there is no popcat setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fartcoin": "there is no fartcoin setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "brett": "there is no brett setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "manta": "there is no manta setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ethfi": "there is no ethfi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ena": "there is no ena setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ondo": "there is no ondo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pendle": "there is no pendle setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "jto": "there is no jto setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ray": "there is no ray setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "drift": "there is no drift setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kmno": "there is no kmno setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zeta": "there is no zeta setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kas": "there is no kas setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tao": "there is no tao setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "virtual": "there is no virtual setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ai16z": "there is no ai16z setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "griffain": "there is no griffain setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zerebro": "there is no zerebro setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "swarms": "there is no swarms setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "arc": "there is no arc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "trump": "there is no trump setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "melania": "there is no melania setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "libra": "there is no libra setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vine": "there is no vine setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "jelly": "there is no jelly setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "spx": "there is no spx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "giga": "there is no giga setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fwog": "there is no fwog setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sigma": "there is no sigma setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mochi": "there is no mochi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "neiro": "there is no neiro setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "turbo": "there is no turbo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ponke": "there is no ponke setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tremp": "there is no tremp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "maga": "there is no maga setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wojak": "there is no wojak setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "chad": "there is no chad setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bera": "there is no bera setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sonic": "there is no sonic setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "eclipse": "there is no eclipse setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fuel": "there is no fuel setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "scroll": "there is no scroll setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "linea": "there is no linea setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zk": "there is no zk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "strk": "there is no strk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "blast": "there is no blast setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "taiko": "there is no taiko setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "metis": "there is no metis setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gno": "there is no gno setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fxs": "there is no fxs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "eigen": "there is no eigen setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ezeth": "there is no ezeth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "hype": "there is no hype setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aevo": "there is no aevo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vrtx": "there is no vrtx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "meteora": "there is no meteora setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "marginfi": "there is no marginfi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "solend": "there is no solend setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lifinity": "there is no lifinity setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sharky": "there is no sharky setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mkr": "there is no mkr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "weth": "there is no weth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wsteth": "there is no wsteth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cbeth": "there is no cbeth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "reth": "there is no reth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sfrxeth": "there is no sfrxeth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ankr": "there is no ankr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "beth": "there is no beth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "stmatic": "there is no stmatic setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "maticx": "there is no maticx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xai": "there is no xai setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "beam": "there is no beam setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ilv": "there is no ilv setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ket": "there is no ket setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "memecoin": "there is no memecoin setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "spx6900": "there is no spx6900 setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "retardio": "there is no retardio setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kekius": "there is no kekius setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "maximus": "there is no maximus setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "slerf": "there is no slerf setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "myro": "there is no myro setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "samo": "there is no samo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wen": "there is no wen setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sloth": "there is no sloth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "michi": "there is no michi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bome": "there is no bome setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "billy": "there is no billy setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mini": "there is no mini setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aixbt": "there is no aixbt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vvaifu": "there is no vvaifu setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "alch": "there is no alch setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cookie": "there is no cookie setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "eliza": "there is no eliza setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sekoia": "there is no sekoia setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nos": "there is no nos setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "geod": "there is no geod setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dimo": "there is no dimo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "peaq": "there is no peaq setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "degen": "there is no degen setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lisk": "there is no lisk setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "puffer": "there is no puffer setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rseth": "there is no rseth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "swell": "there is no swell setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sweth": "there is no sweth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "karak": "there is no karak setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "babylon": "there is no babylon setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bbn": "there is no bbn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lombard": "there is no lombard setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lbtc": "there is no lbtc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "solv": "there is no solv setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "orderly": "there is no orderly setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bluefin": "there is no bluefin setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "perp": "there is no perp setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gns": "there is no gns setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kwenta": "there is no kwenta setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "synthetix": "there is no synthetix setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rabbitx": "there is no rabbitx setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ssv": "there is no ssv setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "diva": "there is no diva setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "obol": "there is no obol setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "swise": "there is no swise setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "mpl": "there is no mpl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "centrifuge": "there is no centrifuge setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "goldfinch": "there is no goldfinch setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gfi": "there is no gfi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "truefi": "there is no truefi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "tru": "there is no tru setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "polytrade": "there is no polytrade setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "hifi": "there is no hifi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "propy": "there is no propy setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "landshare": "there is no landshare setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "clearpool": "there is no clearpool setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cpool": "there is no cpool setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pixels": "there is no pixels setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pixel": "there is no pixel setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bigtime": "there is no bigtime setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xpla": "there is no xpla setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wemix": "there is no wemix setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "myria": "there is no myria setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "uos": "there is no uos setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ghst": "there is no ghst setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pyr": "there is no pyr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sidus": "there is no sidus setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "atlas": "there is no atlas setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "polis": "there is no polis setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aurory": "there is no aurory setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aury": "there is no aury setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "genopets": "there is no genopets setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gene": "there is no gene setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "walken": "there is no walken setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wlkn": "there is no wlkn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sweat": "there is no sweat setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "looks": "there is no looks setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "x2y2": "there is no x2y2 setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sudoswap": "there is no sudoswap setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sudo": "there is no sudo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bend": "there is no bend setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nftfi": "there is no nftfi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "paraspace": "there is no paraspace setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "yneth": "there is no yneth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ynlsde": "there is no ynlsde setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "pufeth": "there is no pufeth setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ebtc": "there is no ebtc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "solvbtc": "there is no solvbtc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gearbox": "there is no gearbox setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gear": "there is no gear setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ageur": "there is no ageur setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lista": "there is no lista setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "venus": "there is no venus setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xvs": "there is no xvs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "alpaca": "there is no alpaca setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bifi": "there is no bifi setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aura": "there is no aura setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fpis": "there is no fpis setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "temple": "there is no temple setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ohm": "there is no ohm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "klima": "there is no klima setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "torn": "there is no torn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "railgun": "there is no railgun setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rail": "there is no rail setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aztec": "there is no aztec setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "penumbra": "there is no penumbra setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "namada": "there is no namada setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nam": "there is no nam setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aleo": "there is no aleo setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "zen": "there is no zen setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rvn": "there is no rvn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "dgb": "there is no dgb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "vtc": "there is no vtc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "grs": "there is no grs setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "nmc": "there is no nmc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ppc": "there is no ppc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xpm": "there is no xpm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ftc": "there is no ftc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "rdd": "there is no rdd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "sys": "there is no sys setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "strax": "there is no strax setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ark": "there is no ark setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "xrd": "there is no xrd setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kda": "there is no kda setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "erg": "there is no erg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "core": "there is no core setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fuse": "there is no fuse setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "glmr": "there is no glmr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "movr": "there is no movr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "astr": "there is no astr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "aca": "there is no aca setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kar": "there is no kar setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "bnc": "there is no bnc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "khala": "there is no khala setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ogn": "there is no ogn setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "clv": "there is no clv setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "para": "there is no para setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "ztg": "there is no ztg setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "intr": "there is no intr setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "kint": "there is no kint setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "air": "there is no air setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "lfnt": "there is no lfnt setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "phoenix": "there is no phoenix setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "openbook": "there is no openbook setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "srm": "there is no srm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "step": "there is no step setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "cope": "there is no cope setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "fida": "there is no fida setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "shdw": "there is no shdw setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "honey": "there is no honey setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "natix": "there is no natix setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "wxm": "there is no wxm setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "slc": "there is no slc setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "gst": "there is no gst setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "media": "there is no media setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "prtcl": "there is no prtcl setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "morpho": "there is no morpho setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "moonwell": "there is no moonwell setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "well": "there is no well setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "seamless": "there is no seamless setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "seam": "there is no seam setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "extra": "there is no extra setting -- there is no currency "
                          "selection; glyphs are declared in the source",
        "alb": "there is no alb setting -- there is no currency "
                          "selection; glyphs are declared in the source",
    }
    return _ABSENT_SETTING_HINTS

def _absent_setting_hint(canonical: str) -> str | None:
    """Hint for a setting other tools have, at either level.

    force/overwrite/watch/jobs/optimize/subset/config_file/
    upem/family/name/in_place/references drew the bare
    allowed-list text at both top level and in [modify],
    although the CLI side names the absence for the flag
    spellings (compiler146).  Shared so the two tables
    cannot drift; acceptance is unchanged.
    """
    return _absent_setting_hints().get(canonical)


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
        raw = _parse_toml(path, _tomllib)
    except OSError as e:
        raise _fail(path, f"cannot read config file: {e}") from e
    except _tomllib.TOMLDecodeError as e:
        # A recognizable non-TOML file (ZIP/PDF/font) names
        # itself instead of drawing a syntax hint from its
        # bytes (compiler140).
        kind = _file_kind_hint(path)
        raise _fail(path, f"invalid TOML: {e}"
                          f"{kind or _toml_syntax_hint(path, e)}") \
            from e
    except UnicodeDecodeError as e:
        # Non-UTF-8 bytes are a config error (exit 2), not an
        # internal error (compiler125).
        raise _fail(path, f"config file is not valid UTF-8: {e}"
                          f"{_file_kind_hint(path)}") from e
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
        if key.lower() == "modify":
            raise _fail(path, f"unknown key '{key}'; the table name "
                              "is lowercase [modify]")
        # Hyphenated CLI-flag spelling of a [modify] key
        # (stab-host-time), or a case variant of one (Mode), is
        # the same misplacement as the exact key at top level.
        canonical = _normalized_key(key)
        if canonical == "input_font":
            # The CLI flag is --input-font, but in the config the
            # Modify input font is [modify] input; edit distance
            # alone misleadingly suggests outline_font here.
            raise _fail(path, f"unknown key '{key}'; the Modify "
                              "input font belongs in the [modify] "
                              "table as 'modify.input'")
        if canonical in ("source", "src", "source_file"):
            # The source file is the one thing the config
            # cannot set; edit distance finds nothing for it.
            raise _fail(path, f"unknown key '{key}'; the source "
                              "file is the CLI positional argument, "
                              "not a config key")
        if canonical == "font":
            # Ambiguous between the two font inputs; edit
            # distance misleadingly suggests 'format'.
            raise _fail(path, f"unknown key '{key}'; name the "
                              "font input meant: 'modify.input' "
                              "(Modify input font, in [modify]) or "
                              "'outline_font' (Standalone outline "
                              "borrowing, top level)")
        if canonical in ("outfile", "outputfile", "out_file",
                         "output_path", "out_path"):
            # Edit distance misleadingly suggests 'profile'
            # for outfile (compiler139) and out_file
            # (compiler144).
            raise _fail(path, f"unknown key '{key}'; the "
                              "output path key is 'output' "
                              "(or 'modify.output' in [modify])")
        if canonical == "outline":
            raise _fail(path, f"unknown key '{key}'; name the "
                              "outline input meant: "
                              "'outline_json' (canonical JSON) "
                              "or 'outline_font' (borrow from "
                              "a TrueType font)")
        if canonical in ("silent", "dry_run", "dryrun"):
            target = "quiet" if canonical == "silent" else "check"
            raise _fail(path, f"unknown key '{key}'; the "
                              f"closest setting is '{target}'")
        # Synonyms edit distance misses or mis-suggests
        # (infile -> 'profile', outline_file ->
        # 'outline_font'), and CLI-only flags written into
        # the config (compiler140).
        if canonical in ("dest", "destination", "target",
                         "modify_output"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "output path key is 'output' "
                              "(or 'modify.output' in [modify])")
        if canonical in ("infile", "inputfile", "input_file",
                         "input_path", "modify_input"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "Modify input font belongs in "
                              "the [modify] table as "
                              "'modify.input' (the source "
                              ".tsharp file is the CLI "
                              "positional argument)")
        if canonical in ("font_file", "font_path"):
            raise _fail(path, f"unknown key '{key}'; name the "
                              "font input meant: 'modify.input' "
                              "(Modify input font, in [modify]) or "
                              "'outline_font' (Standalone outline "
                              "borrowing, top level)")
        if canonical in ("outline_file", "glyph_file",
                         "glyphs_file"):
            raise _fail(path, f"unknown key '{key}'; name the "
                              "outline input meant: "
                              "'outline_json' (canonical JSON) "
                              "or 'outline_font' (borrow from "
                              "a TrueType font)")
        if canonical == "debug":
            raise _fail(path, f"unknown key '{key}'; the "
                              "closest setting is 'verbose'")
        if canonical == "json":
            raise _fail(path, f"unknown key '{key}'; for JSON "
                              'diagnostics write format = "json"')
        # compiler143: an output directory, and the
        # stdin/traceback/settings names other tools use;
        # edit distance sent output_dir to 'output' and
        # found nothing for the rest.
        if canonical in ("output_dir", "outdir"):
            raise _fail(path, f"unknown key '{key}'; there "
                              "is no output-directory "
                              "setting -- 'output' gives the "
                              "full output path, directory "
                              "included")
        if canonical == "stdin":
            raise _fail(path, f"unknown key '{key}'; the "
                              "source is the CLI positional "
                              "argument ('-' reads stdin), "
                              "not a config key")
        if canonical == "traceback":
            raise _fail(path, f"unknown key '{key}'; the "
                              "closest setting is 'verbose' "
                              "(traceback on internal error)")
        if canonical == "settings" and \
                not isinstance(raw[key], dict):
            raise _fail(path, f"unknown key '{key}'; the "
                              "config file itself is chosen "
                              "with --config PATH, not a "
                              "key inside it")
        # Settings other tools have that this config does
        # not (compiler141): name the absence instead of
        # leaving the allowed list to imply a rename.
        if canonical in ("color", "colour", "no_color",
                         "no_colour"):
            raise _fail(path, f"unknown key '{key}'; there "
                              "is no color setting -- "
                              "diagnostics are plain text "
                              '(format = "json" for machine '
                              "consumption)")
        if canonical in ("strict", "warnings", "warning"):
            raise _fail(path, f"unknown key '{key}'; there "
                              "is no strict/warnings "
                              "setting -- 'check' validates "
                              "without writing output, and "
                              "'quiet' suppresses only the "
                              "success summary")
        if canonical in ("config", "no_config",
                         "list_references", "version", "help"):
            flag = canonical.replace("_", "-")
            raise _fail(path, f"unknown key '{key}'; "
                              f"--{flag} is a CLI flag, not a "
                              "config key")
        if canonical in ("components", "modify_components"):
            raise _fail(path, f"unknown key '{key}'; component "
                              "modes go under the "
                              "[modify.components] table header")
        if canonical in ("glyphs", "modify_glyphs"):
            raise _fail(path, f"unknown key '{key}'; target "
                              "glyphs go in [[modify.glyphs]] "
                              "entries (double brackets, one per "
                              "glyph)")
        if canonical in ("band_width", "bandwidth"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "selector band belongs in the "
                              "[modify] table as "
                              "'modify.selector_band'")
        if canonical in ("auto_remove",
                         "remove_referencing_glyphs"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "opt-in belongs in the [modify] "
                              "table as 'modify."
                              "auto_remove_referencing_glyphs'")
        # compiler145: bare/mis-suggested spellings --
        # band/selector, targets, validate_only,
        # log_level, and font_input (mis-suggested as
        # 'output').
        if canonical in ("band", "selector"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "selector band belongs in the "
                              "[modify] table as "
                              "'modify.selector_band'")
        if canonical in ("targets", "target_glyphs"):
            raise _fail(path, f"unknown key '{key}'; target "
                              "glyphs go in [[modify.glyphs]] "
                              "entries (double brackets, one "
                              "per glyph)")
        if canonical in ("validate_only", "validate",
                         "verify"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "validate-only setting is "
                              "'check'")
        if canonical == "emit":
            raise _fail(path, f"unknown key '{key}'; the "
                              "output path key is 'output' "
                              "(or 'modify.output' in "
                              "[modify])")
        if canonical == "output_format":
            # Edit distance suggested 'output'
            # (compiler147).
            raise _fail(path, f"unknown key '{key}'; the "
                              "diagnostic format key is "
                              "'format' ('output' is the "
                              "output path)")
        if canonical == "input_format":
            raise _fail(path, f"unknown key '{key}'; there "
                              "is no input-format setting "
                              "-- 'format' is the "
                              "diagnostic format, a font "
                              "input is 'modify.input' "
                              "(Modify) or 'outline_font' "
                              "(Standalone)")
        if canonical == "log_level":
            raise _fail(path, f"unknown key '{key}'; there "
                              "is no log-level setting -- "
                              "'verbose' shows a traceback on "
                              "internal error and 'quiet' "
                              "suppresses only the success "
                              "summary")
        if canonical == "font_input":
            raise _fail(path, f"unknown key '{key}'; name "
                              "the font input meant: "
                              "'modify.input' (Modify input "
                              "font, in [modify]) or "
                              "'outline_font' (Standalone "
                              "outline borrowing, top level)")
        # compiler148: host_font/existing_font/
        # original_font/template_font were mis-suggested
        # as 'outline_font' and outlines as
        # 'outline_json' -- each is ambiguous between
        # the two inputs it could mean; base_font,
        # glyphs_json, error_format/message_format,
        # json_output, and plain/machine_readable drew
        # the bare allowed list (error_format was
        # mis-suggested as 'format').
        if canonical in ("base_font", "host_font",
                         "existing_font", "original_font",
                         "template_font"):
            raise _fail(path, f"unknown key '{key}'; name "
                              "the font input meant: "
                              "'modify.input' (Modify input "
                              "font, in [modify]) or "
                              "'outline_font' (Standalone "
                              "outline borrowing, top level)")
        if canonical == "outlines":
            raise _fail(path, f"unknown key '{key}'; name "
                              "the outline input meant: "
                              "'outline_json' (canonical "
                              "JSON) or 'outline_font' "
                              "(borrow from a TrueType "
                              "font)")
        if canonical == "glyphs_json":
            raise _fail(path, f"unknown key '{key}'; the "
                              "outline JSON key is "
                              "'outline_json'")
        if canonical in ("error_format",
                         "message_format"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "diagnostic format key is "
                              "'format'")
        if canonical == "json_output":
            raise _fail(path, f"unknown key '{key}'; for "
                              "JSON diagnostics write "
                              'format = "json" (\'output\' '
                              "is the output path)")
        if canonical == "plain" and \
                not isinstance(raw[key], dict):
            raise _fail(path, f"unknown key '{key}'; for "
                              "plain-text diagnostics "
                              'write format = "text"')
        if canonical == "machine_readable" and \
                not isinstance(raw[key], dict):
            raise _fail(path, f"unknown key '{key}'; for "
                              "machine-readable "
                              "diagnostics write "
                              'format = "json"')
        # compiler149: component-mode, selector/stab,
        # font-input, and output-name spellings at top
        # level (source_font/target_font/donor_font/
        # output_name were mis-suggested as
        # 'outline_font'/'output'; the rest drew the
        # bare allowed list).
        if canonical in ("fpgm", "prep", "cvt",
                         "gasp_mode", "component",
                         "components_mode"):
            raise _fail(path, f"unknown key '{key}'; "
                              "component modes go "
                              "under the "
                              "[modify.components] "
                              "table header")
        if canonical == "band_half_width":
            raise _fail(path, f"unknown key '{key}'; "
                              "the selector band "
                              "belongs in the "
                              "[modify] table as "
                              "'modify.selector_band'")
        if canonical == "host_time":
            raise _fail(path, f"unknown key '{key}'; "
                              "the stab setting "
                              "belongs in the "
                              "[modify] table as "
                              "'modify.stab_host_time'")
        if canonical in ("source_font", "target_font",
                         "donor_font",
                         "reference_font"):
            raise _fail(path, f"unknown key '{key}'; "
                              "name the font input "
                              "meant: 'modify.input' "
                              "(Modify input font, "
                              "in [modify]) or "
                              "'outline_font' "
                              "(Standalone outline "
                              "borrowing, top level)")
        if canonical == "metrics_font":
            raise _fail(path, f"unknown key '{key}'; "
                              "there is no metrics "
                              "font setting -- "
                              "'outline_font' borrows "
                              "outlines only, metrics "
                              "are set in the source "
                              "(metrics())")
        if canonical == "output_name":
            raise _fail(path, f"unknown key '{key}'; "
                              "name what is meant: "
                              "'output' is the output "
                              "path; there is no "
                              "font-name setting")
        absent = _absent_setting_hint(canonical)
        if absent:
            raise _fail(path, f"unknown key '{key}'; {absent}")
        if canonical == "no_write":
            raise _fail(path, f"unknown key '{key}'; the "
                              "validate-only setting is "
                              "'check' (it writes no "
                              "output file)")
        if canonical in ("keep", "append"):
            raise _fail(path, f"unknown key '{key}'; the "
                              "mode belongs in the "
                              "[modify] table as "
                              'mode = "keep-append"')
        if canonical == "replace":
            raise _fail(path, f"unknown key '{key}'; the "
                              "mode belongs in the "
                              "[modify] table as "
                              'mode = "replace"')
        if canonical == "standalone" and \
                not isinstance(raw[key], dict):
            raise _fail(path, f"unknown key '{key}'; the "
                              "profile setting is "
                              'profile = "standalone"')
        if canonical == "text" and \
                not isinstance(raw[key], dict):
            raise _fail(path, f"unknown key '{key}'; for "
                              "text diagnostics write "
                              'format = "text"')
        if canonical in _MODIFY_KEYS:
            raise _fail(path, f"unknown key '{key}'; it belongs in "
                              f"the [modify] table as "
                              f"'modify.{canonical}'")
        if isinstance(raw[key], dict):
            # [standalone] / [settings] / [truesharp]: a
            # section header other config formats have.
            # The allowed list alone does not say the
            # top-level keys go before any header, so the
            # settings under the invented header stay
            # stranded (compiler142).
            raise _fail(path, f"unknown key '{key}'; top-level "
                              "settings are written without a "
                              "table header (before any [modify] "
                              "header); the only tables are "
                              "[modify], [modify.components], "
                              "and [[modify.glyphs]]")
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
            # [[modify]] makes an array of tables; naming
            # the bracket slip beats the generic example
            # (compiler140).
            hint = ("; [[modify]] is an array of tables -- "
                    "use single brackets [modify]"
                    if isinstance(section, list) else
                    "; write the settings under a [modify] "
                    "header, e.g. [modify] then "
                    'input = "input.ttf"')
            raise _fail(path, f"'modify' must be a table ([modify]), "
                              f"got {_typename(section)} "
                              f"{_safe_repr(section)}{hint}")
        for key in sorted(set(section) - _MODIFY_KEYS):
            canonical = _normalized_key(key)
            if canonical == "input_font":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify input font is "
                                  "'modify.input'")
            if canonical in ("font", "source", "src",
                             "source_file"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify input font is "
                                  "'modify.input' (the source "
                                  ".tsharp file itself is the CLI "
                                  "positional argument)")
            if canonical == "glyph":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "target glyphs go in "
                                  "[[modify.glyphs]] entries "
                                  "(plural, double brackets)")
            if canonical == "component":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "component modes go under the "
                                  "[modify.components] table "
                                  "header (plural)")
            if canonical in ("outfile", "outputfile",
                             "output_path", "out_file",
                             "out_path"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify output path is "
                                  "'modify.output'")
            if canonical in ("input_file", "input_path",
                             "font_file", "font_path",
                             "font_input",
                             "infile", "inputfile"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify input font is "
                                  "'modify.input'")
            # compiler145: remove_glyphs was mis-suggested
            # as 'glyphs'; targets/validate_only/log_level
            # drew the bare text.
            if canonical == "remove_glyphs":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the opt-in key is 'modify."
                                  "auto_remove_referencing_"
                                  "glyphs'")
            if canonical in ("targets", "target_glyphs"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "target glyphs go in "
                                  "[[modify.glyphs]] entries "
                                  "(double brackets, one per "
                                  "glyph)")
            if canonical in ("validate_only", "validate",
                             "verify"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the validate-only setting "
                                  "is 'check' at top level "
                                  "(before the [modify] "
                                  "header)")
            if canonical == "emit":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify output path "
                                  "is 'modify.output'")
            if canonical == "output_format":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the diagnostic format "
                                  "key is 'format' at top "
                                  "level ('modify.output' "
                                  "is the output path)")
            if canonical == "input_format":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "there is no "
                                  "input-format setting -- "
                                  "'format' at top level "
                                  "is the diagnostic "
                                  "format, the Modify font "
                                  "input is 'modify.input'")
            if canonical == "log_level":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "there is no log-level "
                                  "setting -- 'verbose' and "
                                  "'quiet' are top-level keys")
            if canonical in ("dest", "destination", "target"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify output path is "
                                  "'modify.output'")
            if canonical in ("output_dir", "outdir"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "there is no "
                                  "output-directory setting "
                                  "-- 'modify.output' gives "
                                  "the full output path, "
                                  "directory included")
            if canonical in ("band", "band_width",
                             "bandwidth"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the selector band key is "
                                  "'modify.selector_band'")
            if canonical in ("auto_remove",
                             "remove_referencing_glyphs"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the opt-in key is 'modify."
                                  "auto_remove_referencing_"
                                  "glyphs'")
            if canonical in ("checksum", "allow_mismatch"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the checksum setting is "
                                  "'modify.allow_checksum_mismatch'")
            if canonical == "stab":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the stab setting is "
                                  "'modify.stab_host_time'")
            if canonical == "json":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "for JSON diagnostics write "
                                  'format = "json" at top level '
                                  "(before the [modify] header)")
            if canonical in ("config", "no_config",
                             "list_references", "version",
                             "help"):
                flag = canonical.replace("_", "-")
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  f"--{flag} is a CLI flag, not "
                                  "a config key")
            # compiler148: the [modify] forms of the
            # font-input/outline/format spellings above
            # (glyphs_json was mis-suggested as 'glyphs'
            # here, inspect as 'input'; the rest drew
            # the bare allowed list).
            if canonical in ("base_font", "host_font",
                             "existing_font",
                             "original_font",
                             "template_font",
                             "fallback_font"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the Modify input font is "
                                  "'modify.input' (borrowing "
                                  "outlines is 'outline_font' "
                                  "at top level)")
            if canonical in ("outlines", "outline_file",
                             "glyphs_json"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the outline inputs are "
                                  "top-level keys: "
                                  "'outline_json' (canonical "
                                  "JSON) or 'outline_font' "
                                  "(borrow from a TrueType "
                                  "font)")
            if canonical in ("error_format",
                             "message_format"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the diagnostic format "
                                  "key is 'format' at top "
                                  "level")
            if canonical == "json_output":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "for JSON diagnostics "
                                  'write format = "json" at '
                                  "top level ('modify.output' "
                                  "is the output path)")
            if canonical == "plain" and \
                    not isinstance(section[key], dict):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "for plain-text "
                                  "diagnostics write "
                                  'format = "text" at top '
                                  "level")
            if canonical == "machine_readable" and \
                    not isinstance(section[key], dict):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "for machine-readable "
                                  "diagnostics write "
                                  'format = "json" at top '
                                  "level")
            # compiler149: the [modify] forms of the
            # component-mode, selector/stab, font-input,
            # and output-name spellings above
            # (gasp_mode/components_mode/host_time/
            # glyphs_file/output_name were
            # mis-suggested as 'mode'/'components'/
            # 'stab_host_time'/'glyphs'/'output').
            if canonical in ("fpgm", "prep", "cvt",
                             "gasp_mode",
                             "components_mode"):
                raise _fail(path, f"unknown key "
                                  f"'modify.{key}'; "
                                  "component modes go "
                                  "under the "
                                  "[modify.components] "
                                  "table header")
            if canonical == "band_half_width":
                raise _fail(path, f"unknown key "
                                  f"'modify.{key}'; "
                                  "the selector band "
                                  "key is "
                                  "'modify.selector_band'")
            if canonical == "host_time":
                raise _fail(path, f"unknown key "
                                  f"'modify.{key}'; "
                                  "the stab setting is "
                                  "'modify.stab_host_time'")
            if canonical in ("source_font",
                             "target_font",
                             "donor_font",
                             "reference_font",
                             "glyphs_file"):
                raise _fail(path, f"unknown key "
                                  f"'modify.{key}'; "
                                  "the Modify input "
                                  "font is "
                                  "'modify.input' "
                                  "(borrowing outlines "
                                  "is 'outline_font' at "
                                  "top level)")
            if canonical == "metrics_font":
                raise _fail(path, f"unknown key "
                                  f"'modify.{key}'; "
                                  "there is no metrics "
                                  "font setting -- "
                                  "'outline_font' at "
                                  "top level borrows "
                                  "outlines only, "
                                  "metrics are set in "
                                  "the source "
                                  "(metrics())")
            if canonical == "output_name":
                raise _fail(path, f"unknown key "
                                  f"'modify.{key}'; "
                                  "name what is meant: "
                                  "'modify.output' is "
                                  "the output path; "
                                  "there is no "
                                  "font-name setting")
            absent = _absent_setting_hint(canonical)
            if absent:
                raise _fail(path,
                            f"unknown key 'modify.{key}'; "
                            f"{absent}")
            if canonical == "no_write":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the validate-only "
                                  "setting is 'check' at "
                                  "top level (before the "
                                  "[modify] header)")
            if canonical in ("keep", "append"):
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the mode key is "
                                  'mode = "keep-append"')
            if canonical == "replace":
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "the mode key is "
                                  'mode = "replace"')
            if canonical in _TOP_KEYS - {"output"}:
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  f"'{canonical}' is a top-level "
                                  "key (before the [modify] header)")
            if isinstance(section[key], dict):
                # [modify.settings] and kin: an invented
                # sub-table; the allowed list alone does
                # not say settings sit directly under
                # [modify] (compiler142).
                raise _fail(path, f"unknown key 'modify.{key}'; "
                                  "Modify settings go directly "
                                  "under [modify]; the only "
                                  "tables under it are "
                                  "[modify.components] and "
                                  "[[modify.glyphs]]")
        _unknown(path, "modify.", set(section), _MODIFY_KEYS)
        if "glyphs" in section:
            glyphs = section["glyphs"]
            if isinstance(glyphs, dict):
                raise _fail(path, "'modify.glyphs' must be a "
                                  "non-empty array of tables "
                                  "([[modify.glyphs]]); a single "
                                  "[modify.glyphs] table was given "
                                  "-- use double brackets "
                                  "[[modify.glyphs]] for each entry")
            if not isinstance(glyphs, list) or not glyphs:
                # glyphs = "A" / 65: the entry form for the
                # scalar given, as for [65]/["A"]
                # (compiler140).
                if glyphs == []:
                    hint = "; remove the empty array or add an entry"
                elif type(glyphs) is int and \
                        0 <= glyphs <= 0x10FFFF \
                        and not 0xD800 <= glyphs <= 0xDFFF:
                    hint = (f"; write [[modify.glyphs]] "
                            f"then unicode = {glyphs}")
                elif type(glyphs) is str and re.fullmatch(
                        r"[A-Za-z_.][A-Za-z0-9_.]*", glyphs):
                    hint = (f'; write [[modify.glyphs]] '
                            f'then name = "{glyphs}"')
                else:
                    hint = ""
                raise _fail(path, "'modify.glyphs' must be a non-empty "
                                  "array of tables "
                                  f"([[modify.glyphs]]){hint}")
            # Whole-list fast path (compiler138): a large
            # target list of single-key unicode entries (the
            # usual generated shape) converts in one
            # comprehension.  Anything else -- a combined
            # entry, a bad value, a non-table entry -- leaves
            # parsed empty/short and the per-entry loop below
            # re-derives the exact established result or
            # diagnostic in order.  Single-key name/gid (and
            # mixed) lists take a second whole-list pass
            # (compiler140): they used to fall to the
            # per-entry loop for every entry of a generated
            # list.  The unicode pass stays first and
            # specialized -- it is the faster comprehension
            # for that shape, and a name/gid list leaves it
            # by KeyError on its first entry.
            # A heterogeneous list whose first entries
            # already prove every whole-list pass must
            # come up short -- a combined entry among
            # them (the single-key passes drop it) whose
            # shape is not the first entry's combined
            # shape (the combined pass drops it, or is
            # not tried) -- skips the doomed passes and
            # goes straight to the per-entry loop
            # (compiler149).  The sample is bounded; a
            # list homogeneous at the head takes the
            # passes exactly as before, and the loop
            # re-derives every result/diagnostic either
            # way.
            sample = glyphs[:8]
            first_keys = set(glyphs[0]) \
                if type(glyphs[0]) is dict else None
            hetero = any(type(e) is dict and len(e) > 1
                         for e in sample) and (
                first_keys not in (
                    {"unicode", "name"},
                    {"unicode", "gid"},
                    {"name", "gid"},
                    {"unicode", "gid", "name"})
                or any(type(e) is not dict
                       or set(e) != first_keys
                       for e in sample))
            try:
                parsed = [] if hetero else \
                    [{"unicode": v} for entry in glyphs
                          for v in (entry["unicode"],)
                          if len(entry) == 1
                          and type(v) is int
                          and 0 <= v <= 0x10FFFF
                          and not 0xD800 <= v <= 0xDFFF]
            except (KeyError, TypeError):
                parsed = []
            if len(parsed) != len(glyphs) and not hetero:
                try:
                    parsed = [{k: v} for entry in glyphs
                              if len(entry) == 1
                              for k, v in entry.items()
                              if (k == "unicode"
                                  and type(v) is int
                                  and 0 <= v <= 0x10FFFF
                                  and not 0xD800 <= v <= 0xDFFF)
                              or (k == "gid"
                                  and type(v) is int and v >= 0)
                              or (k == "name"
                                  and type(v) is str
                                  and v.strip())]
                except (KeyError, TypeError, AttributeError):
                    parsed = []
            if len(parsed) != len(glyphs) and not hetero \
                    and type(glyphs[0]) is dict:
                # Combined entries (unicode+name and kin,
                # compiler141): a generated list that pins
                # both the code point and the name used to
                # take the per-entry loop for every entry.
                # The first entry's key set picks the one
                # whole-list pass to try; a heterogeneous or
                # bad list comes up short and the per-entry
                # loop re-derives the exact result or
                # diagnostic, key order included
                # (unicode, gid, name).
                keys = set(glyphs[0])
                try:
                    if keys == {"unicode", "name"}:
                        parsed = [
                            {"unicode": u, "name": n}
                            for entry in glyphs
                            for u in (entry["unicode"],)
                            for n in (entry["name"],)
                            if len(entry) == 2
                            and type(u) is int
                            and 0 <= u <= 0x10FFFF
                            and not 0xD800 <= u <= 0xDFFF
                            and type(n) is str and n.strip()]
                    elif keys == {"unicode", "gid"}:
                        parsed = [
                            {"unicode": u, "gid": g}
                            for entry in glyphs
                            for u in (entry["unicode"],)
                            for g in (entry["gid"],)
                            if len(entry) == 2
                            and type(u) is int
                            and 0 <= u <= 0x10FFFF
                            and not 0xD800 <= u <= 0xDFFF
                            and type(g) is int and g >= 0]
                    elif keys == {"name", "gid"}:
                        parsed = [
                            {"gid": g, "name": n}
                            for entry in glyphs
                            for g in (entry["gid"],)
                            for n in (entry["name"],)
                            if len(entry) == 2
                            and type(g) is int and g >= 0
                            and type(n) is str and n.strip()]
                    elif keys == {"unicode", "gid", "name"}:
                        parsed = [
                            {"unicode": u, "gid": g,
                             "name": n}
                            for entry in glyphs
                            for u in (entry["unicode"],)
                            for g in (entry["gid"],)
                            for n in (entry["name"],)
                            if len(entry) == 3
                            and type(u) is int
                            and 0 <= u <= 0x10FFFF
                            and not 0xD800 <= u <= 0xDFFF
                            and type(g) is int and g >= 0
                            and type(n) is str and n.strip()]
                except (KeyError, TypeError):
                    parsed = []
            if len(parsed) != len(glyphs):
                parsed = []
            parsed_append = parsed.append
            missing = object()
            for i, entry in enumerate(() if parsed else glyphs):
                # Fast path for the well-formed entry a large
                # target list repeats thousands of times
                # (compiler136): no per-entry alias/allowed-set
                # construction, _unknown call, or where-string
                # unless something is actually wrong.  A
                # single-key entry (the usual large-list shape,
                # compiler137) additionally skips the key-set
                # subset test and the probes for the other two
                # keys.  Every error below keeps its
                # established message and validation order.
                if type(entry) is dict and len(entry) == 1:
                    v = entry.get("unicode", missing)
                    if v is not missing:
                        if type(v) is int \
                                and 0 <= v <= 0x10FFFF \
                                and not 0xD800 <= v <= 0xDFFF:
                            parsed_append({"unicode": v})
                            continue
                    else:
                        v = entry.get("gid", missing)
                        if v is not missing:
                            if type(v) is int and v >= 0:
                                parsed_append({"gid": v})
                                continue
                        else:
                            v = entry.get("name", missing)
                            if type(v) is str and v.strip():
                                parsed_append({"name": v})
                                continue
                    # Bad value or unknown/alias key: the
                    # general path below re-derives the exact
                    # established diagnostic.
                elif type(entry) is dict \
                        and 2 <= len(entry) <= 3:
                    # Combined entry in a heterogeneous
                    # list (compiler149): the whole-list
                    # passes above only take a list whose
                    # entries share one shape, so a mixed
                    # generated list paid the general
                    # path -- subset test, _unknown call
                    # setup, where-strings -- for every
                    # combined entry.  A well-formed
                    # combined entry converts directly, in
                    # the canonical key order the general
                    # path builds; anything else falls
                    # through to it unchanged.
                    u = entry.get("unicode", missing)
                    g = entry.get("gid", missing)
                    n = entry.get("name", missing)
                    if (u is missing or (type(u) is int
                            and 0 <= u <= 0x10FFFF
                            and not 0xD800 <= u
                            <= 0xDFFF)) \
                            and (g is missing
                                 or (type(g) is int
                                     and g >= 0)) \
                            and (n is missing
                                 or (type(n) is str
                                     and n.strip())) \
                            and (u is not missing) \
                            + (g is not missing) \
                            + (n is not missing) \
                            == len(entry):
                        item = {}
                        if u is not missing:
                            item["unicode"] = u
                        if g is not missing:
                            item["gid"] = g
                        if n is not missing:
                            item["name"] = n
                        parsed_append(item)
                        continue
                if not isinstance(entry, dict) or not entry:
                    # glyphs = [65] / ["A"] / [{}]: the entry
                    # form for the value given (compiler139).
                    if type(entry) is int and \
                            0 <= entry <= 0x10FFFF \
                            and not 0xD800 <= entry <= 0xDFFF:
                        hint = (f"; write [[modify.glyphs]] "
                                f"then unicode = {entry}")
                    elif type(entry) is str and re.fullmatch(
                            r"[A-Za-z_.][A-Za-z0-9_.]*", entry):
                        hint = (f'; write [[modify.glyphs]] '
                                f'then name = "{entry}"')
                    elif isinstance(entry, dict):
                        hint = ("; give unicode, name, and/or "
                                "gid, or remove this entry")
                    else:
                        hint = ("; write one [[modify.glyphs]] "
                                "entry per glyph, with unicode, "
                                "name, and/or gid")
                    raise _fail(path, f"'modify.glyphs[{i}]' must be "
                                      "a table with unicode, name, "
                                      f"and/or gid{hint}")
                if not entry.keys() <= _GLYPH_ENTRY_KEYS:
                    # A metrics/kerning/editor/outline
                    # field in a target entry drew only
                    # the allowed list (compiler150);
                    # name where it belongs instead.
                    # Only the first unknown key in
                    # sorted order is named, exactly the
                    # key _unknown would have reported,
                    # so precedence is unchanged.
                    first_unknown = sorted(
                        set(entry) - _GLYPH_ENTRY_KEYS)[0]
                    entry_hint = (
                        "metrics are set in the source "
                        "(metrics()), not in a target "
                        "entry"
                        if first_unknown in (
                            "advance", "width", "lsb",
                            "rsb", "advance_width",
                            "left_side_bearing",
                            "right_side_bearing",
                            "advanceWidth")
                        else "kerning/anchors are not "
                        "part of a target entry"
                        if first_unknown in (
                            "kerning", "anchors")
                        else "components/layers/masters "
                        "are not part of a target entry"
                        if first_unknown in (
                            "components", "layer",
                            "layers", "master",
                            "masters")
                        else "presentation/editor/"
                        "metadata fields are not part "
                        "of a target entry"
                        if first_unknown in (
                            "color", "visible", "locked",
                            "note", "comment", "group",
                            "groups", "tags", "category",
                            "script", "language",
                            "direction")
                        else "hints/instructions come "
                        "from the source, not a target "
                        "entry"
                        if first_unknown in (
                            "hint", "hints",
                            "instructions")
                        else "outlines belong in the "
                        "outline JSON, not a target "
                        "entry"
                        if first_unknown in (
                            "outline", "outlines",
                            "contours", "points", "x",
                            "y", "onCurve", "on_curve")
                        else None)
                    if entry_hint is not None:
                        raise _fail(
                            path,
                            f"unknown key "
                            f"'modify.glyphs[{i}]."
                            f"{first_unknown}'; "
                            f"{entry_hint}; allowed: "
                            "gid, name, unicode")
                    _unknown(path, f"modify.glyphs[{i}].",
                             set(entry), _GLYPH_ENTRY_KEYS,
                             aliases=_GLYPH_ENTRY_ALIASES)
                item = {}
                if "unicode" in entry:
                    v = entry["unicode"]
                    if isinstance(v, bool) or not isinstance(v, int) \
                            or not (0 <= v <= 0x10FFFF) \
                            or 0xD800 <= v <= 0xDFFF:
                        raise _fail(
                            path,
                            f"'modify.glyphs[{i}].unicode' must be "
                            "a valid code point, got "
                            f"{_safe_repr(v)}{_unicode_hint(v)}")
                    item["unicode"] = v
                if "gid" in entry:
                    v = entry["gid"]
                    if isinstance(v, bool) or not isinstance(v, int) \
                            or v < 0:
                        raise _fail(
                            path,
                            f"'modify.glyphs[{i}].gid' must be a "
                            "non-negative integer, got "
                            f"{_safe_repr(v)}"
                            f"{'; glyph ids run from 0' if type(v) is int and v < 0 else _int_hint(v)}")
                    item["gid"] = v
                if "name" in entry:
                    v = entry["name"]
                    if type(v) is str and v.strip():
                        item["name"] = v
                    elif (type(v) is int
                          or (type(v) is float
                              and v.is_integer())) \
                            and 0 <= v <= 0x10FFFF \
                            and not 0xD800 <= v <= 0xDFFF:
                        # A bare number under name is the code
                        # point meant, under the other key
                        # (compiler138; float spelling
                        # compiler140).
                        raise _fail(
                            path,
                            f"'modify.glyphs[{i}].name' must be "
                            "a non-empty string, got "
                            f"{_typename(v)} {_safe_repr(v)}; "
                            f"for code point {int(v)} write "
                            f"unicode = {int(v)} instead")
                    else:
                        item["name"] = _str(
                            path, f"modify.glyphs[{i}].name", v)
                parsed_append(item)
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
                # "none" is the CLI spelling for clearing a
                # config value; in the config itself the way
                # back to the default is removing the key
                # (compiler138).
                hint = ("; 'none' is CLI-only "
                        "(--selector-band none) -- remove this "
                        "key to use the default band"
                        if isinstance(value, str)
                        and value.strip().lower()
                        in ("none", "null", "nil")
                        else "; remove this key to use the "
                             "default band, or use 0 for a "
                             "zero-width band"
                        if isinstance(value, str)
                        and value.strip().lower() == "off"
                        else "; remove this key to use the "
                             "default band (there is no "
                             "'default'/'auto' value)"
                        if isinstance(value, str)
                        and value.strip().lower()
                        in ("default", "auto")
                        else "; use 0 or more, or remove this "
                             "key to use the default band"
                        if type(value) is int and value < 0
                        else _int_hint(value))
                raise _fail(path, "'modify.selector_band' must be a "
                                  "non-negative integer, got "
                                  f"{_typename(value)} "
                                  f"{_safe_repr(value)}{hint}")
            modify["selector_band"] = value
        if "components" in section:
            comps = section["components"]
            if not isinstance(comps, dict):
                hint = ("; write one key per component under "
                        "[modify.components], not an array"
                        if isinstance(comps, list) else
                        "; write one key per component under "
                        "[modify.components], e.g. "
                        'fpgm = "keep-append"')
                raise _fail(path, "'modify.components' must be a table "
                                  "([modify.components]), got "
                                  f"{_typename(comps)} "
                                  f"{_safe_repr(comps)}{hint}")
            for key in sorted(set(comps) - set(_COMPONENT_VALUES)):
                canonical = _normalized_key(key)
                if canonical in _MODIFY_KEYS - {"components",
                                                "glyphs"}:
                    raise _fail(path, "unknown key "
                                      f"'modify.components.{key}'; "
                                      f"'{canonical}' belongs in "
                                      "the [modify] table as "
                                      f"'modify.{canonical}'")
                if canonical == "stab":
                    # compiler148: the stab setting is a
                    # [modify] key, not a component mode;
                    # it drew the bare allowed list.
                    raise _fail(
                        path, "unknown key "
                        f"'modify.components.{key}'; the "
                        "stab setting is "
                        "'modify.stab_host_time', not a "
                        "component mode; allowed: "
                        + ", ".join(
                            sorted(_COMPONENT_VALUES)))
                if canonical in ("glyph", "glyphs"):
                    # Mis-suggested as 'glyph_instr' by
                    # edit distance (compiler148); name
                    # it directly.
                    raise _fail(
                        path, "unknown key "
                        f"'modify.components.{key}'; the "
                        "glyph-instruction component is "
                        "'glyph_instr'; allowed: "
                        + ", ".join(
                            sorted(_COMPONENT_VALUES)))
                if canonical in (
                        "glyf", "head", "hhea", "maxp", "name",
                        "post", "os_2", "os2", "cmap", "loca",
                        "hmtx", "kern", "gpos", "gsub", "hinting",
                        "instructions", "glyph_instructions",
                        # compiler148: further tables/areas
                        # with no component mode drew the
                        # bare allowed list.
                        "storage", "twilight", "cvar", "fvar",
                        "gvar", "avar", "hdmx", "bytecode",
                        # compiler149: further tables with
                        # no component mode drew the bare
                        # allowed list.
                        "cff", "cff2", "colr", "cpal",
                        "sbix", "cbdt", "ebdt", "eblc",
                        "svg", "meta", "stat", "gdef",
                        "base", "jstf", "math", "vhea",
                        "vmtx", "vert", "vrt2", "ltsh",
                        "vdmx",
                        # compiler150: the remaining
                        # layout/variation/signature
                        # tables drew the bare list.
                        "morx", "mort", "feat", "dsig",
                        "hvar", "mvar"):
                    # Another sfnt table (or "hinting" in
                    # general) has no component mode here;
                    # the allowed list alone does not say
                    # so (compiler140).
                    raise _fail(
                        path, "unknown key "
                        f"'modify.components.{key}'; only "
                        "fpgm, prep, cvt, glyph_instr, and gasp "
                        "have component modes -- other tables "
                        "are not configurable here; allowed: "
                        + ", ".join(sorted(_COMPONENT_VALUES)))
            _unknown(path, "modify.components.", set(comps),
                     set(_COMPONENT_VALUES))
            modify["components"] = {
                key: _str(path, f"modify.components.{key}", value,
                          _COMPONENT_VALUES[key])
                for key, value in comps.items()}
    return {"top": top, "modify": modify}


def inert_config_warnings(cfg: dict, profile: str,
                          explicit_standalone: bool) -> list[str]:
    """Warnings for config settings that cannot take effect.

    [modify] settings are inert under an *explicit* standalone
    profile (CLI --profile standalone, or profile =
    "standalone" in the config itself): merge() drops them, so
    a user who expected the [modify] input font to be hinted
    silently got a synthesized font instead (compiler131/132
    handoff).  That combination is contradictory enough to
    warn about.  Under the auto profile the same [modify]
    section without an input is *not* warned about: a shared
    config used for both standalone and modify runs relies on
    it staying silent there (pinned by
    test_compiler125/126 standalone acceptance), and an auto
    run with modify.input becomes Modify anyway.  Warnings
    never change acceptance, exit codes, or generated bytes.
    """
    if profile != "standalone" or not explicit_standalone:
        return []
    modify = cfg.get("modify") or {}
    keys = [key for key in
            ("input", "output", "mode", "stab_host_time",
             "allow_checksum_mismatch", "selector_band",
             "auto_remove_referencing_glyphs", "components",
             "glyphs")
            if modify.get(key) not in (None, {}, [])]
    if not keys:
        return []
    named = ", ".join(f"modify.{key}" for key in keys)
    return [f"config setting(s) {named} have no effect under "
            "the explicit standalone profile; the [modify] "
            "input font (if any) is not read. Remove the "
            "standalone profile selection to run Modify, or "
            "remove the [modify] setting(s) if Standalone is "
            "intended"]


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
