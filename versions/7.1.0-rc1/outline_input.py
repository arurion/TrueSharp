#!/usr/bin/env python3
"""Standalone outline input for the TrueSharp CLI (unfrozen draft).

Spec 1.1.2 makes the outline a compile input beside the profile:
it must not be guessed from the source.  Without outline input the
reference model substitutes its RECT placeholder contour for every
glyph (fullpath contours=None); that placeholder is not a drawn
letterform.  This module connects the two practical outline inputs
to the existing single entry point compile_entry(contours=...),
without adding any language syntax:

  --outline-json FILE   canonical JSON schema of spec 1.1.2
                        {"unitsPerEm":2048,"glyphs":{"A":
                         {"contours":[[{"x":0,"y":0,
                                         "onCurve":true},...]]}}}
  --outline-font FILE   borrow the outlines of the declared glyphs
                        from an existing TrueType font.  Standalone
                        UPEM is fixed at 2048 (spec 1.1.2(1)), so a
                        font with a different unitsPerEm is TH070;
                        coordinates are never silently rescaled.
                        Composite glyphs in the source font are
                        expanded to simple contours; phantom points
                        are not part of the outline (1.1.2(3)).

Only outlines are borrowed: advance/lsb still come from the
metrics completion of spec 5.2.2 (or explicit metrics() in the
source), and kerning/name/OS-2 data are not copied.  The output
glyph set is the declared glyphs plus the auto .notdef; extra
outline items are ignored (1.1.2(4)), a declared simple glyph
without an item is TH071 from the compiler, and a composite
(compose) glyph given a non-empty JSON item is TH072.  For
--outline-font a composite declaration simply does not borrow
(the compose defines it).  Schema violations are TH070 and
coordinates outside int16 are TH063 (1.1.2(1)(3)).

Known ordering limit: outline schema/profile errors (TH070 /
TH063 / TH072) are validated at the CLI input stage, so they are
reported before later source diagnostics of an earlier phase
(e.g. a type error), except that a lexical/syntax error in the
source still wins.  This is a CLI convenience layer, not a
GA/freeze/completion declaration.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PATCHED = ROOT / "kit" / "patched"

_NAMES = {
    "TH063": "BinaryFieldOverflow",
    "TH070": "UnsupportedFontProfile",
    "TH072": "AmbiguousGlyphMapping",
}


class OutlineError(Exception):
    """Outline-input diagnostic carrying a TH code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.name = _NAMES.get(code, "")
        self.message = message


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _check_counts(name: str, contours) -> None:
    if len(contours) > 65535 or \
            sum(len(c) for c in contours) > 65535:
        raise OutlineError(
            "TH063", f"glyph {name!r}: contour/point count exceeds "
                     "uint16 maxp field")
    for c in contours:
        for x, y, _on in c:
            if not (-32768 <= x <= 32767 and -32768 <= y <= 32767):
                raise OutlineError(
                    "TH063", f"glyph {name!r}: coordinate ({x}, {y}) "
                             "outside int16 (spec 1.1.2(1))")


# --- declared glyphs (for composite / borrowing decisions) ----------

def declared_glyphs(src: str):
    """[(name, is_composite), ...] in declaration order, or None
    when the source does not lex/parse (the compiler then owns the
    diagnostic and outline errors are deferred behind it)."""
    if str(PATCHED) not in sys.path:
        sys.path.insert(0, str(PATCHED))
    import fullpath
    comp = fullpath.Compiler(src)
    lexed = fullpath.refparser.lex(
        src.encode("utf-8", "surrogatepass"))
    if lexed.errors:
        return None
    bad, grammar = fullpath.validate_grammar(lexed.tokens)
    if bad is not None:
        return None
    if not comp.parse(grammar.toks):
        return None
    return [(name, any(t.text == "compose" for t in body))
            for name, body, _text, _pos in comp.glyphs]


# --- canonical JSON (spec 1.1.2) -------------------------------------

class _Obj(list):
    """JSON object kept as key/value pairs so duplicate keys are
    visible instead of silently last-wins."""


def _obj_dict(obj, what: str, dup_code: str = "TH070") -> dict:
    if not isinstance(obj, _Obj):
        raise OutlineError("TH070", f"{what} must be a JSON object")
    out = {}
    for k, v in obj:
        if k in out:
            raise OutlineError(dup_code,
                               f"{what}: duplicate key {k!r}")
        out[k] = v
    return out


def load_outline_json(path) -> dict:
    """-> {glyph name: [[(x, y, onCurve), ...], ...]}"""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        raise OutlineError("TH070",
                           f"outline JSON is not valid UTF-8: {e}")
    try:
        raw = json.loads(text, object_pairs_hook=_Obj)
    except json.JSONDecodeError as e:
        raise OutlineError("TH070", f"outline JSON is malformed: {e}")
    except RecursionError:
        raise OutlineError(
            "TH070", "outline JSON is malformed: nesting too deep") \
            from None
    except ValueError as e:
        # e.g. an integer literal past Python's int-string
        # conversion limit; a schema/input error (TH070),
        # not an internal error (compiler125).
        raise OutlineError("TH070", f"outline JSON is malformed: {e}") \
            from e
    top = _obj_dict(raw, "outline JSON")
    if set(top) != {"unitsPerEm", "glyphs"}:
        raise OutlineError(
            "TH070", "outline JSON must have exactly the fields "
                     "unitsPerEm and glyphs (spec 1.1.2); got "
                     f"{sorted(top)}")
    upem = top["unitsPerEm"]
    if not _is_int(upem) or upem != 2048:
        raise OutlineError(
            "TH070", f"unitsPerEm {upem!r} != 2048: Standalone "
                     "Profile fixes UPEM at 2048 and coordinates "
                     "must not be silently rescaled (spec 1.1.2(1))")
    glyphs = _obj_dict(top["glyphs"], "glyphs", dup_code="TH072")
    out = {}
    for name, item in glyphs.items():
        item = _obj_dict(item, f"glyph {name!r} item")
        if set(item) != {"contours"}:
            raise OutlineError(
                "TH070", f"glyph {name!r}: item must have exactly "
                         f"the field contours; got {sorted(item)}")
        raw_contours = item["contours"]
        if not isinstance(raw_contours, list) or \
                isinstance(raw_contours, _Obj):
            raise OutlineError(
                "TH070", f"glyph {name!r}: contours must be a list")
        contours = []
        for contour in raw_contours:
            if not isinstance(contour, list) or \
                    isinstance(contour, _Obj) or not contour:
                raise OutlineError(
                    "TH070", f"glyph {name!r}: empty contour is a "
                             "schema violation; a blank glyph is "
                             '"contours":[] (spec 1.1.2(2))')
            pts = []
            for p in contour:
                p = _obj_dict(p, f"glyph {name!r} vertex")
                if set(p) != {"x", "y", "onCurve"} or \
                        not _is_int(p["x"]) or not _is_int(p["y"]) or \
                        not isinstance(p["onCurve"], bool):
                    raise OutlineError(
                        "TH070", f"glyph {name!r}: vertex must be "
                                 "{x:int, y:int, onCurve:bool} "
                                 "(onCurve must not be omitted)")
                pts.append((p["x"], p["y"], int(p["onCurve"])))
            contours.append(pts)
        _check_counts(name, contours)
        out[name] = contours
    return out


# --- borrowing from an existing TrueType font ------------------------

def _resolve_in_font(name: str, order: set, cmap: dict):
    """Glyph name in the outline font for a declared name, or None
    (compiler then reports TH071).  Exact post name and cmap
    character (single-char name, AGL name, uniXXXX/uXXXXX) must
    agree when both resolve, else TH072."""
    hits = set()
    if name in order:
        hits.add(name)
    cps = []
    if len(name) == 1:
        cps.append(ord(name))
    m = re.fullmatch(r"uni([0-9A-Fa-f]{4})", name) or \
        re.fullmatch(r"u([0-9A-Fa-f]{4,6})", name)
    if m:
        cps.append(int(m.group(1), 16))
    try:
        from fontTools.agl import AGL2UV
        if name in AGL2UV:
            cps.append(AGL2UV[name])
    except Exception:
        pass
    for cp in cps:
        if cp in cmap:
            hits.add(cmap[cp])
    if len(hits) > 1:
        raise OutlineError(
            "TH072", f"glyph {name!r} resolves ambiguously in the "
                     f"outline font: {sorted(hits)}")
    return hits.pop() if hits else None


def load_outline_font(path, declared) -> dict:
    """Borrow outlines of declared simple glyphs from a UPEM-2048
    TrueType font.  declared=None (unparsable source) validates the
    font profile only and borrows nothing."""
    head = Path(path).read_bytes()[:4]
    if head == b"OTTO":
        raise OutlineError("TH070", "outline font is CFF-flavoured "
                                    "(OTTO); TrueType glyf outlines "
                                    "only")
    if head == b"ttcf":
        raise OutlineError("TH070", "outline font is a collection "
                                    "(TTC); a single TrueType font "
                                    "is required")
    if head in (b"wOFF", b"wOF2"):
        raise OutlineError("TH070", "outline font is WOFF/WOFF2; "
                                    "a plain TrueType font is "
                                    "required")
    if head not in (b"\x00\x01\x00\x00", b"true", b"typ1"):
        raise OutlineError("TH070", "outline font is not a TrueType "
                                    f"font (sfnt version {head!r})")
    try:
        from fontTools.ttLib import TTFont
        font = TTFont(str(path))
    except Exception as e:
        raise OutlineError("TH070",
                           f"outline font cannot be read: {e}")
    try:
        if "fvar" in font:
            raise OutlineError("TH070", "outline font is a variable "
                                        "font (fvar); borrowing the "
                                        "default instance silently "
                                        "is not supported")
        if "glyf" not in font or "head" not in font:
            raise OutlineError("TH070", "outline font has no glyf/"
                                        "head table")
        upem = font["head"].unitsPerEm
        if upem != 2048:
            raise OutlineError(
                "TH070", f"outline font unitsPerEm {upem} != 2048: "
                         "Standalone Profile fixes UPEM at 2048 "
                         "and coordinates must not be silently "
                         "rescaled (spec 1.1.2(1)); use Modify "
                         "Profile (--input-font) to hint this font "
                         "in place")
        out = {}
        if declared is None:
            return out
        order = set(font.getGlyphOrder())
        cmap = font.getBestCmap() or {}
        glyf = font["glyf"]
        for name, composite in declared:
            if composite or name in out:
                continue
            gname = _resolve_in_font(name, order, cmap)
            if gname is None:
                continue  # missing item: compiler reports TH071
            g = glyf[gname]
            if g.numberOfContours == 0:
                out[name] = []
                continue
            # getCoordinates expands composites and excludes the
            # 4 phantom points (spec 1.1.2(3)).
            coords, end_pts, flags = g.getCoordinates(glyf)
            contours, start = [], 0
            for end in end_pts:
                contours.append(
                    [(int(coords[i][0]), int(coords[i][1]),
                      int(flags[i]) & 1)
                     for i in range(start, end + 1)])
                start = end + 1
            _check_counts(name, contours)
            out[name] = contours
        return out
    finally:
        font.close()


# --- entry used by the CLI -------------------------------------------

def prepare_outline(src: str, json_path=None, font_path=None):
    """-> (contours dict for compile_entry, summary info dict).

    Raises OutlineError for schema/profile violations, unless the
    source itself does not parse, in which case an empty outline
    is returned so the compiler's lexical/syntax diagnostic wins.
    """
    declared = declared_glyphs(src)
    kind = "json" if json_path else "font"
    path = json_path or font_path
    try:
        if json_path:
            contours = load_outline_json(json_path)
            if declared is not None:
                declared_names = {n for n, _c in declared}
                for name, composite in declared:
                    if composite and contours.get(name):
                        raise OutlineError(
                            "TH072", f"composite glyph {name!r} "
                                     "given a non-empty outline "
                                     "item (spec 1.1.2(4))")
                # Extra items are ignored (1.1.2(4)); in
                # particular an undeclared .notdef item must not
                # perturb the auto-synthesized .notdef metrics.
                contours = {n: c for n, c in contours.items()
                            if n in declared_names}
        else:
            contours = load_outline_font(font_path, declared)
    except OutlineError:
        if declared is None:
            return {}, {"kind": kind, "path": str(path),
                        "glyphs": 0, "deferred": True}
        raise
    return contours, {"kind": kind, "path": str(path),
                      "glyphs": len(contours)}
