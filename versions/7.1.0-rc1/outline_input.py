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

Diagnostics name the exact field/contour/point at fault and the
likely intended spelling or value where one is recognizable
(float coordinates from an exporter, onCurve as 1, a font passed
to --outline-json or JSON passed to --outline-font, ...); the
summary info additionally lists ignored extra JSON items and
declared glyphs with no outline item, when either is non-empty.
A single leading UTF-8 BOM in the JSON is tolerated, as in
TrueSharp sources.
"""
from __future__ import annotations

import difflib
import functools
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


def _typename(value) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, _Obj):
        return "object"
    if isinstance(value, list):
        return "list"
    return type(value).__name__


# Exporter field names for the same thing (compiler141):
# upem for unitsPerEm, points/paths for contours.  The
# table is module-level (compiler168) instead of rebuilt
# for every unexpected key; the mapping is unchanged.
_FIELD_ALIASES = {"upem": "unitsPerEm", "points": "contours",
                  "outline": "contours", "outlines": "contours",
                  "paths": "contours", "on": "onCurve"}


def _field_detail_uncached(got: set, required: set) -> str:
    """'; missing: X; unexpected: Y (did you mean Z?)' suffix.

    "Must have exactly the fields ...; got [...]" alone makes
    the user diff two lists by eye; naming the missing and the
    unexpected side (with a spelling suggestion for the usual
    units_per_em / on_curve / contour near misses) is the fix.
    """
    parts = []
    missing = sorted(required - got)
    if missing:
        parts.append(f"missing: {', '.join(missing)}")
    unexpected = sorted(got - required)
    if unexpected:
        # Required names' normalized forms are loop-invariant
        # (compiler150); they were recomputed for every
        # unexpected key.  The exact list, order included, is
        # unchanged.  compiler168 also hoists the sorted
        # required list (re-sorted for every key's edit-
        # distance call), the alias table, and the two
        # required-set identities the suppression rules test
        # per key, and skips all of it when nothing is
        # unexpected; every suggestion and suppression below
        # is the same comparison as before.
        required_norms = [(name, name.lower().replace("_", "")
                           .replace("-", ""))
                          for name in required]
        sorted_required = sorted(required)
        vertex = required == {"x", "y", "onCurve"}
        top = required == {"unitsPerEm", "glyphs"}
        for key in unexpected:
            # A case/separator-only variant (X for x, ONCURVE or
            # on_curve for onCurve) is a sure suggestion that edit
            # distance misses for the one-letter field (compiler135).
            low = key.lower()
            norm = low.replace("_", "").replace("-", "")
            exact = [name for name, name_norm in required_norms
                     if name_norm == norm]
            alias = _FIELD_ALIASES.get(low.replace("_", ""))
            if alias in required:
                exact = [alias]
            close = exact[:1] if len(exact) == 1 else \
                difflib.get_close_matches(key, sorted_required, n=1)
            if norm == "offcurve" and "onCurve" in required:
                # offCurve is the boolean opposite, not a
                # spelling of onCurve: suggesting the rename
                # would flip every point (compiler143).  The
                # vertex detail names the flipped conversion.
                close = []
            if vertex and key in ("dx", "dy", "cx", "cy",
                                  "px", "py", "x1", "y1",
                                  "x2", "y2", "curve"):
                # dx/dy are deltas, cx/cy a control point,
                # px/py pixel or point coordinates, and the
                # numbered x1/y1/x2/y2 of a cubic segment are
                # not spellings of the absolute x/y, and a
                # boolean 'curve' field does not say whether
                # the point is on the curve: suggesting the
                # rename would silently move or flip every
                # point (compiler146/147/148).  The vertex
                # detail names it.
                close = []
            if top and key in ("glyphOrder", "glyphNames"):
                # glyphOrder/glyphNames are exporter
                # metadata, not spellings of glyphs:
                # renaming either would replace the glyph
                # items (compiler148/149).
                close = []
            # Renaming to a field that is already present
            # only duplicates it (compiler149): 'units'
            # beside unitsPerEm, a second outline field
            # beside contours, 'color' (edit distance:
            # contours) beside contours, X beside x.  The
            # suggestion is kept exactly where the target
            # field is missing, which is where a rename
            # is the fix.
            close = [name for name in close if name not in got]
            hint = f" (did you mean {close[0]!r}?)" if close else ""
            parts.append(f"unexpected: {key!r}{hint}")
    return "; " + "; ".join(parts) if parts else ""


@functools.lru_cache(maxsize=512)
def _field_detail_cached(got: frozenset,
                         required: frozenset) -> str:
    return _field_detail_uncached(set(got), set(required))


def _field_detail(got: set, required: set) -> str:
    """_field_detail_uncached, memoized for string sets.

    Memoized (compiler174) through a bounded cache:
    the computation is pure, the same field sets
    repeat across vertices, glyph items, and loads,
    and the edit-distance fallback is the expensive
    part.  A set holding a non-string keeps the
    plain computation without touching the cache,
    and the cache is bounded so arbitrary user
    fields cannot grow it without limit; every
    returned spelling is the same computation as
    before.
    """
    if all(isinstance(k, str) for k in got) and \
            all(isinstance(k, str) for k in required):
        return _field_detail_cached(frozenset(got),
                                    frozenset(required))
    return _field_detail_uncached(got, required)


def _check_counts(name: str, contours) -> None:
    points = sum(len(c) for c in contours)
    if len(contours) > 65535 or points > 65535:
        raise OutlineError(
            "TH063", f"glyph {name!r}: contour/point count exceeds "
                     f"uint16 maxp field (got {len(contours)} "
                     f"contours, {points} points; max 65535 each)")
    for ci, c in enumerate(contours):
        for pi, (x, y, _on) in enumerate(c):
            if not (-32768 <= x <= 32767 and -32768 <= y <= 32767):
                raise OutlineError(
                    "TH063", f"glyph {name!r}: coordinate ({x}, {y}) "
                             "outside int16 (spec 1.1.2(1)) "
                             f"at contour {ci} point {pi}")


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


def _obj_dict(obj, what: str, dup_code: str = "TH070",
              hint: str = "") -> dict:
    if not isinstance(obj, _Obj):
        raise OutlineError(
            "TH070", f"{what} must be a JSON object, got "
                     f"{_typename(obj)}{hint}")
    # dict(pairs) in C, with the length check standing in
    # for the per-pair duplicate scan (compiler140): a
    # many-glyph file's glyphs object is the large case.
    # A length mismatch re-walks the pairs to name the
    # first duplicate exactly as before.
    out = dict(obj)
    if len(out) != len(obj):
        seen = set()
        for k, _v in obj:
            if k in seen:
                raise OutlineError(
                    dup_code,
                    f"{what}: duplicate key {k!r}; keep one "
                    "definition and remove or merge the other "
                    "(JSON objects here do not merge silently)")
            seen.add(k)
    return out


def _vertex_detail_uncached(p: dict) -> str | None:
    """Why vertex dict p violates {x:int, y:int, onCurve:bool}.

    Exporters commonly emit float coordinates, 1/0 or "true"
    for onCurve, and extra per-point fields; each gets its own
    named fix instead of one generic schema sentence that does
    not say which field, in a file that may hold thousands of
    vertices.  None means the vertex is well-formed.
    """
    if set(p) != {"x", "y", "onCurve"}:
        # An exporter per-point field (type/smooth/name)
        # beside the three canonical ones is removed, not
        # renamed; the item/top levels already say so, the
        # vertex did not (compiler142).  A missing field
        # keeps the plain field diff.
        extra = set(p) - {"x", "y", "onCurve"}
        missing = {"x", "y", "onCurve"} - set(p)
        hint = ("; a vertex holds only x, y, and onCurve -- "
                "remove the extra field(s)"
                if extra and not missing else "")
        if any(isinstance(p.get(field), list)
                 and not isinstance(p.get(field), _Obj)
                 and len(p[field]) == 2
                 and _is_int(p[field][0])
                 and _is_int(p[field][1])
                 for field in ("pos", "point", "coords",
                               "position")) \
                and {"x", "y"} <= missing:
            # A [x, y] pair under pos/point/coords
            # instead of x/y fields (compiler145);
            # name the object form with its values.
            field = next(
                f for f in ("pos", "point", "coords",
                            "position")
                if isinstance(p.get(f), list)
                and not isinstance(p.get(f), _Obj)
                and len(p[f]) == 2
                and _is_int(p[f][0])
                and _is_int(p[f][1]))
            on = p.get("onCurve")
            hint = ('; write {"x": %d, "y": %d, '
                    '"onCurve": %s} instead of %r'
                    % (p[field][0], p[field][1],
                       str(on).lower()
                       if isinstance(on, bool)
                       else "true/false", field))
        elif extra & {"px", "py"} and missing & {"x", "y"}:
            hint = ("; coordinates are x/y in funits, not "
                    "px/py -- convert to the point's x/y "
                    "in funits (pixel coordinates are not "
                    "funits)")
        elif extra & {"x1", "y1", "x2", "y2"}:
            # Numbered cubic-segment coordinates beside (or
            # instead of) x/y: each point is its own
            # vertex, and TrueType contours are quadratic.
            hint = ("; a vertex holds only its own x/y -- "
                    "x1/y1/x2/y2 are not fields; each "
                    "point is its own vertex (a control "
                    "point with \"onCurve\": false), and "
                    "cubic segments must be converted to "
                    "quadratic in the exporter")
        elif extra & {"dx", "dy"} and missing & {"x", "y"}:
            # dx/dy deltas in place of the absolute
            # coordinates (compiler146): renaming them
            # to x/y, as edit distance suggested, would
            # silently move the point.
            hint = ("; x/y are absolute coordinates, not "
                    "dx/dy deltas -- convert each delta "
                    "to the point's absolute x/y")
        elif extra & {"cx", "cy"} and missing & {"x", "y"}:
            hint = ("; cx/cy name a control point, not "
                    "this vertex's x/y -- give the "
                    "vertex's own absolute x/y (a "
                    "control point is its own vertex "
                    "with \"onCurve\": false)")
        elif extra & {"left", "top"} and missing & {"x", "y"}:
            hint = ("; coordinates are x/y from the "
                    "glyph origin, not left/top box "
                    "edges -- give the point's x/y")
        elif extra & {"z", "w", "depth"}:
            # A z coordinate beside (or instead of) the
            # canonical fields drew only the generic
            # remove-the-extra text (compiler148);
            # outlines are 2D, as the four-element array
            # vertex already names.  w/depth are the
            # same third dimension (compiler149).
            field = next(f for f in ("z", "w", "depth")
                         if f in extra)
            hint = ("; outlines are 2D -- a vertex holds "
                    "only x, y, and onCurve, so "
                    f"{field} has no field; remove it")
        elif extra & {"color", "opacity", "fill",
                      "stroke", "visible", "locked",
                      "selected", "name", "id", "index",
                      "order", "weight", "group", "tag",
                      "category", "script", "language",
                      "note", "comment", "fontFamily",
                      "styleName", "underline", "embed",
                      "transform", "matrix", "grid",
                      "snap", "rounding", "tolerance",
                      "level", "hintingEngine",
                      "interpreter", "antialias",
                      "rasterize", "proof", "preset",
                      "template", "layers", "masters",
                      # compiler152: rendering/subset/
                      # metadata/feature fields.
                      "gamma", "contrast", "lcd",
                      "subpixelRendering",
                      "grayscaleRendering",
                      "cleartypeRendering",
                      "fontSmoothing", "textRendering",
                      "stemDarkening", "embolden",
                      "hintingLevel", "desubroutinize",
                      "retainGids", "legacyCmap",
                      "symbolCmap", "unicodeCmap",
                      "cmapFormat", "postFormat",
                      "nameIds", "layoutScripts",
                      "notdefGlyph", "dropTables",
                      "passthroughTables",
                      "recalcBounds", "italicAngle",
                      "underlinePosition",
                      "underlineThickness",
                      "strikeoutPosition",
                      "typoMetrics", "winMetrics",
                      "averageWidth", "kerningPairs",
                      "kerningTable", "gposKerning",
                      "kernFeature", "featureFile",
                      "fea", "glyphClasses",
                      "lookups", "markClasses",
                      "frac",
                      # compiler153: feature-tag/CSS/
                      # axis/script fields.
                      "liga", "dlig", "clig", "hlig", "smcp", "c2sc",
                      "onum", "lnum", "tnum", "pnum", "salt", "ss01",
                      "cv01", "zero", "ordn", "sups", "subs", "sinf",
                      "numr", "dnom", "calt", "locl", "ccmp", "mark",
                      "mkmk", "vert", "vrt2", "fwid", "hwid", "palt",
                      "fontFeatureSettings", "fontVariationSettings",
                      "fontOpticalSizing", "fontKerning",
                      "fontVariant", "fontVariantLigatures",
                      "fontVariantNumeric", "fontVariantCaps",
                      "fontVariantPosition", "fontVariantEastAsian",
                      "fontStretch", "fontWeight", "fontStyle",
                      "fontDisplay", "fontSynthesis",
                      "fontLanguageOverride", "fontPalette",
                      "letterSpacing", "wordSpacing", "textTransform",
                      "wght", "wdth", "opsz", "slnt", "ital", "GRAD",
                      "grad", "greek", "cyrillic", "arabic", "hebrew",
                      "devanagari", "thai", "hangul", "kana", "han",
                      "latin", "armenian", "georgian", "ethiopic",
                      "cherokee", "bengali", "tamil", "telugu",
                      "kannada", "malayalam", "gujarati", "gurmukhi",
                      # compiler154.
                      "aalt", "abvf", "abvs", "afrc", "akhn", "blwf",
                      "blws", "case", "chws", "cjct", "cpct", "cpsp",
                      "dist", "drcs", "expt", "haln", "halt", "hist",
                      "hojo", "jalt", "jp04", "jp78", "jp83", "jp90",
                      "ljmo", "nalt", "nlck", "nukt", "pref", "pres",
                      "pstf", "pwid", "qwid", "rand", "rphf", "tjmo",
                      "twid", "unic", "valt", "vatu", "vchw", "vhal",
                      "vjmo", "vkrn", "vpal", "XTRA", "XOPQ", "YOPQ",
                      "YTLC", "YTUC", "YTAS", "YTDE", "YTFI", "xtra",
                      "xopq", "yopq", "ytlc", "ytuc", "ytas", "ytde",
                      "ytfi", "en", "ja", "zh", "ko", "de", "fr", "es",
                      "it", "pt", "ru", "hiragana", "katakana",
                      "kanji", "cjk", "digits", "letters",
                      "punctuation", "direction", "writingMode",
                      "hyphens", "tabSize", "textAlign",
                      "verticalAlign", "overflowWrap", "wordBreak",
                      "lineBreak", "rubyPosition",
                      # compiler155.
                      "latn", "cyrl", "grek", "arab", "hebr", "hani",
                      "hira", "hang", "deva", "beng", "taml", "telu",
                      "knda", "mlym", "gujr", "guru", "armn", "geor",
                      "cher", "ethi", "laoo", "khmr", "mymr", "sinh",
                      "orya", "mong", "tibt", "yiii", "bopo", "zyyy",
                      "zinh", "abvm", "blwm", "cswh", "curs", "dtls",
                      "flac", "half", "isol", "medi", "fina", "med2",
                      "fin2", "fin3", "rclt", "rlig", "rtla", "rtlm",
                      "ssty", "stch", "titl", "trad", "rvrn",
                      "textIndent", "textOverflow", "whiteSpace",
                      "textDecoration", "textShadow", "textJustify",
                      "textOrientation", "unicodeBidi",
                      "initialLetter", "hangingPunctuation",
                      "textSpacingTrim", "overflow", "basicLatin",
                      "latin1", "latinExtended",
                      "generalPunctuation", "currencySymbols",
                      "mathematicalOperators", "arrows", "dingbats",
                      "emoticons", "pictographs", "SOFT", "WONK",
                      "CASL", "CRSV", "MONO", "soft", "wonk", "casl",
                      "crsv", "mono",
                      # compiler156.
                      "adlm", "aghb", "ahom", "armi", "avst", "bali",
                      "bamu", "bass", "batk", "bhks", "brah", "brai",
                      "bugi", "buhd", "cakm", "cans", "cari", "cham",
                      "chrs", "copt", "cpmn", "cprt", "diak", "dogr",
                      "dsrt", "dupl", "egyp", "elba", "elym", "glag",
                      "gong", "gonm", "goth", "gran", "hano", "hatr",
                      "c2pc", "falt", "hkna", "lfbd", "ltra", "ltrm",
                      "mset", "opbd", "ornm", "pcap", "rkrf", "rtbd",
                      "ruby", "swsh", "tnam", "vkna", "lineClamp",
                      "textWrap", "textWrapMode", "textWrapStyle",
                      "textSizeAdjust", "textAutospace", "textBox",
                      "textBoxTrim", "textBoxEdge", "textEmphasis",
                      "rubyAlign", "textSpacing", "textUnderlineOffset",
                      "letterlikeSymbols", "numberForms",
                      "miscellaneousSymbols", "miscellaneousTechnical",
                      "controlPictures", "enclosedAlphanumerics",
                      "boxDrawing", "blockElements", "geometricShapes",
                      "braillePatterns", "FILL", "ROND", "BNCE", "INFM",
                      "SPAC", "rond", "bnce", "infm", "spac",
                      # compiler157.
                      "hluw", "hmng", "hmnp", "hrkt", "hung", "java",
                      "kali", "khar", "khoj", "kits", "kthi", "lana",
                      "lepc", "limb", "lina", "linb", "lisu", "lyci",
                      "lydi", "mahj", "maka", "mand", "mani", "marc",
                      "mend", "merc", "mero", "modi", "mroo", "mtei",
                      "mult", "narb", "nbat", "nkoo", "nshu", "ogam",
                      "mgrk", "ss02", "ss03", "ss04", "ss05", "ss06",
                      "ss07", "ss08", "ss09", "ss10", "cv02", "cv03",
                      "cv04", "cv05", "cv06", "cv07",
                      "textDecorationLine", "textDecorationColor",
                      "textDecorationStyle", "textDecorationThickness",
                      "textUnderlinePosition", "textEmphasisPosition",
                      "textEmphasisColor", "textEmphasisStyle",
                      "rubyOverhang", "overflowX", "overflowY",
                      "wordWrap", "textAlignLast", "lao", "tibetan",
                      "myanmar", "bopomofo", "kanbun", "enclosedCjk",
                      "cjkSymbols", "halfwidthForms", "fullwidthForms",
                      "verticalForms", "HEXP", "SERE", "SERF", "SRIF",
                      "VROT", "hexp", "sere", "serf", "srif", "vrot",
                      # compiler158.
                      "geok", "newa", "olch", "orkh", "osge", "osma",
                      "palm", "pauc", "perm", "phag", "phlp", "phnx",
                      "plrd", "prti", "rjng", "runr", "samr", "sarb",
                      "saur", "sgnw", "shaw", "sind", "sora", "sund",
                      "sylo", "syrc", "tagb", "tale", "talu", "tang",
                      "tavt", "tfng", "thaa", "tirh", "tnsa", "ugaa",
                      "ss11", "ss12", "ss13", "ss14", "ss15", "ss16",
                      "ss17", "ss18", "cv08", "cv09", "cv10", "cv11",
                      "cv12", "cv13", "cv14", "cv15", "textUnderline", "textEmphasisSkip",
                      "textEmphasisSkipInk", "overflowAnchor", "overflowBlock", "overflowInline", "hyphenateCharacter", "whiteSpaceCollapse",
                      "textCombineUpright", "rubyMerge", "fontVariantAlternates", "mongolian", "sinhala", "oriya",
                      "cjkUnified", "combiningDiacritical", "superscripts", "subscripts", "smallFormVariants", "arabicPresentation",
                      "runic", "EDPT", "EHLT", "XROT", "YROT", "ZROT",
                      "BLED", "SCAN", "edpt", "ehlt", "xrot", "yrot",
                      "zrot", "bled", "scan",
                      # compiler159.
                      "vith", "wara", "wcho", "xpeo", "xsux", "zanb",
                      "zzzz", "olck", "tglg", "vaii", "byzm", "dev2",
                      "mym2", "syre", "syrj", "syrn", "kawi", "nagm",
                      "ss19", "ss20", "cv16", "cv17", "cv18", "cv19",
                      "cv20", "cv21", "cv22", "cv23", "cv24", "cv25",
                      "cv26", "cv27", "cv28", "cv29", "cfar", "psts",
                      "rjmo", "textKashidaSpace", "fontVariantEmoji", "fontWidth", "textDecorationSkip", "textDecorationSkipInk",
                      "textJustifyTrim", "fontSynthesisWeight", "fontSynthesisStyle", "fontSynthesisSmallCaps", "fontSynthesisPosition", "hyphenateLimitChars",
                      "canadianSyllabics", "ogham", "hanunoo", "buhid", "tagbanwa", "khmer",
                      "limbu", "taiLe", "linearB", "ugaritic", "shavian", "osmanya",
                      "cypriot", "braille", "buginese", "coptic", "glagolitic", "tifinagh",
                      "sylotiNagari", "oldPersian", "kharoshthi", "balinese", "cuneiform", "phoenician",
                      "phagsPa", "linearA", "egyptianHieroglyphs", "anatolianHieroglyphs", "imperialAramaic", "palmyrene",
                      "nabataean", "hatran",
                      # compiler160.
                      "aran", "cyrs", "dolo", "mro", "nko", "phlv", "qaac",
                      "qaai", "rohg", "shui", "soyo", "tagl", "takr", "toto",
                      "ugar", "vai", "zmth", "zsym", "hngl", "pkna", "smpl",
                      "vrtr", "cv30", "cv31", "cv32", "cv33", "cv34", "cv35",
                      "cv36", "cv37", "cv38", "cv39", "cv40", "cv41", "cv42",
                      "cv43", "cv44", "cv45", "hyphenateLimitZone",
                      "hyphenateLimitLines", "hyphenateLimitLast",
                      "fontSizeAdjust", "samaritan", "mandaic", "syriac",
                      "thaana", "tagalog", "cypriotSyllabary", "oldItalic",
                      "gothic", "deseret", "avestan", "inscriptionalPahlavi",
                      "inscriptionalParthian", "javanese", "kaithi",
                      "lepcha", "olChiki", "rejang", "saurashtra",
                      "sundanese", "taiTham", "taiViet", "batak", "brahmi",
                      "chakma", "meroiticCursive", "meroiticHieroglyphs",
                      "miao", "sharada", "soraSompeng", "bamum", "bassaVah",
                      "caucasianAlbanian", "duployan", "elbasan", "grantha",
                      "pahawHmong", "pauCinHau", "psalterPahlavi",
                      # compiler161.
                      "bng2", "diac", "gujr2", "han2", "lao2", "mcre",
                      "mly2", "mro2", "nko2", "shrd", "vai2", "cv46",
                      "cv47", "cv48", "cv49", "cv50", "cv51", "cv52",
                      "cv53", "cv54", "cv55", "cv56", "cv57", "cv58",
                      "cv59", "cv60", "cv61", "fontVariantMath",
                      "textAnchor", "dominantBaseline",
                      "alignmentBaseline", "baselineShift",
                      "glyphOrientationHorizontal",
                      "glyphOrientationVertical", "linearBSyllabary",
                      "linearBIdeograms", "aegeanNumbers",
                      "ancientGreekNumbers", "ancientSymbols",
                      "phaistosDisc", "lycian", "lydian", "carian",
                      "oldSouthArabian", "oldNorthArabian",
                      "manichaean", "oldTurkic", "oldHungarian",
                      "hanifiRohingya", "rumiNumeralSymbols", "yezidi",
                      "arabicExtendedB", "devanagariExtendedA",
                      "znamennyMusicalNotation", "cyproMinoan",
                      "oldUyghur", "tangut", "tangutComponents",
                      "khitanSmallScript", "nushu",
                      "shorthandFormatControls", "znamenny",
                      "musicalSymbols", "ancientGreekMusicalNotation",
                      "byzantineMusicalSymbols", "countingRodNumerals",
                      "mathematicalAlphanumericSymbols",
                      "mahjongTiles", "dominoTiles", "playingCards",
                      "enclosedAlphanumericSupplement",
                      "enclosedIdeographicSupplement",
                      "miscellaneousSymbolsAndPictographs",
                      "transportAndMapSymbols", "alchemicalSymbols",
                      "geometricShapesExtended", "supplementalArrowsC",
                      "supplementalSymbolsAndPictographs",
                      "chessSymbols", "symbolsAndPictographsExtendedA",
                      # compiler162.
                      "latf", "latg", "cv62", "cv63", "cv64", "cv65",
                      "cv66", "cv67", "cv68", "cv69", "cv70", "cv71",
                      "cv72", "cv73", "cv74", "cv75", "cv76", "cv77",
                      "latin1Supplement", "latinExtendedA",
                      "latinExtendedB", "ipaExtensions",
                      "spacingModifierLetters",
                      "combiningDiacriticalMarks", "greekAndCoptic",
                      "cyrillicSupplement", "arabicSupplement",
                      "syriacSupplement", "arabicExtendedA",
                      "hangulJamo", "ethiopicSupplement",
                      "canadianAboriginalSyllabics", "newTaiLue",
                      "combiningDiacriticalMarksExtended",
                      "cyrillicExtendedB", "georgianExtended",
                      "sundaneseSupplement", "vedicExtensions",
                      "phoneticExtensions",
                      "phoneticExtensionsSupplement",
                      "combiningDiacriticalMarksSupplement",
                      "latinExtendedAdditional", "greekExtended",
                      "superscriptsAndSubscripts",
                      "combiningDiacriticalMarksForSymbols",
                      "opticalCharacterRecognition",
                      "miscellaneousMathematicalSymbolsA",
                      "supplementalArrowsA", "supplementalArrowsB",
                      "miscellaneousMathematicalSymbolsB",
                      "supplementalMathematicalOperators",
                      "miscellaneousSymbolsAndArrows",
                      "latinExtendedC", "georgianSupplement",
                      "ethiopicExtended", "cyrillicExtendedA",
                      "supplementalPunctuation",
                      "cjkRadicalsSupplement", "kangxiRadicals",
                      "ideographicDescriptionCharacters",
                      "cjkSymbolsAndPunctuation",
                      "hangulCompatibilityJamo", "bopomofoExtended",
                      "cjkStrokes", "katakanaPhoneticExtensions",
                      "enclosedCjkLettersAndMonths",
                      "cjkCompatibility",
                      "cjkUnifiedIdeographsExtensionA",
                      "yijingHexagramSymbols", "cjkUnifiedIdeographs",
                      "yiSyllables", "yiRadicals",
                      "modifierToneLetters", "latinExtendedD",
                      "commonIndicNumberForms", "devanagariExtended",
                      "kayahLi", "hangulJamoExtendedA",
                      "myanmarExtendedB", "myanmarExtendedA",
                      # compiler163.
                      "cv78", "cv79", "cv80", "cv81", "cv82", "cv83",
                      "cv84", "cv85", "cv86", "cv87", "cv88", "cv89",
                      "cv90", "cv91", "cv92", "cv93", "cv94", "cv95",
                      "cv96", "cv97", "cv98", "cv99", "latinExtendedE",
                      "cherokeeSupplement", "meeteiMayek",
                      "hangulSyllables", "hangulJamoExtendedB",
                      "highSurrogates", "highPrivateUseSurrogates",
                      "lowSurrogates", "privateUseArea",
                      "cjkCompatibilityIdeographs",
                      "alphabeticPresentationForms",
                      "arabicPresentationFormsA", "variationSelectors",
                      "combiningHalfMarks", "cjkCompatibilityForms",
                      "arabicPresentationFormsB",
                      "halfwidthAndFullwidthForms", "specials",
                      "copticEpactNumbers", "oldPermic", "osage",
                      "vithkuqi", "latinExtendedF", "latinExtendedG",
                      "sidetic", "arabicExtendedC", "oldSogdian",
                      "sogdian", "elymaic", "mahajani",
                      "sinhalaArchaicNumbers", "khojki", "multani",
                      "khudawadi", "tirhuta", "siddham",
                      "mongolianSupplement", "takri", "myanmarExtendedC",
                      "dogra", "warangCiti", "divesAkuru", "nandinagari",
                      "zanabazarSquare", "soyombo",
                      "canadianAboriginalSyllabicsExtendedA",
                      "masaramGondi", "gunjalaGondi", "makasar",
                      "kaktovikNumerals", "lisuSupplement",
                      "tamilSupplement", "cuneiformNumbersAndPunctuation",
                      "earlyDynasticCuneiform", "bamumSupplement",
                      "tangsa", "medefaidrin",
                      "ideographicSymbolsAndPunctuation",
                      # compiler164.
                      "gara", "gukh", "krai", "onao", "sunw", "todr",
                      "tutg", "sidt", "bhaiksuki", "marchen",
                      "khmerSymbols", "ethiopicExtendedA",
                      "meeteiMayekExtensions",
                      "cjkUnifiedIdeographsExtensionB",
                      "cjkUnifiedIdeographsExtensionC",
                      "cjkUnifiedIdeographsExtensionD",
                      "cjkUnifiedIdeographsExtensionE",
                      "cjkUnifiedIdeographsExtensionF",
                      "cjkUnifiedIdeographsExtensionG",
                      "cjkUnifiedIdeographsExtensionH",
                      "cjkUnifiedIdeographsExtensionI",
                      "cjkCompatibilityIdeographsSupplement", "tags",
                      "variationSelectorsSupplement",
                      "supplementaryPrivateUseAreaA",
                      "supplementaryPrivateUseAreaB",
                      "symbolsForLegacyComputing",
                      "symbolsForLegacyComputingSupplement",
                      "ornamentalDingbats", "nagMundari", "kiratRai",
                      "gurungKhema", "olOnal", "sunuwar", "todhri",
                      "garay", "tuluTigalari",
                      "egyptianHieroglyphsFormatControls",
                      "kanaSupplement", "kanaExtendedA", "kanaExtendedB",
                      "smallKanaExtension", "cyrillicExtendedC",
                      "arabicMathematicalAlphabeticSymbols", "wancho",
                      "mendeKikakui", "adlam", "chorasmian", "signwriting",
                      "latinExtendedH", "cyrillicExtendedD",
                      "arabicExtendedD", "devanagariExtendedB",
                      "myanmarExtendedD", "cjkUnifiedIdeographsExtensionJ",
                      "tangutSupplement", "nushuSupplement",
                      "miscellaneousSymbolsSupplement",
                      "geometricShapesSupplement", "supplementalArrowsD",
                      "miscellaneousMathematicalSymbolsC",
                      "combiningDiacriticalMarksExtendedB",
                      "canadianAboriginalSyllabicsExtendedB",
                      "runicSupplement", "oghamSupplement",
                      "tifinaghSupplement", "copticSupplement",
                      "glagoliticSupplement", "cuneiformSupplement",
                      "egyptianHieroglyphsSupplement", "linearASupplement",
                      "braillePatternsSupplement",
                      "musicalSymbolsSupplement", "chessSupplement",
                      "hiraganaExtended", "katakanaExtended",
                      "bopomofoExtendedB", "yiSyllablesSupplement",
                      "vaiExtended", "chamExtended",
                      # compiler165.
                      "jpn", "kor", "zho", "ara", "urd", "fas",
                      "hin", "ben", "tam", "kan", "mal", "guj",
                      "pan", "ori", "asm", "mar", "mya", "khm",
                      "tha", "vie", "ind", "msa", "spa", "ita",
                      "por", "nld", "rus", "ukr", "bul", "srp",
                      "hrv", "slv", "ces", "slk", "hun", "tur",
                      "yid", "amh", "tir", "som", "hau", "yor",
                      "ibo", "swa", "zul", "xho", "afr", "eus",
                      "cat", "glg", "cym", "gle", "isl", "est",
                      "lav", "lit", "fin", "swe", "dan", "nor",
                      "fao", "mlt", "sqi", "kaz", "kir", "tgk",
                      "uzb", "tuk", "aze", "tat", "bak", "ava",
                      "lez", "dar", "inh", "kbd", "ady", "abk",
                      "oss", "tgl",
                      # compiler166.
                      "en-us", "en-gb", "ja-jp", "ko-kr", "zh-cn", "zh-tw",
                      "ar-eg", "ar-sa", "ur-pk", "fa-ir", "hi-in", "bn-in",
                      "ta-in", "te-in", "kn-in", "ml-in", "gu-in", "pa-in",
                      "mr-in", "my-mm", "km-kh", "th-th", "vi-vn", "id-id",
                      "ms-my", "es-es", "es-mx", "it-it", "pt-pt", "pt-br",
                      "nl-nl", "ru-ru", "uk-ua", "bg-bg", "sr-rs", "hr-hr",
                      "sl-si", "cs-cz", "sk-sk", "hu-hu", "tr-tr", "am-et",
                      "so-so", "ha-ng", "yo-ng", "ig-ng", "sw-ke", "zu-za",
                      "xh-za", "af-za", "eu-es", "ca-es", "gl-es", "cy-gb",
                      "ga-ie", "is-is", "et-ee", "lv-lv", "lt-lt", "fi-fi",
                      "sv-se", "da-dk", "nb-no", "nn-no", "fo-fo", "mt-mt",
                      "sq-al", "kk-kz", "ky-kg", "tg-tj", "uz-uz", "tk-tm",
                      "az-az", "tt-ru", "fil-ph", "el-gr", "pl-pl", "ro-ro",
                      "de-de", "fr-fr",
                      # compiler167.
                      "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua", "th",
                      "vn", "ph", "mm", "kh", "la", "mn", "np", "bt", "bd",
                      "pk", "lk", "af", "ir", "iq", "tr", "eg", "ng", "ke",
                      "et", "gh", "ma", "dz", "tn", "sd", "ao", "zm", "zw",
                      "mz", "cm", "ug", "tz", "sn", "ml", "bf", "ne", "td",
                      "so", "er", "dj", "mr", "ga", "cg", "bw", "na", "ls",
                      "sz", "il", "sa", "ae", "qa", "kw", "om", "bh", "jo",
                      "lb", "sy", "ye", "ps", "uz", "kz", "kg", "tj", "tm",
                      "az", "ge", "am", "by", "md", "rs", "hr", "ba",
                      # compiler168.
                      "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe",
                      "bo", "py", "uy", "gt", "cu", "do", "pa", "cr", "sv",
                      "ni", "hn", "jm", "ht", "tt", "bs", "bz", "gy", "sr",
                      "at", "be", "bg", "cy", "cz", "dk", "ee", "fi", "gr",
                      "hu", "lv", "lt", "lu", "mt", "nl", "pl", "ro", "sk",
                      "si", "ag", "dm", "gd", "is", "kn", "mk", "ad", "mc",
                      "lc", "sm", "va", "vc", "gi", "je", "gg", "im", "ax",
                      "sj", "gl", "bb", "vi", "gu", "mp", "as", "um", "fk",
                      "vg", "ky", "tc", "bm", "ai", "aw", "cw", "sx",

                      # compiler169.
                      "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                      "ci", "cv", "cx", "eh", "fj", "fm", "gf", "gm", "gn",
                      "gp", "gq", "gs", "gw", "hm", "id", "io", "ki", "km",
                      "kp", "lr", "ly", "mf", "mg", "mh", "mq", "ms", "mu",
                      "mv", "mw", "nc", "nf", "nr", "nu", "pf", "pg", "pm",
                      "pn", "pw", "re", "rw", "sb", "sc", "sh", "sl", "ss",
                      "tf", "tg", "tk", "tl", "to", "tv", "vu", "wf", "ws",
                      "yt", "za", "uk", "eu", "su", "tp", "yu", "cs", "dd",
                      "fx", "an", "zr", "bu", "hv", "rh", "nt", "pc",
                      # compiler170.
                      "aa", "ab", "ak", "av", "ay", "da", "dv", "eo", "fa", 
                      "ff", "fy", "gv", "ha", "hi", "ho", "hy", "hz", "ia", 
                      "ig", "ii", "ik", "iu", "jv", "ka", "kj", "kk", "kl", 
                      "ks", "ku", "kv", "lg", "ln", "lo", "mi", "nb", "nd", 
                      "nn", "nv", "ny", "oc", "oj", "or", "os", "pi", "rm", 
                      "rn", "sq", "sw", "ta", "te", "ti", "ts", "ty", "ur", 
                      "vo", "wa", "wo", "xh", "yi", "yo", "zu", "usd", "eur", 
                      "jpy", "gbp", "aud", "cad", "chf", "cny", "hkd", "nzd", "sek", 
                      "krw", "sgd", "nok", "mxn", "inr", "rub", "brl", "zar",
                      # compiler171.
                      "aed", "afn", "ang", "aoa", "ars", "awg", "azn", "bam", "bbd",
                      "bdt", "bgn", "bhd", "bif", "bnd", "bob", "bsd", "btn", "bwp",
                      "byn", "bzd", "cdf", "clf", "cop", "crc", "cup", "cve", "czk",
                      "djf", "dkk", "dop", "dzd", "etb", "fjd", "fkp", "ghs", "gip",
                      "gnf", "gtq", "gyd", "htg", "huf", "idr", "ils", "iqd", "irr",
                      "isk", "kes", "kgs", "khr", "kmf", "kpw", "kwd", "kyd", "kzt",
                      "lak", "lkr", "lrd", "lsl", "lyd", "mga", "mmk", "mnt", "mru",
                      "mur", "mvr", "mwk", "myr", "mzn", "nad", "ngn", "nio", "npr",
                      "omr", "pab", "pen", "pgk", "pkr", "pln", "pyg", "qar",
                      # compiler172.
                      "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                      "srd", "ssp", "stn", "syp", "szl", "thb", "tjs", "tmt", "tnd",
                      "top", "try", "ttd", "twd", "tzs", "uah", "ugx", "uyu", "uzs",
                      "vnd", "vuv", "wst", "xaf", "xcd", "xof", "xpf", "yer", "zmw",
                      "zwg", "zwl", "btc", "eth", "xrp", "ada", "doge", "dot", "matic",
                      "ltc", "bch", "xlm", "algo", "vet", "sol", "trx", "etc", "xmr",
                      "comp", "aave", "atom", "neo", "xtz", "cake", "uni", "link", "avax",
                      "near", "ftm", "sand", "mana", "gala", "ape", "shib", "cro", "hbar",
                      "theta", "kcs", "okb", "leo", "qnt", "icp", "grt", "snx",
                      # compiler173.
                      "bnb", "usdt", "usdc", "dai", "busd", "wbtc", "steth", "ton", "sui",
                      "apt", "arb", "op", "inj", "sei", "tia", "jup", "pyth", "wld",
                      "pepe", "floki", "bonk", "wif", "rndr", "fet", "agix", "ocean", "gmx",
                      "dydx", "ldo", "rpl", "crv", "cvx", "bal", "sushi", "yfi", "zrx",
                      "bat", "enj", "chz", "hot", "zil", "icx", "ont", "qtum", "waves",
                      "dash", "zec", "dcr", "ksm", "mina", "flow", "egld", "klay", "kaia",
                      "hnt", "stx", "imx", "axs", "gmt", "blur", "lrc", "omg", "knc",
                      "ren", "uma", "storj", "audio", "tfuel", "iota", "miota", "nano", "xno",
                      "ban", "iost", "harmony", "celo", "kava", "scrt", "secret", "osmo",
                      # compiler174.
                      "popcat", "fartcoin", "brett", "manta", "ethfi", "ena", "ondo", "pendle", "jto",
                      "ray", "drift", "kmno", "zeta", "kas", "tao", "virtual", "ai16z", "griffain",
                      "zerebro", "swarms", "arc", "trump", "melania", "libra", "vine", "jelly", "spx",
                      "giga", "fwog", "sigma", "mochi", "neiro", "turbo", "ponke", "tremp", "maga",
                      "wojak", "chad", "bera", "sonic", "eclipse", "fuel", "scroll", "linea", "zk",
                      "strk", "blast", "taiko", "metis", "gno", "fxs", "eigen", "ezeth", "hype",
                      "aevo", "vrtx", "meteora", "marginfi", "solend", "lifinity", "sharky", "mkr", "weth",
                      "wsteth", "cbeth", "reth", "sfrxeth", "ankr", "beth", "stmatic", "maticx", "xai",
                      "beam", "ilv", "ket", "memecoin", "spx6900", "retardio", "kekius", "maximus",
                      # compiler175.
                      "slerf", "myro", "samo", "wen", "sloth", "michi", "bome", "billy", "mini",
                      "aixbt", "vvaifu", "alch", "cookie", "eliza", "sekoia", "nos", "geod", "dimo",
                      "peaq", "degen", "lisk", "puffer", "rseth", "swell", "sweth", "karak", "babylon",
                      "bbn", "lombard", "lbtc", "solv", "orderly", "bluefin", "perp", "gns", "kwenta",
                      "synthetix", "rabbitx", "ssv", "diva", "obol", "swise", "mpl", "centrifuge", "goldfinch",
                      "gfi", "truefi", "tru", "polytrade", "hifi", "propy", "landshare", "clearpool", "cpool",
                      "pixels", "pixel", "bigtime", "xpla", "wemix", "myria", "uos", "ghst", "pyr",
                      "sidus", "atlas", "polis", "aurory", "aury", "genopets", "gene", "walken", "wlkn",
                      "sweat", "looks", "x2y2", "sudoswap", "sudo", "bend", "nftfi", "paraspace",
                      # compiler176.
                      "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                      "gearbox", "gear", "ageur", "lista", "venus", "xvs",
                      "alpaca", "bifi", "aura", "fpis", "temple", "ohm",
                      "klima", "torn", "railgun", "rail", "aztec",
                      "penumbra", "namada", "nam", "aleo", "zen", "rvn",
                      "dgb", "vtc", "grs", "nmc", "ppc", "xpm", "ftc", "rdd",
                      "sys", "strax", "ark", "xrd", "kda", "erg", "core",
                      "fuse", "glmr", "movr", "astr", "aca", "kar", "bnc",
                      "khala", "ogn", "clv", "para", "ztg", "intr", "kint",
                      "air", "lfnt", "phoenix", "openbook", "srm", "step",
                      "cope", "fida", "shdw", "honey", "natix", "wxm", "slc",
                      "gst", "media", "prtcl", "morpho", "moonwell", "well",
                      "seamless", "seam", "extra", "alb"}:
            # Presentation/editor/metadata/transform
            # fields beside the canonical three drew only
            # the generic remove-the-extra text
            # (compiler151), as at the item level.
            # compiler152: the rendering/subset/
            # metadata/feature-file fields likewise.
            field = next(
                f for f in ("color", "opacity", "fill",
                            "stroke", "visible", "locked",
                            "selected", "name", "id",
                            "index", "order", "weight",
                            "group", "tag", "category",
                            "script", "language", "note",
                            "comment", "fontFamily",
                            "styleName", "underline",
                            "embed", "transform",
                            "matrix", "grid", "snap",
                            "rounding", "tolerance",
                            "level", "hintingEngine",
                            "interpreter", "antialias",
                            "rasterize", "proof",
                            "preset", "template",
                            "layers", "masters",
                            "gamma",
                            "contrast", "lcd",
                            "subpixelRendering",
                            "grayscaleRendering",
                            "cleartypeRendering",
                            "fontSmoothing",
                            "textRendering",
                            "stemDarkening", "embolden",
                            "hintingLevel",
                            "desubroutinize",
                            "retainGids", "legacyCmap",
                            "symbolCmap", "unicodeCmap",
                            "cmapFormat", "postFormat",
                            "nameIds", "layoutScripts",
                            "notdefGlyph", "dropTables",
                            "passthroughTables",
                            "recalcBounds",
                            "italicAngle",
                            "underlinePosition",
                            "underlineThickness",
                            "strikeoutPosition",
                            "typoMetrics", "winMetrics",
                            "averageWidth",
                            "kerningPairs",
                            "kerningTable",
                            "gposKerning", "kernFeature",
                            "featureFile", "fea",
                            "glyphClasses", "lookups",
                            "markClasses", "frac",
                            "liga", "dlig", "clig", "hlig", "smcp",
                            "c2sc", "onum", "lnum", "tnum", "pnum",
                            "salt", "ss01", "cv01", "zero", "ordn",
                            "sups", "subs", "sinf", "numr", "dnom",
                            "calt", "locl", "ccmp", "mark", "mkmk",
                            "vert", "vrt2", "fwid", "hwid", "palt",
                            "fontFeatureSettings",
                            "fontVariationSettings",
                            "fontOpticalSizing", "fontKerning",
                            "fontVariant", "fontVariantLigatures",
                            "fontVariantNumeric", "fontVariantCaps",
                            "fontVariantPosition",
                            "fontVariantEastAsian", "fontStretch",
                            "fontWeight", "fontStyle", "fontDisplay",
                            "fontSynthesis", "fontLanguageOverride",
                            "fontPalette", "letterSpacing",
                            "wordSpacing", "textTransform", "wght",
                            "wdth", "opsz", "slnt", "ital", "GRAD",
                            "grad", "greek", "cyrillic", "arabic",
                            "hebrew", "devanagari", "thai", "hangul",
                            "kana", "han", "latin", "armenian",
                            "georgian", "ethiopic", "cherokee",
                            "bengali", "tamil", "telugu", "kannada",
                            "malayalam", "gujarati", "gurmukhi",
                            "aalt", "abvf", "abvs", "afrc", "akhn",
                            "blwf", "blws", "case", "chws", "cjct",
                            "cpct", "cpsp", "dist", "drcs", "expt",
                            "haln", "halt", "hist", "hojo", "jalt",
                            "jp04", "jp78", "jp83", "jp90", "ljmo",
                            "nalt", "nlck", "nukt", "pref", "pres",
                            "pstf", "pwid", "qwid", "rand", "rphf",
                            "tjmo", "twid", "unic", "valt", "vatu",
                            "vchw", "vhal", "vjmo", "vkrn", "vpal",
                            "XTRA", "XOPQ", "YOPQ", "YTLC", "YTUC",
                            "YTAS", "YTDE", "YTFI", "xtra", "xopq",
                            "yopq", "ytlc", "ytuc", "ytas", "ytde",
                            "ytfi", "en", "ja", "zh", "ko", "de", "fr",
                            "es", "it", "pt", "ru", "hiragana",
                            "katakana", "kanji", "cjk", "digits",
                            "letters", "punctuation", "direction",
                            "writingMode", "hyphens", "tabSize",
                            "textAlign", "verticalAlign",
                            "overflowWrap", "wordBreak", "lineBreak",
                            "rubyPosition",
                            "latn", "cyrl", "grek", "arab", "hebr",
                            "hani", "hira", "hang", "deva", "beng",
                            "taml", "telu", "knda", "mlym", "gujr",
                            "guru", "armn", "geor", "cher", "ethi",
                            "laoo", "khmr", "mymr", "sinh", "orya",
                            "mong", "tibt", "yiii", "bopo", "zyyy",
                            "zinh", "abvm", "blwm", "cswh", "curs",
                            "dtls", "flac", "half", "isol", "medi",
                            "fina", "med2", "fin2", "fin3", "rclt",
                            "rlig", "rtla", "rtlm", "ssty", "stch",
                            "titl", "trad", "rvrn", "textIndent",
                            "textOverflow", "whiteSpace",
                            "textDecoration", "textShadow",
                            "textJustify", "textOrientation",
                            "unicodeBidi", "initialLetter",
                            "hangingPunctuation", "textSpacingTrim",
                            "overflow", "basicLatin", "latin1",
                            "latinExtended", "generalPunctuation",
                            "currencySymbols",
                            "mathematicalOperators", "arrows",
                            "dingbats", "emoticons", "pictographs",
                            "SOFT", "WONK", "CASL", "CRSV", "MONO",
                            "soft", "wonk", "casl", "crsv", "mono",
                            "adlm", "aghb", "ahom", "armi", "avst", "bali",
                            "bamu", "bass", "batk", "bhks", "brah", "brai",
                            "bugi", "buhd", "cakm", "cans", "cari", "cham",
                            "chrs", "copt", "cpmn", "cprt", "diak", "dogr",
                            "dsrt", "dupl", "egyp", "elba", "elym", "glag",
                            "gong", "gonm", "goth", "gran", "hano", "hatr",
                            "c2pc", "falt", "hkna", "lfbd", "ltra", "ltrm",
                            "mset", "opbd", "ornm", "pcap", "rkrf", "rtbd",
                            "ruby", "swsh", "tnam", "vkna", "lineClamp",
                            "textWrap", "textWrapMode", "textWrapStyle",
                            "textSizeAdjust", "textAutospace", "textBox",
                            "textBoxTrim", "textBoxEdge", "textEmphasis",
                            "rubyAlign", "textSpacing",
                            "textUnderlineOffset", "letterlikeSymbols",
                            "numberForms", "miscellaneousSymbols",
                            "miscellaneousTechnical", "controlPictures",
                            "enclosedAlphanumerics", "boxDrawing",
                            "blockElements", "geometricShapes",
                            "braillePatterns", "FILL", "ROND", "BNCE",
                            "INFM", "SPAC", "rond", "bnce", "infm", "spac",
                            "hluw", "hmng", "hmnp", "hrkt", "hung",
                            "java", "kali", "khar", "khoj", "kits",
                            "kthi", "lana", "lepc", "limb", "lina",
                            "linb", "lisu", "lyci", "lydi", "mahj",
                            "maka", "mand", "mani", "marc", "mend",
                            "merc", "mero", "modi", "mroo", "mtei",
                            "mult", "narb", "nbat", "nkoo", "nshu",
                            "ogam", "mgrk", "ss02", "ss03", "ss04",
                            "ss05", "ss06", "ss07", "ss08", "ss09",
                            "ss10", "cv02", "cv03", "cv04", "cv05",
                            "cv06", "cv07", "textDecorationLine",
                            "textDecorationColor",
                            "textDecorationStyle",
                            "textDecorationThickness",
                            "textUnderlinePosition",
                            "textEmphasisPosition",
                            "textEmphasisColor", "textEmphasisStyle",
                            "rubyOverhang", "overflowX", "overflowY",
                            "wordWrap", "textAlignLast", "lao",
                            "tibetan", "myanmar", "bopomofo", "kanbun",
                            "enclosedCjk", "cjkSymbols",
                            "halfwidthForms", "fullwidthForms",
                            "verticalForms", "HEXP", "SERE", "SERF",
                            "SRIF", "VROT", "hexp", "sere", "serf",
                            "srif", "vrot",
                            # compiler158.
                            "geok", "newa", "olch", "orkh", "osge", "osma",
                            "palm", "pauc", "perm", "phag", "phlp", "phnx",
                            "plrd", "prti", "rjng", "runr", "samr", "sarb",
                            "saur", "sgnw", "shaw", "sind", "sora", "sund",
                            "sylo", "syrc", "tagb", "tale", "talu", "tang",
                            "tavt", "tfng", "thaa", "tirh", "tnsa", "ugaa",
                            "ss11", "ss12", "ss13", "ss14", "ss15", "ss16",
                            "ss17", "ss18", "cv08", "cv09", "cv10", "cv11",
                            "cv12", "cv13", "cv14", "cv15", "textUnderline", "textEmphasisSkip",
                            "textEmphasisSkipInk", "overflowAnchor", "overflowBlock", "overflowInline", "hyphenateCharacter", "whiteSpaceCollapse",
                            "textCombineUpright", "rubyMerge", "fontVariantAlternates", "mongolian", "sinhala", "oriya",
                            "cjkUnified", "combiningDiacritical", "superscripts", "subscripts", "smallFormVariants", "arabicPresentation",
                            "runic", "EDPT", "EHLT", "XROT", "YROT", "ZROT",
                            "BLED", "SCAN", "edpt", "ehlt", "xrot", "yrot",
                            "zrot", "bled", "scan",
                            # compiler159.
                            "vith", "wara", "wcho", "xpeo", "xsux", "zanb",
                            "zzzz", "olck", "tglg", "vaii", "byzm", "dev2",
                            "mym2", "syre", "syrj", "syrn", "kawi", "nagm",
                            "ss19", "ss20", "cv16", "cv17", "cv18", "cv19",
                            "cv20", "cv21", "cv22", "cv23", "cv24", "cv25",
                            "cv26", "cv27", "cv28", "cv29", "cfar", "psts",
                            "rjmo", "textKashidaSpace", "fontVariantEmoji", "fontWidth", "textDecorationSkip", "textDecorationSkipInk",
                            "textJustifyTrim", "fontSynthesisWeight", "fontSynthesisStyle", "fontSynthesisSmallCaps", "fontSynthesisPosition", "hyphenateLimitChars",
                            "canadianSyllabics", "ogham", "hanunoo", "buhid", "tagbanwa", "khmer",
                            "limbu", "taiLe", "linearB", "ugaritic", "shavian", "osmanya",
                            "cypriot", "braille", "buginese", "coptic", "glagolitic", "tifinagh",
                            "sylotiNagari", "oldPersian", "kharoshthi", "balinese", "cuneiform", "phoenician",
                            "phagsPa", "linearA", "egyptianHieroglyphs", "anatolianHieroglyphs", "imperialAramaic", "palmyrene",
                            "nabataean", "hatran",
                            # compiler160.
                            "aran", "cyrs", "dolo", "mro", "nko", "phlv",
                            "qaac", "qaai", "rohg", "shui", "soyo", "tagl",
                            "takr", "toto", "ugar", "vai", "zmth", "zsym",
                            "hngl", "pkna", "smpl", "vrtr", "cv30", "cv31",
                            "cv32", "cv33", "cv34", "cv35", "cv36", "cv37",
                            "cv38", "cv39", "cv40", "cv41", "cv42", "cv43",
                            "cv44", "cv45", "hyphenateLimitZone",
                            "hyphenateLimitLines", "hyphenateLimitLast",
                            "fontSizeAdjust", "samaritan", "mandaic",
                            "syriac", "thaana", "tagalog",
                            "cypriotSyllabary", "oldItalic", "gothic",
                            "deseret", "avestan", "inscriptionalPahlavi",
                            "inscriptionalParthian", "javanese", "kaithi",
                            "lepcha", "olChiki", "rejang", "saurashtra",
                            "sundanese", "taiTham", "taiViet", "batak",
                            "brahmi", "chakma", "meroiticCursive",
                            "meroiticHieroglyphs", "miao", "sharada",
                            "soraSompeng", "bamum", "bassaVah",
                            "caucasianAlbanian", "duployan", "elbasan",
                            "grantha", "pahawHmong", "pauCinHau",
                            "psalterPahlavi",
                            # compiler161.
                            "bng2", "diac", "gujr2", "han2", "lao2",
                            "mcre", "mly2", "mro2", "nko2", "shrd",
                            "vai2", "cv46", "cv47", "cv48", "cv49",
                            "cv50", "cv51", "cv52", "cv53", "cv54",
                            "cv55", "cv56", "cv57", "cv58", "cv59",
                            "cv60", "cv61", "fontVariantMath",
                            "textAnchor", "dominantBaseline",
                            "alignmentBaseline", "baselineShift",
                            "glyphOrientationHorizontal",
                            "glyphOrientationVertical",
                            "linearBSyllabary", "linearBIdeograms",
                            "aegeanNumbers", "ancientGreekNumbers",
                            "ancientSymbols", "phaistosDisc", "lycian",
                            "lydian", "carian", "oldSouthArabian",
                            "oldNorthArabian", "manichaean",
                            "oldTurkic", "oldHungarian",
                            "hanifiRohingya", "rumiNumeralSymbols",
                            "yezidi", "arabicExtendedB",
                            "devanagariExtendedA",
                            "znamennyMusicalNotation", "cyproMinoan",
                            "oldUyghur", "tangut", "tangutComponents",
                            "khitanSmallScript", "nushu",
                            "shorthandFormatControls", "znamenny",
                            "musicalSymbols",
                            "ancientGreekMusicalNotation",
                            "byzantineMusicalSymbols",
                            "countingRodNumerals",
                            "mathematicalAlphanumericSymbols",
                            "mahjongTiles", "dominoTiles",
                            "playingCards",
                            "enclosedAlphanumericSupplement",
                            "enclosedIdeographicSupplement",
                            "miscellaneousSymbolsAndPictographs",
                            "transportAndMapSymbols",
                            "alchemicalSymbols",
                            "geometricShapesExtended",
                            "supplementalArrowsC",
                            "supplementalSymbolsAndPictographs",
                            "chessSymbols",
                            "symbolsAndPictographsExtendedA",
                            # compiler162.
                            "latf", "latg", "cv62", "cv63", "cv64",
                            "cv65", "cv66", "cv67", "cv68", "cv69",
                            "cv70", "cv71", "cv72", "cv73", "cv74",
                            "cv75", "cv76", "cv77", "latin1Supplement",
                            "latinExtendedA", "latinExtendedB",
                            "ipaExtensions", "spacingModifierLetters",
                            "combiningDiacriticalMarks",
                            "greekAndCoptic", "cyrillicSupplement",
                            "arabicSupplement", "syriacSupplement",
                            "arabicExtendedA", "hangulJamo",
                            "ethiopicSupplement",
                            "canadianAboriginalSyllabics", "newTaiLue",
                            "combiningDiacriticalMarksExtended",
                            "cyrillicExtendedB", "georgianExtended",
                            "sundaneseSupplement", "vedicExtensions",
                            "phoneticExtensions",
                            "phoneticExtensionsSupplement",
                            "combiningDiacriticalMarksSupplement",
                            "latinExtendedAdditional", "greekExtended",
                            "superscriptsAndSubscripts",
                            "combiningDiacriticalMarksForSymbols",
                            "opticalCharacterRecognition",
                            "miscellaneousMathematicalSymbolsA",
                            "supplementalArrowsA",
                            "supplementalArrowsB",
                            "miscellaneousMathematicalSymbolsB",
                            "supplementalMathematicalOperators",
                            "miscellaneousSymbolsAndArrows",
                            "latinExtendedC", "georgianSupplement",
                            "ethiopicExtended", "cyrillicExtendedA",
                            "supplementalPunctuation",
                            "cjkRadicalsSupplement", "kangxiRadicals",
                            "ideographicDescriptionCharacters",
                            "cjkSymbolsAndPunctuation",
                            "hangulCompatibilityJamo",
                            "bopomofoExtended", "cjkStrokes",
                            "katakanaPhoneticExtensions",
                            "enclosedCjkLettersAndMonths",
                            "cjkCompatibility",
                            "cjkUnifiedIdeographsExtensionA",
                            "yijingHexagramSymbols",
                            "cjkUnifiedIdeographs", "yiSyllables",
                            "yiRadicals", "modifierToneLetters",
                            "latinExtendedD", "commonIndicNumberForms",
                            "devanagariExtended", "kayahLi",
                            "hangulJamoExtendedA", "myanmarExtendedB",
                            "myanmarExtendedA",
                            # compiler163.
                            "cv78", "cv79", "cv80", "cv81", "cv82", "cv83",
                            "cv84", "cv85", "cv86", "cv87", "cv88", "cv89",
                            "cv90", "cv91", "cv92", "cv93", "cv94", "cv95",
                            "cv96", "cv97", "cv98", "cv99",
                            "latinExtendedE", "cherokeeSupplement",
                            "meeteiMayek", "hangulSyllables",
                            "hangulJamoExtendedB", "highSurrogates",
                            "highPrivateUseSurrogates", "lowSurrogates",
                            "privateUseArea", "cjkCompatibilityIdeographs",
                            "alphabeticPresentationForms",
                            "arabicPresentationFormsA",
                            "variationSelectors", "combiningHalfMarks",
                            "cjkCompatibilityForms",
                            "arabicPresentationFormsB",
                            "halfwidthAndFullwidthForms", "specials",
                            "copticEpactNumbers", "oldPermic", "osage",
                            "vithkuqi", "latinExtendedF", "latinExtendedG",
                            "sidetic", "arabicExtendedC", "oldSogdian",
                            "sogdian", "elymaic", "mahajani",
                            "sinhalaArchaicNumbers", "khojki", "multani",
                            "khudawadi", "tirhuta", "siddham",
                            "mongolianSupplement", "takri",
                            "myanmarExtendedC", "dogra", "warangCiti",
                            "divesAkuru", "nandinagari", "zanabazarSquare",
                            "soyombo",
                            "canadianAboriginalSyllabicsExtendedA",
                            "masaramGondi", "gunjalaGondi", "makasar",
                            "kaktovikNumerals", "lisuSupplement",
                            "tamilSupplement",
                            "cuneiformNumbersAndPunctuation",
                            "earlyDynasticCuneiform", "bamumSupplement",
                            "tangsa", "medefaidrin",
                            "ideographicSymbolsAndPunctuation",
                            # compiler164.
                            "gara", "gukh", "krai", "onao", "sunw", "todr",
                            "tutg", "sidt", "bhaiksuki", "marchen",
                            "khmerSymbols", "ethiopicExtendedA",
                            "meeteiMayekExtensions",
                            "cjkUnifiedIdeographsExtensionB",
                            "cjkUnifiedIdeographsExtensionC",
                            "cjkUnifiedIdeographsExtensionD",
                            "cjkUnifiedIdeographsExtensionE",
                            "cjkUnifiedIdeographsExtensionF",
                            "cjkUnifiedIdeographsExtensionG",
                            "cjkUnifiedIdeographsExtensionH",
                            "cjkUnifiedIdeographsExtensionI",
                            "cjkCompatibilityIdeographsSupplement", "tags",
                            "variationSelectorsSupplement",
                            "supplementaryPrivateUseAreaA",
                            "supplementaryPrivateUseAreaB",
                            "symbolsForLegacyComputing",
                            "symbolsForLegacyComputingSupplement",
                            "ornamentalDingbats", "nagMundari", "kiratRai",
                            "gurungKhema", "olOnal", "sunuwar", "todhri",
                            "garay", "tuluTigalari",
                            "egyptianHieroglyphsFormatControls",
                            "kanaSupplement", "kanaExtendedA",
                            "kanaExtendedB", "smallKanaExtension",
                            "cyrillicExtendedC",
                            "arabicMathematicalAlphabeticSymbols",
                            "wancho", "mendeKikakui", "adlam",
                            "chorasmian", "signwriting", "latinExtendedH",
                            "cyrillicExtendedD", "arabicExtendedD",
                            "devanagariExtendedB", "myanmarExtendedD",
                            "cjkUnifiedIdeographsExtensionJ",
                            "tangutSupplement", "nushuSupplement",
                            "miscellaneousSymbolsSupplement",
                            "geometricShapesSupplement",
                            "supplementalArrowsD",
                            "miscellaneousMathematicalSymbolsC",
                            "combiningDiacriticalMarksExtendedB",
                            "canadianAboriginalSyllabicsExtendedB",
                            "runicSupplement", "oghamSupplement",
                            "tifinaghSupplement", "copticSupplement",
                            "glagoliticSupplement", "cuneiformSupplement",
                            "egyptianHieroglyphsSupplement",
                            "linearASupplement",
                            "braillePatternsSupplement",
                            "musicalSymbolsSupplement", "chessSupplement",
                            "hiraganaExtended", "katakanaExtended",
                            "bopomofoExtendedB", "yiSyllablesSupplement",
                            "vaiExtended", "chamExtended",
                            # compiler165.
                            "jpn", "kor", "zho", "ara", "urd", "fas",
                            "hin", "ben", "tam", "kan", "mal", "guj",
                            "pan", "ori", "asm", "mar", "mya", "khm",
                            "tha", "vie", "ind", "msa", "spa", "ita",
                            "por", "nld", "rus", "ukr", "bul", "srp",
                            "hrv", "slv", "ces", "slk", "hun", "tur",
                            "yid", "amh", "tir", "som", "hau", "yor",
                            "ibo", "swa", "zul", "xho", "afr", "eus",
                            "cat", "glg", "cym", "gle", "isl", "est",
                            "lav", "lit", "fin", "swe", "dan", "nor",
                            "fao", "mlt", "sqi", "kaz", "kir", "tgk",
                            "uzb", "tuk", "aze", "tat", "bak", "ava",
                            "lez", "dar", "inh", "kbd", "ady", "abk",
                            "oss", "tgl",
                            # compiler166.
                            "en-us", "en-gb", "ja-jp", "ko-kr", "zh-cn", "zh-tw",
                            "ar-eg", "ar-sa", "ur-pk", "fa-ir", "hi-in", "bn-in",
                            "ta-in", "te-in", "kn-in", "ml-in", "gu-in", "pa-in",
                            "mr-in", "my-mm", "km-kh", "th-th", "vi-vn", "id-id",
                            "ms-my", "es-es", "es-mx", "it-it", "pt-pt", "pt-br",
                            "nl-nl", "ru-ru", "uk-ua", "bg-bg", "sr-rs", "hr-hr",
                            "sl-si", "cs-cz", "sk-sk", "hu-hu", "tr-tr", "am-et",
                            "so-so", "ha-ng", "yo-ng", "ig-ng", "sw-ke", "zu-za",
                            "xh-za", "af-za", "eu-es", "ca-es", "gl-es", "cy-gb",
                            "ga-ie", "is-is", "et-ee", "lv-lv", "lt-lt", "fi-fi",
                            "sv-se", "da-dk", "nb-no", "nn-no", "fo-fo", "mt-mt",
                            "sq-al", "kk-kz", "ky-kg", "tg-tj", "uz-uz", "tk-tm",
                            "az-az", "tt-ru", "fil-ph", "el-gr", "pl-pl", "ro-ro",
                            "de-de", "fr-fr",
                            # compiler167.
                            "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua",
                            "th", "vn", "ph", "mm", "kh", "la", "mn", "np",
                            "bt", "bd", "pk", "lk", "af", "ir", "iq", "tr",
                            "eg", "ng", "ke", "et", "gh", "ma", "dz", "tn",
                            "sd", "ao", "zm", "zw", "mz", "cm", "ug", "tz",
                            "sn", "ml", "bf", "ne", "td", "so", "er", "dj",
                            "mr", "ga", "cg", "bw", "na", "ls", "sz", "il",
                            "sa", "ae", "qa", "kw", "om", "bh", "jo", "lb",
                            "sy", "ye", "ps", "uz", "kz", "kg", "tj", "tm",
                            "az", "ge", "am", "by", "md", "rs", "hr", "ba",
                            # compiler168.
                            "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe",
                            "bo", "py", "uy", "gt", "cu", "do", "pa", "cr", "sv",
                            "ni", "hn", "jm", "ht", "tt", "bs", "bz", "gy", "sr",
                            "at", "be", "bg", "cy", "cz", "dk", "ee", "fi", "gr",
                            "hu", "lv", "lt", "lu", "mt", "nl", "pl", "ro", "sk",
                            "si", "ag", "dm", "gd", "is", "kn", "mk", "ad", "mc",
                            "lc", "sm", "va", "vc", "gi", "je", "gg", "im", "ax",
                            "sj", "gl", "bb", "vi", "gu", "mp", "as", "um", "fk",
                            "vg", "ky", "tc", "bm", "ai", "aw", "cw", "sx",

                            # compiler169.
                            "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                            "ci", "cv", "cx", "eh", "fj", "fm", "gf", "gm", "gn",
                            "gp", "gq", "gs", "gw", "hm", "id", "io", "ki", "km",
                            "kp", "lr", "ly", "mf", "mg", "mh", "mq", "ms", "mu",
                            "mv", "mw", "nc", "nf", "nr", "nu", "pf", "pg", "pm",
                            "pn", "pw", "re", "rw", "sb", "sc", "sh", "sl", "ss",
                            "tf", "tg", "tk", "tl", "to", "tv", "vu", "wf", "ws",
                            "yt", "za", "uk", "eu", "su", "tp", "yu", "cs", "dd",
                            "fx", "an", "zr", "bu", "hv", "rh", "nt", "pc",
                            # compiler170.
                            "aa", "ab", "ak", "av", "ay", "da", "dv", "eo", "fa", 
                            "ff", "fy", "gv", "ha", "hi", "ho", "hy", "hz", "ia", 
                            "ig", "ii", "ik", "iu", "jv", "ka", "kj", "kk", "kl", 
                            "ks", "ku", "kv", "lg", "ln", "lo", "mi", "nb", "nd", 
                            "nn", "nv", "ny", "oc", "oj", "or", "os", "pi", "rm", 
                            "rn", "sq", "sw", "ta", "te", "ti", "ts", "ty", "ur", 
                            "vo", "wa", "wo", "xh", "yi", "yo", "zu", "usd", "eur", 
                            "jpy", "gbp", "aud", "cad", "chf", "cny", "hkd", "nzd", "sek", 
                            "krw", "sgd", "nok", "mxn", "inr", "rub", "brl", "zar",
                            # compiler171.
                            "aed", "afn", "ang", "aoa", "ars", "awg", "azn", "bam", "bbd",
                            "bdt", "bgn", "bhd", "bif", "bnd", "bob", "bsd", "btn", "bwp",
                            "byn", "bzd", "cdf", "clf", "cop", "crc", "cup", "cve", "czk",
                            "djf", "dkk", "dop", "dzd", "etb", "fjd", "fkp", "ghs", "gip",
                            "gnf", "gtq", "gyd", "htg", "huf", "idr", "ils", "iqd", "irr",
                            "isk", "kes", "kgs", "khr", "kmf", "kpw", "kwd", "kyd", "kzt",
                            "lak", "lkr", "lrd", "lsl", "lyd", "mga", "mmk", "mnt", "mru",
                            "mur", "mvr", "mwk", "myr", "mzn", "nad", "ngn", "nio", "npr",
                            "omr", "pab", "pen", "pgk", "pkr", "pln", "pyg", "qar",
                            # compiler172.
                            "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                            "srd", "ssp", "stn", "syp", "szl", "thb", "tjs", "tmt", "tnd",
                            "top", "try", "ttd", "twd", "tzs", "uah", "ugx", "uyu", "uzs",
                            "vnd", "vuv", "wst", "xaf", "xcd", "xof", "xpf", "yer", "zmw",
                            "zwg", "zwl", "btc", "eth", "xrp", "ada", "doge", "dot", "matic",
                            "ltc", "bch", "xlm", "algo", "vet", "sol", "trx", "etc", "xmr",
                            "comp", "aave", "atom", "neo", "xtz", "cake", "uni", "link", "avax",
                            "near", "ftm", "sand", "mana", "gala", "ape", "shib", "cro", "hbar",
                            "theta", "kcs", "okb", "leo", "qnt", "icp", "grt", "snx",
                            # compiler173.
                            "bnb", "usdt", "usdc", "dai", "busd", "wbtc", "steth", "ton", "sui",
                            "apt", "arb", "op", "inj", "sei", "tia", "jup", "pyth", "wld",
                            "pepe", "floki", "bonk", "wif", "rndr", "fet", "agix", "ocean", "gmx",
                            "dydx", "ldo", "rpl", "crv", "cvx", "bal", "sushi", "yfi", "zrx",
                            "bat", "enj", "chz", "hot", "zil", "icx", "ont", "qtum", "waves",
                            "dash", "zec", "dcr", "ksm", "mina", "flow", "egld", "klay", "kaia",
                            "hnt", "stx", "imx", "axs", "gmt", "blur", "lrc", "omg", "knc",
                            "ren", "uma", "storj", "audio", "tfuel", "iota", "miota", "nano", "xno",
                            "ban", "iost", "harmony", "celo", "kava", "scrt", "secret", "osmo",
                            # compiler174.
                            "popcat", "fartcoin", "brett", "manta", "ethfi", "ena", "ondo", "pendle", "jto",
                            "ray", "drift", "kmno", "zeta", "kas", "tao", "virtual", "ai16z", "griffain",
                            "zerebro", "swarms", "arc", "trump", "melania", "libra", "vine", "jelly", "spx",
                            "giga", "fwog", "sigma", "mochi", "neiro", "turbo", "ponke", "tremp", "maga",
                            "wojak", "chad", "bera", "sonic", "eclipse", "fuel", "scroll", "linea", "zk",
                            "strk", "blast", "taiko", "metis", "gno", "fxs", "eigen", "ezeth", "hype",
                            "aevo", "vrtx", "meteora", "marginfi", "solend", "lifinity", "sharky", "mkr", "weth",
                            "wsteth", "cbeth", "reth", "sfrxeth", "ankr", "beth", "stmatic", "maticx", "xai",
                            "beam", "ilv", "ket", "memecoin", "spx6900", "retardio", "kekius", "maximus",
                            # compiler175.
                            "slerf", "myro", "samo", "wen", "sloth", "michi", "bome", "billy", "mini",
                            "aixbt", "vvaifu", "alch", "cookie", "eliza", "sekoia", "nos", "geod", "dimo",
                            "peaq", "degen", "lisk", "puffer", "rseth", "swell", "sweth", "karak", "babylon",
                            "bbn", "lombard", "lbtc", "solv", "orderly", "bluefin", "perp", "gns", "kwenta",
                            "synthetix", "rabbitx", "ssv", "diva", "obol", "swise", "mpl", "centrifuge", "goldfinch",
                            "gfi", "truefi", "tru", "polytrade", "hifi", "propy", "landshare", "clearpool", "cpool",
                            "pixels", "pixel", "bigtime", "xpla", "wemix", "myria", "uos", "ghst", "pyr",
                            "sidus", "atlas", "polis", "aurory", "aury", "genopets", "gene", "walken", "wlkn",
                            "sweat", "looks", "x2y2", "sudoswap", "sudo", "bend", "nftfi", "paraspace",
                            # compiler176.
                            "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                            "gearbox", "gear", "ageur", "lista", "venus",
                            "xvs", "alpaca", "bifi", "aura", "fpis",
                            "temple", "ohm", "klima", "torn", "railgun",
                            "rail", "aztec", "penumbra", "namada", "nam",
                            "aleo", "zen", "rvn", "dgb", "vtc", "grs", "nmc",
                            "ppc", "xpm", "ftc", "rdd", "sys", "strax",
                            "ark", "xrd", "kda", "erg", "core", "fuse",
                            "glmr", "movr", "astr", "aca", "kar", "bnc",
                            "khala", "ogn", "clv", "para", "ztg", "intr",
                            "kint", "air", "lfnt", "phoenix", "openbook",
                            "srm", "step", "cope", "fida", "shdw", "honey",
                            "natix", "wxm", "slc", "gst", "media", "prtcl",
                            "morpho", "moonwell", "well", "seamless", "seam",
                            "extra", "alb")
                if f in extra)
            hint = (f"; {field!r} is not part of "
                    "outline JSON -- a vertex holds "
                    "only x, y, and onCurve; remove it")
        elif extra & {"pressure", "tilt", "angle",
                      "radius"}:
            # Pen/geometry fields with no home in a
            # glyph vertex (compiler149) drew only the
            # generic remove-the-extra text.
            field = next(
                f for f in ("pressure", "tilt", "angle",
                            "radius") if f in extra)
            hint = (f"; {field!r} is not part of "
                    "outline JSON -- a vertex holds "
                    "only x, y, and onCurve; remove it")
        elif "onCurve" in missing and \
                isinstance(p.get("off"), bool):
            # 'off' is the boolean opposite, like
            # offCurve (compiler148); it drew the bare
            # field diff.
            hint = ("; write \"onCurve\": "
                    f"{str(not p['off']).lower()} "
                    "instead of 'off' (the boolean "
                    "flips)")
        elif "onCurve" in missing and \
                isinstance(p.get("curve"), bool):
            hint = ("; 'curve' does not say whether "
                    "the point is on the curve -- give "
                    "\"onCurve\": true or false "
                    "explicitly")
        elif "onCurve" in missing and any(
                isinstance(p.get(f), bool) for f in
                ("corner", "tangent", "endpoint",
                 "start", "end", "close", "closed",
                 "sharp", "round",
                 # compiler150: anchor/control and
                 # further kind fields drew the bare
                 # field diff; none picks true/false.
                 "anchor", "control", "cusp",
                 "inflection", "extreme", "bezier",
                 "spline", "implicit", "explicit",
                 "phantom", "interpolated", "touch",
                 "hinted", "unhinted")):
            # A boolean kind field in place of onCurve
            # (compiler148 corner; compiler149 the
            # rest, which drew the bare field diff):
            # none of them says whether the point is
            # on the curve.
            field = next(
                f for f in ("corner", "tangent",
                            "endpoint", "start", "end",
                            "close", "closed", "sharp",
                            "round", "anchor", "control",
                            "cusp", "inflection",
                            "extreme", "bezier",
                            "spline", "implicit",
                            "explicit", "phantom",
                            "interpolated", "touch",
                            "hinted", "unhinted")
                if isinstance(p.get(f), bool))
            hint = (f"; {field!r} does not say whether "
                    "the point is on the curve -- give "
                    "\"onCurve\": true or false "
                    "explicitly")
        elif "onCurve" in missing and any(
                isinstance(p.get(f), bool) for f in
                ("controlPoint", "isControl",
                 "offPoint", "anchorPoint", "isAnchor",
                 "onPoint", "linePoint", "handle",
                 "curvePoint")):
            # A boolean role field in place of onCurve
            # (compiler149) drew the bare field diff.
            # A true control/off-point is off the
            # curve and a true anchor/on/line point is
            # on it; a false one, and handle/curvePoint
            # either way, does not pick a value.
            field = next(
                f for f in ("controlPoint", "isControl",
                            "offPoint", "anchorPoint",
                            "isAnchor", "onPoint",
                            "linePoint", "handle",
                            "curvePoint")
                if isinstance(p.get(f), bool))
            if p[field] and field in (
                    "controlPoint", "isControl",
                    "offPoint"):
                hint = ("; a control point is "
                        "\"onCurve\": false -- write "
                        f"that instead of {field!r}")
            elif p[field] and field in (
                    "anchorPoint", "isAnchor",
                    "onPoint", "linePoint"):
                hint = ("; an on-curve point is "
                        "\"onCurve\": true -- write "
                        f"that instead of {field!r}")
            else:
                hint = (f"; {field!r} does not say "
                        "whether the point is on the "
                        "curve -- give \"onCurve\": "
                        "true or false explicitly")
        elif "onCurve" in missing and \
                extra & {"flag", "flags"}:
            hint = ("; a flag/flags field is not "
                    "onCurve -- give \"onCurve\": true "
                    "or false explicitly")
        elif "onCurve" in missing:
            # Exporter point-kind spellings in place of
            # onCurve (compiler143): offCurve carries the
            # opposite boolean, and a type string names
            # the kind directly.  Naming the conversion
            # beats the bare field diff, which for
            # offCurve even suggested the flipping rename.
            if isinstance(p.get("offCurve"), bool):
                hint = ("; write \"onCurve\": "
                        f"{str(not p['offCurve']).lower()} "
                        "instead of 'offCurve' (the boolean "
                        "flips)")
            elif any(isinstance(p.get(f), str) for f in
                     ("type", "kind", "segmentType",
                      "pointType", "segment",
                      "curveType", "nodeType", "ptype",
                      "role")):
                # 'kind' is the same exporter point-kind
                # field under another name (compiler144);
                # segmentType/pointType/segment are the
                # same field again and drew the bare field
                # diff (compiler147).
                field = next(
                    f for f in ("type", "kind",
                                "segmentType", "pointType",
                                "segment", "curveType",
                                "nodeType", "ptype",
                                "role")
                    if isinstance(p.get(f), str))
                kind = p[field].strip().lower()
                on = {"line": True, "curve": True,
                      "qcurve": True, "move": True,
                      "oncurve": True, "on-curve": True,
                      "on": True, "offcurve": False,
                      "off-curve": False,
                      "off": False}.get(kind)
                if on is not None:
                    hint = (f"; a {kind!r} point is "
                            f"\"onCurve\": "
                            f"{str(on).lower()} -- write "
                            f"that instead of {field!r}")
                elif kind in ("cubic", "quadratic",
                              "anchor", "control",
                              "corner", "smooth",
                              "tangent", "endpoint",
                              "start", "end", "close",
                              # compiler149: further
                              # kind words drew the
                              # bare field diff.
                              "closed", "sharp", "round",
                              "cusp", "inflection",
                              "extreme", "point",
                              "node", "vertex",
                              "segment", "path",
                              "contour",
                              # compiler150: segment/
                              # shape words drew the
                              # bare field diff.
                              "bezier", "spline", "arc",
                              "circle", "ellipse",
                              "rect", "polygon",
                              "polyline", "lineto",
                              "curveto", "quadto",
                              "moveto", "closepath",
                              "horizontal", "vertical",
                              "hline", "vline",
                              "hvline", "vhline",
                              "implicit", "explicit",
                              "phantom", "interpolated",
                              "touch", "hinted",
                              "unhinted",
                              # compiler151: further
                              # kind words drew the
                              # bare field diff.
                              "glyph", "outline",
                              "shape", "geometry",
                              "drawing", "stroke",
                              "fill", "color", "colour",
                              "layer", "master",
                              "component", "composite",
                              "reference", "handle",
                              "guide", "metric",
                              "advance", "bearing",
                              "kerning", "ligature",
                              "feature", "script",
                              "language", "unicode",
                              "codepoint", "name", "id",
                              "index", "order",
                              "weight", "width",
                              "height", "bbox",
                              "bounds", "origin",
                              "hint", "instruction",
                              "bytecode", "grid",
                              "snap", "transform",
                              "matrix", "scale",
                              "rotate", "flip",
                              "mirror", "reverse",
                              "winding", "open",
                              # compiler152.
                              "rendering", "raster",
                              "subset", "cmap",
                              "lookup", "metrics",
                              "feature-file",
                              "kerning-pair",
                              # compiler153.
                              "liga", "smcp", "onum",
                              "wght", "wdth", "opsz",
                              "greek", "cyrillic",
                              "arabic", "layout", "css",
                              "variation", "variable",
                              # compiler154.
                              "aalt", "halt", "jp78",
                              "xtra", "ytuc", "hiragana",
                              "kanji", "cjk", "digits",
                              "punctuation", "direction",
                              "hyphens",
                              # compiler155.
                              "latn", "cher", "abvm",
                              "rlig", "soft", "wonk",
                              "arrows", "dingbats",
                              "emoticons", "overflow",
                              "textindent",
                              "whitespace",
                              # compiler156.
                              "adlm", "gong", "falt", "rkrf", "ruby",
                              "rond", "bnce", "boxdrawing",
                              "braillepatterns", "lineclamp", "textwrap",
                              "textspacing",
                              # compiler157.
                              "hluw", "ogam", "mgrk", "ss02", "hexp",
                              "sere", "enclosedcjk", "halfwidthforms",
                              "textdecorationline", "overflowx",
                              "tibetan", "kanbun",
                              # compiler158.
                              "geok", "ugaa", "ss11", "cv08",
                              "edpt", "xrot", "cjkunified", "smallformvariants",
                              "textunderline", "overflowanchor", "mongolian", "runic",
                              # compiler159.
                              "vith", "nagm", "ss19", "cv16",
                              "cfar", "rjmo", "textkashidaspace",
                              "fontvariantemoji",
                              "canadiansyllabics", "linearb",
                              "ogham", "braille",
                              # compiler160.
                              "aran", "zsym", "cv30", "hngl",
                              "vrtr", "hyphenatelimitzone", "fontsizeadjust", "samaritan",
                              "cypriotsyllabary", "olditalic", "inscriptionalpahlavi", "psalterpahlavi",
                              # compiler161.
                              "bng2", "vai2", "cv46",
                              "fontvariantmath", "textanchor",
                              "linearbsyllabary", "musicalsymbols",
                              "chesssymbols", "tangut", "nushu",
                              "lycian", "znamenny",
                              # compiler162.
                              "latf", "latg", "cv62",
                              "latin1supplement", "ipaextensions",
                              "greekandcoptic", "hanguljamo",
                              "cjkstrokes", "yisyllables", "kayahli",
                              "myanmarextendeda",
                              "devanagariextended",
                              # compiler163.
                              "cv78", "latinextendede", "hangulsyllables", "privateusearea", "specials", "osage", "vithkuqi", "siddham", "takri", "soyombo", "makasar", "tangsa", "medefaidrin",
                              # compiler164.
                              "gara", "gukh", "krai", "onao", "sunw",
                              "todr", "tutg", "sidt", "bhaiksuki",
                              "marchen", "khmersymbols", "wancho", "adlam",
                              # compiler165.
                              "jpn", "kor", "zho", "ara", "hin", "ben", "tam", "kan", "mal", "tha", "vie", "ind",
                              # compiler166.
                              "en-us", "ja-jp", "ko-kr", "zh-cn", "ar-eg", "hi-in", "bn-in", "ta-in", "th-th", "vi-vn", "id-id", "fr-fr",
                              # compiler167.
                              "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua", "th", "vn", "ph", "mm",
                              # compiler168.
                              "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe", "bo", "py", "uy",

                              # compiler169.
                              "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                              "ci", "cv", "cx",
                              # compiler170.
                              "aa", "ab", "ak", "av", "ay", "da", 
                              "dv", "eo", "fa", "ff", "fy", "gv",
                              # compiler171.
                              "aed", "afn", "ang", "aoa", "ars", "awg",
                              "azn", "bam", "bbd", "bdt", "bgn", "bhd",
                              # compiler172.
                              "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                              "srd", "ssp", "stn",
                              # compiler173.
                              "bnb", "usdt", "usdc", "dai", "busd", "wbtc",
                              "steth", "ton", "sui", "apt", "arb", "op",
                              # compiler174.
                              "popcat", "fartcoin", "brett", "manta", "ethfi", "ena",
                              "ondo", "pendle", "jto", "ray", "drift", "kmno",
                              # compiler175.
                              "slerf", "myro", "samo", "wen", "sloth", "michi",
                              "bome", "billy", "mini", "aixbt", "vvaifu", "alch",
                              # compiler176.
                              "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                              "gearbox", "gear", "ageur", "lista", "venus",
                              "xvs", "alpaca"):
                    # A curve-type/anchor/control word does
                    # not by itself say whether this point
                    # is on the curve; guessing would
                    # change the outline (compiler147;
                    # corner/smooth/tangent/endpoint/
                    # start/end/close drew the bare field
                    # diff, compiler148).
                    hint = (f"; {kind!r} does not say "
                            "whether the point is on the "
                            "curve -- give \"onCurve\": "
                            "true or false explicitly")
            elif isinstance(p.get("smooth"), bool):
                # 'smooth' does not say whether the point
                # is on or off the curve (compiler144);
                # guessing true would silently change the
                # outline, so name the missing field.
                hint = ("; 'smooth' does not say whether "
                        "the point is on the curve -- give "
                        "\"onCurve\": true or false "
                        "explicitly")
        return ("fields are " + f"{sorted(p)}"
                + _field_detail(set(p), {"x", "y", "onCurve"})
                + hint)
    for axis in ("x", "y"):
        value = p[axis]
        if _is_int(value):
            continue
        if isinstance(value, float):
            if value.is_integer():
                return (f"{axis} must be an integer, got float "
                        f"{value!r}; write {int(value)} without "
                        "a decimal point")
            return (f"{axis} must be an integer (funits), got "
                    f"float {value!r}; round or rescale in the "
                    "exporter, coordinates are not rounded "
                    "silently")
        if isinstance(value, str) and \
                value.strip().lstrip("+-").isdigit():
            return (f"{axis} must be an integer, got str "
                    f"{value!r}; write {int(value)} without quotes")
        if isinstance(value, str):
            # Exporter spellings (compiler139): a unit, a
            # hex prefix, or a decimal point in a string.
            text = value.strip()
            match = re.fullmatch(
                r"([+-]?\d+)\s*(?:px|pt|funits?|units?|fu"
                r"|font-units?|design-units?)",
                text, re.IGNORECASE)
            if match:
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; write {int(match.group(1))} "
                        "without the unit or quotes")
            unit = re.fullmatch(
                r"[+-]?\d+\s*(em|rem|ex|ch|mm|cm|in|pc"
                r"|vh|vw|vmin|vmax|svw|svh|q|cap|ic|lh"
                r"|rlh|deg|rad|grad|turn|s|ms|hz|dpi"
                r"|dppx|fr|khz|mhz|ghz|min|sec|msec|us"
                r"|ns|kg|lb|oz|km|ft|yd|mi|ml|db|rpm"
                r"|fps|h|g|m|l|x"
                # compiler152: the container/viewport,
                # spelled-out, data-size, count-noun,
                # logical-viewport, permil/ppm,
                # typographic, and upem units the CLI
                # selector-band names drew the bare
                # type text here.
                r"|cqi|cqw|cqh|dvh|dvw|lvh|lvw|svmin"
                r"|svmax|lvmin|lvmax|dvmin|dvmax"
                r"|pixels?|points?|seconds?|minutes?"
                r"|hours?|bytes?|bits?|kb|mb|gb|tb"
                r"|ppem|dpcm|chars?|glyphs?|contours?"
                r"|cqmin|cqmax|svb|svi|dvb|dvi|lvb|lvi"
                r"|permil|ppm|pica|cicero|didot|twip"
                # compiler153: vb/vi, cqb, rcap/rch/
                # rex/ric, and binary data sizes, as
                # on the CLI selector-band.
                r"|emu|upem|units-per-em|vb|vi|cqb"
                r"|rcap|rch|rex|ric|kib|mib|gib|tib"
                # compiler154: larger data sizes,
                # angle and typographic units, as
                # on the CLI selector-band.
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
            if unit:
                # A relative/physical/viewport unit is not
                # a funit count, so name the unit instead
                # of suggesting the number (compiler146
                # em; compiler147 the other CSS units;
                # compiler148 vmin/vmax/q/cap/lh and
                # kin, and fu above).
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        f"funits, not {unit.group(1)}")
            if re.fullmatch(r"[+-]?\d+[eE][+-]?\d+", text):
                # Scientific notation (compiler147).
                number = float(text)
                if number.is_integer() and \
                        abs(number) < 1e15:
                    return (f"{axis} must be an integer, "
                            f"got str {value!r}; write "
                            f"{int(number)} without an "
                            "exponent or quotes")
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits and are not rounded "
                        "silently")
            match = re.fullmatch(r"([+-]?)0[xX]([0-9A-Fa-f]+)",
                                 text)
            if match:
                number = int(match.group(2), 16)
                if match.group(1) == "-":
                    number = -number
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; write {number} in decimal, "
                        "without quotes")
            match = re.fullmatch(
                r"([+-]?)(?:0[bB]([01]+)|0[oO]([0-7]+))", text)
            if match:
                # Binary/octal string coordinates, beside
                # the hex spelling above (compiler145).
                number = int(match.group(2), 2) \
                    if match.group(2) else \
                    int(match.group(3), 8)
                if match.group(1) == "-":
                    number = -number
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; write {number} in decimal, "
                        "without quotes")
            if re.fullmatch(r"[+-]?\d+%", text):
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits, not percentages")
            match = re.fullmatch(r"([+-]?\d+)\.0+", text)
            if match:
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; write {int(match.group(1))} "
                        "without a decimal point or quotes")
            if re.fullmatch(r"[+-]?\d+\.\d+", text):
                # "10.5": fractional, not rounded to a
                # suggested integer (compiler140).
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits and are not rounded silently")
            if re.fullmatch(r"[+-]?\d+,\d{1,2}", text):
                # "10,5": a comma decimal separator, not a
                # thousands separator (compiler141).
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits and are not rounded silently")
            if re.fullmatch(r"[+-]?(?:\d(?:_?\d)+"
                            r"|\d{1,3}(?:,\d{3})+)", text):
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; write "
                        f"{int(text.replace('_', '').replace(',', ''))} "
                        "without separators or quotes")
            if re.fullmatch(r"[+-]?\d+\s*/\s*\d+", text):
                # A fraction/range/ratio string
                # (compiler150) drew the bare type text;
                # the quotient is not suggested back.
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits, not a fraction")
            if re.fullmatch(r"\d+\s*-\s*\d+", text):
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits, not a range")
            if re.fullmatch(r"[+-]?\d+\s*:\s*\d+", text):
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; coordinates are whole "
                        "funits, not a ratio")
            if re.fullmatch(
                    r"[+-]?\d+\.\d+\s*(?:px|pt|em|rem|%|"
                    r"funits?|units?|fu|vh|vw|vmin|vmax"
                    r"|mm|cm|in|pc|ex|ch|q|cap|ic|lh"
                    r"|rlh|svw|svh|vb|vi"
                    # compiler154: a decimal with a
                    # container/root/data/angle/time
                    # unit, as on the CLI.
                    r"|cqi|cqw|cqh|cqb|cqmin|cqmax"
                    r"|rcap|rch|rex|ric|kib|mib|gib"
                    r"|tib|svmin|svmax|deg|rad|s|ms"
                    # compiler155: a decimal with one
                    # of the units above likewise.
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
                    # compiler158: further binary/
                    # spelled-out data, length, volume,
                    # mass, electrical, time, and
                    # frequency units likewise.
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
                    text,
                    re.IGNORECASE):
                # A decimal with a unit (compiler152;
                # 20.5vh and kin, compiler153).
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; coordinates are "
                        "whole funits, without a unit")
            match = re.fullmatch(r"([+-]?\d+)\.", text)
            if match:
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; write "
                        f"{int(match.group(1))} without a "
                        "decimal point or quotes")
            if re.fullmatch(r"[+-]?\d+\s*[‰‱°′″]",
                            text):
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; coordinates are "
                        "whole funits, not a symbol unit")
            if re.fullmatch(r"\d+\s*~\s*\d+", text):
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; coordinates are "
                        "whole funits, not a range")
            if re.fullmatch(r"\d{1,3}(?: \d{3})+",
                            text):
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; write "
                        f"{int(text.replace(' ', ''))} "
                        "without separators or quotes")
            match = re.fullmatch(
                r"[\(\[\{]\s*([+-]?\d+)\s*[\)\]\}]", text)
            if match:
                # A bracketed number (compiler153), as
                # on the CLI selector-band.
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; write "
                        f"{int(match.group(1))} without "
                        "brackets or quotes")
            match = re.fullmatch(
                r"""['"]([+-]?\d+)['"]""", text)
            if match:
                return (f"{axis} must be an integer, got "
                        f"str {value!r}; write "
                        f"{int(match.group(1))} without "
                        "quotes")
            if text.lower() == "zero":
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; write 0 without quotes")
            if not text:
                return (f"{axis} must be an integer, got str "
                        f"{value!r}; give an integer coordinate")
        if isinstance(value, bool):
            return (f"{axis} must be an integer, got bool "
                    f"{value}; true/false is not a coordinate")
        if value is None:
            return (f"{axis} must be an integer, got null; "
                    "give an integer coordinate")
        if isinstance(value, (list, _Obj)):
            return (f"{axis} must be an integer, got "
                    f"{_typename(value)}; give a single "
                    "integer coordinate")
        return (f"{axis} must be an integer, got "
                f"{_typename(value)} {value!r}")
    on_curve = p["onCurve"]
    if not isinstance(on_curve, bool):
        if isinstance(on_curve, int) and on_curve in (0, 1):
            return (f"onCurve must be a boolean, got int "
                    f"{on_curve}; write "
                    f"{'true' if on_curve else 'false'}")
        if isinstance(on_curve, str) and \
                on_curve.strip().lower() in ("true", "false",
                                             "yes", "no",
                                             "on", "off",
                                             "y", "n", "t", "f",
                                             "enabled",
                                             "disabled"):
            word = on_curve.strip().lower()
            value = word if word in ("true", "false") else \
                "true" if word in ("yes", "on", "y", "t",
                                   "enabled") \
                else "false"
            return (f"onCurve must be a boolean, got str "
                    f"{on_curve!r}; write {value} without quotes")
        if isinstance(on_curve, str) and \
                on_curve.strip() in ("1", "0"):
            return (f"onCurve must be a boolean, got str "
                    f"{on_curve!r}; write "
                    f"{'true' if on_curve.strip() == '1' else 'false'} "
                    "without quotes")
        if isinstance(on_curve, float) and on_curve in (0.0, 1.0):
            return (f"onCurve must be a boolean, got float "
                    f"{on_curve!r}; write "
                    f"{'true' if on_curve else 'false'}")
        if on_curve is None:
            return ("onCurve must be a boolean, got null; "
                    "write true or false")
        if isinstance(on_curve, int):
            return (f"onCurve must be a boolean, got int "
                    f"{on_curve}; write true or false")
        if isinstance(on_curve, str) and \
                on_curve.strip().lower() in (
                    "cubic", "quadratic", "anchor",
                    "control", "corner", "smooth",
                    "tangent", "endpoint", "close",
                    # compiler149: start/end and the
                    # further kind words drew the bare
                    # type text here, although the type
                    # field already named them.
                    "start", "end", "closed", "sharp",
                    "round", "cusp", "inflection",
                    "extreme", "point", "node",
                    "vertex", "segment", "path",
                    "contour",
                    # compiler150, as the type field.
                    "bezier", "spline", "arc",
                    "circle", "ellipse", "rect",
                    "polygon", "polyline", "lineto",
                    "curveto", "quadto", "moveto",
                    "closepath", "horizontal",
                    "vertical", "hline", "vline",
                    "hvline", "vhline", "implicit",
                    "explicit", "phantom",
                    "interpolated", "touch",
                    "hinted", "unhinted",
                    # compiler153: feature-tag/axis/
                    # script/layout words.
                    "liga", "smcp", "onum", "wght",
                    "wdth", "opsz", "greek",
                    "cyrillic", "arabic", "layout",
                    "css", "variation", "variable",
                    # compiler154.
                    "aalt", "halt", "jp78", "xtra",
                    "ytuc", "hiragana", "kanji", "cjk",
                    "digits", "punctuation",
                    "direction", "hyphens",
                    # compiler155.
                    "latn", "cher", "abvm", "rlig",
                    "soft", "wonk", "arrows",
                    "dingbats", "emoticons",
                    "overflow", "textindent",
                    "whitespace",
                    # compiler156.
                    "adlm", "gong", "falt", "rkrf", "ruby", "rond", "bnce",
                    "boxdrawing", "braillepatterns", "lineclamp",
                    "textwrap", "textspacing",
                    # compiler157.
                    "hluw", "ogam", "mgrk", "ss02", "hexp", "sere",
                    "enclosedcjk", "halfwidthforms",
                    "textdecorationline", "overflowx", "tibetan",
                    "kanbun",
                    # compiler158.
                    "geok", "ugaa", "ss11", "cv08",
                    "edpt", "xrot", "cjkunified", "smallformvariants",
                    "textunderline", "overflowanchor", "mongolian", "runic",
                    # compiler159.
                    "vith", "nagm", "ss19", "cv16",
                    "cfar", "rjmo", "textkashidaspace",
                    "fontvariantemoji",
                    "canadiansyllabics", "linearb",
                    "ogham", "braille",
                    # compiler160.
                    "aran", "zsym", "cv30", "hngl",
                    "vrtr", "hyphenatelimitzone", "fontsizeadjust", "samaritan",
                    "cypriotsyllabary", "olditalic", "inscriptionalpahlavi", "psalterpahlavi",
                    # compiler161.
                    "bng2", "vai2", "cv46", "fontvariantmath",
                    "textanchor", "linearbsyllabary", "musicalsymbols",
                    "chesssymbols", "tangut", "nushu", "lycian",
                    "znamenny",
                    # compiler162.
                    "latf", "latg", "cv62", "latin1supplement",
                    "ipaextensions", "greekandcoptic", "hanguljamo",
                    "cjkstrokes", "yisyllables", "kayahli",
                    "myanmarextendeda", "devanagariextended",
                    # compiler163.
                    "cv78", "latinextendede", "hangulsyllables", "privateusearea", "specials", "osage", "vithkuqi", "siddham", "takri", "soyombo", "makasar", "tangsa", "medefaidrin",
                    # compiler164.
                    "gara", "gukh", "krai", "onao", "sunw", "todr", "tutg",
                    "sidt", "bhaiksuki", "marchen", "khmersymbols",
                    "wancho", "adlam",
                    # compiler165.
                    "jpn", "kor", "zho", "ara", "hin", "ben", "tam", "kan", "mal", "tha", "vie", "ind",
                    # compiler166.
                    "en-us", "ja-jp", "ko-kr", "zh-cn", "ar-eg", "hi-in", "bn-in", "ta-in", "th-th", "vi-vn", "id-id", "fr-fr",
                    # compiler167.
                    "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua", "th", "vn", "ph", "mm",
                              # compiler168.
                              "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe", "bo", "py", "uy",

                              # compiler169.
                              "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                              "ci", "cv", "cx",
                              # compiler170.
                              "aa", "ab", "ak", "av", "ay", "da", 
                              "dv", "eo", "fa", "ff", "fy", "gv",
                              # compiler171.
                              "aed", "afn", "ang", "aoa", "ars", "awg",
                              "azn", "bam", "bbd", "bdt", "bgn", "bhd",
                              # compiler172.
                              "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                              "srd", "ssp", "stn",
                              # compiler173.
                              "bnb", "usdt", "usdc", "dai", "busd", "wbtc",
                              "steth", "ton", "sui", "apt", "arb", "op",
                              # compiler174.
                              "popcat", "fartcoin", "brett", "manta", "ethfi", "ena",
                              "ondo", "pendle", "jto", "ray", "drift", "kmno",
                              # compiler175.
                              "slerf", "myro", "samo", "wen", "sloth", "michi",
                              "bome", "billy", "mini", "aixbt", "vvaifu", "alch",
                              # compiler176.
                              "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                              "gearbox", "gear", "ageur", "lista", "venus",
                              "xvs", "alpaca"):
            # A curve-type/anchor/control word as the
            # onCurve value (compiler147) drew the bare
            # type text; it does not pick true/false
            # (corner/smooth/tangent/endpoint/close
            # likewise, compiler148).
            return ("onCurve must be a boolean, got str "
                    f"{on_curve!r}; "
                    f"{on_curve.strip().lower()!r} does not "
                    "say whether the point is on the "
                    "curve -- write true or false")
        if isinstance(on_curve, str) and \
                on_curve.strip().lower() in (
                    "on-curve", "oncurve", "line", "curve",
                    "off-curve", "offcurve", "move",
                    "qcurve"):
            # The point kind written as the onCurve value
            # itself (compiler144) drew the bare type text
            # (move likewise, compiler148; the type field
            # already maps it to true).
            word = on_curve.strip().lower()
            value = "false" if word.startswith("off") \
                else "true"
            return ("onCurve must be a boolean, got str "
                    f"{on_curve!r}; write {value} "
                    "without quotes")
        if isinstance(on_curve, str) and not on_curve.strip():
            return ("onCurve must be a boolean, got str "
                    f"{on_curve!r}; write true or false")
        if isinstance(on_curve, (list, _Obj)):
            return ("onCurve must be a boolean, got "
                    f"{_typename(on_curve)}; write a single "
                    "true or false")
        return (f"onCurve must be a boolean, got "
                f"{_typename(on_curve)} {on_curve!r}")
    return None


@functools.lru_cache(maxsize=512)
def _vertex_detail_cached(key: tuple) -> str | None:
    p = {field: float(value) if kind is float else value
         for field, (kind, value)
         in zip(("x", "y", "onCurve"), key)}
    return _vertex_detail_uncached(p)


def _vertex_detail(p: dict) -> str | None:
    """_vertex_detail_uncached, memoized for scalar vertices.

    Memoized (compiler175) through a bounded cache:
    the computation is pure, the same mistyped vertex
    (a string coordinate with a unit, a kind word as
    onCurve) repeats across glyphs, contours, and
    loads, and the unit-alternation regex and the
    kind-word scan are the expensive parts.  Only a
    vertex holding exactly x/y/onCurve with plain
    scalar values (str/int/float/bool/None of the
    exact type, short strings, small ints) is
    cached, keyed by each value's type as well as
    the value itself -- 1, True, and 1.0 draw
    different messages, and a float is keyed by its
    repr so -0.0 and 0.0 stay apart; anything else
    keeps the plain computation without touching
    the cache, and the cache is bounded so
    arbitrary user vertices cannot grow it without
    limit.  Every returned spelling is the same
    computation as before.
    """
    if set(p) == {"x", "y", "onCurve"}:
        key = []
        for field in ("x", "y", "onCurve"):
            value = p[field]
            kind = type(value)
            if kind is float:
                key.append((kind, repr(value)))
            elif kind in (str, int, bool) or value is None:
                if kind is int and value.bit_length() > 64:
                    break
                if kind is str and len(value) > 128:
                    break
                key.append((kind, value))
            else:
                break
        else:
            return _vertex_detail_cached(tuple(key))
    return _vertex_detail_uncached(p)


def _is_vertex_like(obj) -> bool:
    """A vertex object where a list level was expected: the
    exporter dropped one [...] level (contours: [vertex, ...]
    or contours: vertex), which the plain type message does
    not say (compiler135)."""
    return isinstance(obj, _Obj) and bool(obj) and \
        all(k in ("x", "y", "onCurve") for k, _v in obj)


def _fast_contour(contour):
    """[(x, y, on), ...] for a uniformly well-formed contour,
    else None (the caller falls through to the per-vertex
    loop, which keeps every message and error precedence).

    Canonical x/y/onCurve order converts in one comprehension
    (compiler136).  A contour whose vertices uniformly use
    another field order (an exporter emitting y first, or
    onCurve first) used to fall to the per-vertex loop for
    every point; the first vertex's order now picks the
    column positions for the same whole-contour conversion
    (compiler148).  Anything the filter drops -- a mixed
    order, a duplicate key, an out-of-range or mistyped
    vertex, a non-object vertex -- returns None exactly as
    the canonical filter's short result did.
    """
    # A first vertex whose first field is not x cannot
    # be canonical order, so the canonical scan would
    # filter out every vertex before the permuted-order
    # scan below re-walked the contour (compiler151);
    # skip it then.  The x/onCurve/y order is the same:
    # its second field is onCurve, not y, so the
    # canonical scan filters the first vertex and its
    # result is short whatever follows (compiler152).
    # The type/len/isinstance guards compiler152 put
    # around that test are not needed (compiler153):
    # whenever the two key accesses succeed and name a
    # first field other than x or a second field of
    # onCurve, the canonical filter drops the first
    # vertex whatever its shape (a non-_Obj vertex, a
    # wrong field count, and a list entry all drop
    # alike), so its result is short and skipping it
    # changes nothing; whenever an access fails, the
    # old path runs.  Dropping the guards removes the
    # small tax the test put on canonical contours.
    # The first vertex is bound once and reused for
    # the permuted-order dispatch below, which used
    # to re-index contour[0] three more times
    # (compiler154).  On the failure path it is
    # re-indexed there, so the dispatch still sees
    # the same object (and raises the same way on a
    # malformed first vertex) as before.
    try:
        first = contour[0]
        skip_canonical = first[0][0] != "x" \
            or first[1][0] == "onCurve"
    except (TypeError, KeyError, IndexError):
        first = contour[0] if contour else None
        skip_canonical = False
    if not skip_canonical:
        try:
            fast = [(x, y, 1 if on else 0) for p in contour
                    if type(p) is _Obj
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
    if not contour or type(first) is not _Obj \
            or len(first) != 3:
        return None
    order = tuple(k for k, _v in first)
    # Membership in the five permuted orders replaces
    # sorting the order and comparing lists
    # (compiler154).  A non-permuted order of strings
    # (canonical, a duplicate, another field) returns
    # None exactly as the sorted test did; a
    # non-string key keeps the sorted test itself,
    # so even its TypeError on an unorderable key is
    # unchanged (JSON keys are always strings).
    if order not in (("y", "x", "onCurve"),
                     ("x", "onCurve", "y"),
                     ("y", "onCurve", "x"),
                     ("onCurve", "x", "y"),
                     ("onCurve", "y", "x")):
        if type(order[0]) is str \
                and type(order[1]) is str \
                and type(order[2]) is str:
            return None
        if sorted(order) != ["onCurve", "x", "y"] \
                or order == ("x", "y", "onCurve"):
            return None
    # Each of the five non-canonical orders converts in
    # its own comprehension with the values bound
    # directly (compiler150), where the generic form
    # built a value tuple per vertex and indexed it for
    # every check.  The filter drops exactly the same
    # vertices, so a short result still returns None.
    try:
        if order == ("y", "x", "onCurve"):
            fast = [(x, y, 1 if on else 0)
                    for p in contour
                    if type(p) is _Obj
                    for (ky, y), (kx, x), (ko, on) in (p,)
                    if ky == "y" and kx == "x"
                    and ko == "onCurve"
                    and type(x) is int
                    and type(y) is int
                    and type(on) is bool
                    and -32768 <= x <= 32767
                    and -32768 <= y <= 32767]
        elif order == ("x", "onCurve", "y"):
            fast = [(x, y, 1 if on else 0)
                    for p in contour
                    if type(p) is _Obj
                    for (kx, x), (ko, on), (ky, y) in (p,)
                    if kx == "x" and ko == "onCurve"
                    and ky == "y"
                    and type(x) is int
                    and type(y) is int
                    and type(on) is bool
                    and -32768 <= x <= 32767
                    and -32768 <= y <= 32767]
        elif order == ("y", "onCurve", "x"):
            fast = [(x, y, 1 if on else 0)
                    for p in contour
                    if type(p) is _Obj
                    for (ky, y), (ko, on), (kx, x) in (p,)
                    if ky == "y" and ko == "onCurve"
                    and kx == "x"
                    and type(x) is int
                    and type(y) is int
                    and type(on) is bool
                    and -32768 <= x <= 32767
                    and -32768 <= y <= 32767]
        elif order == ("onCurve", "x", "y"):
            fast = [(x, y, 1 if on else 0)
                    for p in contour
                    if type(p) is _Obj
                    for (ko, on), (kx, x), (ky, y) in (p,)
                    if ko == "onCurve" and kx == "x"
                    and ky == "y"
                    and type(x) is int
                    and type(y) is int
                    and type(on) is bool
                    and -32768 <= x <= 32767
                    and -32768 <= y <= 32767]
        else:  # ("onCurve", "y", "x")
            fast = [(x, y, 1 if on else 0)
                    for p in contour
                    if type(p) is _Obj
                    for (ko, on), (ky, y), (kx, x) in (p,)
                    if ko == "onCurve" and ky == "y"
                    and kx == "x"
                    and type(x) is int
                    and type(y) is int
                    and type(on) is bool
                    and -32768 <= x <= 32767
                    and -32768 <= y <= 32767]
    except (TypeError, ValueError):
        return None
    return fast if len(fast) == len(contour) else None


_SFNT_MAGICS = (b"\x00\x01\x00\x00", b"true", b"typ1", b"OTTO",
                b"ttcf", b"wOFF", b"wOF2")


_PY_LITERAL = re.compile(
    r"(?:True|False|None|yes|no|on|off|nan|inf(?:inity)?"
    r"|undefined)"
    r"(?![A-Za-z0-9_])", re.IGNORECASE)


def _json_syntax_hint(text: str, e: json.JSONDecodeError) -> str:
    """'; ...' fix for the hand-edit slips behind a bare
    JSONDecodeError position (compiler136/137): a trailing
    comma, single-quoted strings, unquoted property names,
    comments, non-JSON number spellings (0x10, 02048, 2_048,
    +2048, .5), Python True/False/None, a missing comma or
    colon, an unterminated string, and extra data after the
    top-level object are the usual ways a hand-written or
    JavaScript/Python-flavoured outline file fails, and the
    stock message ("Expecting ',' delimiter") names none of
    them.  Anything unrecognized keeps the plain message."""
    pos = e.pos
    ch = text[pos:pos + 1]
    if text[pos:pos + 2] in ("//", "/*"):
        return "; JSON has no comments; remove the comment"
    if ch == "'":
        return ('; JSON strings use double quotes, '
                'not single quotes')
    if e.msg.startswith("Invalid \\escape"):
        return ('; JSON string escapes are \\" \\\\ \\/ \\b '
                '\\f \\n \\r \\t and \\uXXXX only -- a '
                'backslash in a glyph name is written \\\\')
    if e.msg.startswith("Invalid control character"):
        return ("; a literal control character (tab/newline) "
                "inside a string must be escaped, e.g. \\t")
    if pos == 0 and re.match(r"(?:glyph|prep|fpgm|cvt)\b",
                             text):
        return ('; this looks like a TrueSharp source; the '
                'outline file is one JSON object: '
                '{"unitsPerEm": 2048, "glyphs": {...}}')
    if ch in ("}", "]"):
        before = text[:pos].rstrip()
        if before.endswith(","):
            return (f"; remove the trailing comma before "
                    f"{ch!r} (JSON allows no trailing comma)")
    if e.msg.startswith("Expecting property name") and \
            (ch.isalpha() or ch in ("_", "$")):
        return ('; property names must be double-quoted, '
                'e.g. "unitsPerEm"')
    if e.msg.startswith("Unterminated string"):
        return "; the string starting here is not closed"
    if e.msg.startswith("Extra data"):
        if ch == "{":
            return ("; the file holds exactly one JSON object; "
                    "a second object starts here -- remove it "
                    "or merge its glyphs into the first")
        return ("; remove everything after the closing '}' of "
                "the top-level object; the file holds exactly "
                "one JSON object")
    # Number spellings JSON does not allow.  The decoder stops
    # inside the token, so look at the characters around pos.
    if ch in "xXbBoO" and text[pos - 1:pos] == "0" and \
            text[pos - 2:pos - 1] in ("", ":", ",", "[", "-",
                                      " ", "\t", "\r", "\n"):
        kind = {"x": "hexadecimal", "b": "binary",
                "o": "octal"}[ch.lower()]
        digits = re.match(r"[0-9A-Fa-f]+", text[pos + 1:])
        value = ""
        if digits:
            try:
                value = (f"; write "
                         f"{int(digits.group(0), {'x': 16, 'b': 2, 'o': 8}[ch.lower()])} "
                         "in decimal")
            except ValueError:
                value = ""
        return (f"; JSON numbers are decimal only, no "
                f"{kind} 0{ch} prefix{value}")
    if ch == "_" and text[pos - 1:pos].isdigit():
        token = re.match(r"[0-9_]+", text[pos:])
        head = re.search(r"[0-9]+$", text[:pos])
        whole = (head.group(0) if head else "") + \
            (token.group(0) if token else "")
        return ("; JSON numbers allow no '_' separators; write "
                f"{whole.replace('_', '')}")
    if ch.isdigit() and text[pos - 1:pos] == "0" and \
            text[pos - 2:pos - 1] in ("", ":", ",", "[", "-",
                                      " ", "\t", "\r", "\n"):
        token = re.match(r"[0-9]+", text[pos - 1:])
        whole = token.group(0) if token else "0"
        sign = "-" if text[pos - 2:pos - 1] == "-" else ""
        return ("; JSON numbers allow no leading zero; write "
                f"{sign}{whole.lstrip('0') or '0'}")
    if ch == "+" and text[pos + 1:pos + 2].isdigit():
        token = re.match(r"\+[0-9]+", text[pos:])
        whole = token.group(0)[1:] if token else ""
        return ("; JSON numbers allow no leading '+'; write "
                f"{whole}")
    if ch == "." and text[pos + 1:pos + 2].isdigit():
        token = re.match(r"\.[0-9]+", text[pos:])
        whole = token.group(0) if token else ".0"
        return f"; write 0{whole}, not {whole} (and coordinates " \
               "must be integers in any case)"
    if ch == "." and text[pos - 1:pos].isdigit():
        return ("; a decimal point needs digits after it, and "
                "coordinates/unitsPerEm must be integers")
    literal = _PY_LITERAL.match(text, pos)
    if literal and e.msg.startswith("Expecting value"):
        word = literal.group(0)
        if word.lower() in ("true", "false"):
            return (f"; JSON booleans are lowercase: write "
                    f"{word.lower()}, not {word}")
        if word.lower() in ("yes", "no", "on", "off"):
            value = "true" if word.lower() in ("yes", "on") \
                else "false"
            return (f"; JSON booleans are true/false: write "
                    f"{value}, not {word}")
        if word.lower() == "none":
            return "; JSON spells it null, not None"
        if word.lower() == "undefined":
            return ("; JSON has no undefined -- give a "
                    "value, or remove the field")
        return (f"; {word} is not valid JSON; coordinates and "
                "unitsPerEm must be integers")
    if e.msg.startswith("Expecting value") and \
            not text[:pos].strip() and re.match(
                r"[A-Za-z_][A-Za-z0-9_.-]*\s*=", text[pos:]):
        # A TOML config passed as the outline JSON
        # (compiler138): the bare position says nothing
        # about the expected shape.
        return ('; this looks like TOML key = value; the '
                'outline file is one JSON object: '
                '{"unitsPerEm": 2048, "glyphs": {...}}')
    if e.msg.startswith("Expecting ':' delimiter"):
        if ch == "=":
            return ("; JSON uses ':' between the property "
                    "name and its value, not '='")
        return ("; a ':' belongs between the property name "
                "and its value")
    if e.msg.startswith("Expecting ',' delimiter") and ch == ";":
        return ("; JSON separates items with ',', not ';'")
    if e.msg.startswith("Expecting ',' delimiter") and ch and \
            ch in '"{[-0123456789tfn':
        return "; a ',' is probably missing before this"
    if not ch and e.msg.startswith(
            ("Expecting value", "Expecting property name",
             "Expecting ',' delimiter")):
        return ("; the file ends here -- it looks truncated "
                "(a closing '}' or ']' is missing)")
    return ""


def _reject_json_constant(name: str):
    # Python's json accepts NaN/Infinity/-Infinity, which are
    # not JSON; left through, NaN reached the vertex check and
    # was reported as a float to round (compiler136).
    raise OutlineError(
        "TH070", f"outline JSON is malformed: {name} is not "
                 "valid JSON; coordinates and unitsPerEm must "
                 "be integers")


def _is_json_text(data: bytes) -> bool:
    """Printable UTF-8 text starting with a JSON literal.

    Only consulted when the first four bytes are also an
    sfnt version ("true"/"typ1"): a font binary's table
    directory is not printable text, while a hand-written
    outline file holding a bare scalar is.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    stripped = text.strip().lstrip("\ufeff").strip()
    return bool(stripped) and stripped[:1] in "{[\"-0123456789tfn" \
        and all(c.isprintable() or c in " \t\r\n" for c in text)


def _is_printable_text(data: bytes) -> bool:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return bool(text.strip()) and all(
        c.isprintable() or c in " \t\r\n" for c in text)


def _wrong_file_kind(head: bytes) -> str | None:
    """Kind name for a recognizable non-outline file, else None.

    PNG/PDF/ZIP/UTF-16 were named in compiler140; the other
    image/archive/executable picks still drew a bare decode
    or position error (compiler141).  An alphabetic magic
    can start a text line, so it only counts when the next
    byte cannot continue one.
    """
    def _magic(magic: bytes) -> bool:
        if not head.startswith(magic):
            return False
        nxt = head[len(magic):len(magic) + 1]
        return not (nxt.isalnum() or nxt in b"_ \t=")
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
            return kind
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "a WebP image"
    return None


def load_outline_json(path) -> dict:
    """-> {glyph name: [[(x, y, onCurve), ...], ...]}"""
    data = Path(path).read_bytes()
    if data.startswith(b"PK\x03\x04"):
        raise OutlineError(
            "TH070", "outline JSON file is a ZIP archive; "
                     "extract the canonical JSON (spec 1.1.2) "
                     "and pass that file to --outline-json")
    # Other wrong-file picks (compiler140): a UTF-16 JSON
    # saved by a Windows editor drew a bare decode error,
    # and a PNG/PDF a bare position.  Acceptance is
    # unchanged -- these still fail TH070.
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        raise OutlineError(
            "TH070", "outline JSON file looks like UTF-16/32 "
                     "text; re-save it as UTF-8 -- "
                     "--outline-json takes canonical JSON "
                     "(spec 1.1.2) in UTF-8")
    if data.startswith(b"\x89PNG"):
        raise OutlineError(
            "TH070", "outline JSON file is a PNG image; "
                     "--outline-json takes canonical JSON "
                     "(spec 1.1.2), not a rendered glyph")
    if data.startswith(b"%PDF-"):
        raise OutlineError(
            "TH070", "outline JSON file is a PDF; "
                     "--outline-json takes canonical JSON "
                     "(spec 1.1.2)")
    kind = _wrong_file_kind(data[:16])
    if kind:
        raise OutlineError(
            "TH070", f"outline JSON file is {kind}; "
                     "--outline-json takes canonical JSON "
                     "(spec 1.1.2)")
    # lstrip() copied the whole (possibly multi-MB) file to
    # inspect its first non-space byte; only a leading
    # BOM/whitespace byte can change that byte, so the copy
    # is made only then (compiler140, result identical).
    if data[:1] == b"<" or (
            data[:1] in b"\xef\xbb\xbf \t\r\n"
            and data.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] == b"<"):
        raise OutlineError(
            "TH070", "outline JSON file looks like XML/SVG "
                     "text; --outline-json takes canonical "
                     'JSON: {"unitsPerEm": 2048, '
                     '"glyphs": {...}}')
    if data[:4] in _SFNT_MAGICS and not _is_json_text(data):
        # The two outline inputs swapped is a common slip; a
        # bare "not valid UTF-8" decode error does not say so.
        # _is_json_text keeps a bare JSON scalar file ("true",
        # whose first four bytes are also an sfnt version)
        # from being misreported as a font (compiler139).
        raise OutlineError(
            "TH070", "outline JSON file looks like a font binary "
                     f"(sfnt version {data[:4]!r}); --outline-json "
                     "takes canonical JSON (spec 1.1.2), a "
                     "TrueType font goes to --outline-font")
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]  # one BOM, as in TrueSharp sources
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise OutlineError("TH070",
                           f"outline JSON is not valid UTF-8: {e}")
    # isspace() stops at the first non-space character;
    # strip() would copy a multi-MB document to answer
    # the same question (compiler140).
    if not text or text.isspace():
        raise OutlineError(
            "TH070", "outline JSON is malformed: file is "
                     "empty; expected "
                     '{"unitsPerEm": 2048, "glyphs": {...}}')
    try:
        raw = json.loads(text, object_pairs_hook=_Obj,
                         parse_constant=_reject_json_constant)
    except json.JSONDecodeError as e:
        raise OutlineError(
            "TH070", f"outline JSON is malformed: {e}"
                     f"{_json_syntax_hint(text, e)}")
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
    top = _obj_dict(
        raw, "outline JSON",
        hint='; expected {"unitsPerEm": 2048, "glyphs": {...}}')
    if set(top) != {"unitsPerEm", "glyphs"}:
        # An exporter metadata field (version, name, ...)
        # is removed, not renamed (compiler140).
        top_extra = set(top) - {"unitsPerEm", "glyphs"}
        # Exporter metadata / table fields beside the
        # two canonical ones (compiler149) drew only
        # the generic remove-the-extra text, and
        # glyphNames/units were mis-suggested as the
        # rename that would replace/duplicate a field
        # already present.
        extra = ("; there is no glyphOrder field -- "
                 "remove it; only unitsPerEm and glyphs "
                 "belong here"
                 if top_extra == {"glyphOrder"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; glyphNames is a name list, not "
                 "the glyph items -- remove it; only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra == {"glyphNames"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; exporter metadata is not part "
                 "of outline JSON -- remove the "
                 "field(s); only unitsPerEm and "
                 "glyphs belong here"
                 if top_extra and top_extra <= {
                     "version", "format", "name",
                     "familyName", "fontName",
                     "metadata", "source", "generator",
                     "created", "modified", "copyright",
                     "license", "author", "vendor",
                     "order",
                     # compiler150: further exporter
                     # metadata/name-list fields drew
                     # only the generic text.
                     "font", "family", "schema", "spec",
                     "comment", "notes", "description",
                     "designer", "manufacturer",
                     "createdAt", "updatedAt",
                     "sourceFile", "sourceFont",
                     "inputFont", "outlineFont",
                     "names", "glyphIds", "glyphMap",
                     "charMap",
                     # compiler151.
                     "fontFamily", "styleName",
                     "underline", "strikeout",
                     "superscript", "subscript",
                     "embed", "specimen", "foundry",
                     "designerName",
                     "manufacturerName",
                     "previewText", "pangram",
                     "corpus", "preset", "template",
                     # compiler152.
                     "italicAngle",
                     "underlinePosition",
                     "underlineThickness",
                     "strikeoutPosition",
                     "strikeoutSize", "macStyle",
                     "fsSelection", "headFlags"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; kerning/anchors/layers/tables "
                 "are not part of outline JSON -- "
                 "remove the field(s); only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra and top_extra <= {
                     "kerning", "anchors", "layers",
                     "masters", "components", "cmap",
                     "post", "head", "OS2",
                     # compiler150.
                     "kerningPairs", "ligatures",
                     "tables",
                     # compiler151.
                     "kernTable", "listTables",
                     "showTables", "layers",
                     "masters", "onlyGlyphs",
                     "retainGlyphs", "pruneGlyphs",
                     "stripNames", "brotli",
                     "zopfli",
                     # compiler152.
                     "kerningTable", "gposKerning",
                     "kernFeature", "legacyCmap",
                     "symbolCmap", "unicodeCmap",
                     "cmapFormat", "postFormat",
                     "nameIds", "nameLegacy",
                     "nameLanguages", "layoutScripts",
                     "notdefGlyph", "notdefOutline",
                     "recommendedGlyphs",
                     "noLayoutClosure",
                     "passthroughTables", "dropTables",
                     "desubroutinize", "retainGids",
                     "recalcBounds", "recalcTimestamp",
                     "featureFile", "fea", "feaFile",
                     "featuresFile", "glyphClasses",
                     "lookups", "markClasses",
                     "frac"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; metrics are not part of "
                 "outline JSON -- set them in the "
                 "source (metrics()) and remove the "
                 "field; only unitsPerEm and glyphs "
                 "belong here"
                 if top_extra and top_extra <= {
                     "advanceWidth",
                     # compiler150.
                     "advanceWidths", "ascender",
                     "descender", "capHeight",
                     "xHeight", "metrics",
                     # compiler152.
                     "typoMetrics", "useTypoMetrics",
                     "winMetrics", "averageWidth",
                     "avgWidth"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; counts are derived from the "
                 "glyphs and are not part of outline "
                 "JSON -- remove the field(s); only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra and top_extra <= {
                     "glyphCount", "numGlyphs",
                     "contourCount", "pointCount"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; unitsPerEm is fixed at 2048 "
                 "and coordinates are not rescaled -- "
                 "remove the field(s); only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra and top_extra <= {
                     "emSize", "ppem", "dpi",
                     "resolution", "scale", "transform",
                     "matrix",
                     # compiler151.
                     "grid", "snap", "rounding",
                     "tolerance", "threshold",
                     "level"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; hints/instructions come from "
                 "the source, not outline JSON -- "
                 "remove the field(s); only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra and top_extra <= {
                     "hinting", "instructions", "hints",
                     # compiler151.
                     "hintingEngine", "interpreter",
                     "antialias", "rasterize",
                     "proof",
                     # compiler152: rendering fields.
                     "gamma", "contrast", "lcd",
                     "subpixelRendering",
                     "grayscaleRendering",
                     "cleartypeRendering",
                     "fontSmoothing",
                     "textRendering",
                     "stemDarkening", "embolden",
                     "hintingLevel"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; layout/CSS/variation/script "
                 "fields are not part of outline JSON "
                 "-- remove the field(s); only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra and top_extra <= {
                     # compiler153.
                     "liga", "dlig", "clig", "hlig", "smcp", "c2sc",
                     "onum", "lnum", "tnum", "pnum", "salt", "ss01",
                     "cv01", "zero", "ordn", "sups", "subs", "sinf",
                     "numr", "dnom", "calt", "locl", "ccmp", "mark",
                     "mkmk", "vert", "vrt2", "fwid", "hwid", "palt",
                     "fontFeatureSettings", "fontVariationSettings",
                     "fontOpticalSizing", "fontKerning",
                     "fontVariant", "fontVariantLigatures",
                     "fontVariantNumeric", "fontVariantCaps",
                     "fontVariantPosition", "fontVariantEastAsian",
                     "fontStretch", "fontWeight", "fontStyle",
                     "fontDisplay", "fontSynthesis",
                     "fontLanguageOverride", "fontPalette",
                     "letterSpacing", "wordSpacing", "textTransform",
                     "wght", "wdth", "opsz", "slnt", "ital", "GRAD",
                     "grad", "greek", "cyrillic", "arabic", "hebrew",
                     "devanagari", "thai", "hangul", "kana", "han",
                     "latin", "armenian", "georgian", "ethiopic",
                     "cherokee", "bengali", "tamil", "telugu",
                     "kannada", "malayalam", "gujarati", "gurmukhi",
                     # compiler154.
                     "aalt", "abvf", "abvs", "afrc", "akhn", "blwf",
                     "blws", "case", "chws", "cjct", "cpct", "cpsp",
                     "dist", "drcs", "expt", "haln", "halt", "hist",
                     "hojo", "jalt", "jp04", "jp78", "jp83", "jp90",
                     "ljmo", "nalt", "nlck", "nukt", "pref", "pres",
                     "pstf", "pwid", "qwid", "rand", "rphf", "tjmo",
                     "twid", "unic", "valt", "vatu", "vchw", "vhal",
                     "vjmo", "vkrn", "vpal", "XTRA", "XOPQ", "YOPQ",
                     "YTLC", "YTUC", "YTAS", "YTDE", "YTFI", "xtra",
                     "xopq", "yopq", "ytlc", "ytuc", "ytas", "ytde",
                     "ytfi", "en", "ja", "zh", "ko", "de", "fr", "es",
                     "it", "pt", "ru", "hiragana", "katakana", "kanji",
                     "cjk", "digits", "letters", "punctuation",
                     "direction", "writingMode", "hyphens", "tabSize",
                     "textAlign", "verticalAlign", "overflowWrap",
                     "wordBreak", "lineBreak", "rubyPosition",
                     # compiler155.
                     "latn", "cyrl", "grek", "arab", "hebr", "hani",
                     "hira", "hang", "deva", "beng", "taml", "telu",
                     "knda", "mlym", "gujr", "guru", "armn", "geor",
                     "cher", "ethi", "laoo", "khmr", "mymr", "sinh",
                     "orya", "mong", "tibt", "yiii", "bopo", "zyyy",
                     "zinh", "abvm", "blwm", "cswh", "curs", "dtls",
                     "flac", "half", "isol", "medi", "fina", "med2",
                     "fin2", "fin3", "rclt", "rlig", "rtla", "rtlm",
                     "ssty", "stch", "titl", "trad", "rvrn",
                     "textIndent", "textOverflow", "whiteSpace",
                     "textDecoration", "textShadow", "textJustify",
                     "textOrientation", "unicodeBidi",
                     "initialLetter", "hangingPunctuation",
                     "textSpacingTrim", "overflow", "basicLatin",
                     "latin1", "latinExtended", "generalPunctuation",
                     "currencySymbols", "mathematicalOperators",
                     "arrows", "dingbats", "emoticons",
                     "pictographs", "SOFT", "WONK", "CASL", "CRSV",
                     "MONO", "soft", "wonk", "casl", "crsv", "mono",
                     # compiler156.
                     "adlm", "aghb", "ahom", "armi", "avst", "bali",
                     "bamu", "bass", "batk", "bhks", "brah", "brai",
                     "bugi", "buhd", "cakm", "cans", "cari", "cham",
                     "chrs", "copt", "cpmn", "cprt", "diak", "dogr",
                     "dsrt", "dupl", "egyp", "elba", "elym", "glag",
                     "gong", "gonm", "goth", "gran", "hano", "hatr",
                     "c2pc", "falt", "hkna", "lfbd", "ltra", "ltrm",
                     "mset", "opbd", "ornm", "pcap", "rkrf", "rtbd",
                     "ruby", "swsh", "tnam", "vkna", "lineClamp",
                     "textWrap", "textWrapMode", "textWrapStyle",
                     "textSizeAdjust", "textAutospace", "textBox",
                     "textBoxTrim", "textBoxEdge", "textEmphasis",
                     "rubyAlign", "textSpacing", "textUnderlineOffset",
                     "letterlikeSymbols", "numberForms",
                     "miscellaneousSymbols", "miscellaneousTechnical",
                     "controlPictures", "enclosedAlphanumerics",
                     "boxDrawing", "blockElements", "geometricShapes",
                     "braillePatterns", "FILL", "ROND", "BNCE", "INFM",
                     "SPAC", "fill", "rond", "bnce", "infm", "spac",
                     # compiler157.
                     "hluw", "hmng", "hmnp", "hrkt", "hung", "java",
                     "kali", "khar", "khoj", "kits", "kthi", "lana",
                     "lepc", "limb", "lina", "linb", "lisu", "lyci",
                     "lydi", "mahj", "maka", "mand", "mani", "marc",
                     "mend", "merc", "mero", "modi", "mroo", "mtei",
                     "mult", "narb", "nbat", "nkoo", "nshu", "ogam",
                     "mgrk", "ss02", "ss03", "ss04", "ss05", "ss06",
                     "ss07", "ss08", "ss09", "ss10", "cv02", "cv03",
                     "cv04", "cv05", "cv06", "cv07",
                     "textDecorationLine", "textDecorationColor",
                     "textDecorationStyle", "textDecorationThickness",
                     "textUnderlinePosition", "textEmphasisPosition",
                     "textEmphasisColor", "textEmphasisStyle",
                     "rubyOverhang", "overflowX", "overflowY",
                     "wordWrap", "textAlignLast", "lao", "tibetan",
                     "myanmar", "bopomofo", "kanbun", "enclosedCjk",
                     "cjkSymbols", "halfwidthForms", "fullwidthForms",
                     "verticalForms", "HEXP", "SERE", "SERF", "SRIF",
                     "VROT", "hexp", "sere", "serf", "srif", "vrot",
                     # compiler158.
                     "geok", "newa", "olch", "orkh", "osge", "osma",
                     "palm", "pauc", "perm", "phag", "phlp", "phnx",
                     "plrd", "prti", "rjng", "runr", "samr", "sarb",
                     "saur", "sgnw", "shaw", "sind", "sora", "sund",
                     "sylo", "syrc", "tagb", "tale", "talu", "tang",
                     "tavt", "tfng", "thaa", "tirh", "tnsa", "ugaa",
                     "ss11", "ss12", "ss13", "ss14", "ss15", "ss16",
                     "ss17", "ss18", "cv08", "cv09", "cv10", "cv11",
                     "cv12", "cv13", "cv14", "cv15", "textUnderline", "textEmphasisSkip",
                     "textEmphasisSkipInk", "overflowAnchor", "overflowBlock", "overflowInline", "hyphenateCharacter", "whiteSpaceCollapse",
                     "textCombineUpright", "rubyMerge", "fontVariantAlternates", "mongolian", "sinhala", "oriya",
                     "cjkUnified", "combiningDiacritical", "superscripts", "subscripts", "smallFormVariants", "arabicPresentation",
                     "runic", "EDPT", "EHLT", "XROT", "YROT", "ZROT",
                     "BLED", "SCAN", "edpt", "ehlt", "xrot", "yrot",
                     "zrot", "bled", "scan",
                     # compiler159.
                     "vith", "wara", "wcho", "xpeo", "xsux", "zanb",
                     "zzzz", "olck", "tglg", "vaii", "byzm", "dev2",
                     "mym2", "syre", "syrj", "syrn", "kawi", "nagm",
                     "ss19", "ss20", "cv16", "cv17", "cv18", "cv19",
                     "cv20", "cv21", "cv22", "cv23", "cv24", "cv25",
                     "cv26", "cv27", "cv28", "cv29", "cfar", "psts",
                     "rjmo", "textKashidaSpace", "fontVariantEmoji", "fontWidth", "textDecorationSkip", "textDecorationSkipInk",
                     "textJustifyTrim", "fontSynthesisWeight", "fontSynthesisStyle", "fontSynthesisSmallCaps", "fontSynthesisPosition", "hyphenateLimitChars",
                     "canadianSyllabics", "ogham", "hanunoo", "buhid", "tagbanwa", "khmer",
                     "limbu", "taiLe", "linearB", "ugaritic", "shavian", "osmanya",
                     "cypriot", "braille", "buginese", "coptic", "glagolitic", "tifinagh",
                     "sylotiNagari", "oldPersian", "kharoshthi", "balinese", "cuneiform", "phoenician",
                     "phagsPa", "linearA", "egyptianHieroglyphs", "anatolianHieroglyphs", "imperialAramaic", "palmyrene",
                     "nabataean", "hatran",
                     # compiler160.
                     "aran", "cyrs", "dolo", "mro", "nko", "phlv", "qaac",
                     "qaai", "rohg", "shui", "soyo", "tagl", "takr", "toto",
                     "ugar", "vai", "zmth", "zsym", "hngl", "pkna", "smpl",
                     "vrtr", "cv30", "cv31", "cv32", "cv33", "cv34", "cv35",
                     "cv36", "cv37", "cv38", "cv39", "cv40", "cv41", "cv42",
                     "cv43", "cv44", "cv45", "hyphenateLimitZone",
                     "hyphenateLimitLines", "hyphenateLimitLast",
                     "fontSizeAdjust", "samaritan", "mandaic", "syriac",
                     "thaana", "tagalog", "cypriotSyllabary", "oldItalic",
                     "gothic", "deseret", "avestan", "inscriptionalPahlavi",
                     "inscriptionalParthian", "javanese", "kaithi", "lepcha",
                     "olChiki", "rejang", "saurashtra", "sundanese",
                     "taiTham", "taiViet", "batak", "brahmi", "chakma",
                     "meroiticCursive", "meroiticHieroglyphs", "miao",
                     "sharada", "soraSompeng", "bamum", "bassaVah",
                     "caucasianAlbanian", "duployan", "elbasan", "grantha",
                     "pahawHmong", "pauCinHau", "psalterPahlavi",
                     # compiler161.
                     "bng2", "diac", "gujr2", "han2", "lao2", "mcre",
                     "mly2", "mro2", "nko2", "shrd", "vai2", "cv46",
                     "cv47", "cv48", "cv49", "cv50", "cv51", "cv52",
                     "cv53", "cv54", "cv55", "cv56", "cv57", "cv58",
                     "cv59", "cv60", "cv61", "fontVariantMath",
                     "textAnchor", "dominantBaseline",
                     "alignmentBaseline", "baselineShift",
                     "glyphOrientationHorizontal",
                     "glyphOrientationVertical", "linearBSyllabary",
                     "linearBIdeograms", "aegeanNumbers",
                     "ancientGreekNumbers", "ancientSymbols",
                     "phaistosDisc", "lycian", "lydian", "carian",
                     "oldSouthArabian", "oldNorthArabian",
                     "manichaean", "oldTurkic", "oldHungarian",
                     "hanifiRohingya", "rumiNumeralSymbols", "yezidi",
                     "arabicExtendedB", "devanagariExtendedA",
                     "znamennyMusicalNotation", "cyproMinoan",
                     "oldUyghur", "tangut", "tangutComponents",
                     "khitanSmallScript", "nushu",
                     "shorthandFormatControls", "znamenny",
                     "musicalSymbols", "ancientGreekMusicalNotation",
                     "byzantineMusicalSymbols", "countingRodNumerals",
                     "mathematicalAlphanumericSymbols", "mahjongTiles",
                     "dominoTiles", "playingCards",
                     "enclosedAlphanumericSupplement",
                     "enclosedIdeographicSupplement",
                     "miscellaneousSymbolsAndPictographs",
                     "transportAndMapSymbols", "alchemicalSymbols",
                     "geometricShapesExtended", "supplementalArrowsC",
                     "supplementalSymbolsAndPictographs",
                     "chessSymbols", "symbolsAndPictographsExtendedA",
                     # compiler162.
                     "latf", "latg", "cv62", "cv63", "cv64", "cv65",
                     "cv66", "cv67", "cv68", "cv69", "cv70", "cv71",
                     "cv72", "cv73", "cv74", "cv75", "cv76", "cv77",
                     "latin1Supplement", "latinExtendedA",
                     "latinExtendedB", "ipaExtensions",
                     "spacingModifierLetters",
                     "combiningDiacriticalMarks", "greekAndCoptic",
                     "cyrillicSupplement", "arabicSupplement",
                     "syriacSupplement", "arabicExtendedA",
                     "hangulJamo", "ethiopicSupplement",
                     "canadianAboriginalSyllabics", "newTaiLue",
                     "combiningDiacriticalMarksExtended",
                     "cyrillicExtendedB", "georgianExtended",
                     "sundaneseSupplement", "vedicExtensions",
                     "phoneticExtensions",
                     "phoneticExtensionsSupplement",
                     "combiningDiacriticalMarksSupplement",
                     "latinExtendedAdditional", "greekExtended",
                     "superscriptsAndSubscripts",
                     "combiningDiacriticalMarksForSymbols",
                     "opticalCharacterRecognition",
                     "miscellaneousMathematicalSymbolsA",
                     "supplementalArrowsA", "supplementalArrowsB",
                     "miscellaneousMathematicalSymbolsB",
                     "supplementalMathematicalOperators",
                     "miscellaneousSymbolsAndArrows", "latinExtendedC",
                     "georgianSupplement", "ethiopicExtended",
                     "cyrillicExtendedA", "supplementalPunctuation",
                     "cjkRadicalsSupplement", "kangxiRadicals",
                     "ideographicDescriptionCharacters",
                     "cjkSymbolsAndPunctuation",
                     "hangulCompatibilityJamo", "bopomofoExtended",
                     "cjkStrokes", "katakanaPhoneticExtensions",
                     "enclosedCjkLettersAndMonths", "cjkCompatibility",
                     "cjkUnifiedIdeographsExtensionA",
                     "yijingHexagramSymbols", "cjkUnifiedIdeographs",
                     "yiSyllables", "yiRadicals",
                     "modifierToneLetters", "latinExtendedD",
                     "commonIndicNumberForms", "devanagariExtended",
                     "kayahLi", "hangulJamoExtendedA",
                     "myanmarExtendedB", "myanmarExtendedA",
                     # compiler163.
                     "cv78", "cv79", "cv80", "cv81", "cv82", "cv83",
                     "cv84", "cv85", "cv86", "cv87", "cv88", "cv89",
                     "cv90", "cv91", "cv92", "cv93", "cv94", "cv95",
                     "cv96", "cv97", "cv98", "cv99", "latinExtendedE",
                     "cherokeeSupplement", "meeteiMayek",
                     "hangulSyllables", "hangulJamoExtendedB",
                     "highSurrogates", "highPrivateUseSurrogates",
                     "lowSurrogates", "privateUseArea",
                     "cjkCompatibilityIdeographs",
                     "alphabeticPresentationForms",
                     "arabicPresentationFormsA", "variationSelectors",
                     "combiningHalfMarks", "cjkCompatibilityForms",
                     "arabicPresentationFormsB",
                     "halfwidthAndFullwidthForms", "specials",
                     "copticEpactNumbers", "oldPermic", "osage",
                     "vithkuqi", "latinExtendedF", "latinExtendedG",
                     "sidetic", "arabicExtendedC", "oldSogdian", "sogdian",
                     "elymaic", "mahajani", "sinhalaArchaicNumbers",
                     "khojki", "multani", "khudawadi", "tirhuta",
                     "siddham", "mongolianSupplement", "takri",
                     "myanmarExtendedC", "dogra", "warangCiti",
                     "divesAkuru", "nandinagari", "zanabazarSquare",
                     "soyombo", "canadianAboriginalSyllabicsExtendedA",
                     "masaramGondi", "gunjalaGondi", "makasar",
                     "kaktovikNumerals", "lisuSupplement",
                     "tamilSupplement", "cuneiformNumbersAndPunctuation",
                     "earlyDynasticCuneiform", "bamumSupplement", "tangsa",
                     "medefaidrin", "ideographicSymbolsAndPunctuation",
                     # compiler164.
                     "gara", "gukh", "krai", "onao", "sunw", "todr",
                     "tutg", "sidt", "bhaiksuki", "marchen",
                     "khmerSymbols", "ethiopicExtendedA",
                     "meeteiMayekExtensions",
                     "cjkUnifiedIdeographsExtensionB",
                     "cjkUnifiedIdeographsExtensionC",
                     "cjkUnifiedIdeographsExtensionD",
                     "cjkUnifiedIdeographsExtensionE",
                     "cjkUnifiedIdeographsExtensionF",
                     "cjkUnifiedIdeographsExtensionG",
                     "cjkUnifiedIdeographsExtensionH",
                     "cjkUnifiedIdeographsExtensionI",
                     "cjkCompatibilityIdeographsSupplement", "tags",
                     "variationSelectorsSupplement",
                     "supplementaryPrivateUseAreaA",
                     "supplementaryPrivateUseAreaB",
                     "symbolsForLegacyComputing",
                     "symbolsForLegacyComputingSupplement",
                     "ornamentalDingbats", "nagMundari", "kiratRai",
                     "gurungKhema", "olOnal", "sunuwar", "todhri", "garay",
                     "tuluTigalari", "egyptianHieroglyphsFormatControls",
                     "kanaSupplement", "kanaExtendedA", "kanaExtendedB",
                     "smallKanaExtension", "cyrillicExtendedC",
                     "arabicMathematicalAlphabeticSymbols", "wancho",
                     "mendeKikakui", "adlam", "chorasmian", "signwriting",
                     "latinExtendedH", "cyrillicExtendedD",
                     "arabicExtendedD", "devanagariExtendedB",
                     "myanmarExtendedD", "cjkUnifiedIdeographsExtensionJ",
                     "tangutSupplement", "nushuSupplement",
                     "miscellaneousSymbolsSupplement",
                     "geometricShapesSupplement", "supplementalArrowsD",
                     "miscellaneousMathematicalSymbolsC",
                     "combiningDiacriticalMarksExtendedB",
                     "canadianAboriginalSyllabicsExtendedB",
                     "runicSupplement", "oghamSupplement",
                     "tifinaghSupplement", "copticSupplement",
                     "glagoliticSupplement", "cuneiformSupplement",
                     "egyptianHieroglyphsSupplement", "linearASupplement",
                     "braillePatternsSupplement",
                     "musicalSymbolsSupplement", "chessSupplement",
                     "hiraganaExtended", "katakanaExtended",
                     "bopomofoExtendedB", "yiSyllablesSupplement",
                     "vaiExtended", "chamExtended",
                     # compiler165.
                     "jpn", "kor", "zho", "ara", "urd", "fas",
                     "hin", "ben", "tam", "kan", "mal", "guj",
                     "pan", "ori", "asm", "mar", "mya", "khm",
                     "tha", "vie", "ind", "msa", "spa", "ita",
                     "por", "nld", "rus", "ukr", "bul", "srp",
                     "hrv", "slv", "ces", "slk", "hun", "tur",
                     "yid", "amh", "tir", "som", "hau", "yor",
                     "ibo", "swa", "zul", "xho", "afr", "eus",
                     "cat", "glg", "cym", "gle", "isl", "est",
                     "lav", "lit", "fin", "swe", "dan", "nor",
                     "fao", "mlt", "sqi", "kaz", "kir", "tgk",
                     "uzb", "tuk", "aze", "tat", "bak", "ava",
                     "lez", "dar", "inh", "kbd", "ady", "abk",
                     "oss", "tgl",
                     # compiler166.
                     "en-us", "en-gb", "ja-jp", "ko-kr", "zh-cn", "zh-tw",
                     "ar-eg", "ar-sa", "ur-pk", "fa-ir", "hi-in", "bn-in",
                     "ta-in", "te-in", "kn-in", "ml-in", "gu-in", "pa-in",
                     "mr-in", "my-mm", "km-kh", "th-th", "vi-vn", "id-id",
                     "ms-my", "es-es", "es-mx", "it-it", "pt-pt", "pt-br",
                     "nl-nl", "ru-ru", "uk-ua", "bg-bg", "sr-rs", "hr-hr",
                     "sl-si", "cs-cz", "sk-sk", "hu-hu", "tr-tr", "am-et",
                     "so-so", "ha-ng", "yo-ng", "ig-ng", "sw-ke", "zu-za",
                     "xh-za", "af-za", "eu-es", "ca-es", "gl-es", "cy-gb",
                     "ga-ie", "is-is", "et-ee", "lv-lv", "lt-lt", "fi-fi",
                     "sv-se", "da-dk", "nb-no", "nn-no", "fo-fo", "mt-mt",
                     "sq-al", "kk-kz", "ky-kg", "tg-tj", "uz-uz", "tk-tm",
                     "az-az", "tt-ru", "fil-ph", "el-gr", "pl-pl", "ro-ro",
                     "de-de", "fr-fr",
                     # compiler167.
                     "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua", "th",
                     "vn", "ph", "mm", "kh", "la", "mn", "np", "bt", "bd",
                     "pk", "lk", "af", "ir", "iq", "tr", "eg", "ng", "ke",
                     "et", "gh", "ma", "dz", "tn", "sd", "ao", "zm", "zw",
                     "mz", "cm", "ug", "tz", "sn", "ml", "bf", "ne", "td",
                     "so", "er", "dj", "mr", "ga", "cg", "bw", "na", "ls",
                     "sz", "il", "sa", "ae", "qa", "kw", "om", "bh", "jo",
                     "lb", "sy", "ye", "ps", "uz", "kz", "kg", "tj", "tm",
                     "az", "ge", "am", "by", "md", "rs", "hr", "ba",
                     # compiler168.
                     "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe",
                     "bo", "py", "uy", "gt", "cu", "do", "pa", "cr", "sv",
                     "ni", "hn", "jm", "ht", "tt", "bs", "bz", "gy", "sr",
                     "at", "be", "bg", "cy", "cz", "dk", "ee", "fi", "gr",
                     "hu", "lv", "lt", "lu", "mt", "nl", "pl", "ro", "sk",
                     "si", "ag", "dm", "gd", "is", "kn", "mk", "ad", "mc",
                     "lc", "sm", "va", "vc", "gi", "je", "gg", "im", "ax",
                     "sj", "gl", "bb", "vi", "gu", "mp", "as", "um", "fk",
                     "vg", "ky", "tc", "bm", "ai", "aw", "cw", "sx",

                     # compiler169.
                     "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                     "ci", "cv", "cx", "eh", "fj", "fm", "gf", "gm", "gn",
                     "gp", "gq", "gs", "gw", "hm", "id", "io", "ki", "km",
                     "kp", "lr", "ly", "mf", "mg", "mh", "mq", "ms", "mu",
                     "mv", "mw", "nc", "nf", "nr", "nu", "pf", "pg", "pm",
                     "pn", "pw", "re", "rw", "sb", "sc", "sh", "sl", "ss",
                     "tf", "tg", "tk", "tl", "to", "tv", "vu", "wf", "ws",
                     "yt", "za", "uk", "eu", "su", "tp", "yu", "cs", "dd",
                     "fx", "an", "zr", "bu", "hv", "rh", "nt", "pc",
                     # compiler170.
                     "aa", "ab", "ak", "av", "ay", "da", "dv", "eo", "fa", 
                     "ff", "fy", "gv", "ha", "hi", "ho", "hy", "hz", "ia", 
                     "ig", "ii", "ik", "iu", "jv", "ka", "kj", "kk", "kl", 
                     "ks", "ku", "kv", "lg", "ln", "lo", "mi", "nb", "nd", 
                     "nn", "nv", "ny", "oc", "oj", "or", "os", "pi", "rm", 
                     "rn", "sq", "sw", "ta", "te", "ti", "ts", "ty", "ur", 
                     "vo", "wa", "wo", "xh", "yi", "yo", "zu", "usd", "eur", 
                     "jpy", "gbp", "aud", "cad", "chf", "cny", "hkd", "nzd", "sek", 
                     "krw", "sgd", "nok", "mxn", "inr", "rub", "brl", "zar",
                     # compiler171.
                     "aed", "afn", "ang", "aoa", "ars", "awg", "azn", "bam", "bbd",
                     "bdt", "bgn", "bhd", "bif", "bnd", "bob", "bsd", "btn", "bwp",
                     "byn", "bzd", "cdf", "clf", "cop", "crc", "cup", "cve", "czk",
                     "djf", "dkk", "dop", "dzd", "etb", "fjd", "fkp", "ghs", "gip",
                     "gnf", "gtq", "gyd", "htg", "huf", "idr", "ils", "iqd", "irr",
                     "isk", "kes", "kgs", "khr", "kmf", "kpw", "kwd", "kyd", "kzt",
                     "lak", "lkr", "lrd", "lsl", "lyd", "mga", "mmk", "mnt", "mru",
                     "mur", "mvr", "mwk", "myr", "mzn", "nad", "ngn", "nio", "npr",
                     "omr", "pab", "pen", "pgk", "pkr", "pln", "pyg", "qar",
                     # compiler172.
                     "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                     "srd", "ssp", "stn", "syp", "szl", "thb", "tjs", "tmt", "tnd",
                     "top", "try", "ttd", "twd", "tzs", "uah", "ugx", "uyu", "uzs",
                     "vnd", "vuv", "wst", "xaf", "xcd", "xof", "xpf", "yer", "zmw",
                     "zwg", "zwl", "btc", "eth", "xrp", "ada", "doge", "dot", "matic",
                     "ltc", "bch", "xlm", "algo", "vet", "sol", "trx", "etc", "xmr",
                     "comp", "aave", "atom", "neo", "xtz", "cake", "uni", "link", "avax",
                     "near", "ftm", "sand", "mana", "gala", "ape", "shib", "cro", "hbar",
                     "theta", "kcs", "okb", "leo", "qnt", "icp", "grt", "snx",
                     # compiler173.
                     "bnb", "usdt", "usdc", "dai", "busd", "wbtc", "steth", "ton", "sui",
                     "apt", "arb", "op", "inj", "sei", "tia", "jup", "pyth", "wld",
                     "pepe", "floki", "bonk", "wif", "rndr", "fet", "agix", "ocean", "gmx",
                     "dydx", "ldo", "rpl", "crv", "cvx", "bal", "sushi", "yfi", "zrx",
                     "bat", "enj", "chz", "hot", "zil", "icx", "ont", "qtum", "waves",
                     "dash", "zec", "dcr", "ksm", "mina", "flow", "egld", "klay", "kaia",
                     "hnt", "stx", "imx", "axs", "gmt", "blur", "lrc", "omg", "knc",
                     "ren", "uma", "storj", "audio", "tfuel", "iota", "miota", "nano", "xno",
                     "ban", "iost", "harmony", "celo", "kava", "scrt", "secret", "osmo",
                     # compiler174.
                     "popcat", "fartcoin", "brett", "manta", "ethfi", "ena", "ondo", "pendle", "jto",
                     "ray", "drift", "kmno", "zeta", "kas", "tao", "virtual", "ai16z", "griffain",
                     "zerebro", "swarms", "arc", "trump", "melania", "libra", "vine", "jelly", "spx",
                     "giga", "fwog", "sigma", "mochi", "neiro", "turbo", "ponke", "tremp", "maga",
                     "wojak", "chad", "bera", "sonic", "eclipse", "fuel", "scroll", "linea", "zk",
                     "strk", "blast", "taiko", "metis", "gno", "fxs", "eigen", "ezeth", "hype",
                     "aevo", "vrtx", "meteora", "marginfi", "solend", "lifinity", "sharky", "mkr", "weth",
                     "wsteth", "cbeth", "reth", "sfrxeth", "ankr", "beth", "stmatic", "maticx", "xai",
                     "beam", "ilv", "ket", "memecoin", "spx6900", "retardio", "kekius", "maximus",
                     # compiler175.
                     "slerf", "myro", "samo", "wen", "sloth", "michi", "bome", "billy", "mini",
                     "aixbt", "vvaifu", "alch", "cookie", "eliza", "sekoia", "nos", "geod", "dimo",
                     "peaq", "degen", "lisk", "puffer", "rseth", "swell", "sweth", "karak", "babylon",
                     "bbn", "lombard", "lbtc", "solv", "orderly", "bluefin", "perp", "gns", "kwenta",
                     "synthetix", "rabbitx", "ssv", "diva", "obol", "swise", "mpl", "centrifuge", "goldfinch",
                     "gfi", "truefi", "tru", "polytrade", "hifi", "propy", "landshare", "clearpool", "cpool",
                     "pixels", "pixel", "bigtime", "xpla", "wemix", "myria", "uos", "ghst", "pyr",
                     "sidus", "atlas", "polis", "aurory", "aury", "genopets", "gene", "walken", "wlkn",
                     "sweat", "looks", "x2y2", "sudoswap", "sudo", "bend", "nftfi", "paraspace",
                     # compiler176.
                     "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                     "gearbox", "gear", "ageur", "lista", "venus", "xvs",
                     "alpaca", "bifi", "aura", "fpis", "temple", "ohm",
                     "klima", "torn", "railgun", "rail", "aztec", "penumbra",
                     "namada", "nam", "aleo", "zen", "rvn", "dgb", "vtc",
                     "grs", "nmc", "ppc", "xpm", "ftc", "rdd", "sys",
                     "strax", "ark", "xrd", "kda", "erg", "core", "fuse",
                     "glmr", "movr", "astr", "aca", "kar", "bnc", "khala",
                     "ogn", "clv", "para", "ztg", "intr", "kint", "air",
                     "lfnt", "phoenix", "openbook", "srm", "step", "cope",
                     "fida", "shdw", "honey", "natix", "wxm", "slc", "gst",
                     "media", "prtcl", "morpho", "moonwell", "well",
                     "seamless", "seam", "extra", "alb"}
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "; remove the extra field(s) -- only "
                 "unitsPerEm and glyphs belong here"
                 if top_extra
                 and not {"unitsPerEm", "glyphs"} - set(top)
                 else "")
        raise OutlineError(
            "TH070", "outline JSON must have exactly the fields "
                     "unitsPerEm and glyphs (spec 1.1.2); got "
                     f"{sorted(top)}"
                     + _field_detail(set(top),
                                     {"unitsPerEm", "glyphs"})
                     + extra)
    upem = top["unitsPerEm"]
    if not _is_int(upem):
        hint = ""
        if isinstance(upem, str) and upem.strip() == "2048":
            hint = "; write 2048 without quotes"
        elif isinstance(upem, str) and re.fullmatch(
                r"2[,_ ]?048\s*(?:px|pt|funits?)?",
                upem.strip()):
            hint = ("; write 2048 without quotes, separators, "
                    "or a unit")
        elif isinstance(upem, str) and \
                upem.strip() in ("2048.0", "2048.00"):
            hint = ("; write 2048 without a decimal point "
                    "or quotes")
        elif isinstance(upem, float) and upem == 2048:
            hint = "; write 2048 without a decimal point"
        elif isinstance(upem, bool) or upem is None \
                or isinstance(upem, (list, _Obj)):
            hint = "; write the integer 2048"
        raise OutlineError(
            "TH070", "unitsPerEm must be the integer 2048, got "
                     f"{_typename(upem)} {upem!r}{hint}: Standalone "
                     "Profile fixes UPEM at 2048 and coordinates "
                     "must not be silently rescaled (spec 1.1.2(1))")
    if upem != 2048:
        raise OutlineError(
            "TH070", f"unitsPerEm {upem!r} != 2048: Standalone "
                     "Profile fixes UPEM at 2048 and coordinates "
                     "must not be silently rescaled (spec "
                     "1.1.2(1)); re-export the outlines at "
                     "unitsPerEm 2048 (rescaling the "
                     "coordinates there), or hint the font "
                     "in place with Modify Profile "
                     "(--input-font)")
    # An exporter array form ([{"name": "H", ...}, ...] or
    # ["H", ...]) names its conversion to the keyed object
    # (compiler141), with its own first glyph name.
    glyphs_hint = ("; glyphs is an object keyed by glyph "
                   'name, e.g. {"H": {"contours": [...]}}')
    raw_glyphs = top["glyphs"]
    if isinstance(raw_glyphs, list) \
            and not isinstance(raw_glyphs, _Obj) \
            and raw_glyphs:
        first = raw_glyphs[0]
        if isinstance(first, _Obj) and any(
                k in ("name", "glyphName")
                and isinstance(v, str)
                for k, v in first):
            # glyphName is the same exporter name field
            # (compiler147); it drew the generic hint.
            name0 = next(v for k, v in first
                         if k in ("name", "glyphName"))
            glyphs_hint = (
                "; glyphs is an object keyed by glyph name, "
                "not an array of items -- move each item's "
                f'"name" to its key, e.g. {{"{name0}": '
                '{"contours": [...]}}')
        elif isinstance(first, str):
            glyphs_hint = (
                "; glyphs is an object keyed by glyph name, "
                "not an array of names -- each name keys its "
                f'item, e.g. {{"{first}": '
                '{"contours": [...]}}')
    glyphs = _obj_dict(
        raw_glyphs, "glyphs", dup_code="TH072",
        hint=glyphs_hint
        + ("; use {} for no glyph items"
           if raw_glyphs is None else ""))
    out = {}
    obj_type = _Obj
    for name, item in glyphs.items():
        # Fast path for the well-formed item a many-glyph file
        # repeats thousands of times (compiler136): exactly
        # {"contours": ...} needs no _obj_dict call or field
        # set.  Anything else takes the detailed checks below,
        # messages unchanged (a duplicate "contours" key has
        # len 2 and still lands there).
        if type(item) is obj_type and len(item) == 1 \
                and item[0][0] == "contours":
            raw_contours = item[0][1]
        else:
            item = _obj_dict(
                item, f"glyph {name!r} item",
                hint='; an item is {"contours": [...]}, so wrap '
                     'the contour list: {"contours": [[...]]}'
                     if isinstance(item, list)
                     and not isinstance(item, _Obj) and item
                     and isinstance(item[0], list)
                     and not isinstance(item[0], _Obj)
                     else '; an item is {"contours": [...]}'
                     + ('; a blank glyph is '
                        '{"contours": []}'
                        if item is None else ""))
            if set(item) != {"contours"}:
                # Exporter metrics beside contours
                # (advanceWidth/width/lsb) belong in the
                # source, not the outline item
                # (compiler140).
                extra = set(item) - {"contours"}
                hint = ("; a composite glyph is defined by "
                        "compose in the source, not by "
                        "components in outline JSON -- an "
                        "item holds only contours"
                        if extra == {"components"}
                        else "; metrics are not part of outline "
                        "JSON -- set them in the source "
                        "(metrics()) and remove the field"
                        if extra and extra <= {
                            "advanceWidth", "advance", "width",
                            "lsb", "rsb", "metrics",
                            # compiler150.
                            "leftSideBearing",
                            "rightSideBearing",
                            "advanceHeight",
                            "verticalAdvance",
                            "ascender", "descender",
                            "capHeight", "xHeight",
                            # compiler152.
                            "typoMetrics",
                            "useTypoMetrics",
                            "winMetrics",
                            "averageWidth", "avgWidth",
                            "italicAngle",
                            "underlinePosition",
                            "underlineThickness",
                            "strikeoutPosition",
                            "strikeoutSize", "macStyle",
                            "fsSelection", "headFlags"}
                        else "; the glyph name is the "
                        "item's key in \"glyphs\", not a "
                        "field inside the item -- remove "
                        "it; an item holds only contours"
                        if extra and extra <= {
                            "name", "glyphName"}
                        else "; unicode/anchors/kerning "
                        "are not part of outline JSON, "
                        "and neither is codepoint -- "
                        "remove the field; an "
                        "item holds only contours"
                        if extra and extra <= {
                            "unicode", "codepoint",
                            "anchors", "kerning",
                            # compiler150.
                            "codePoint", "char",
                            "character",
                            # compiler152.
                            "kerningPairs",
                            "kerningTable",
                            "gposKerning", "kernFeature",
                            "legacyCmap", "symbolCmap",
                            "unicodeCmap", "cmapFormat",
                            "postFormat", "nameIds",
                            "nameLegacy",
                            "nameLanguages",
                            "layoutScripts",
                            "notdefGlyph",
                            "notdefOutline",
                            "recommendedGlyphs",
                            "noLayoutClosure",
                            "passthroughTables",
                            "dropTables",
                            "desubroutinize",
                            "retainGids", "recalcBounds",
                            "recalcTimestamp",
                            "featureFile", "fea",
                            "feaFile", "featuresFile",
                            "glyphClasses", "lookups",
                            "markClasses", "frac"}
                        # compiler148: bbox/bounds/gid/
                        # layer fields drew only the
                        # generic remove-the-extra text
                        # beside contours, and nothing
                        # without contours.
                        else "; bbox/bounds are derived "
                        "from the contours and are not "
                        "part of outline JSON -- remove "
                        "the field; an item holds only "
                        "contours"
                        if extra and extra <= {
                            "bbox", "bounds",
                            # compiler150.
                            "boundingBox", "xMin", "xMax",
                            "yMin", "yMax", "xmin",
                            "xmax", "ymin", "ymax"}
                        else "; a gid is not part of "
                        "outline JSON -- the glyph name "
                        "is the item's key in "
                        "\"glyphs\"; an item holds only "
                        "contours"
                        if extra and extra <= {"gid"}
                        else "; layers/masters are not "
                        "part of outline JSON -- an "
                        "item holds only contours"
                        if extra and extra <= {
                            "layer", "layers", "master",
                            "masters"}
                        # compiler149: a second outline
                        # field beside contours was
                        # mis-suggested as the contours
                        # rename (outline/points/paths/
                        # coords/color), and the
                        # presentation/editor/metadata/
                        # hint fields drew only the
                        # generic remove-the-extra text.
                        else "; the item already holds "
                        "its contours -- remove the "
                        "extra outline field; an item "
                        "holds only contours"
                        if extra and extra <= {
                            "outline", "outlines",
                            "points", "paths",
                            "segments", "nodes",
                            "shape", "coords",
                            "coordinates"}
                        else "; height is derived from "
                        "the contours and is not part "
                        "of outline JSON -- remove "
                        "the field; an item holds "
                        "only contours"
                        if extra and extra <= {"height"}
                        else "; presentation fields are "
                        "not part of outline JSON -- "
                        "remove the field; an item "
                        "holds only contours"
                        if extra and extra <= {
                            "color", "fill", "stroke",
                            "opacity",
                            # compiler151.
                            "fontFamily", "styleName",
                            "underline", "embed",
                            "specimen", "foundry",
                            "previewText", "pangram"}
                        else "; editor state is not part "
                        "of outline JSON -- remove "
                        "the field; an item holds "
                        "only contours"
                        if extra and extra <= {
                            "visible", "locked",
                            # compiler151.
                            "selected"}
                        else "; glyph metadata is not "
                        "part of outline JSON -- "
                        "remove the field; an item "
                        "holds only contours"
                        if extra and extra <= {
                            "note", "comment", "id",
                            "index", "order", "group",
                            "groups", "tags",
                            "category", "script",
                            "language",
                            # compiler151.
                            "weight", "preset",
                            "template", "corpus"}
                        else "; direction/origin/phantom "
                        "fields are not part of "
                        "outline JSON -- remove the "
                        "field; an item holds only "
                        "contours"
                        if extra and extra <= {
                            "direction", "vertical",
                            "horizontal", "origin",
                            "phantom"}
                        else "; hints/instructions come "
                        "from the source, not outline "
                        "JSON -- remove the field; "
                        "an item holds only contours"
                        if extra and extra <= {
                            "hint", "hints",
                            "instructions", "hinting",
                            # compiler151.
                            "hintingEngine",
                            "interpreter", "antialias",
                            "rasterize", "proof",
                            # compiler152: rendering.
                            "gamma", "contrast", "lcd",
                            "subpixelRendering",
                            "grayscaleRendering",
                            "cleartypeRendering",
                            "fontSmoothing",
                            "textRendering",
                            "stemDarkening", "embolden",
                            "hintingLevel"}
                        # compiler150: composite/
                        # transform/winding fields drew
                        # only the generic text.
                        else "; a composite glyph is "
                        "defined by compose in the "
                        "source -- remove the field; an "
                        "item holds only contours"
                        if extra and extra <= {
                            "composite", "baseGlyph",
                            "references"}
                        else "; transforms/winding are "
                        "not part of outline JSON -- "
                        "remove the field; an item "
                        "holds only contours"
                        if extra and extra <= {
                            "transform", "matrix",
                            "scale", "rotate",
                            "translate", "skew", "flip",
                            "mirror", "reverse",
                            "winding", "fillRule",
                            "evenOdd", "closed", "open",
                            "startPoint", "endPoint",
                            "originX", "originY",
                            "phantomPoints",
                            # compiler151.
                            "grid", "snap", "rounding",
                            "tolerance", "threshold",
                            "level"}
                        else "; layout/CSS/variation/"
                        "script fields are not part of "
                        "outline JSON -- remove the "
                        "field; an item holds only "
                        "contours"
                        if extra and extra <= {
                            # compiler153.
                            "liga", "dlig", "clig", "hlig", "smcp",
                            "c2sc", "onum", "lnum", "tnum", "pnum",
                            "salt", "ss01", "cv01", "zero", "ordn",
                            "sups", "subs", "sinf", "numr", "dnom",
                            "calt", "locl", "ccmp", "mark", "mkmk",
                            "vert", "vrt2", "fwid", "hwid", "palt",
                            "fontFeatureSettings",
                            "fontVariationSettings",
                            "fontOpticalSizing", "fontKerning",
                            "fontVariant", "fontVariantLigatures",
                            "fontVariantNumeric", "fontVariantCaps",
                            "fontVariantPosition",
                            "fontVariantEastAsian", "fontStretch",
                            "fontWeight", "fontStyle", "fontDisplay",
                            "fontSynthesis", "fontLanguageOverride",
                            "fontPalette", "letterSpacing",
                            "wordSpacing", "textTransform", "wght",
                            "wdth", "opsz", "slnt", "ital", "GRAD",
                            "grad", "greek", "cyrillic", "arabic",
                            "hebrew", "devanagari", "thai", "hangul",
                            "kana", "han", "latin", "armenian",
                            "georgian", "ethiopic", "cherokee",
                            "bengali", "tamil", "telugu", "kannada",
                            "malayalam", "gujarati", "gurmukhi",
                            # compiler154.
                            "aalt", "abvf", "abvs", "afrc", "akhn",
                            "blwf", "blws", "case", "chws", "cjct",
                            "cpct", "cpsp", "dist", "drcs", "expt",
                            "haln", "halt", "hist", "hojo", "jalt",
                            "jp04", "jp78", "jp83", "jp90", "ljmo",
                            "nalt", "nlck", "nukt", "pref", "pres",
                            "pstf", "pwid", "qwid", "rand", "rphf",
                            "tjmo", "twid", "unic", "valt", "vatu",
                            "vchw", "vhal", "vjmo", "vkrn", "vpal",
                            "XTRA", "XOPQ", "YOPQ", "YTLC", "YTUC",
                            "YTAS", "YTDE", "YTFI", "xtra", "xopq",
                            "yopq", "ytlc", "ytuc", "ytas", "ytde",
                            "ytfi", "en", "ja", "zh", "ko", "de", "fr",
                            "es", "it", "pt", "ru", "hiragana",
                            "katakana", "kanji", "cjk", "digits",
                            "letters", "punctuation", "direction",
                            "writingMode", "hyphens", "tabSize",
                            "textAlign", "verticalAlign",
                            "overflowWrap", "wordBreak", "lineBreak",
                            "rubyPosition",
                            # compiler155.
                            "latn", "cyrl", "grek", "arab", "hebr",
                            "hani", "hira", "hang", "deva", "beng",
                            "taml", "telu", "knda", "mlym", "gujr",
                            "guru", "armn", "geor", "cher", "ethi",
                            "laoo", "khmr", "mymr", "sinh", "orya",
                            "mong", "tibt", "yiii", "bopo", "zyyy",
                            "zinh", "abvm", "blwm", "cswh", "curs",
                            "dtls", "flac", "half", "isol", "medi",
                            "fina", "med2", "fin2", "fin3", "rclt",
                            "rlig", "rtla", "rtlm", "ssty", "stch",
                            "titl", "trad", "rvrn", "textIndent",
                            "textOverflow", "whiteSpace",
                            "textDecoration", "textShadow",
                            "textJustify", "textOrientation",
                            "unicodeBidi", "initialLetter",
                            "hangingPunctuation", "textSpacingTrim",
                            "overflow", "basicLatin", "latin1",
                            "latinExtended", "generalPunctuation",
                            "currencySymbols",
                            "mathematicalOperators", "arrows",
                            "dingbats", "emoticons", "pictographs",
                            "SOFT", "WONK", "CASL", "CRSV", "MONO",
                            "soft", "wonk", "casl", "crsv", "mono",
                            # compiler156.
                            "adlm", "aghb", "ahom", "armi", "avst", "bali",
                            "bamu", "bass", "batk", "bhks", "brah", "brai",
                            "bugi", "buhd", "cakm", "cans", "cari", "cham",
                            "chrs", "copt", "cpmn", "cprt", "diak", "dogr",
                            "dsrt", "dupl", "egyp", "elba", "elym", "glag",
                            "gong", "gonm", "goth", "gran", "hano", "hatr",
                            "c2pc", "falt", "hkna", "lfbd", "ltra", "ltrm",
                            "mset", "opbd", "ornm", "pcap", "rkrf", "rtbd",
                            "ruby", "swsh", "tnam", "vkna", "lineClamp",
                            "textWrap", "textWrapMode", "textWrapStyle",
                            "textSizeAdjust", "textAutospace", "textBox",
                            "textBoxTrim", "textBoxEdge", "textEmphasis",
                            "rubyAlign", "textSpacing",
                            "textUnderlineOffset", "letterlikeSymbols",
                            "numberForms", "miscellaneousSymbols",
                            "miscellaneousTechnical", "controlPictures",
                            "enclosedAlphanumerics", "boxDrawing",
                            "blockElements", "geometricShapes",
                            "braillePatterns", "FILL", "ROND", "BNCE",
                            "INFM", "SPAC", "fill", "rond", "bnce", "infm",
                            "spac",
                            # compiler157.
                            "hluw", "hmng", "hmnp", "hrkt", "hung",
                            "java", "kali", "khar", "khoj", "kits",
                            "kthi", "lana", "lepc", "limb", "lina",
                            "linb", "lisu", "lyci", "lydi", "mahj",
                            "maka", "mand", "mani", "marc", "mend",
                            "merc", "mero", "modi", "mroo", "mtei",
                            "mult", "narb", "nbat", "nkoo", "nshu",
                            "ogam", "mgrk", "ss02", "ss03", "ss04",
                            "ss05", "ss06", "ss07", "ss08", "ss09",
                            "ss10", "cv02", "cv03", "cv04", "cv05",
                            "cv06", "cv07", "textDecorationLine",
                            "textDecorationColor",
                            "textDecorationStyle",
                            "textDecorationThickness",
                            "textUnderlinePosition",
                            "textEmphasisPosition",
                            "textEmphasisColor", "textEmphasisStyle",
                            "rubyOverhang", "overflowX", "overflowY",
                            "wordWrap", "textAlignLast", "lao",
                            "tibetan", "myanmar", "bopomofo", "kanbun",
                            "enclosedCjk", "cjkSymbols",
                            "halfwidthForms", "fullwidthForms",
                            "verticalForms", "HEXP", "SERE", "SERF",
                            "SRIF", "VROT", "hexp", "sere", "serf",
                            "srif", "vrot",
                            # compiler158.
                            "geok", "newa", "olch", "orkh", "osge", "osma",
                            "palm", "pauc", "perm", "phag", "phlp", "phnx",
                            "plrd", "prti", "rjng", "runr", "samr", "sarb",
                            "saur", "sgnw", "shaw", "sind", "sora", "sund",
                            "sylo", "syrc", "tagb", "tale", "talu", "tang",
                            "tavt", "tfng", "thaa", "tirh", "tnsa", "ugaa",
                            "ss11", "ss12", "ss13", "ss14", "ss15", "ss16",
                            "ss17", "ss18", "cv08", "cv09", "cv10", "cv11",
                            "cv12", "cv13", "cv14", "cv15", "textUnderline", "textEmphasisSkip",
                            "textEmphasisSkipInk", "overflowAnchor", "overflowBlock", "overflowInline", "hyphenateCharacter", "whiteSpaceCollapse",
                            "textCombineUpright", "rubyMerge", "fontVariantAlternates", "mongolian", "sinhala", "oriya",
                            "cjkUnified", "combiningDiacritical", "superscripts", "subscripts", "smallFormVariants", "arabicPresentation",
                            "runic", "EDPT", "EHLT", "XROT", "YROT", "ZROT",
                            "BLED", "SCAN", "edpt", "ehlt", "xrot", "yrot",
                            "zrot", "bled", "scan",
                            # compiler159.
                            "vith", "wara", "wcho", "xpeo", "xsux", "zanb",
                            "zzzz", "olck", "tglg", "vaii", "byzm", "dev2",
                            "mym2", "syre", "syrj", "syrn", "kawi", "nagm",
                            "ss19", "ss20", "cv16", "cv17", "cv18", "cv19",
                            "cv20", "cv21", "cv22", "cv23", "cv24", "cv25",
                            "cv26", "cv27", "cv28", "cv29", "cfar", "psts",
                            "rjmo", "textKashidaSpace", "fontVariantEmoji", "fontWidth", "textDecorationSkip", "textDecorationSkipInk",
                            "textJustifyTrim", "fontSynthesisWeight", "fontSynthesisStyle", "fontSynthesisSmallCaps", "fontSynthesisPosition", "hyphenateLimitChars",
                            "canadianSyllabics", "ogham", "hanunoo", "buhid", "tagbanwa", "khmer",
                            "limbu", "taiLe", "linearB", "ugaritic", "shavian", "osmanya",
                            "cypriot", "braille", "buginese", "coptic", "glagolitic", "tifinagh",
                            "sylotiNagari", "oldPersian", "kharoshthi", "balinese", "cuneiform", "phoenician",
                            "phagsPa", "linearA", "egyptianHieroglyphs", "anatolianHieroglyphs", "imperialAramaic", "palmyrene",
                            "nabataean", "hatran",
                            # compiler160.
                            "aran", "cyrs", "dolo", "mro", "nko", "phlv",
                            "qaac", "qaai", "rohg", "shui", "soyo", "tagl",
                            "takr", "toto", "ugar", "vai", "zmth", "zsym",
                            "hngl", "pkna", "smpl", "vrtr", "cv30", "cv31",
                            "cv32", "cv33", "cv34", "cv35", "cv36", "cv37",
                            "cv38", "cv39", "cv40", "cv41", "cv42", "cv43",
                            "cv44", "cv45", "hyphenateLimitZone",
                            "hyphenateLimitLines", "hyphenateLimitLast",
                            "fontSizeAdjust", "samaritan", "mandaic",
                            "syriac", "thaana", "tagalog",
                            "cypriotSyllabary", "oldItalic", "gothic",
                            "deseret", "avestan", "inscriptionalPahlavi",
                            "inscriptionalParthian", "javanese", "kaithi",
                            "lepcha", "olChiki", "rejang", "saurashtra",
                            "sundanese", "taiTham", "taiViet", "batak",
                            "brahmi", "chakma", "meroiticCursive",
                            "meroiticHieroglyphs", "miao", "sharada",
                            "soraSompeng", "bamum", "bassaVah",
                            "caucasianAlbanian", "duployan", "elbasan",
                            "grantha", "pahawHmong", "pauCinHau",
                            "psalterPahlavi",
                            # compiler161.
                            "bng2", "diac", "gujr2", "han2", "lao2",
                            "mcre", "mly2", "mro2", "nko2", "shrd",
                            "vai2", "cv46", "cv47", "cv48", "cv49",
                            "cv50", "cv51", "cv52", "cv53", "cv54",
                            "cv55", "cv56", "cv57", "cv58", "cv59",
                            "cv60", "cv61", "fontVariantMath",
                            "textAnchor", "dominantBaseline",
                            "alignmentBaseline", "baselineShift",
                            "glyphOrientationHorizontal",
                            "glyphOrientationVertical",
                            "linearBSyllabary", "linearBIdeograms",
                            "aegeanNumbers", "ancientGreekNumbers",
                            "ancientSymbols", "phaistosDisc", "lycian",
                            "lydian", "carian", "oldSouthArabian",
                            "oldNorthArabian", "manichaean",
                            "oldTurkic", "oldHungarian",
                            "hanifiRohingya", "rumiNumeralSymbols",
                            "yezidi", "arabicExtendedB",
                            "devanagariExtendedA",
                            "znamennyMusicalNotation", "cyproMinoan",
                            "oldUyghur", "tangut", "tangutComponents",
                            "khitanSmallScript", "nushu",
                            "shorthandFormatControls", "znamenny",
                            "musicalSymbols",
                            "ancientGreekMusicalNotation",
                            "byzantineMusicalSymbols",
                            "countingRodNumerals",
                            "mathematicalAlphanumericSymbols",
                            "mahjongTiles", "dominoTiles",
                            "playingCards",
                            "enclosedAlphanumericSupplement",
                            "enclosedIdeographicSupplement",
                            "miscellaneousSymbolsAndPictographs",
                            "transportAndMapSymbols",
                            "alchemicalSymbols",
                            "geometricShapesExtended",
                            "supplementalArrowsC",
                            "supplementalSymbolsAndPictographs",
                            "chessSymbols",
                            "symbolsAndPictographsExtendedA",
                            # compiler162.
                            "latf", "latg", "cv62", "cv63", "cv64",
                            "cv65", "cv66", "cv67", "cv68", "cv69",
                            "cv70", "cv71", "cv72", "cv73", "cv74",
                            "cv75", "cv76", "cv77", "latin1Supplement",
                            "latinExtendedA", "latinExtendedB",
                            "ipaExtensions", "spacingModifierLetters",
                            "combiningDiacriticalMarks",
                            "greekAndCoptic", "cyrillicSupplement",
                            "arabicSupplement", "syriacSupplement",
                            "arabicExtendedA", "hangulJamo",
                            "ethiopicSupplement",
                            "canadianAboriginalSyllabics", "newTaiLue",
                            "combiningDiacriticalMarksExtended",
                            "cyrillicExtendedB", "georgianExtended",
                            "sundaneseSupplement", "vedicExtensions",
                            "phoneticExtensions",
                            "phoneticExtensionsSupplement",
                            "combiningDiacriticalMarksSupplement",
                            "latinExtendedAdditional", "greekExtended",
                            "superscriptsAndSubscripts",
                            "combiningDiacriticalMarksForSymbols",
                            "opticalCharacterRecognition",
                            "miscellaneousMathematicalSymbolsA",
                            "supplementalArrowsA",
                            "supplementalArrowsB",
                            "miscellaneousMathematicalSymbolsB",
                            "supplementalMathematicalOperators",
                            "miscellaneousSymbolsAndArrows",
                            "latinExtendedC", "georgianSupplement",
                            "ethiopicExtended", "cyrillicExtendedA",
                            "supplementalPunctuation",
                            "cjkRadicalsSupplement", "kangxiRadicals",
                            "ideographicDescriptionCharacters",
                            "cjkSymbolsAndPunctuation",
                            "hangulCompatibilityJamo",
                            "bopomofoExtended", "cjkStrokes",
                            "katakanaPhoneticExtensions",
                            "enclosedCjkLettersAndMonths",
                            "cjkCompatibility",
                            "cjkUnifiedIdeographsExtensionA",
                            "yijingHexagramSymbols",
                            "cjkUnifiedIdeographs", "yiSyllables",
                            "yiRadicals", "modifierToneLetters",
                            "latinExtendedD", "commonIndicNumberForms",
                            "devanagariExtended", "kayahLi",
                            "hangulJamoExtendedA", "myanmarExtendedB",
                            "myanmarExtendedA",
                            # compiler163.
                            "cv78", "cv79", "cv80", "cv81", "cv82", "cv83",
                            "cv84", "cv85", "cv86", "cv87", "cv88", "cv89",
                            "cv90", "cv91", "cv92", "cv93", "cv94", "cv95",
                            "cv96", "cv97", "cv98", "cv99",
                            "latinExtendedE", "cherokeeSupplement",
                            "meeteiMayek", "hangulSyllables",
                            "hangulJamoExtendedB", "highSurrogates",
                            "highPrivateUseSurrogates", "lowSurrogates",
                            "privateUseArea", "cjkCompatibilityIdeographs",
                            "alphabeticPresentationForms",
                            "arabicPresentationFormsA",
                            "variationSelectors", "combiningHalfMarks",
                            "cjkCompatibilityForms",
                            "arabicPresentationFormsB",
                            "halfwidthAndFullwidthForms", "specials",
                            "copticEpactNumbers", "oldPermic", "osage",
                            "vithkuqi", "latinExtendedF", "latinExtendedG",
                            "sidetic", "arabicExtendedC", "oldSogdian",
                            "sogdian", "elymaic", "mahajani",
                            "sinhalaArchaicNumbers", "khojki", "multani",
                            "khudawadi", "tirhuta", "siddham",
                            "mongolianSupplement", "takri",
                            "myanmarExtendedC", "dogra", "warangCiti",
                            "divesAkuru", "nandinagari", "zanabazarSquare",
                            "soyombo",
                            "canadianAboriginalSyllabicsExtendedA",
                            "masaramGondi", "gunjalaGondi", "makasar",
                            "kaktovikNumerals", "lisuSupplement",
                            "tamilSupplement",
                            "cuneiformNumbersAndPunctuation",
                            "earlyDynasticCuneiform", "bamumSupplement",
                            "tangsa", "medefaidrin",
                            "ideographicSymbolsAndPunctuation",
                            # compiler164.
                            "gara", "gukh", "krai", "onao", "sunw", "todr",
                            "tutg", "sidt", "bhaiksuki", "marchen",
                            "khmerSymbols", "ethiopicExtendedA",
                            "meeteiMayekExtensions",
                            "cjkUnifiedIdeographsExtensionB",
                            "cjkUnifiedIdeographsExtensionC",
                            "cjkUnifiedIdeographsExtensionD",
                            "cjkUnifiedIdeographsExtensionE",
                            "cjkUnifiedIdeographsExtensionF",
                            "cjkUnifiedIdeographsExtensionG",
                            "cjkUnifiedIdeographsExtensionH",
                            "cjkUnifiedIdeographsExtensionI",
                            "cjkCompatibilityIdeographsSupplement", "tags",
                            "variationSelectorsSupplement",
                            "supplementaryPrivateUseAreaA",
                            "supplementaryPrivateUseAreaB",
                            "symbolsForLegacyComputing",
                            "symbolsForLegacyComputingSupplement",
                            "ornamentalDingbats", "nagMundari", "kiratRai",
                            "gurungKhema", "olOnal", "sunuwar", "todhri",
                            "garay", "tuluTigalari",
                            "egyptianHieroglyphsFormatControls",
                            "kanaSupplement", "kanaExtendedA",
                            "kanaExtendedB", "smallKanaExtension",
                            "cyrillicExtendedC",
                            "arabicMathematicalAlphabeticSymbols",
                            "wancho", "mendeKikakui", "adlam",
                            "chorasmian", "signwriting", "latinExtendedH",
                            "cyrillicExtendedD", "arabicExtendedD",
                            "devanagariExtendedB", "myanmarExtendedD",
                            "cjkUnifiedIdeographsExtensionJ",
                            "tangutSupplement", "nushuSupplement",
                            "miscellaneousSymbolsSupplement",
                            "geometricShapesSupplement",
                            "supplementalArrowsD",
                            "miscellaneousMathematicalSymbolsC",
                            "combiningDiacriticalMarksExtendedB",
                            "canadianAboriginalSyllabicsExtendedB",
                            "runicSupplement", "oghamSupplement",
                            "tifinaghSupplement", "copticSupplement",
                            "glagoliticSupplement", "cuneiformSupplement",
                            "egyptianHieroglyphsSupplement",
                            "linearASupplement",
                            "braillePatternsSupplement",
                            "musicalSymbolsSupplement", "chessSupplement",
                            "hiraganaExtended", "katakanaExtended",
                            "bopomofoExtendedB", "yiSyllablesSupplement",
                            "vaiExtended", "chamExtended",
                            # compiler165.
                            "jpn", "kor", "zho", "ara", "urd", "fas",
                            "hin", "ben", "tam", "kan", "mal", "guj",
                            "pan", "ori", "asm", "mar", "mya", "khm",
                            "tha", "vie", "ind", "msa", "spa", "ita",
                            "por", "nld", "rus", "ukr", "bul", "srp",
                            "hrv", "slv", "ces", "slk", "hun", "tur",
                            "yid", "amh", "tir", "som", "hau", "yor",
                            "ibo", "swa", "zul", "xho", "afr", "eus",
                            "cat", "glg", "cym", "gle", "isl", "est",
                            "lav", "lit", "fin", "swe", "dan", "nor",
                            "fao", "mlt", "sqi", "kaz", "kir", "tgk",
                            "uzb", "tuk", "aze", "tat", "bak", "ava",
                            "lez", "dar", "inh", "kbd", "ady", "abk",
                            "oss", "tgl",
                            # compiler166.
                            "en-us", "en-gb", "ja-jp", "ko-kr", "zh-cn", "zh-tw",
                            "ar-eg", "ar-sa", "ur-pk", "fa-ir", "hi-in", "bn-in",
                            "ta-in", "te-in", "kn-in", "ml-in", "gu-in", "pa-in",
                            "mr-in", "my-mm", "km-kh", "th-th", "vi-vn", "id-id",
                            "ms-my", "es-es", "es-mx", "it-it", "pt-pt", "pt-br",
                            "nl-nl", "ru-ru", "uk-ua", "bg-bg", "sr-rs", "hr-hr",
                            "sl-si", "cs-cz", "sk-sk", "hu-hu", "tr-tr", "am-et",
                            "so-so", "ha-ng", "yo-ng", "ig-ng", "sw-ke", "zu-za",
                            "xh-za", "af-za", "eu-es", "ca-es", "gl-es", "cy-gb",
                            "ga-ie", "is-is", "et-ee", "lv-lv", "lt-lt", "fi-fi",
                            "sv-se", "da-dk", "nb-no", "nn-no", "fo-fo", "mt-mt",
                            "sq-al", "kk-kz", "ky-kg", "tg-tj", "uz-uz", "tk-tm",
                            "az-az", "tt-ru", "fil-ph", "el-gr", "pl-pl", "ro-ro",
                            "de-de", "fr-fr",
                            # compiler167.
                            "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua",
                            "th", "vn", "ph", "mm", "kh", "la", "mn", "np",
                            "bt", "bd", "pk", "lk", "af", "ir", "iq", "tr",
                            "eg", "ng", "ke", "et", "gh", "ma", "dz", "tn",
                            "sd", "ao", "zm", "zw", "mz", "cm", "ug", "tz",
                            "sn", "ml", "bf", "ne", "td", "so", "er", "dj",
                            "mr", "ga", "cg", "bw", "na", "ls", "sz", "il",
                            "sa", "ae", "qa", "kw", "om", "bh", "jo", "lb",
                            "sy", "ye", "ps", "uz", "kz", "kg", "tj", "tm",
                            "az", "ge", "am", "by", "md", "rs", "hr", "ba",
                            # compiler168.
                            "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe",
                            "bo", "py", "uy", "gt", "cu", "do", "pa", "cr", "sv",
                            "ni", "hn", "jm", "ht", "tt", "bs", "bz", "gy", "sr",
                            "at", "be", "bg", "cy", "cz", "dk", "ee", "fi", "gr",
                            "hu", "lv", "lt", "lu", "mt", "nl", "pl", "ro", "sk",
                            "si", "ag", "dm", "gd", "is", "kn", "mk", "ad", "mc",
                            "lc", "sm", "va", "vc", "gi", "je", "gg", "im", "ax",
                            "sj", "gl", "bb", "vi", "gu", "mp", "as", "um", "fk",
                            "vg", "ky", "tc", "bm", "ai", "aw", "cw", "sx",

                            # compiler169.
                            "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                            "ci", "cv", "cx", "eh", "fj", "fm", "gf", "gm", "gn",
                            "gp", "gq", "gs", "gw", "hm", "id", "io", "ki", "km",
                            "kp", "lr", "ly", "mf", "mg", "mh", "mq", "ms", "mu",
                            "mv", "mw", "nc", "nf", "nr", "nu", "pf", "pg", "pm",
                            "pn", "pw", "re", "rw", "sb", "sc", "sh", "sl", "ss",
                            "tf", "tg", "tk", "tl", "to", "tv", "vu", "wf", "ws",
                            "yt", "za", "uk", "eu", "su", "tp", "yu", "cs", "dd",
                            "fx", "an", "zr", "bu", "hv", "rh", "nt", "pc",
                            # compiler170.
                            "aa", "ab", "ak", "av", "ay", "da", "dv", "eo", "fa", 
                            "ff", "fy", "gv", "ha", "hi", "ho", "hy", "hz", "ia", 
                            "ig", "ii", "ik", "iu", "jv", "ka", "kj", "kk", "kl", 
                            "ks", "ku", "kv", "lg", "ln", "lo", "mi", "nb", "nd", 
                            "nn", "nv", "ny", "oc", "oj", "or", "os", "pi", "rm", 
                            "rn", "sq", "sw", "ta", "te", "ti", "ts", "ty", "ur", 
                            "vo", "wa", "wo", "xh", "yi", "yo", "zu", "usd", "eur", 
                            "jpy", "gbp", "aud", "cad", "chf", "cny", "hkd", "nzd", "sek", 
                            "krw", "sgd", "nok", "mxn", "inr", "rub", "brl", "zar",
                     # compiler171.
                     "aed", "afn", "ang", "aoa", "ars", "awg", "azn", "bam", "bbd",
                     "bdt", "bgn", "bhd", "bif", "bnd", "bob", "bsd", "btn", "bwp",
                     "byn", "bzd", "cdf", "clf", "cop", "crc", "cup", "cve", "czk",
                     "djf", "dkk", "dop", "dzd", "etb", "fjd", "fkp", "ghs", "gip",
                     "gnf", "gtq", "gyd", "htg", "huf", "idr", "ils", "iqd", "irr",
                     "isk", "kes", "kgs", "khr", "kmf", "kpw", "kwd", "kyd", "kzt",
                     "lak", "lkr", "lrd", "lsl", "lyd", "mga", "mmk", "mnt", "mru",
                     "mur", "mvr", "mwk", "myr", "mzn", "nad", "ngn", "nio", "npr",
                     "omr", "pab", "pen", "pgk", "pkr", "pln", "pyg", "qar",
                     # compiler172.
                     "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                     "srd", "ssp", "stn", "syp", "szl", "thb", "tjs", "tmt", "tnd",
                     "top", "try", "ttd", "twd", "tzs", "uah", "ugx", "uyu", "uzs",
                     "vnd", "vuv", "wst", "xaf", "xcd", "xof", "xpf", "yer", "zmw",
                     "zwg", "zwl", "btc", "eth", "xrp", "ada", "doge", "dot", "matic",
                     "ltc", "bch", "xlm", "algo", "vet", "sol", "trx", "etc", "xmr",
                     "comp", "aave", "atom", "neo", "xtz", "cake", "uni", "link", "avax",
                     "near", "ftm", "sand", "mana", "gala", "ape", "shib", "cro", "hbar",
                     "theta", "kcs", "okb", "leo", "qnt", "icp", "grt", "snx",
                     # compiler173.
                     "bnb", "usdt", "usdc", "dai", "busd", "wbtc", "steth", "ton", "sui",
                     "apt", "arb", "op", "inj", "sei", "tia", "jup", "pyth", "wld",
                     "pepe", "floki", "bonk", "wif", "rndr", "fet", "agix", "ocean", "gmx",
                     "dydx", "ldo", "rpl", "crv", "cvx", "bal", "sushi", "yfi", "zrx",
                     "bat", "enj", "chz", "hot", "zil", "icx", "ont", "qtum", "waves",
                     "dash", "zec", "dcr", "ksm", "mina", "flow", "egld", "klay", "kaia",
                     "hnt", "stx", "imx", "axs", "gmt", "blur", "lrc", "omg", "knc",
                     "ren", "uma", "storj", "audio", "tfuel", "iota", "miota", "nano", "xno",
                     "ban", "iost", "harmony", "celo", "kava", "scrt", "secret", "osmo",
                     # compiler174.
                     "popcat", "fartcoin", "brett", "manta", "ethfi", "ena", "ondo", "pendle", "jto",
                     "ray", "drift", "kmno", "zeta", "kas", "tao", "virtual", "ai16z", "griffain",
                     "zerebro", "swarms", "arc", "trump", "melania", "libra", "vine", "jelly", "spx",
                     "giga", "fwog", "sigma", "mochi", "neiro", "turbo", "ponke", "tremp", "maga",
                     "wojak", "chad", "bera", "sonic", "eclipse", "fuel", "scroll", "linea", "zk",
                     "strk", "blast", "taiko", "metis", "gno", "fxs", "eigen", "ezeth", "hype",
                     "aevo", "vrtx", "meteora", "marginfi", "solend", "lifinity", "sharky", "mkr", "weth",
                     "wsteth", "cbeth", "reth", "sfrxeth", "ankr", "beth", "stmatic", "maticx", "xai",
                     "beam", "ilv", "ket", "memecoin", "spx6900", "retardio", "kekius", "maximus",
                     # compiler175.
                     "slerf", "myro", "samo", "wen", "sloth", "michi", "bome", "billy", "mini",
                     "aixbt", "vvaifu", "alch", "cookie", "eliza", "sekoia", "nos", "geod", "dimo",
                     "peaq", "degen", "lisk", "puffer", "rseth", "swell", "sweth", "karak", "babylon",
                     "bbn", "lombard", "lbtc", "solv", "orderly", "bluefin", "perp", "gns", "kwenta",
                     "synthetix", "rabbitx", "ssv", "diva", "obol", "swise", "mpl", "centrifuge", "goldfinch",
                     "gfi", "truefi", "tru", "polytrade", "hifi", "propy", "landshare", "clearpool", "cpool",
                     "pixels", "pixel", "bigtime", "xpla", "wemix", "myria", "uos", "ghst", "pyr",
                     "sidus", "atlas", "polis", "aurory", "aury", "genopets", "gene", "walken", "wlkn",
                     "sweat", "looks", "x2y2", "sudoswap", "sudo", "bend", "nftfi", "paraspace",
                     # compiler176.
                     "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                     "gearbox", "gear", "ageur", "lista", "venus", "xvs",
                     "alpaca", "bifi", "aura", "fpis", "temple", "ohm",
                     "klima", "torn", "railgun", "rail", "aztec", "penumbra",
                     "namada", "nam", "aleo", "zen", "rvn", "dgb", "vtc",
                     "grs", "nmc", "ppc", "xpm", "ftc", "rdd", "sys",
                     "strax", "ark", "xrd", "kda", "erg", "core", "fuse",
                     "glmr", "movr", "astr", "aca", "kar", "bnc", "khala",
                     "ogn", "clv", "para", "ztg", "intr", "kint", "air",
                     "lfnt", "phoenix", "openbook", "srm", "step", "cope",
                     "fida", "shdw", "honey", "natix", "wxm", "slc", "gst",
                     "media", "prtcl", "morpho", "moonwell", "well",
                     "seamless", "seam", "extra", "alb"}
                        else "; remove the extra field(s) -- "
                             "an item holds only contours"
                        if extra and "contours" in item
                        else "")
                raise OutlineError(
                    "TH070", f"glyph {name!r}: item must have "
                             "exactly the field contours; got "
                             f"{sorted(item)}"
                             + _field_detail(set(item),
                                             {"contours"})
                             + hint)
            raw_contours = item["contours"]
        # The JSON parser only ever produces list/_Obj/str/
        # number/bool/None here, so a type test is the same
        # check as the isinstance pair it replaces.
        if type(raw_contours) is not list:
            if _is_vertex_like(raw_contours):
                hint = ('; a single vertex still needs both '
                        'list levels: "contours": [[{"x": int, '
                        '"y": int, "onCurve": bool}]]')
            elif isinstance(raw_contours, _Obj):
                # {"0": [...], "1": [...]} from an exporter
                # that keyed contours by index (compiler139).
                hint = ('; contours is a list, not an object '
                        'keyed by contour index -- keep the '
                        'values in order and drop the keys')
            elif raw_contours is None:
                hint = '; use [] for a blank glyph'
            elif isinstance(raw_contours, (str, int, float,
                                           bool)):
                hint = ('; contours is a list of contours: '
                        '"contours": [[{"x": int, "y": int, '
                        '"onCurve": bool}, ...]]')
            else:
                hint = ""
            raise OutlineError(
                "TH070", f"glyph {name!r}: contours must be a list "
                         "of contours, got "
                         f"{_typename(raw_contours)}{hint}; a blank "
                         'glyph is "contours":[] (spec 1.1.2(2))')
        if not raw_contours:
            # Blank glyph (compiler141): the general loop
            # below only re-derives [] with its count/range
            # bookkeeping; a many-blank-glyph file (space
            # glyphs, unfilled CJK slots) paid it per glyph.
            out[name] = []
            continue
        # Single-contour glyph fast path (compiler139): the
        # common many-glyph shape skips the enumerate/points/
        # count bookkeeping below.  Anything the filter drops
        # -- a duplicate field, an out-of-range or
        # mistyped vertex, an empty or over-long contour --
        # falls through to the general loop, which re-derives
        # the exact result, message, and error precedence.
        # A uniformly permuted field order converts in the
        # same whole-contour pass (compiler148).
        if len(raw_contours) == 1:
            contour = raw_contours[0]
            if type(contour) is list and contour \
                    and len(contour) <= 65535:
                fast = _fast_contour(contour)
                if fast is not None:
                    out[name] = [fast]
                    continue
        contours = []
        # Count/range validation fused into the vertex loop
        # (compiler135): _check_counts re-walked every point.
        # Only the first out-of-range point is remembered and
        # raised after the whole glyph, in _check_counts'
        # order (count overflow first), so a schema error later
        # in the glyph still wins exactly as before.
        points = 0
        first_bad = None
        for ci, contour in enumerate(raw_contours):
            if type(contour) is not list:
                if _is_vertex_like(contour):
                    hint = ('; contours is a list of contours, '
                            'so wrap the vertices of one '
                            'contour in [...]: "contours": '
                            '[[vertex, ...]]')
                elif isinstance(contour, _Obj) and \
                        len(contour) == 1 and contour[0][0] in (
                            "points", "vertices",
                            "segments", "path", "nodes",
                            "outline", "contour", "shape",
                            "coords", "coordinates",
                            # compiler149: further
                            # exporter wrappers drew the
                            # generic object text.
                            "data", "items", "children",
                            "elements", "geometry",
                            "commands",
                            # compiler150: further
                            # wrappers drew the generic
                            # object text.
                            "paths", "outlines",
                            "shapes", "list", "array",
                            "value", "values", "content",
                            "body", "contours") and \
                        isinstance(contour[0][1], list):
                    # {"points": [vertex, ...]} wrapper
                    # (compiler145; segments/path are the
                    # same exporter wrapper, compiler146,
                    # nodes compiler147, outline/contour/
                    # shape/coords/coordinates
                    # compiler148): the contour is
                    # the list itself.
                    hint = ('; a contour is the list of '
                            'vertices itself -- drop the '
                            f'{contour[0][0]!r} wrapper: '
                            '"contours": [[vertex, ...]]')
                elif isinstance(contour, _Obj) and \
                        len(contour) == 1 and contour[0][0] in (
                            "d", "pathData", "svg",
                            # compiler150: the same SVG
                            # path string under other
                            # keys drew the generic text.
                            "path", "outline",
                            "commands", "data") and \
                        isinstance(contour[0][1], str):
                        # An SVG path string where the
                        # vertex list belongs
                        # (compiler149) drew the generic
                        # object text.
                        hint = ('; an SVG path string is '
                                'not a contour -- convert '
                                'it to vertices in the '
                                'exporter: "contours": '
                                '[[vertex, ...]]')
                elif isinstance(contour, _Obj) and \
                        {k for k, _v in contour} <= {
                            "points", "vertices",
                            "segments", "path", "nodes",
                            "outline", "contour", "shape",
                            "coords", "coordinates",
                            "data", "items", "children",
                            "elements", "geometry",
                            "commands",
                            # compiler150, as above.
                            "paths", "outlines",
                            "shapes", "list", "array",
                            "value", "values", "content",
                            "body", "contours",
                            "closed"} and any(
                            k != "closed"
                            and isinstance(v, list)
                            for k, v in contour):
                    # {"points": [...], "closed": true}
                    # (compiler147): the wrapper and its
                    # closed flag are not fields here;
                    # contours close back to the first
                    # point.
                    hint = ('; a contour is the list of '
                            'vertices itself -- drop the '
                            'wrapper and its closed flag '
                            '(contours close back to the '
                            'first point): "contours": '
                            '[[vertex, ...]]')
                elif isinstance(contour, _Obj):
                    hint = ('; a contour is a list of vertex '
                            'objects, not an object')
                elif contour is None:
                    hint = ('; remove the null contour, or '
                            'use "contours": [] for a blank '
                            'glyph')
                else:
                    hint = ('; a contour is a list of '
                            '{"x": int, "y": int, '
                            '"onCurve": bool} vertices')
                raise OutlineError(
                    "TH070", f"glyph {name!r}: contour {ci} must "
                             "be a list of vertices, got "
                             f"{_typename(contour)}{hint}")
            if not contour:
                raise OutlineError(
                    "TH070", f"glyph {name!r}: empty contour is a "
                             "schema violation; a blank glyph is "
                             '"contours":[] (spec 1.1.2(2)) '
                             f"(contour {ci})")
            points += len(contour)
            # Whole-contour fast path (compiler136): a contour
            # of canonical-order, in-range vertices converts in
            # one comprehension; a uniformly permuted field
            # order takes the same pass (compiler148, see
            # _fast_contour).  The filter drops (or the
            # unpack rejects) anything else -- mixed orders,
            # an out-of-range coordinate, a duplicate key, a
            # non-object vertex -- and a None result falls
            # through to the per-vertex loop below, which keeps
            # every message and the error precedence (a later
            # schema error still wins over an earlier range
            # error, recorded there as first_bad).  onCurve is
            # a verified bool on every path that reaches a
            # conversion, so 1/0 by conditional replaces int()
            # (compiler137, result identical).
            fast = _fast_contour(contour)
            if fast is not None:
                contours.append(fast)
                continue
            pts = []
            append = pts.append
            for pi, p in enumerate(contour):
                # Fast path for the well-formed vertex every
                # exporter emits (compiler135): exact fields in
                # any order, int coordinates, bool onCurve.
                # Anything else falls through to the detailed
                # checks below, messages unchanged.  type() is
                # int excludes bool coordinates, as _is_int did.
                if type(p) is obj_type and len(p) == 3:
                    (k1, v1), (k2, v2), (k3, v3) = p
                    if k1 == "x" and k2 == "y" \
                            and k3 == "onCurve":
                        x, y, on = v1, v2, v3
                    elif {k1, k2, k3} == {"x", "y", "onCurve"}:
                        vals = {k1: v1, k2: v2, k3: v3}
                        x, y, on = (vals["x"], vals["y"],
                                    vals["onCurve"])
                    else:
                        x = y = on = None
                    if type(x) is int and type(y) is int \
                            and type(on) is bool:
                        append((x, y, 1 if on else 0))
                        if first_bad is None and not (
                                -32768 <= x <= 32767
                                and -32768 <= y <= 32767):
                            first_bad = (ci, pi, x, y)
                        continue
                where = (f"glyph {name!r} contour {ci} "
                         f"point {pi}")
                # A [x, y, onCurve] array vertex names its
                # object form with its own values
                # (compiler140).
                if isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 3 \
                        and _is_int(p[0]) and _is_int(p[1]) \
                        and isinstance(p[2], bool):
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": %s} instead of an '
                            "array" % (p[0], p[1],
                                       "true" if p[2]
                                       else "false"))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 3 \
                        and _is_int(p[0]) and _is_int(p[1]) \
                        and _is_int(p[2]) and p[2] in (0, 1):
                    # [x, y, 1] array vertex (compiler144):
                    # the 0/1 third element is the onCurve
                    # boolean in exporter tuple form.
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": %s} instead of an '
                            "array" % (p[0], p[1],
                                       "true" if p[2]
                                       else "false"))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 3 \
                        and _is_int(p[0]) and _is_int(p[1]) \
                        and _is_int(p[2]):
                    # [x, y, 2]: only 0/1 are the boolean
                    # in tuple form; any other integer
                    # drew the bare array text
                    # (compiler146).  Guessing true/false
                    # from it would change the outline.
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": true/false} '
                            "instead of an array -- the "
                            "third element %d is not "
                            "true/false (or 1/0)"
                            % (p[0], p[1], p[2]))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 3 \
                        and _is_int(p[0]) and _is_int(p[1]) \
                        and isinstance(p[2], str) \
                        and p[2].strip().lower() in (
                            "true", "false", "yes", "no",
                            "on", "off", "y", "n", "t", "f",
                            "1", "0", "enabled", "disabled",
                            "on-curve", "oncurve", "line",
                            "curve", "off-curve",
                            "offcurve", "move"):
                    # [x, y, "true"] array vertex
                    # (compiler145; enabled/disabled and
                    # the kind words are the object form's
                    # spellings, compiler147).
                    word = p[2].strip().lower()
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": %s} instead of an '
                            "array" % (p[0], p[1],
                                       "true" if word in (
                                           "true", "yes", "on",
                                           "y", "t", "1",
                                           "enabled",
                                           "on-curve",
                                           "oncurve",
                                           "line", "curve",
                                           "move")
                                       else "false"))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 3 \
                        and _is_int(p[0]) and _is_int(p[1]) \
                        and isinstance(p[2], str) \
                        and p[2].strip().lower() in (
                            "corner", "smooth", "tangent",
                            "endpoint", "cubic",
                            "quadratic", "anchor",
                            "control",
                            # compiler149: further
                            # kind words drew the
                            # generic array text.
                            "start", "end", "close",
                            "closed", "sharp", "round",
                            "cusp", "point", "node",
                            # compiler150: further
                            # kind words drew the
                            # generic array text.
                            "inflection", "extreme",
                            "vertex", "segment",
                            "path", "contour",
                            "bezier", "spline", "arc",
                            "implicit", "explicit",
                            "phantom", "interpolated",
                            "touch", "hinted",
                            "unhinted",
                            # compiler151, as above.
                            "glyph", "outline", "shape",
                            "geometry", "drawing",
                            "stroke", "fill", "color",
                            "colour", "layer", "master",
                            "component", "composite",
                            "reference", "handle",
                            "guide", "metric", "advance",
                            "bearing", "kerning",
                            "ligature", "feature",
                            "script", "language",
                            "unicode", "codepoint",
                            "name", "id", "index",
                            "order", "weight", "width",
                            "height", "bbox", "bounds",
                            "origin", "hint",
                            "instruction", "bytecode",
                            "grid", "snap", "transform",
                            "matrix", "scale", "rotate",
                            "flip", "mirror", "reverse",
                            "winding", "open",
                            # compiler152, as above.
                            "rendering", "raster",
                            "subset", "cmap", "lookup",
                            "metrics", "feature-file",
                            "kerning-pair",
                            # compiler153, as above.
                            "liga", "smcp", "onum",
                            "wght", "wdth", "opsz",
                            "greek", "cyrillic",
                            "arabic", "layout", "css",
                            "variation", "variable",
                            # compiler154, as above.
                            "aalt", "halt", "jp78",
                            "xtra", "ytuc", "hiragana",
                            "kanji", "cjk", "digits",
                            "punctuation", "direction",
                            "hyphens",
                            # compiler155, as above.
                            "latn", "cher", "abvm",
                            "rlig", "soft", "wonk",
                            "arrows", "dingbats",
                            "emoticons", "overflow",
                            "textindent",
                            "whitespace",
                            # compiler156.
                            "adlm", "gong", "falt", "rkrf", "ruby", "rond",
                            "bnce", "boxdrawing", "braillepatterns",
                            "lineclamp", "textwrap", "textspacing",
                            # compiler157.
                            "hluw", "ogam", "mgrk", "ss02", "hexp",
                            "sere", "enclosedcjk", "halfwidthforms",
                            "textdecorationline", "overflowx",
                            "tibetan", "kanbun",
                            # compiler158.
                            "geok", "ugaa", "ss11", "cv08",
                            "edpt", "xrot", "cjkunified", "smallformvariants",
                            "textunderline", "overflowanchor", "mongolian", "runic",
                            # compiler159.
                            "vith", "nagm", "ss19", "cv16",
                            "cfar", "rjmo", "textkashidaspace",
                            "fontvariantemoji",
                            "canadiansyllabics", "linearb",
                            "ogham", "braille",
                            # compiler160.
                            "aran", "zsym", "cv30", "hngl",
                            "vrtr", "hyphenatelimitzone", "fontsizeadjust", "samaritan",
                            "cypriotsyllabary", "olditalic", "inscriptionalpahlavi", "psalterpahlavi",
                            # compiler161.
                            "bng2", "vai2", "cv46", "fontvariantmath",
                            "textanchor", "linearbsyllabary",
                            "musicalsymbols", "chesssymbols", "tangut",
                            "nushu", "lycian", "znamenny",
                            # compiler162.
                            "latf", "latg", "cv62", "latin1supplement",
                            "ipaextensions", "greekandcoptic",
                            "hanguljamo", "cjkstrokes", "yisyllables",
                            "kayahli", "myanmarextendeda",
                            "devanagariextended",
                            # compiler163.
                            "cv78", "latinextendede", "hangulsyllables", "privateusearea", "specials", "osage", "vithkuqi", "siddham", "takri", "soyombo", "makasar", "tangsa", "medefaidrin",
                            # compiler164.
                            "gara", "gukh", "krai", "onao", "sunw", "todr",
                            "tutg", "sidt", "bhaiksuki", "marchen",
                            "khmersymbols", "wancho", "adlam",
                            # compiler165.
                            "jpn", "kor", "zho", "ara", "hin", "ben", "tam", "kan", "mal", "tha", "vie", "ind",
                            # compiler166.
                            "en-us", "ja-jp", "ko-kr", "zh-cn", "ar-eg", "hi-in", "bn-in", "ta-in", "th-th", "vi-vn", "id-id", "fr-fr",
                            # compiler167.
                            "jp", "kr", "cn", "tw", "hk", "sg", "my", "ua", "th", "vn", "ph", "mm",
                              # compiler168.
                              "us", "gb", "ca", "nz", "mx", "br", "ar", "cl", "pe", "bo", "py", "uy",

                              # compiler169.
                              "aq", "bi", "bj", "bl", "bn", "bq", "bv", "cd", "cf",
                              "ci", "cv", "cx",
                              # compiler170.
                              "aa", "ab", "ak", "av", "ay", "da", 
                              "dv", "eo", "fa", "ff", "fy", "gv",
                              # compiler171.
                              "aed", "afn", "ang", "aoa", "ars", "awg",
                              "azn", "bam", "bbd", "bdt", "bgn", "bhd",
                              # compiler172.
                              "rsd", "rwf", "sar", "sbd", "scr", "sdg", "sle", "sll", "sos",
                              "srd", "ssp", "stn",
                              # compiler173.
                              "bnb", "usdt", "usdc", "dai", "busd", "wbtc",
                              "steth", "ton", "sui", "apt", "arb", "op",
                              # compiler174.
                              "popcat", "fartcoin", "brett", "manta", "ethfi", "ena",
                              "ondo", "pendle", "jto", "ray", "drift", "kmno",
                              # compiler175.
                              "slerf", "myro", "samo", "wen", "sloth", "michi",
                              "bome", "billy", "mini", "aixbt", "vvaifu", "alch",
                              # compiler176.
                              "yneth", "ynlsde", "pufeth", "ebtc", "solvbtc",
                              "gearbox", "gear", "ageur", "lista", "venus",
                              "xvs", "alpaca"):
                    # [x, y, "corner"] array vertex
                    # (compiler148): the kind word does
                    # not pick true/false, as in the
                    # object form.
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": true/false} '
                            "instead of an array -- %r "
                            "does not say whether the "
                            "point is on the curve"
                            % (p[0], p[1],
                               p[2].strip().lower()))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) >= 4 \
                        and _is_int(p[0]) and _is_int(p[1]):
                    # [x, y, z, onCurve] / [x, y, onCurve,
                    # extra] (compiler147; five or more
                    # elements drew the generic array
                    # text, compiler148): outlines are
                    # 2D and a vertex holds exactly x, y,
                    # onCurve; the generic array text did
                    # not say which element has no home.
                    hint = ('; a vertex holds exactly x, y, '
                            'and onCurve -- outlines are '
                            '2D, so a fourth element (z or '
                            'other extra) has no field; '
                            'write {"x": %d, "y": %d, '
                            '"onCurve": true/false}'
                            % (p[0], p[1]))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 3 \
                        and _is_int(p[0]) and _is_int(p[1]) \
                        and p[2] is None:
                    # [x, y, null]: onCurve must not be
                    # omitted or null, and guessing it
                    # would change the outline
                    # (compiler145).
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": true/false} '
                            "instead of an array -- onCurve "
                            "must not be omitted or null"
                            % (p[0], p[1]))
                elif isinstance(p, list) \
                        and not isinstance(p, _Obj) \
                        and len(p) == 2 \
                        and _is_int(p[0]) and _is_int(p[1]):
                    # [x, y] array vertex: onCurve must not
                    # be omitted, and guessing it would
                    # change the outline (compiler144).
                    hint = ('; write {"x": %d, "y": %d, '
                            '"onCurve": true/false} '
                            "instead of an array -- onCurve "
                            "must not be omitted"
                            % (p[0], p[1]))
                else:
                    hint = ('; a vertex is {"x": int, '
                            '"y": int, "onCurve": bool}'
                            + (', not an array'
                               if isinstance(p, list)
                               and not isinstance(p, _Obj)
                               else '; remove the null vertex'
                               if p is None else ""))
                p = _obj_dict(p, f"{where} vertex", hint=hint)
                detail = _vertex_detail(p)
                if detail is not None:
                    raise OutlineError(
                        "TH070", f"glyph {name!r}: vertex must be "
                                 "{x:int, y:int, onCurve:bool} "
                                 "(onCurve must not be omitted) "
                                 f"at contour {ci} point {pi}: "
                                 f"{detail}")
                x, y = p["x"], p["y"]
                append((x, y, 1 if p["onCurve"] else 0))
                if first_bad is None and not (
                        -32768 <= x <= 32767
                        and -32768 <= y <= 32767):
                    first_bad = (ci, pi, x, y)
            contours.append(pts)
        if len(contours) > 65535 or points > 65535:
            raise OutlineError(
                "TH063", f"glyph {name!r}: contour/point count "
                         "exceeds uint16 maxp field (got "
                         f"{len(contours)} contours, {points} "
                         "points; max 65535 each)")
        if first_bad is not None:
            ci, pi, x, y = first_bad
            raise OutlineError(
                "TH063", f"glyph {name!r}: coordinate ({x}, {y}) "
                         "outside int16 (spec 1.1.2(1)) "
                         f"at contour {ci} point {pi}")
        out[name] = contours
    return out


# --- borrowing from an existing TrueType font ------------------------

_UNI_NAME = re.compile(r"uni([0-9A-Fa-f]{4})|u([0-9A-Fa-f]{4,6})")
_AGL2UV = None
_AGL_TRIED = False


def _agl2uv():
    """fontTools AGL table, imported once (compiler137: the
    per-glyph import in _resolve_in_font repeated for every
    declared glyph of a many-glyph borrow).  None when the
    import fails, as before."""
    global _AGL2UV, _AGL_TRIED
    if not _AGL_TRIED:
        _AGL_TRIED = True
        try:
            from fontTools.agl import AGL2UV
            _AGL2UV = AGL2UV
        except Exception:
            _AGL2UV = None
    return _AGL2UV


_AGL_UNSET = object()


def _resolve_in_font(name: str, order: set, cmap: dict,
                     agl=_AGL_UNSET):
    """Glyph name in the outline font for a declared name, or None
    (compiler then reports TH071).  Exact post name and cmap
    character (single-char name, AGL name, uniXXXX/uXXXXX) must
    agree when both resolve, else TH072.  A many-glyph borrow
    passes the AGL table it fetched once (compiler138); the
    uniXXXX/uXXXXX pattern only runs for names starting with
    'u', the only ones it can match."""
    result = name if name in order else None
    cps = []
    if len(name) == 1:
        cps.append(ord(name))
    if name[:1] == "u":
        m = _UNI_NAME.fullmatch(name)
        if m:
            cps.append(int(m.group(1) or m.group(2), 16))
    if agl is _AGL_UNSET:
        agl = _agl2uv()
    if agl is not None and name in agl:
        cps.append(agl[name])
    for cp in cps:
        hit = cmap.get(cp)
        if hit is None or hit == result:
            continue
        if result is not None:
            # Ambiguous: rebuild the full hit set so the
            # diagnostic lists exactly what it listed before
            # the set-free fast path (compiler137).
            hits = {result}
            hits.update(cmap[cp] for cp in cps if cp in cmap)
            raise OutlineError(
                "TH072", f"glyph {name!r} resolves ambiguously "
                         f"in the outline font: {sorted(hits)} "
                         "(its post name and its cmap character "
                         "point at different glyphs); make the "
                         "two agree in the outline font, or give "
                         "this glyph via --outline-json")
        result = hit
    return result


def load_outline_font(path, declared) -> dict:
    """Borrow outlines of declared simple glyphs from a UPEM-2048
    TrueType font.  declared=None (unparsable source) validates the
    font profile only and borrows nothing."""
    # Sniff only the head (compiler139): read_bytes()[:4]
    # read a whole CJK font to check four bytes.  512 bytes
    # also tell a text/ZIP/XML file from a font binary.
    with open(path, "rb") as fh:
        sniff = fh.read(512)
    head = sniff[:4]
    if not head:
        raise OutlineError("TH070", "outline font is empty; a "
                                    "single UPEM-2048 TrueType "
                                    "font is required")
    if sniff.startswith(b"PK\x03\x04"):
        raise OutlineError("TH070", "outline font file is a "
                                    "ZIP archive; extract the "
                                    "TrueType font and pass "
                                    "that file to --outline-font")
    # PNG/PDF/UTF-16 picks named instead of a bare sfnt
    # version or "looks like text" (compiler140; a PDF
    # header is printable and drew the text message).
    if sniff.startswith(b"\x89PNG"):
        raise OutlineError("TH070", "outline font file is a "
                                    "PNG image; --outline-font "
                                    "takes a TrueType font binary")
    if sniff.startswith(b"%PDF-"):
        raise OutlineError("TH070", "outline font file is a "
                                    "PDF; --outline-font takes "
                                    "a TrueType font binary")
    if sniff.startswith((b"\xff\xfe", b"\xfe\xff")):
        raise OutlineError("TH070", "outline font file looks "
                                    "like UTF-16/32 text; "
                                    "--outline-font takes a "
                                    "TrueType font binary")
    kind = _wrong_file_kind(sniff[:16])
    if kind:
        raise OutlineError("TH070", f"outline font file is "
                                    f"{kind}; --outline-font "
                                    "takes a TrueType font "
                                    "binary")
    if sniff.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] in (b"{", b"["):
        # Swapped outline inputs, as in load_outline_json.
        raise OutlineError(
            "TH070", "outline font file looks like JSON text; "
                     "--outline-font takes a TrueType font, "
                     "canonical JSON goes to --outline-json")
    if sniff.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] == b"<":
        raise OutlineError("TH070", "outline font file looks "
                                    "like XML/SVG text; "
                                    "--outline-font takes a "
                                    "TrueType font binary")
    if head not in (b"\x00\x01\x00\x00", b"true", b"typ1",
                    b"OTTO", b"ttcf", b"wOFF", b"wOF2") \
            and _is_printable_text(sniff):
        # A TOML config or TrueSharp source passed here:
        # printable text, not a font binary (compiler139).
        raise OutlineError("TH070", "outline font file looks "
                                    "like text (a config or "
                                    "source file?); "
                                    "--outline-font takes a "
                                    "TrueType font binary")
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
    # compiler180 (F7): the outline font is a file/CLI input inside
    # the same trust boundary as Modify, so it goes through the
    # Modify structural gate (directory/checksums, required tables,
    # DSIG/variable-font rejection, head/maxp/cmap/post/glyph
    # structure) instead of a bare TTFont open.  Before this, most
    # structural corruption in tables unrelated to the borrowed
    # glyph was silently accepted and several shapes crashed with
    # uncaught exceptions (fixed corpus layer A, outline path).
    # Borrowing itself is unchanged: only declared glyphs' outlines
    # are taken, metrics/kerning are not.
    _modify_dir = str(ROOT / "modify")
    if _modify_dir not in sys.path:
        sys.path.insert(0, _modify_dir)
    import modify_proto as _mp
    try:
        font = _mp.open_input(path)
    except _mp.ModifyError as e:
        raise OutlineError(
            e.code if e.code in _NAMES else "TH070",
            f"outline font is structurally invalid: {e.message}")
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
        agl = _agl2uv()
        for name, composite in declared:
            if composite or name in out:
                continue
            gname = _resolve_in_font(name, order, cmap, agl)
            if gname is None:
                continue  # missing item: compiler reports TH071
            g = glyf[gname]
            if g.numberOfContours == 0:
                out[name] = []
                continue
            # getCoordinates expands composites and excludes the
            # 4 phantom points (spec 1.1.2(3)).  A simple
            # glyph's getCoordinates returns its own
            # coordinates/endPtsOfContours/flags unchanged,
            # so read them directly and skip the call (and,
            # below, the per-point type tests: simple glyf
            # coordinates are ints by construction, only a
            # scaled composite yields floats) (compiler140).
            simple = g.numberOfContours > 0
            if simple:
                coords = g.coordinates
                end_pts = g.endPtsOfContours
                flags = g.flags
            else:
                coords, end_pts, flags = \
                    g.getCoordinates(glyf)
            contours, start = [], 0
            contours_append = contours.append
            # Range validation fused into the conversion
            # (compiler138): the filter drops an out-of-range
            # point, so a short contour -- or a count past
            # uint16 -- redoes the unfiltered conversion and
            # lets _check_counts raise its exact diagnostic
            # in its exact order (count before coordinate).
            # The agreeing path saves _check_counts' second
            # walk over every point.  The filter also drops a
            # float coordinate (compiler139): plain glyf
            # coordinates are already int, and a scaled
            # composite's floats take the redo below, whose
            # int() truncation is the established result.
            points = 0
            bad = False
            for end in end_pts:
                # zip over the contour's slice instead of
                # indexing coords/flags point by point
                # (compiler136).
                if simple:
                    seg = [(x, y, flag & 1)
                           for (x, y), flag in zip(
                               coords[start:end + 1],
                               flags[start:end + 1])
                           if -32768 <= x <= 32767
                           and -32768 <= y <= 32767]
                else:
                    seg = [(x, y, flag & 1)
                           for (x, y), flag in zip(
                               coords[start:end + 1],
                               flags[start:end + 1])
                           if type(x) is int
                           and type(y) is int
                           and -32768 <= x <= 32767
                           and -32768 <= y <= 32767]
                if len(seg) != end - start + 1:
                    bad = True
                points += end - start + 1
                contours_append(seg)
                start = end + 1
            if bad or len(contours) > 65535 or points > 65535:
                contours, start = [], 0
                contours_append = contours.append
                for end in end_pts:
                    contours_append(
                        [(x if type(x) is int else int(x),
                          y if type(y) is int else int(y),
                          flag & 1)
                         for (x, y), flag in zip(
                             coords[start:end + 1],
                             flags[start:end + 1])])
                    start = end + 1
                _check_counts(name, contours)
            out[name] = contours
        return out
    except OutlineError:
        raise
    except Exception as e:
        # compiler180 (F7): corruption that only surfaces while
        # borrowing (cmap/glyf decompile, composite expansion) is a
        # structural diagnostic, never an uncaught exception.
        raise OutlineError(
            "TH070",
            f"outline font cannot be read: {type(e).__name__}: {e}")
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
    ignored: list = []
    missing_names = None
    try:
        if json_path:
            contours = load_outline_json(json_path)
            if declared is not None:
                declared_names = {n for n, _c in declared}
                # The missing-glyph list below used to
                # re-scan declared after this loop
                # (compiler155); collecting the simple
                # declared names with no outline item
                # here gives the same list, since the
                # extra-item filter below removes only
                # undeclared names.  The TH072 raise
                # order is unchanged.
                missing_names = []
                for name, composite in declared:
                    if composite:
                        if contours.get(name):
                            raise OutlineError(
                                "TH072",
                                f"composite glyph {name!r} "
                                "given a non-empty outline "
                                "item (spec 1.1.2(4)); remove "
                                "the item (or make it "
                                '"contours": []), or drop the '
                                "compose from the declaration")
                    elif name not in contours:
                        missing_names.append(name)
                # Extra items are ignored (1.1.2(4)); in
                # particular an undeclared .notdef item must not
                # perturb the auto-synthesized .notdef metrics.
                # They are still named in the summary info: a
                # mistyped glyph name in the JSON is otherwise
                # invisible until the declared glyph it meant
                # fails as TH071, with no sign of the near miss.
                # The subset test is the same question
                # in C (compiler155): with nothing
                # extra, the generator scan and sort
                # below only re-derive [].
                ignored = [] if contours.keys() \
                    <= declared_names else sorted(
                        n for n in contours
                        if n not in declared_names)
                if ignored:
                    # With nothing extra the filter is the
                    # identity; skip copying a many-glyph dict
                    # (compiler137, result identical).
                    contours = {n: c for n, c in contours.items()
                                if n in declared_names}
        else:
            contours = load_outline_font(font_path, declared)
    except OutlineError:
        if declared is None:
            return {}, {"kind": kind, "path": str(path),
                        "glyphs": 0, "deferred": True}
        raise
    info = {"kind": kind, "path": str(path),
            "glyphs": len(contours)}
    if ignored:
        info["ignored_glyphs"] = ignored
    if declared is not None:
        # Declared simple glyphs with no outline item: the
        # compiler reports TH071 for them, and the JSON summary
        # (which carries this info even on that error) can name
        # them all at once instead of one compile per glyph.
        missing = sorted(set(missing_names)) \
            if missing_names is not None else sorted(
                {n for n, composite in declared
                 if not composite and n not in contours})
        if missing:
            info["missing_glyphs"] = missing
    return contours, info
