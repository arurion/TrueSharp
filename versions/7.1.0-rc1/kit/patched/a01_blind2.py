#!/usr/bin/env python3
"""TrueSharp 7.0.0-rc64 A01 blind checker, expanded (blind2).

Written ONLY from spec/truesharp-spec-7.0.0-rc64-draft.md (U01-U15
reflected), reports/a01-u-spec.md, and kit/patched/a01_blind_impl.py
(imported as the lexical/parser base).  No other kit/modify code or
existing tests were read.

Public API (see reports/a01-blind2.md for the full contract):

  check2(source, outline=None, profile=None) -> Result2
      source : bytes | str (TrueSharp source)
      outline: None | dict in the 1.1.2 canonical schema
               {"unitsPerEm": 2048, "glyphs": {name: {"contours":
               [[{"x": int, "y": int, "onCurve": bool}, ...], ...]}}}
               ("glyphs" may also be a list of [name, item] pairs so
               duplicate items -- TH072 -- are representable; a bare
               {"contours": [...]} applies to every declared glyph).
               None means "not supplied": outline-dependent verdicts
               become undetermined instead of TH071.
      profile: None (Standalone) | dict describing a Modify Profile
               input font + settings (schema in the report; fields:
               kind/format/tables/unitsPerEm/mode/components/
               stab_host_time/input_path/output_path/glyphs/offsets/
               existing/head_y_max/band/orphan_refs/checksum_ok...).
      Result2(accepted, code, position, message, warnings,
              undetermined): accepted True/False/None(undetermined),
      code = first fatal diagnostic (7.1 phase order, then source
      order), warnings = tuple of (code, position, message) reported
      only when there is no fatal diagnostic, undetermined = tuple of
      reason strings for points the given inputs do not decide.

  extract2(contours, selector, upem=2048, cap_ref=None, band=None)
      -> dict(status='ok'|'TH004'|'TH067'|'undetermined', verts,
              rep, axis, type, edges, message)
      selector in {VerticalPair.Leftmost, VerticalPair.Rightmost,
      HorizontalBar.Middle, Baseline, CapHeight,
      Contour[i].Extremes.Top|Bottom|Left|Right}.
      Curved (off-curve) contours are decided by the 3.6.1 finite
      procedure (critical-position subdivision + exact winding of the
      true quadratic curves); only a coverage value within numerical
      reach of the 1/2-1e-9 threshold is undetermined.

  predict(source, outline=None, profile=None) -> dict
      For accepted programs: per-glyph Phase-ordered operation list,
      when-arm DELTAP/SHPIX classification, canonical resource totals
      (Storage/CVT/FDEF/depth/stack peak), and observable constant
      results.  For rejected/undetermined programs it returns the
      check2 verdict and no fabricated operations.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a01_blind_impl as blind
from a01_blind_impl import (Lexer, Parser, SyntaxFailure, Diag, node,
                            is_zero_poly, KEYWORDS, SCALARS, UNITS,
                            GEO_TYPES, SELECTOR_BASES, GEO_METHODS,
                            INT_MAX, INT_MIN_MAG)

PH_LEX, PH_SYN, PH_NAME, PH_TYPE, PH_GEO, PH_RES, PH_PROF = range(7)
PHASE_OF = {}
for _ph, _codes in [
        (PH_LEX, "TH029 TH034"), (PH_NAME, "TH005 TH010 TH011 TH018 TH028 "
         "TH033 TH042 TH050 TH051 TH057"),
        (PH_TYPE, "TH007 TH008 TH009 TH012 TH013 TH014 TH015 TH016 TH017 "
         "TH019 TH020 TH021 TH022 TH023 TH024 TH025 TH026 TH027 TH030 "
         "TH031 TH032 TH036 TH038 TH039 TH040 TH041 TH043 TH044 TH045 "
         "TH046 TH047 TH048 TH049 TH052 TH053 TH054 TH056 TH058 TH059 "
         "TH060 TH061 TH062 TH065 TH066 TH069 TH074 TH103 TH104 TH106 "
         "TH107"),
        (PH_GEO, "TH002 TH004 TH055 TH062 TH064 TH067 TH068 TH075"),
        (PH_RES, "TH063 TH101 TH102 TH105 TH108 TH109 TH110 TH111 TH112 "
         "TH115 TH116"),
        (PH_PROF, "TH070 TH071 TH072 TH073 TH113")]:
    for _c in _codes.split():
        PHASE_OF.setdefault(_c, _ph)
# TH062 is listed in the geometry phase in 7.1; keep that.
PHASE_OF["TH062"] = PH_GEO
REGISTERED = (
    "TH001 TH002 TH004 TH005 TH007 TH008 TH009 TH010 TH011 TH012 TH013 "
    "TH014 TH015 TH016 TH017 TH018 TH019 TH020 TH021 TH022 TH023 TH024 "
    "TH025 TH026 TH027 TH028 TH029 TH030 TH031 TH032 TH033 TH034 TH036 "
    "TH038 TH039 TH040 TH041 TH042 TH043 TH044 TH045 TH046 TH047 TH048 "
    "TH049 TH050 TH051 TH052 TH053 TH054 TH055 TH056 TH057 TH058 TH059 "
    "TH060 TH061 TH062 TH063 TH064 TH065 TH066 TH067 TH068 TH069 TH070 "
    "TH071 TH072 TH073 TH074 TH101 TH102 TH103 TH104 TH105 TH106 TH107 "
    "TH108 TH109 TH110 TH111 TH112 TH113 TH115 TH116 TH201 TH202 TH203 "
    "TH206 TH235 TH237").split()
WARNING_CODES = {"TH201", "TH202", "TH203", "TH206", "TH235", "TH237"}
PROTECTED = set(
    "Render PreserveNativeOutlines Selector PointRef EdgeRef StemPair "
    "VerticalStemPair HorizontalStemPair TokenRef VerticalPair "
    "HorizontalBar Contour Baseline CapHeight Width Height Extremes "
    "Leftmost Rightmost Middle Outer Inner Top Bottom Left Right length "
    "AlignToGrid ConstrainTo InterpolateBetween Shift ShiftX ShiftY "
    "RandomSinglePoint All Discrete Continuous IgnoreDof RawPoints "
    "AllowStackGlitch AllowCorruptor raw_pt Tokens void".split())
UNSAFE_FLAGS = {"IgnoreDof", "RawPoints", "AllowStackGlitch",
                "AllowCorruptor"}
RENDER_PARAMS = {"GridFit", "Grayscale", "ClearType", "SymmetricGridFit",
                 "PreserveClearTypeV40"}
# AGL 2.0 subset (spec 5.2.5 references the full external list; names
# outside this subset are treated as unmapped development glyphs, which
# is recorded as undetermined only when it could change a verdict).
AGL = {c: ord(c) for c in
       "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"}
AGL.update({"acute": 0xB4, "grave": 0x60, "circumflex": 0x5E,
            "tilde": 0x7E, "macron": 0xAF, "breve": 0x2D8,
            "dotaccent": 0x2D9, "dieresis": 0xA8, "ring": 0x2DA,
            "cedilla": 0xB8, "hungarumlaut": 0x2DD, "ogonek": 0x2DB,
            "caron": 0x2C7, "space": 0x20, "period": 0x2E, "comma": 0x2C,
            "hyphen": 0x2D, "underscore": 0x5F, "exclam": 0x21,
            "question": 0x3F, "colon": 0x3A, "semicolon": 0x3B,
            "parenleft": 0x28, "parenright": 0x29, "bracketleft": 0x5B,
            "bracketright": 0x5D, "braceleft": 0x7B, "braceright": 0x7D,
            "slash": 0x2F, "backslash": 0x5C, "ampersand": 0x26,
            "asterisk": 0x2A, "plus": 0x2B, "equal": 0x3D,
            "less": 0x3C, "greater": 0x3E, "at": 0x40, "dollar": 0x24,
            "percent": 0x25, "numbersign": 0x23, "quotedbl": 0x22,
            "quotesingle": 0x27, "AE": 0xC6, "ae": 0xE6, "OE": 0x152,
            "oe": 0x153, "SS": 0x1E9E, "germandbls": 0xDF,
            "Eth": 0xD0, "eth": 0xF0, "Thorn": 0xDE, "thorn": 0xFE,
            "Scaron": 0x160, "scaron": 0x161, "Zcaron": 0x17D,
            "zcaron": 0x17E, "Ydieresis": 0x178, "ydieresis": 0xFF,
            "Lslash": 0x141, "lslash": 0x142, "Oslash": 0xD8,
            "oslash": 0xF8, "Scedilla": 0x15E, "scedilla": 0x15F,
            "Idotaccent": 0x130, "dotlessi": 0x131})


@dataclass
class Result2:
    accepted: bool | None
    code: str | None = None
    position: int | None = None
    message: str = ""
    warnings: tuple = ()
    undetermined: tuple = ()

    def __repr__(self):
        return (f"Result2(accepted={self.accepted}, code={self.code}, "
                f"position={self.position}, warnings="
                f"{[w[0] for w in self.warnings]}, undetermined="
                f"{list(self.undetermined)!r}, message={self.message!r})")


# ---------------------------------------------------------------------------
# Parser extension: structured when/stab/asm, unsafe flags, Render args,
# kerning names (the base parser raw-spans / skips these).
# ---------------------------------------------------------------------------
class Parser2(Parser):
    def parse_top(self):
        tok = self.cur()
        if self.at("["):
            return self._attribute()
        if self.at("kerning"):
            self.eat(); self.eat("{")
            pairs = []
            while not self.at("}"):
                p = self.eat("pair"); self.eat("(")
                a = self.cur()
                if a.kind != "STRING":
                    raise SyntaxFailure(a.pos, "kerning name must be string")
                self.eat(); self.eat(",")
                b = self.cur()
                if b.kind != "STRING":
                    raise SyntaxFailure(b.pos, "kerning name must be string")
                self.eat(); self.eat(")"); self.eat("=>")
                pairs.append(node("kernpair", p.pos, a=a.value, b=b.value,
                                  expr=self.parse_expr()))
                self.eat(";")
            self.eat("}")
            return node("kerning", tok.pos, pairs=pairs)
        return super().parse_top()

    def _attribute(self):
        start = self.eat("[")
        name = self.cur()
        if name.kind != "IDENT":
            raise SyntaxFailure(name.pos, "bad attribute")
        self.eat()
        if name.text == "PreserveNativeOutlines":
            self.eat("]")
            g = self.parse_glyph()
            g["preserve"] = True
            return g
        if name.text != "Render":
            raise SyntaxFailure(name.pos, f"unknown attribute {name.text}")
        self.eat("(")
        args = []
        if not self.at(")"):
            while True:
                p = self.cur()
                if p.kind != "IDENT":
                    raise SyntaxFailure(p.pos, "Render parameter name")
                self.eat(); self.eat("=")
                # AttributeArg ::= Ident "=" Literal
                neg = False
                if self.at("-"):
                    self.eat(); neg = True
                v = self.cur()
                if v.text in ("true", "false") and not neg:
                    val = ("bool", v.text == "true")
                elif v.kind == "INT":
                    val = ("int", -v.value if neg else v.value)
                elif v.kind == "UNIT":
                    val = (v.value[0], -v.value[1] if neg else v.value[1])
                elif v.kind == "STRING" and not neg:
                    val = ("string", v.value)
                else:
                    raise SyntaxFailure(v.pos, "Render value must be literal")
                self.eat()
                args.append((p.text, val, p.pos))
                if self.at(","):
                    self.eat(",")
                    continue
                break
        self.eat(")"); self.eat("]")
        return node("render", start.pos, args=args)

    def _unsafe_flags(self):
        """After 'unsafe': optional (Flag {|/, Flag}). -> [(name,pos)]"""
        flags = []
        if self.at("("):
            self.eat("(")
            while True:
                f = self.cur()
                if f.kind != "IDENT":
                    raise SyntaxFailure(f.pos, "unsafe flag name")
                self.eat()
                flags.append((f.text, f.pos))
                if self.at(",") or self.at("|"):
                    self.eat()
                    continue
                break
            self.eat(")")
        return flags

    def parse_glyph(self):
        start = self.cur()
        flags = []
        if self.at("unsafe"):
            self.eat("unsafe")
            flags = self._unsafe_flags()
        self.eat("glyph")
        self.eat("(")
        name = self.cur()
        if name.kind != "STRING":
            raise SyntaxFailure(name.pos, "glyph needs a string name")
        self.eat(); self.eat(")"); self.eat("{")
        members = self.parse_members("}")
        self.eat("}")
        return node("glyph", start.pos, name=name.value, members=members,
                    flags=flags, preserve=False)

    def parse_member(self):
        tok = self.cur()
        if self.at("when"):
            return self._parse_when()
        if self.at("stab"):
            return self._parse_stab()
        if self.at("asm"):
            return self._parse_asm()
        if self.at("unsafe"):
            self.eat()
            flags = self._unsafe_flags()
            blk = self.parse_block()
            return node("unsafe", tok.pos, members=blk["members"],
                        flags=flags)
        return super().parse_member()

    def _parse_when(self):
        tok = self.eat("when")
        self.eat("(")
        if not self.at("ppem"):
            raise SyntaxFailure(self.cur().pos, "when needs (ppem)")
        self.eat(); self.eat(")"); self.eat("{")
        arms = []
        while not self.at("}"):
            apos = self.cur().pos
            if self.at("in"):
                self.eat()
                lo = self._match_int(); self.eat(".."); hi = self._match_int()
                rng = ("in", lo, hi)
            elif self.cur().text in ("<", "<=", ">", ">=", "=="):
                op = self.eat().text
                rng = (op, self._match_int())
            else:
                raise SyntaxFailure(self.cur().pos, "bad when MatchRange")
            self.eat("=>")
            if self.at("{"):
                self.eat("{")
                actions = []
                while not self.at("}"):
                    actions.append(self.parse_expr())
                    self.eat(";")
                self.eat("}")
            else:
                actions = [self.parse_expr()]
            if self.at(",") or self.at(";"):
                self.eat()
            arms.append(node("whenarm", apos, range=rng, actions=actions))
        self.eat("}")
        return node("when", tok.pos, arms=arms)

    def _match_int(self):
        t = self.cur()
        if t.kind != "INT":
            raise SyntaxFailure(t.pos, "MatchRange needs IntLiteral")
        self.eat()
        return (t.value, t.pos, t.text)

    def _parse_stab(self):
        tok = self.eat("stab")
        self.eat("{")
        props = []
        while not self.at("}"):
            p = self.cur()
            if p.text == "interval":
                self.eat(); self.eat("=")
                props.append(node("stabprop", p.pos, name="interval",
                                  expr=self.parse_expr()))
                self.eat(";")
            elif p.text in ("select", "stepping"):
                self.eat(); self.eat("=")
                v = self.cur()
                allowed = ({"RandomSinglePoint", "All"} if p.text == "select"
                           else {"Discrete", "Continuous"})
                if v.kind != "IDENT" or v.text not in allowed:
                    raise SyntaxFailure(v.pos, f"bad {p.text} value")
                self.eat(); self.eat(";")
                props.append(node("stabprop", p.pos, name=p.text,
                                  value=v.text))
            elif p.text == "inject_bytecode_glitch":
                self.eat(); self.eat("=")
                props.append(node("stabprop", p.pos,
                                  name="inject_bytecode_glitch",
                                  expr=self.parse_expr()))
                self.eat(";")
            elif p.text == "displacement":
                self.eat(); self.eat("{")
                dprops = []
                while not self.at("}"):
                    d = self.cur()
                    if d.text == "default":
                        self.eat(); self.eat("=")
                        dprops.append(node("dispprop", d.pos, name="default",
                                           expr=self.parse_expr()))
                        self.eat(";")
                    elif d.text == "exceptions":
                        self.eat(); self.eat("="); self.eat("{")
                        exc = []
                        while not self.at("}"):
                            lhs = self.parse_expr()
                            self.eat("=>")
                            exc.append(node("exception", lhs["pos"],
                                            lhs=lhs,
                                            expr=self.parse_expr()))
                            if self.at(","):
                                self.eat(",")
                            else:
                                break
                        self.eat("}"); self.eat(";")
                        dprops.append(node("dispprop", d.pos,
                                           name="exceptions", exc=exc))
                    else:
                        raise SyntaxFailure(d.pos, "bad displacement prop")
                self.eat("}")
                props.append(node("stabprop", p.pos, name="displacement",
                                  dprops=dprops))
            else:
                raise SyntaxFailure(p.pos, "bad stab property")
        self.eat("}")
        return node("stab", tok.pos, props=props)

    def _parse_asm(self):
        tok = self.eat("asm")
        self.eat("{")
        instrs = []
        while not self.at("}"):
            m = self.cur()
            if m.kind not in ("IDENT", "KW"):
                raise SyntaxFailure(m.pos, "asm mnemonic expected")
            self.eat()
            flags = None
            if self.at("["):
                self.eat("[")
                if self.at("]"):
                    flags = []
                else:
                    f = self.cur()
                    if f.kind != "INT":
                        raise SyntaxFailure(f.pos, "asm flags IntLiteral")
                    self.eat()
                    flags = f.value
                self.eat("]")
            args = []
            if self.cur().kind == "INT" or self.at("-"):
                while True:
                    neg = False
                    if self.at("-"):
                        self.eat(); neg = True
                    a = self.cur()
                    if a.kind != "INT":
                        raise SyntaxFailure(a.pos, "asm int argument")
                    self.eat()
                    args.append(-a.value if neg else a.value)
                    if self.at(","):
                        self.eat(",")
                        continue
                    break
            self.eat(";")
            instrs.append(node("asminstr", m.pos, name=m.text,
                               flags=flags, args=args))
        self.eat("}")
        return node("asm", tok.pos, instrs=instrs)


# ---------------------------------------------------------------------------
# Outline schema (1.1.2) and selector extraction (3.6.1, curved included)
# ---------------------------------------------------------------------------
def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def validate_outline(outline, upem_expected=None):
    """-> (glyphs, diags, coord_overflow)
    glyphs: name -> contours [[(x,y,on),...],...] (first item wins;
    duplicates recorded as TH072 diags).  diags: list of (code,msg)
    profile-phase.  coord_overflow: list of glyph names with a
    coordinate outside int16 (TH063, resource phase)."""
    diags, glyphs, overflow = [], {}, []
    if outline is None:
        return glyphs, diags, overflow
    if not isinstance(outline, dict):
        return glyphs, [("TH070", "outline is not an object")], overflow
    if set(outline) - {"unitsPerEm", "glyphs", "contours", "headYMax"}:
        diags.append(("TH070", "unknown outline field"))
    upem = outline.get("unitsPerEm")
    if "glyphs" in outline or "unitsPerEm" in outline:
        if not _is_int(upem):
            diags.append(("TH070", "unitsPerEm missing/not integer"))
        elif upem_expected is not None and upem != upem_expected:
            diags.append(("TH070",
                          f"unitsPerEm {upem} != {upem_expected}"))
    raw = outline.get("glyphs")
    items = []
    if raw is None and "contours" in outline:
        items = [(None, {"contours": outline["contours"]})]
    elif isinstance(raw, dict):
        items = list(raw.items())
    elif isinstance(raw, list):
        for it in raw:
            if isinstance(it, (list, tuple)) and len(it) == 2:
                items.append((it[0], it[1]))
            else:
                diags.append(("TH070", "glyphs list item not [name,item]"))
    elif raw is not None:
        diags.append(("TH070", "glyphs is not an object/list"))
    for name, item in items:
        if name in glyphs:
            diags.append(("TH072", f"duplicate outline item {name!r}"))
            continue
        contours = _validate_glyph_item(item, diags)
        if contours is None:
            glyphs[name] = None
            continue
        glyphs[name] = contours
        if any(not (-32768 <= x <= 32767 and -32768 <= y <= 32767)
               for c in contours for x, y, _ in c):
            overflow.append(name)
    return glyphs, diags, overflow


def _validate_glyph_item(item, diags):
    if not isinstance(item, dict) or set(item) != {"contours"}:
        diags.append(("TH070", "glyph item must be {contours:[...]}"))
        return None
    contours = item["contours"]
    if not isinstance(contours, list):
        diags.append(("TH070", "contours not a list"))
        return None
    out = []
    for contour in contours:
        if not isinstance(contour, list) or not contour:
            diags.append(("TH070", "empty contour (use contours:[] "
                                   "for a blank glyph)"))
            return None
        pts = []
        for p in contour:
            if not isinstance(p, dict) or set(p) != {"x", "y", "onCurve"} \
                    or not _is_int(p["x"]) or not _is_int(p["y"]) \
                    or not isinstance(p["onCurve"], bool):
                diags.append(("TH070", "vertex must be "
                                       "{x:int,y:int,onCurve:bool}"))
                return None
            pts.append((p["x"], p["y"], p["onCurve"]))
        out.append(pts)
    return out


def _bez(p0, p1, p2, t):
    mt = 1 - t
    return (mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
            mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1])


def _pieces(contours):
    """All quadratic pieces (p0,p1,p2) with implied on-curve joints.
    Straight segments are pieces with p1 = midpoint."""
    pieces = []
    for contour in contours:
        n = len(contour)
        if n == 0:
            continue
        # expanded vertex ring with implied on-curve points inserted
        ring = []          # (x, y, on, orig_index_or_None)
        base = sum(len(c) for c in contours[:contours.index(contour)]) \
            if False else None
        for i, (x, y, on) in enumerate(contour):
            ring.append((Fraction(x), Fraction(y), on, i))
            nx, ny, non = contour[(i + 1) % n]
            if not on and not non:
                ring.append((Fraction(x + nx, 2), Fraction(y + ny, 2),
                             True, None))
        if not any(on for _, _, on, _ in ring):
            # all off-curve: implied joint before first vertex
            x0, y0 = ring[0][0], ring[0][1]
            xl, yl = ring[-1][0], ring[-1][1]
            ring.insert(0, ((x0 + xl) / 2, (y0 + yl) / 2, True, None))
        # rotate to start at an on-curve point
        s = next(i for i, r in enumerate(ring) if r[2])
        ring = ring[s:] + ring[:s]
        i = 0
        m = len(ring)
        while i < m:
            p0 = ring[i]
            nxt = ring[(i + 1) % m]
            if nxt[2]:
                mid = ((p0[0] + nxt[0]) / 2, (p0[1] + nxt[1]) / 2)
                pieces.append(((p0[0], p0[1]), mid, (nxt[0], nxt[1])))
                i += 1
            else:
                p2 = ring[(i + 2) % m]
                pieces.append(((p0[0], p0[1]), (nxt[0], nxt[1]),
                               (p2[0], p2[1])))
                i += 2
    return pieces


def _winding_curved(pieces, x, y):
    """Nonzero winding of (x,y) wrt true quadratic pieces (floats ok;
    caller avoids boundary points).  Ray in +x direction."""
    wn = 0
    for p0, p1, p2 in pieces:
        # y(t) quadratic coefficients
        ay = p0[1] - 2 * p1[1] + p2[1]
        by = 2 * (p1[1] - p0[1])
        cy = p0[1] - y
        roots = []
        if abs(ay) < 1e-12:
            if abs(by) > 1e-12:
                roots = [-cy / by]
        else:
            disc = by * by - 4 * ay * cy
            if disc >= 0:
                sq = math.sqrt(disc)
                roots = [(-by - sq) / (2 * ay), (-by + sq) / (2 * ay)]
        for t in roots:
            if t < 0 or t >= 1:
                continue
            px, _ = _bez(p0, p1, p2, t)
            if px <= x:
                continue
            dy = 2 * ay * t + by
            if dy > 0:
                wn += 1
            elif dy < 0:
                wn -= 1
    return wn


def _sections(contour, base):
    """3.6.1(1) sections: maximal on->off*->on spans.
    -> list of dict(verts=[global idx], pts=[(x,y,on)], pieces=[...],
    start=(x,y), end=(x,y)) ; all-off-curve contour = one section whose
    ends are the implied joint before the first vertex."""
    n = len(contour)
    pts = [(Fraction(x), Fraction(y), on) for x, y, on in contour]
    if not any(on for _, _, on in pts):
        jx = (pts[-1][0] + pts[0][0]) / 2
        jy = (pts[-1][1] + pts[0][1]) / 2
        return [{"verts": [base + i for i in range(n)], "pts": pts,
                 "start": (jx, jy), "end": (jx, jy), "all_off": True}]
    start = next(i for i in range(n) if pts[i][2])
    order = [(start + k) % n for k in range(n)]
    sections, cur = [], [order[0]]
    for idx in order[1:]:
        cur.append(idx)
        if pts[idx][2]:
            sections.append(cur)
            cur = [idx]
    if cur and cur[0] != order[0]:  # trailing span wraps to first on
        sections.append(cur + [order[0]])
    out = []
    for sec in sections:
        out.append({"verts": [base + i for i in sec],
                    "pts": [pts[i] for i in sec],
                    "start": (pts[sec[0]][0], pts[sec[0]][1]),
                    "end": (pts[sec[-1]][0], pts[sec[-1]][1]),
                    "all_off": False})
    return out


def _section_pieces(sec):
    """Quadratic pieces of a section (implied joints inserted)."""
    ring = [(x, y, on) for x, y, on in sec["pts"]]
    if sec["all_off"]:
        ring = [(sec["start"][0], sec["start"][1], True)] + ring + \
               [(sec["end"][0], sec["end"][1], True)]
    exp = []
    for i, (x, y, on) in enumerate(ring):
        exp.append((x, y, on))
        if i + 1 < len(ring):
            nx, ny, non = ring[i + 1]
            if not on and not non:
                exp.append(((x + nx) / 2, (y + ny) / 2, True))
    pieces, i = [], 0
    while i < len(exp) - 1:
        p0 = exp[i]
        if exp[i + 1][2]:
            p2 = exp[i + 1]
            pieces.append(((p0[0], p0[1]),
                           ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2),
                           (p2[0], p2[1])))
            i += 1
        else:
            p1, p2 = exp[i + 1], exp[i + 2]
            pieces.append(((p0[0], p0[1]), (p1[0], p1[1]),
                           (p2[0], p2[1])))
            i += 2
    return pieces


def _proj_extrema(pieces, axis):
    """(lo,hi) of projection coordinate (axis 0=x,1=y) over pieces."""
    vals = []
    for p0, p1, p2 in pieces:
        a, b, c = p0[axis], p1[axis], p2[axis]
        vals += [a, c]
        den = a - 2 * b + c
        if den != 0:
            t = (a - b) / den
            if 0 < t < 1:
                vals.append(_bez(p0, p1, p2, t)[axis])
    return min(vals), max(vals)


def _candidate_edges(contours, vertical):
    """3.6.1(1)(2): candidate edges for vertical stems / horizontal bars."""
    edges = []
    base = 0
    for ci, contour in enumerate(contours):
        secs = _sections(contour, base)
        chords = []   # (verts, p_from, p_to, section_ids)
        for si, sec in enumerate(secs):
            dx = sec["end"][0] - sec["start"][0]
            dy = sec["end"][1] - sec["start"][1]
            has_off = any(not on for _, _, on in sec["pts"])
            if has_off and not sec["all_off"] and _dir_ok(dx, dy, vertical):
                pieces = _section_pieces(sec)
                lo, hi = _proj_extrema(pieces, 1 if vertical else 0)
                avg = ((sec["start"][0] + sec["end"][0]) / 2 if vertical
                       else (sec["start"][1] + sec["end"][1]) / 2)
                edges.append({"contour": ci, "verts": frozenset(sec["verts"]),
                              "avg": avg, "lo": lo, "hi": hi,
                              "sections": {(ci, si)}, "pieces": pieces,
                              "secant": (sec["start"], sec["end"]),
                              "curved": True})
            else:
                # chords between consecutive original vertices (cyclic
                # within the section's vertex list; section end is the
                # next section's start, so chords tile the contour)
                vs = sec["verts"]
                for k in range(len(vs) - 1):
                    chords.append(([vs[k], vs[k + 1]],
                                   contour[vs[k] - base][:2],
                                   contour[vs[k + 1] - base][:2], {(ci, si)}))
        # merge collinear same-direction consecutive chord runs (cyclic)
        merged = []
        for verts, p, q, sids in chords:
            if p == q:
                continue
            if merged and merged[-1][0][-1] == verts[0]:
                mp, mq = merged[-1][1], merged[-1][2]
                d1 = (mq[0] - mp[0], mq[1] - mp[1])
                d2 = (q[0] - p[0], q[1] - p[1])
                if d1[0] * d2[1] == d1[1] * d2[0] and \
                        d1[0] * d2[0] + d1[1] * d2[1] > 0:
                    merged[-1][0].append(verts[1])
                    merged[-1][2] = q
                    merged[-1][3] |= sids
                    continue
            merged.append([list(verts), p, q, set(sids)])
        if len(merged) > 1 and merged[-1][0][-1] == merged[0][0][0]:
            lp, lq = merged[-1][1], merged[-1][2]
            fp, fq = merged[0][1], merged[0][2]
            d1 = (lq[0] - lp[0], lq[1] - lp[1])
            d2 = (fq[0] - fp[0], fq[1] - fp[1])
            if d1[0] * d2[1] == d1[1] * d2[0] and \
                    d1[0] * d2[0] + d1[1] * d2[1] > 0:
                merged[0][0] = merged[-1][0] + merged[0][0][1:]
                merged[0][1] = lp
                merged[0][3] |= merged[-1][3]
                merged.pop()
        for verts, p, q, sids in merged:
            dx, dy = Fraction(q[0] - p[0]), Fraction(q[1] - p[1])
            if not _dir_ok(dx, dy, vertical):
                continue
            pf = (Fraction(p[0]), Fraction(p[1]))
            qf = (Fraction(q[0]), Fraction(q[1]))
            mid = ((pf[0] + qf[0]) / 2, (pf[1] + qf[1]) / 2)
            if vertical:
                avg, lo, hi = mid[0], min(pf[1], qf[1]), max(pf[1], qf[1])
            else:
                avg, lo, hi = mid[1], min(pf[0], qf[0]), max(pf[0], qf[0])
            edges.append({"contour": ci, "verts": frozenset(verts),
                          "avg": avg, "lo": lo, "hi": hi, "sections": sids,
                          "pieces": [(pf, mid, qf)], "secant": (pf, qf),
                          "curved": False})
        base += len(contour)
    # identical candidates count once (3.6.1(1))
    uniq = []
    for e in edges:
        if not any(e["contour"] == u["contour"] and e["verts"] == u["verts"]
                   and e["avg"] == u["avg"] and e["lo"] == u["lo"]
                   and e["hi"] == u["hi"] for u in uniq):
            uniq.append(e)
    return uniq


def _dir_ok(dx, dy, vertical):
    if vertical:
        return abs(dy) > 0 and abs(dx) * 4 <= abs(dy)
    return abs(dx) > 0 and abs(dy) * 4 <= abs(dx)


def _edge_value(edge, u, vertical):
    """Boundary value v(u): piece value closest to the secant (3.6.1(5));
    secant value when no piece covers u.  Floats."""
    (sx1, sy1), (sx2, sy2) = [(float(a), float(b)) for a, b in edge["secant"]]
    if vertical:
        sec = sx1 if sy2 == sy1 else sx1 + (sx2 - sx1) * (u - sy1) / (sy2 - sy1)
    else:
        sec = sy1 if sx2 == sx1 else sy1 + (sy2 - sy1) * (u - sx1) / (sx2 - sx1)
    best = None
    for p0, p1, p2 in edge["pieces"]:
        p0 = (float(p0[0]), float(p0[1])); p1 = (float(p1[0]), float(p1[1]))
        p2 = (float(p2[0]), float(p2[1]))
        ai = 1 if vertical else 0
        a = p0[ai] - 2 * p1[ai] + p2[ai]
        b = 2 * (p1[ai] - p0[ai])
        c = p0[ai] - u
        roots = []
        if abs(a) < 1e-12:
            if abs(b) > 1e-12:
                roots = [-c / b]
        else:
            disc = b * b - 4 * a * c
            if disc >= -1e-9:
                sq = math.sqrt(max(disc, 0.0))
                roots = [(-b - sq) / (2 * a), (-b + sq) / (2 * a)]
        for t in roots:
            if -1e-9 <= t <= 1 + 1e-9:
                t = min(max(t, 0.0), 1.0)
                v = _bez(p0, p1, p2, t)[0 if vertical else 1]
                key = (abs(v - sec), v)
                if best is None or key < best[0]:
                    best = (key, v)
    return best[1] if best else sec


def _material_coverage(contours, pieces, low, high, olo, ohi, vertical):
    """Covered length / overlap length per 3.6.1(5)+U02 finite
    procedure: subdivide at critical positions (piece projection
    endpoints/extrema of all pieces, secant crossings approximated by
    adaptive refinement) and evaluate the material predicate at exact
    midpoints.  Returns (coverage_float, near_boundary_bool)."""
    if ohi <= olo:
        return 0.0, False
    crit = {float(olo), float(ohi)}
    ai = 1 if vertical else 0
    for p0, p1, p2 in pieces:
        for p in (p0, p2):
            v = float(p[ai])
            if olo < v < ohi:
                crit.add(v)
        a, b, c = p0[ai], p1[ai], p2[ai]
        den = a - 2 * b + c
        if den != 0:
            t = (a - b) / den
            if 0 < t < 1:
                v = float(_bez(p0, p1, p2, t)[ai])
                if olo < v < ohi:
                    crit.add(v)
    pts = sorted(crit)
    # adaptive refinement: split intervals whose endpoint predicates
    # (sampled just inside) disagree, down to a tiny width.
    def predicate(u):
        a = _edge_value(low, u, vertical)
        b = _edge_value(high, u, vertical)
        if not a < b:
            return False
        eps = max((b - a) * 1e-6, 1e-7)
        def wind(v):
            x, y = (v, u) if vertical else (u, v)
            return _winding_curved(pieces, x, y)
        if wind((a + b) / 2) == 0:
            return False
        # layer boundaries: |w| grows across a, shrinks across b
        if abs(wind(a + eps)) <= abs(wind(a - eps)):
            return False
        if abs(wind(b + eps)) >= abs(wind(b - eps)):
            return False
        return True

    intervals = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    covered = 0.0
    total = float(ohi - olo)
    stack = [(lo, hi, 0) for lo, hi in intervals]
    guard = 0
    while stack:
        lo, hi, depth = stack.pop()
        guard += 1
        if hi - lo <= 0:
            continue
        mid = (lo + hi) / 2
        pm = predicate(mid)
        if depth < 14 and guard < 20000:
            p1 = predicate(lo + (hi - lo) * 0.25)
            p2 = predicate(lo + (hi - lo) * 0.75)
            if not (p1 == p2 == pm):
                stack.append((lo, mid, depth + 1))
                stack.append((mid, hi, depth + 1))
                continue
        if pm:
            covered += hi - lo
    cov = covered / total
    near = abs(cov - (0.5 - 1e-9)) < 1e-6
    return cov, near


def _degenerate(contour):
    pts = [(x, y) for x, y, _ in contour]
    if len(pts) < 2:
        return True
    (x0, y0), rest = pts[0], pts[1:]
    d = next(((x - x0, y - y0) for x, y in rest if (x, y) != (x0, y0)),
             None)
    if d is None:
        return True
    return all((x - x0) * d[1] == (y - y0) * d[0] for x, y in pts)


def extract2(contours, selector, upem=2048, cap_ref=None, band=None):
    """Selector extraction incl. curved contours.  contours:
    [[(x,y,on),...],...].  See module docstring."""
    def res(status, verts=(), rep=None, axis=None, typ=None, edges=(),
            msg=""):
        return {"status": status, "verts": tuple(sorted(verts)),
                "rep": rep, "axis": axis, "type": typ,
                "edges": tuple(edges), "message": msg}
    if contours is None:
        return res("undetermined", msg="no outline for glyph")
    if selector.startswith("Contour["):
        try:
            i = int(selector[len("Contour["):selector.index("]")])
            direction = selector.rsplit(".", 1)[1]
        except Exception:
            return res("undetermined", msg="bad Contour selector")
        if not (0 <= i < len(contours)):
            return res("TH108", msg="contour index out of bounds")
        base = sum(len(c) for c in contours[:i])
        contour = contours[i]
        on = [(base + k, x, y) for k, (x, y, o) in enumerate(contour) if o]
        cand = on or [(base + k, x, y)
                      for k, (x, y, o) in enumerate(contour)]
        if direction == "Top":
            key = max(y for _, _, y in cand)
            pick = min(k for k, _, y in cand if y == key)
            axis = "y"
        elif direction == "Bottom":
            key = min(y for _, _, y in cand)
            pick = min(k for k, _, y in cand if y == key)
            axis = "y"
        elif direction == "Left":
            key = min(x for _, x, _ in cand)
            pick = min(k for k, x, _ in cand if x == key)
            axis = "x"
        elif direction == "Right":
            key = max(x for _, x, _ in cand)
            pick = min(k for k, x, _ in cand if x == key)
            axis = "x"
        else:
            return res("undetermined", msg="bad Extremes direction")
        return res("ok", (pick,), pick, axis, "PointRef",
                   msg="on-curve priority, tie = smallest index")
    if selector in ("Baseline", "CapHeight"):
        if band is None:
            band = max(1, math.floor(upem / 100 + 0.5))
        if selector == "Baseline":
            y0 = Fraction(0)
        else:
            if cap_ref is None:
                return res("undetermined",
                           msg="CapHeight reference (H ymax / head.yMax) "
                               "not supplied")
            y0 = Fraction(cap_ref)
        edges = _candidate_edges(contours, vertical=False)
        verts = set()
        used = []
        for e in edges:
            if y0 - band <= e["avg"] <= y0 + band:
                verts |= e["verts"]
                used.append(e)
        if not verts:
            return res("TH004", msg=f"no horizontal edge in {selector} band")
        return res("ok", verts, min(verts), "y", "EdgeRef",
                   edges=[tuple(sorted(e["verts"])) for e in used],
                   msg="union candidate (U03), never TH067")
    vertical = selector.startswith("VerticalPair")
    if not vertical and selector != "HorizontalBar.Middle":
        return res("undetermined", msg=f"unknown selector {selector}")
    edges = _candidate_edges(contours, vertical)
    pieces = _pieces(contours)
    pieces_f = [tuple((float(x), float(y)) for x, y in p) for p in pieces]
    degen = [_degenerate(c) for c in contours]
    pairs = []
    for low in edges:
        cands = []
        for high in edges:
            if high is low or high["avg"] <= low["avg"]:
                continue
            if low["sections"] & high["sections"]:
                continue
            # Spec 3.6.1 item 5 (K04 round2): boundaries sharing a
            # constituent vertex do not form a candidate pair.
            if low["verts"] & high["verts"]:
                continue
            olo, ohi = max(low["lo"], high["lo"]), min(low["hi"], high["hi"])
            overlap = ohi - olo
            shorter = min(low["hi"] - low["lo"], high["hi"] - high["lo"])
            if shorter <= 0 or overlap * 2 < shorter:
                continue
            if degen[low["contour"]] and degen[high["contour"]]:
                cov, near = 1.0, False     # material exempt (3.6.1(5))
            else:
                cov, near = _material_coverage(
                    contours, pieces_f, low, high, olo, ohi, vertical)
            if near:
                return res("undetermined",
                           msg="material coverage within numerical reach "
                               "of 1/2-1e-9 threshold")
            if cov < 0.5 - 1e-9:
                continue
            cands.append((high["avg"], high, overlap))
        if not cands:
            continue
        nearest = min(c[0] for c in cands)
        for avg, high, overlap in cands:
            if avg == nearest:
                pairs.append({"low": low, "high": high, "overlap": overlap,
                              "center": (low["avg"] + high["avg"]) / 2,
                              "verts": low["verts"] | high["verts"]})
    # merge same-contour pairs with equal boundary averages (3.6.1(6))
    merged = []
    for p in pairs:
        found = None
        for q in merged:
            if q["low"]["contour"] == p["low"]["contour"] == \
                    q["high"]["contour"] == p["high"]["contour"] and \
                    q["low"]["avg"] == p["low"]["avg"] and \
                    q["high"]["avg"] == p["high"]["avg"]:
                found = q
                break
        if found is not None:
            found["verts"] |= p["verts"]
            found["overlap"] += p["overlap"]
            found["low_verts"] = found.get("low_verts", found["low"]["verts"]) | p["low"]["verts"]
            found["high_verts"] = found.get("high_verts", found["high"]["verts"]) | p["high"]["verts"]
        else:
            q = dict(p)
            q["low_verts"], q["high_verts"] = p["low"]["verts"], p["high"]["verts"]
            merged.append(q)
    pairs = merged
    dedup = []
    for p in pairs:
        if not any(p["verts"] == q["verts"] and p["center"] == q["center"]
                   and p["low_verts"] == q["low_verts"]
                   and p["high_verts"] == q["high_verts"] for q in dedup):
            dedup.append(p)
    pairs = dedup
    if selector in ("VerticalPair.Leftmost", "VerticalPair.Rightmost"):
        if not pairs:
            return res("TH004", msg="no vertical stem pair candidate")
        key = (min if selector.endswith("Leftmost") else max)(
            p["center"] for p in pairs)
        tied = [p for p in pairs if p["center"] == key]
    else:
        ys = [y for c in contours for _, y, _ in c]
        if not ys:
            return res("TH004", msg="empty outline")
        ymin, ymax = min(ys), max(ys)
        if ymax == ymin:
            return res("TH004", msg="flat glyph: no HorizontalBar.Middle")
        band_lo = ymin + (ymax - ymin) * Fraction(15, 100)
        band_hi = ymin + (ymax - ymin) * Fraction(85, 100)
        in_band = [p for p in pairs if band_lo <= p["center"] <= band_hi]
        if not in_band:
            return res("TH004", msg="no horizontal bar in middle band")
        best = max(p["overlap"] for p in in_band)
        cands = [p for p in in_band if p["overlap"] == best]
        centre = Fraction(ymin + ymax, 2)
        bd = min(abs(p["center"] - centre) for p in cands)
        tied = [p for p in cands if abs(p["center"] - centre) == bd]
    if len({(p["verts"], p["low_verts"], p["high_verts"]) for p in tied}) > 1:
        return res("TH067", msg=f"ambiguous {selector}: "
                                f"{len(tied)} tied candidates")
    p = tied[0]
    # Outer/Inner (3.6.1(8))
    xs = [x for c in contours for x, _, _ in c]
    ys = [y for c in contours for _, y, _ in c]
    mid = Fraction(min(xs) + max(xs), 2) if vertical else \
        Fraction(min(ys) + max(ys), 2)
    d_low = abs(p["low"]["avg"] - mid)
    d_high = abs(p["high"]["avg"] - mid)
    if d_low > d_high or d_low == d_high:
        outer, inner = p["low_verts"], p["high_verts"]
    else:
        outer, inner = p["high_verts"], p["low_verts"]
    typ = "VerticalStemPair" if vertical else "HorizontalStemPair"
    return res("ok", p["verts"], min(p["verts"]),
               "x" if vertical else "y", typ,
               edges=[tuple(sorted(outer)), tuple(sorted(inner))],
               msg="unique candidate; edges=(Outer,Inner)")


# ---------------------------------------------------------------------------
# Semantic checker
# ---------------------------------------------------------------------------
HELPER_DEPTH = {"tdiv_pos": 1, "signed_tdiv": 2, "signed_mod": 2,
                "schrage": 2, "mod_mul_div": 2, "lerp32": 3, "bitop": 1,
                "shl": 1, "ashr": 1, "cast_px": 3, "cast_funits": 3}
HELPER_STORAGE = {"tdiv_pos": 8, "signed_tdiv": 9, "signed_mod": 10,
                  "schrage": 4, "mod_mul_div": 9, "lerp32": 22,
                  "bitop": 12, "shl": 4, "ashr": 10, "cast_px": 11,
                  "cast_funits": 10}
HELPER_SIZE = {"tdiv_pos": 2599, "signed_tdiv": 395, "signed_mod": 390,
               "schrage": 284, "mod_mul_div": 5099, "lerp32": 936,
               "bitop": 4528, "shl": 422, "ashr": 3556, "cast_px": 879,
               "cast_funits": 497}
HELPER_DEPS = {"signed_tdiv": {"tdiv_pos"}, "signed_mod": {"tdiv_pos"},
               "schrage": {"tdiv_pos"}, "mod_mul_div": {"tdiv_pos"},
               "lerp32": {"mod_mul_div", "tdiv_pos"},
               "cast_px": {"signed_tdiv", "tdiv_pos"},
               "cast_funits": {"signed_tdiv", "mod_mul_div", "tdiv_pos"}}
OP_REL_PEAK = {"+": 0, "-": 0, "*": 3, "/": 4, "%": 5, "&": 3, "|": 3,
               "^": 3, "<<": 2, ">>": 62}
TT_MNEMONICS = set(
    "SVTCA SPVTCA SFVTCA SPVTL SFVTL SPVFS SFVFS SROUND S45ROUND "
    "SLOOP SMD INSTCTRL SCANCTRL SCANTYPE FLIPPT FLIPRGON FLIPRGOFF "
    "SANGW SDPVTL GC MD MPPEM MPS FLIPON FLIPOFF DEBUG LT LTEQ GT GTEQ "
    "EQ NEQ ODD EVEN IF EIF AND OR NOT DELTAP1 DELTAP2 DELTAP3 "
    "DELTAC1 DELTAC2 DELTAC3 SDB SDS ROUND NROUND WCVTP WCVTF RCVT "
    "GC MDAP IUP SHP SHC SHZ SHPIX IP MSIRP ALIGNRP RTDG MIAP MDRP "
    "MIRP PUSHB PUSHW NPUSHB NPUSHW RS WS WCvtP CLEAR CINDEX MINDEX "
    "ALIGNPTS UTP LOOPCALL CALL FDEF ENDF IDEF GETVARIATION JMPR JROT "
    "JROF DUP POP SWAP DEPTH ADD SUB DIV MUL ABS NEG FLOOR CEILING "
    "MAX MIN SZP0 SZP1 SZP2 SZPS SRP0 SRP1 SRP2 SCVTCI SSWCI SSW "
    "RTG RTHG SMD".split())
# flag ranges for common flagged instructions (OpenType 1.9.1)
ASM_FLAG_MAX = {"SVTCA": 1, "SPVTCA": 1, "SFVTCA": 1, "SPVTL": 1,
                "SFVTL": 1, "SHP": 1, "SHC": 1, "SHZ": 1, "MDAP": 1,
                "MIAP": 1, "IUP": 1, "GC": 1, "MD": 1, "ROUND": 2,
                "NROUND": 2, "MDRP": 31, "MIRP": 31, "PUSHB": 7,
                "PUSHW": 7, "DELTAP1": 0, "DELTAP2": 0, "DELTAP3": 0}
ASM_STACK = {  # mnemonic -> (pops, pushes); loop instrs handled apart
    "ADD": (2, 1), "SUB": (2, 1), "DIV": (2, 1), "MUL": (2, 1),
    "MAX": (2, 1), "MIN": (2, 1), "AND": (2, 1), "OR": (2, 1),
    "LT": (2, 1), "LTEQ": (2, 1), "GT": (2, 1), "GTEQ": (2, 1),
    "EQ": (2, 1), "NEQ": (2, 1), "NOT": (1, 1), "ABS": (1, 1),
    "NEG": (1, 1), "FLOOR": (1, 1), "CEILING": (1, 1), "ODD": (1, 1),
    "EVEN": (1, 1), "DUP": (1, 2), "POP": (1, 0), "SWAP": (2, 2),
    "DEPTH": (0, 1), "MPPEM": (0, 1), "MPS": (0, 1), "GC": (1, 1),
    "MD": (2, 1), "RCVT": (1, 1), "RS": (1, 1), "WS": (2, 0),
    "WCVTP": (2, 0), "WCVTF": (2, 0), "MDAP": (1, 0), "MIAP": (2, 0),
    "MSIRP": (2, 0), "MDRP": (1, 0), "MIRP": (2, 0), "ALIGNRP": (1, 0),
    "UTP": (1, 0), "FLIPPT": (1, 0), "IP": (1, 0), "IUP": (0, 0),
    "SVTCA": (0, 0), "SPVTCA": (0, 0), "SFVTCA": (0, 0),
    "RTDG": (0, 0), "RTG": (0, 0), "RTHG": (0, 0), "FLIPON": (0, 0),
    "FLIPOFF": (0, 0), "FLIPRGON": (2, 0), "FLIPRGOFF": (2, 0),
    "SROUND": (1, 0), "S45ROUND": (1, 0), "SLOOP": (1, 0),
    "SMD": (1, 0), "INSTCTRL": (2, 0), "SCANCTRL": (1, 0),
    "SCANTYPE": (1, 0), "SANGW": (1, 0), "SDB": (1, 0), "SDS": (1, 0),
    "SZP0": (1, 0), "SZP1": (1, 0), "SZP2": (1, 0), "SZPS": (1, 0),
    "SRP0": (1, 0), "SRP1": (1, 0), "SRP2": (1, 0), "SCVTCI": (1, 0),
    "SSWCI": (1, 0), "SSW": (1, 0), "SPVFS": (2, 0), "SFVFS": (2, 0),
    "SPVTL": (2, 0), "SFVTL": (2, 0), "SDPVTL": (2, 0),
    "ALIGNPTS": (2, 0), "SHC": (1, 0), "SHZ": (1, 0)}


@dataclass
class Ctx2:
    kind: str = "top"          # top prep fpgm glyph compute
    glyph: str | None = None
    composite: bool = False
    fn: str | None = None
    control: bool = False      # inside compute/control (static geo ban)
    flags: frozenset = frozenset()
    loop: int = 0
    tape_ok: bool = False
    glyph_direct: bool = False  # static geo / when / stab placement ok
    design: bool = False        # Tokens.val is funits const here
    const_ctx: str | None = None  # tokens/metrics/kerning/compose/...
    when: bool = False
    conditional: bool = False
    ppem_lo: int = 1
    ppem_hi: int = 10 ** 9
    root: str = "prep"          # resource root key


def _t(type_, val=None, const=False, peak=1, need=0, mayleak=False,
       alias=None, size=2):
    return {"type": type_, "val": val, "const": const, "peak": peak,
            "need": need, "mayleak": mayleak, "alias": alias, "size": size}


class Checker2:
    def __init__(self, items, outline, profile):
        self.items = items
        self.outline_in = outline
        self.profile = profile or {}
        self.modify = self.profile.get("kind") == "modify" or \
            "format" in self.profile or "mode" in self.profile
        self.upem = self.profile.get("unitsPerEm", 2048) if self.modify \
            else 2048
        if not _is_int(self.upem):
            self.upem = 2048
        self.diags = []
        self.warnings = []
        self.undet = []
        self.functions = {}
        self.glyph_items = []
        self.glyph_names = []
        self.tokens_val = {}       # name -> (value, pos) ordered
        self.tokens_const = {}     # name -> (type, value)
        self.metrics = {}
        self.kerning = []
        self.render = None
        self.globals = {}          # name -> decl
        self.global_tape_len = 0
        self.prep_local_names = set()
        self.glyph_data = {}       # name -> dict
        self.fn_data = {}          # name -> dict
        self.call_edges = {}
        self.root_calls = {}       # root -> [(callee,pos)]
        self.helper_refs = {}      # root-or-fn -> set(helpers direct)
        self.tz_refs = {}          # root-or-fn -> max k or -1
        self.const_values = {}
        self.scalar_inits = {}
        self.asm_blocks = []
        self.zone0 = 0
        self.peak_root = {}
        self.need_root = {}
        self.size_root = {}
        self.shadow_writes = set()  # global names written in glyph ctx
        self.fn_global_refs = {}
        self.fn_has_asm = {}
        self.cap_ref = None
        # outline
        self.outline_supplied = outline is not None or self.modify
        og, odiags, ooverflow = validate_outline(
            outline, upem_expected=self.upem if outline is not None
            else None)
        self.outline_glyphs = og
        self.outline_diags = odiags
        self.coord_overflow = ooverflow
        if self.modify:
            self._profile_outlines()
        if isinstance(outline, dict) and _is_int(outline.get("headYMax")):
            self.cap_ref = outline["headYMax"]
        if _is_int(self.profile.get("head_y_max")):
            self.cap_ref = self.profile["head_y_max"]

    # -- utilities ---------------------------------------------------------
    def diag(self, code, pos, msg, phase=None):
        self.diags.append(Diag(code, pos or 0,
                               PHASE_OF.get(code, PH_TYPE)
                               if phase is None else phase, msg))

    def warn(self, code, pos, msg):
        self.warnings.append((code, pos or 0, msg))

    def note(self, msg):
        if msg not in self.undet:
            self.undet.append(msg)

    def _profile_outlines(self):
        for g in self.profile.get("glyphs", []) or []:
            if not isinstance(g, dict):
                continue
            name = g.get("name")
            if name is not None and "contours" in g:
                raw = g["contours"]
                if raw and raw[0] and isinstance(raw[0][0], (tuple, list)):
                    raw = [[{"x": v[0], "y": v[1], "onCurve": v[2]}
                            for v in contour] for contour in raw]
                item = {"contours": raw}
                diags = []
                contours = _validate_glyph_item(item, diags)
                self.outline_diags += diags
                if name not in self.outline_glyphs:
                    self.outline_glyphs[name] = contours

    def contours_of(self, glyph):
        if glyph in self.outline_glyphs:
            return self.outline_glyphs[glyph]
        if None in self.outline_glyphs:
            return self.outline_glyphs[None]
        return None

    def outline_known(self, glyph):
        return self.contours_of(glyph) is not None

    # -- entry --------------------------------------------------------------
    def run(self):
        self._collect()
        self._check_profile_static()
        for it in self.items:
            self.walk_top(it)
        self._check_recursion()
        self._check_geometry_final()
        self._check_resources()
        self._check_profile_final()
        if self.diags:
            d = min(self.diags, key=lambda d: (d.phase, d.pos, d.code))
            return Result2(False, d.code, d.pos, d.message, (),
                           tuple(self.undet))
        warns = tuple(sorted(self.warnings, key=lambda w: (w[0], w[1])))
        if self.undet:
            return Result2(None, None, None,
                           "undetermined: inputs do not decide every "
                           "verdict", warns, tuple(self.undet))
        return Result2(True, None, None, "accepted", warns, ())

    def _collect(self):
        # pre-collect global declarations: visible from fpgm/glyph
        # regardless of block order (prep executes first); prep-direct
        # references still require declaration completion (TH010/TH060)
        self.globals_pre = {}
        def _pre(members):
            for m in members:
                if m["kind"] == "vardecl":
                    ty = m["ann"]["name"] if m.get("ann") else None
                    if ty is None:
                        e = m["expr"]
                        ty = {"intlit": "int", "boollit": "bool"}.get(
                            e["kind"], e.get("unit", "unknown"))
                    self.globals_pre.setdefault(
                        m["name"], {"kind": "var", "type": ty,
                                    "flavor": m["flavor"]})
                elif m["kind"] == "tape":
                    self.globals_pre.setdefault(
                        m["name"], {"kind": "tape", "type": "tape",
                                    "elem": m["elem"]["name"],
                                    "tape_len": None})
        _pre(self.items)
        for it in self.items:
            if it["kind"] == "prep":
                _pre(it["members"])
        seen_blocks = {}
        for it in self.items:
            k = it["kind"]
            if k in ("tokens", "prep", "fpgm", "kerning"):
                if k in seen_blocks:
                    self.diag("TH050", it["pos"], f"duplicate {k} block")
                seen_blocks[k] = it
            if k == "render":
                if self.render is not None:
                    self.diag("TH039", it["pos"], "duplicate [Render]")
                else:
                    self.render = it
                seen = set()
                for pname, (vty, vval), ppos in it["args"]:
                    if pname not in RENDER_PARAMS or pname in seen \
                            or vty != "bool":
                        self.diag("TH030", ppos,
                                  f"invalid Render argument {pname}")
                    seen.add(pname)
            elif k == "fpgm":
                for fn in it["fns"]:
                    if fn["name"] in self.functions:
                        self.diag("TH018", fn["pos"],
                                  f"duplicate function {fn['name']}")
                    else:
                        self.functions[fn["name"]] = fn
                        self.call_edges[fn["name"]] = {}
                        self.fn_data[fn["name"]] = {
                            "locals": set(), "need": 0, "peak": 1,
                            "size": 0, "global_refs": set(),
                            "has_asm": False, "returns": fn["ret"]}
            elif k == "glyph":
                self.glyph_items.append(it)
                if it["name"] in self.glyph_names:
                    self.diag("TH050", it["pos"],
                              f"duplicate glyph {it['name']!r}")
                else:
                    self.glyph_names.append(it["name"])
                self._check_glyph_name(it)
            elif k == "metrics":
                if it["name"] in self.metrics:
                    self.diag("TH050", it["pos"], "duplicate metrics")
                self.metrics.setdefault(it["name"], it)
                seen = set()
                for p in it["props"]:
                    if p["name"] in seen:
                        self.diag("TH050", p["pos"],
                                  "duplicate metrics property")
                    seen.add(p["name"])
        # unicode mapping duplicates (TH040) + post-name collisions
        by_cp, by_post = {}, {}
        for it in self.glyph_items:
            name = it["name"]
            cp = self._unicode_of(name)
            if cp is not None and name != ".notdef":
                if cp in by_cp and by_cp[cp] != name:
                    self.diag("TH040", it["pos"],
                              f"duplicate Unicode mapping U+{cp:04X}")
                by_cp.setdefault(cp, name)
            post = _post_name(name)
            if post in by_post and by_post[post] != name:
                self.diag("TH050", it["pos"],
                          f"post name collision {post!r}")
            by_post.setdefault(post, name)
        # fn asm presence (transitive, for MayLeakAsm approximation)
        for name, fn in self.functions.items():
            self.fn_has_asm[name] = _contains_kind(fn["body"], "asm")
        changed = True
        while changed:
            changed = False
            for name, fn in self.functions.items():
                if not self.fn_has_asm[name] and any(
                        self.fn_has_asm.get(c) for c in
                        _called_names(fn["body"]) if c in self.functions):
                    self.fn_has_asm[name] = True
                    changed = True
        # CapHeight reference from 'H' outline
        h = self.contours_of("H") if "H" in self.glyph_names else None
        if h:
            self.cap_ref = max(y for c in h for _, y, _ in c)

    def _unicode_of(self, name):
        if len(name) == 1 and ord(name) != 0xFFFF:
            return ord(name)
        return AGL.get(name)

    def _check_glyph_name(self, it):
        name = it["name"]
        if len(name.encode("utf-8")) == 0 or \
                len(name.encode("utf-8")) > 63 or \
                len(_post_name(name).encode()) > 63:
            self.diag("TH043", it["pos"],
                      f"glyph name length invalid: {name!r}")

    # -- top level ------------------------------------------------------------
    def walk_top(self, it):
        k = it["kind"]
        if k == "tokens":
            ctx = Ctx2("top", design=True, const_ctx="tokens", root="prep")
            env = [{}]
            for b in it["binds"]:
                if b["name"] in self.tokens_val or \
                        b["name"] in self.tokens_const:
                    self.diag("TH011", b["pos"],
                              f"duplicate token {b['name']}")
                r = self.type_expr(b["expr"], env, ctx)
                if b["flavor"] == "val":
                    self._const_context_check(r, "funits", b, "TH044")
                    if r["const"] and r["type"] == "funits" and \
                            r["val"] is not None:
                        if not (-32768 <= r["val"] <= 32767):
                            self.diag("TH063", b["pos"],
                                      "tokens val outside int16")
                        self.tokens_val[b["name"]] = (r["val"], b["pos"])
                        self.const_values[f"Tokens.{b['name']}"] = r["val"]
                    else:
                        self.tokens_val.setdefault(b["name"], (0, b["pos"]))
                else:
                    if not r["const"]:
                        self.diag("TH044", b["expr"]["pos"],
                                  "tokens const needs ConstExpr")
                    elif r["type"] not in SCALARS:
                        self.diag("TH104", b["expr"]["pos"],
                                  "tokens const must be scalar")
                    else:
                        self.tokens_const[b["name"]] = (r["type"], r["val"])
                        self.const_values[f"Tokens.{b['name']}"] = r["val"]
        elif k == "metrics":
            if it["name"] not in self.glyph_names and \
                    it["name"] != ".notdef":
                self.diag("TH042", it["pos"],
                          f"metrics glyph {it['name']!r} not declared")
            ctx = Ctx2("top", design=True, const_ctx="metrics", root="prep")
            for p in it["props"]:
                r = self.type_expr(p["expr"], [{}], ctx)
                self._const_context_check(r, "funits", p, "TH044")
                p["value"] = r["val"] if r["const"] else None
        elif k == "kerning":
            ctx = Ctx2("top", design=True, const_ctx="kerning", root="prep")
            seen = set()
            for p in it["pairs"]:
                for nm in (p["a"], p["b"]):
                    if nm not in self.glyph_names and nm != ".notdef":
                        self.diag("TH033", p["pos"],
                                  f"kerning glyph {nm!r} not declared")
                if (p["a"], p["b"]) in seen:
                    self.diag("TH050", p["pos"], "duplicate kerning pair")
                seen.add((p["a"], p["b"]))
                r = self.type_expr(p["expr"], [{}], ctx)
                self._const_context_check(r, "funits", p, "TH044")
                if r["const"] and r["val"] is not None and \
                        not (-32768 <= r["val"] <= 32767):
                    self.diag("TH063", p["pos"], "kerning outside int16")
                self.kerning.append(p)
        elif k == "prep":
            ctx = Ctx2("prep", tape_ok=True, root="prep")
            p, n, sz = self._walk_members(it["members"], [{}], ctx,
                                          prep_direct=True)
            self.peak_root["prep"] = max(self.peak_root.get("prep", 1), p)
            self.need_root["prep"] = max(self.need_root.get("prep", 0), n)
            self.size_root["prep"] = self.size_root.get("prep", 0) + sz
        elif k == "fpgm":
            for fn in it["fns"]:
                if self.functions.get(fn["name"]) is fn:
                    self._walk_fn(fn)
        elif k == "glyph":
            self._walk_glyph(it)
        elif k == "tape":
            ctx = Ctx2("top", tape_ok=True, root="prep")
            p, n, sz = self._walk_tape(it, [{}], ctx, global_=True)
            self.need_root["prep"] = max(self.need_root.get("prep", 0), n)
            self.size_root["prep"] = self.size_root.get("prep", 0) + sz
        elif k == "vardecl":
            ctx = Ctx2("prep", tape_ok=True, root="prep")
            p, n, sz = self._walk_vardecl(it, [{}], ctx, global_=True)
            self.peak_root["prep"] = max(self.peak_root.get("prep", 1), p)
            self.need_root["prep"] = max(self.need_root.get("prep", 0), n)
            self.size_root["prep"] = self.size_root.get("prep", 0) + sz
        elif k == "render":
            pass

    def _const_context_check(self, r, expect, where, const_code):
        if not r["const"]:
            self.diag(const_code, where["expr"]["pos"],
                      "constant expression required")
        elif r["type"] != expect:
            self.diag("TH104", where["expr"]["pos"],
                      f"expected {expect}, got {r['type']}")

    def _walk_fn(self, fn):
        ctx = Ctx2("fpgm", fn=fn["name"], root=f"fn:{fn['name']}")
        env = [{}]
        for pname, pty, ppos in fn["params"]:
            self._declare_check(pname, ppos, env, ctx)
            ty = self._type_name(pty, ctx, role="param")
            env[0][pname] = {"kind": "param", "type": ty, "flavor": "var"}
        if fn["ret"] is not None:
            self._type_name(fn["ret"], ctx, role="return")
        data = self.fn_data[fn["name"]]
        peak, need, size = self._walk_members(fn["body"]["members"], env,
                                              ctx)
        data["peak"] = max(data["peak"], peak)
        data["need"] = max(data["need"], need)
        data["size"] += size + 8
        if fn["ret"] is not None and not _definite_return(fn["body"]):
            self.diag("TH020", fn["pos"],
                      f"function {fn['name']} may fall through")

    def _walk_glyph(self, it):
        name = it["name"]
        composite = any(m["kind"] == "compose" for m in it["members"]) or \
            self._profile_composite(name)
        flags = self._check_flags(it.get("flags", []))
        contours = self.contours_of(name)
        data = {"item": it, "composite": composite, "flags": flags,
                "preserve": it.get("preserve", False),
                "locals": set(), "tape_len": 0, "need": 0, "peak": 1,
                "size": 0, "ops": [], "constraints": [], "shifts": [],
                "whens": [], "interp": [], "stab": None, "contours": contours,
                "compose": []}
        self.glyph_data[name] = data
        ctx = Ctx2("glyph", glyph=name, composite=composite, flags=flags,
                   tape_ok=True, glyph_direct=True, root=f"glyph:{name}")
        peak, need, size = self._walk_members(it["members"], [{}], ctx)
        data["peak"] = max(data["peak"], peak)
        data["need"] = max(data["need"], need)
        data["size"] += size
        # empty-glyph side effects (TH069)
        def has_side(members):
            for m in members:
                if m["kind"] in ("compute", "asm", "when", "stab"):
                    return m
                if m["kind"] in ("unsafe", "block"):
                    r = has_side(m["members"])
                    if r:
                        return r
            return None
        side = has_side(it["members"])
        if side is not None and not composite:
            if contours is not None and len(contours) == 0:
                self.diag("TH069", side["pos"],
                          "side-effect block in contour-0 glyph")
            elif contours is None and not self.outline_supplied:
                self.note(f"glyph {name!r}: TH069/DoF need outline input")

    def _profile_composite(self, name):
        for g in self.profile.get("glyphs", []) or []:
            if isinstance(g, dict) and g.get("name") == name:
                return bool(g.get("composite"))
        return False

    def _check_flags(self, flags):
        out = set()
        for fname, fpos in flags:
            if fname not in UNSAFE_FLAGS:
                self.diag("TH012", fpos, f"unknown unsafe flag {fname}")
            out.add(fname)
        return frozenset(out)


def _post_name(name):
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
                  "0123456789._-")
    if name and all(c in allowed for c in name):
        return name
    if len(name) == 1:
        c = ord(name)
        return f"uni{c:04X}" if c <= 0xFFFF else f"u{c:05X}"
    parts, cur = [], ""
    for ch in name:
        if ch in allowed:
            cur += ch
        else:
            if cur:
                parts.append(cur)
                cur = ""
            c = ord(ch)
            parts.append(f"uni{c:04X}" if c <= 0xFFFF else f"u{c:05X}")
    if cur:
        parts.append(cur)
    return "_".join(parts)


def _contains_kind(n, kind):
    if isinstance(n, dict):
        if n.get("kind") == kind:
            return True
        return any(_contains_kind(v, kind) for v in n.values())
    if isinstance(n, (list, tuple)):
        return any(_contains_kind(v, kind) for v in n)
    return False


def _called_names(n):
    out = []
    if isinstance(n, dict):
        if n.get("kind") == "call" and n["func"].get("kind") == "ident":
            out.append(n["func"]["name"])
        for v in n.values():
            out += _called_names(v)
    elif isinstance(n, (list, tuple)):
        for v in n:
            out += _called_names(v)
    return out


def _definite_return(block):
    return any(_stmt_returns(m) for m in block["members"])


def _stmt_returns(m):
    if m["kind"] == "return":
        return m["expr"] is not None
    if m["kind"] == "block":
        return _definite_return(m)
    if m["kind"] == "if" and m["els"] is not None:
        then = _definite_return(m["then"])
        els = _stmt_returns(m["els"]) if m["els"]["kind"] == "if" \
            else _definite_return(m["els"])
        return then and els
    return False


# --- Checker2: members / statements (attached below) -----------------------
def _ck_walk_members(self, members, env, ctx, prep_direct=False):
    peak, need, size = 1, 0, 0
    for m in members:
        p, n, s = self._walk_member(m, env, ctx, prep_direct=prep_direct)
        peak, need, size = max(peak, p), max(need, n), size + s
    return peak, need, size


def _ck_sub(self, ctx, **kw):
    import copy
    c = copy.copy(ctx)
    for k, v in kw.items():
        setattr(c, k, v)
    return c


def _ck_walk_member(self, m, env, ctx, prep_direct=False):
    k = m["kind"]
    if k == "tape":
        return self._walk_tape(m, env, ctx,
                               global_=(prep_direct or ctx.kind == "top"))
    if k == "vardecl":
        return self._walk_vardecl(m, env, ctx, global_=prep_direct)
    if k == "compose":
        return self._walk_compose(m, env, ctx)
    if k == "compute":
        sub = self._sub(ctx, kind="compute", control=True, tape_ok=True,
                        glyph_direct=False, conditional=False)
        env.append({})
        r = self._walk_members(m["members"], env, sub)
        env.pop()
        return r
    if k == "when":
        return self._walk_when(m, env, ctx)
    if k == "stab":
        return self._walk_stab(m, env, ctx)
    if k == "asm":
        return self._walk_asm(m, env, ctx)
    if k == "unsafe":
        flags = ctx.flags | self._check_flags(m.get("flags", []))
        sub = self._sub(ctx, flags=flags, tape_ok=False)
        env.append({})
        r = self._walk_members(m["members"], env, sub)
        env.pop()
        return r
    if k == "block":
        sub = self._sub(ctx, tape_ok=False, control=True,
                        glyph_direct=False)
        env.append({})
        r = self._walk_members(m["members"], env, sub)
        env.pop()
        return r
    if k in ("if", "while", "for"):
        return self._walk_control(m, env, ctx)
    if k in ("break", "continue"):
        if ctx.loop == 0:
            self.diag("TH013", m["pos"], f"{k} outside loop")
        return 2, 0, 4
    if k == "return":
        return self._walk_return(m, env, ctx)
    if k == "assign":
        return self._walk_assign(m, env, ctx)
    if k == "exprstmt":
        return self._walk_exprstmt(m, env, ctx)
    return 1, 0, 0


def _ck_walk_control(self, m, env, ctx):
    sub = self._sub(ctx, control=True, tape_ok=False, glyph_direct=False)
    peak, need, size = 1, 0, 6
    if m["kind"] == "for":
        env.append({})
        if m["init"] is not None:
            if m["init"]["kind"] == "vardecl":
                p, n, s = self._walk_vardecl(m["init"], env, sub)
            else:
                p, n, s = self._walk_member(m["init"], env, sub)
            peak, need, size = max(peak, p), max(need, n), size + s
        if m["cond"] is not None:
            r = self.type_expr(m["cond"], env, sub)
            self._condition_check(r, m["cond"])
            peak, need = max(peak, r["peak"] + 1), max(need, r["need"])
        body_ctx = self._sub(sub, loop=ctx.loop + 1, conditional=True,
                             **self._ppem_interval(m["cond"], ctx, True))
        env.append({})
        p, n, s = self._walk_members(m["body"]["members"], env, body_ctx)
        env.pop()
        peak, need, size = max(peak, p), max(need, n), size + s
        if m["upd"] is not None:
            if m["upd"]["kind"] == "assign":
                p, n, s = self._walk_assign(m["upd"], env, sub)
            else:
                r = self.type_expr(m["upd"]["expr"], env, sub)
                if not self._is_call_like(m["upd"]["expr"]):
                    self.diag("TH027", m["upd"]["pos"],
                              "ForUpdate must be assign/call/shift")
                p, n, s = r["peak"], r["need"], r["size"]
            peak, need, size = max(peak, p), max(need, n), size + s
        env.pop()
        return peak, need, size
    r = self.type_expr(m["cond"], env, sub)
    self._condition_check(r, m["cond"])
    peak, need, size = max(peak, r["peak"] + 1), max(need, r["need"]), \
        size + r["size"]
    if m["kind"] == "while":
        body_ctx = self._sub(sub, loop=ctx.loop + 1, conditional=True,
                             **self._ppem_interval(m["cond"], ctx, True))
        env.append({})
        p, n, s = self._walk_members(m["body"]["members"], env, body_ctx)
        env.pop()
        return max(peak, p), max(need, n), size + s
    # if
    then_ctx = self._sub(sub, conditional=True, **self._ppem_interval(m["cond"], ctx, True))
    env.append({})
    p, n, s = self._walk_members(m["then"]["members"], env, then_ctx)
    env.pop()
    peak, need, size = max(peak, p), max(need, n), size + s
    if m["els"] is not None:
        else_ctx = self._sub(sub, conditional=True,
                             **self._ppem_interval(m["cond"], ctx, False))
        if m["els"]["kind"] == "if":
            p, n, s = self._walk_member(m["els"], env, else_ctx)
        else:
            env.append({})
            p, n, s = self._walk_members(m["els"]["members"], env, else_ctx)
            env.pop()
        peak, need, size = max(peak, p), max(need, n), size + s
    return peak, need, size


def _ck_ppem_interval(self, cond, ctx, truth):
    """Simple ppem interval from comparisons (TH074 static analysis)."""
    lo, hi = ctx.ppem_lo, ctx.ppem_hi
    if cond is None:
        return {"ppem_lo": lo, "ppem_hi": hi}
    n = cond
    while n["kind"] == "paren":
        n = n["inner"]
    if n["kind"] == "unary" and n["op"] == "!":
        return self._ppem_interval(n["operand"], ctx, not truth)
    if n["kind"] == "bin" and n["op"] in ("&&", "||"):
        if (n["op"] == "&&") == truth:
            a = self._ppem_interval(n["left"], ctx, truth)
            sub = self._sub(ctx, ppem_lo=a["ppem_lo"], ppem_hi=a["ppem_hi"])
            return self._ppem_interval(n["right"], sub, truth)
        return {"ppem_lo": lo, "ppem_hi": hi}
    if n["kind"] == "bin" and n["op"] in ("<", "<=", ">", ">=", "==", "!="):
        def const_of(x):
            r = self._fold_only(x)
            return r
        left, right, op = n["left"], n["right"], n["op"]
        flip = {"<": ">", "<=": ">=", ">": "<", ">=": "<=",
                "==": "==", "!=": "!="}
        if _is_ppem(left) and const_of(right) is not None:
            v = const_of(right)
        elif _is_ppem(right) and const_of(left) is not None:
            v, op = const_of(left), flip[op]
        else:
            return {"ppem_lo": lo, "ppem_hi": hi}
        if not truth:
            op = {"<": ">=", "<=": ">", ">": "<=", ">=": "<",
                  "==": "!=", "!=": "=="}[op]
        if op == "<":
            hi = min(hi, v - 1)
        elif op == "<=":
            hi = min(hi, v)
        elif op == ">":
            lo = max(lo, v + 1)
        elif op == ">=":
            lo = max(lo, v)
        elif op == "==":
            lo, hi = max(lo, v), min(hi, v)
        return {"ppem_lo": lo, "ppem_hi": hi}
    return {"ppem_lo": lo, "ppem_hi": hi}


def _is_ppem(n):
    while n["kind"] == "paren":
        n = n["inner"]
    return n["kind"] == "ppem"


def _ck_fold_only(self, n):
    """Constant value without diagnostics (for interval analysis)."""
    k = n["kind"]
    if k == "intlit":
        return n["mag"]
    if k == "paren":
        return self._fold_only(n["inner"])
    if k == "unary" and n["op"] in "+-":
        v = self._fold_only(n["operand"])
        return None if v is None else (v if n["op"] == "+" else -v)
    if k == "bin":
        a, b = self._fold_only(n["left"]), self._fold_only(n["right"])
        if a is None or b is None:
            return None
        try:
            return {"+" : a + b, "-": a - b, "*": a * b}.get(n["op"])
        except Exception:
            return None
    return None


def _ck_condition_check(self, r, expr):
    if r["type"] != "bool" and r["type"] != "unknown":
        self.diag("TH107", expr["pos"], "condition must be bool")


def _ck_is_call_like(self, e):
    return e["kind"] == "call"  # TH057/TH065/TH014 diagnosed inside
    return False


def _ck_walk_exprstmt(self, m, env, ctx):
    e = m["expr"]
    r = self.type_expr(e, env, ctx, stmt=True)
    if e["kind"] == "ident" and self._lookup(env, e["name"]) is not None \
            and isinstance(self._lookup(env, e["name"]), dict) and \
            self._lookup(env, e["name"]).get("kind") == "tape":
        pass  # TH104 already (tape as value)
    elif not self._is_call_like(e):
        # raw_pt(...) alone: context diags already emitted take priority
        if not any(d.pos == e["pos"] and d.code in
                   ("TH022", "TH032", "TH056", "TH014", "TH007", "TH058",
                    "TH104") for d in self.diags):
            self.diag("TH027", m["pos"],
                      "expression statement without side effect")
    return r["peak"], r["need"], r["size"]


def _ck_walk_return(self, m, env, ctx):
    if ctx.fn is None:
        self.diag("TH015", m["pos"], "return outside function")
        if m["expr"] is not None:
            r = self.type_expr(m["expr"], env, ctx)
            return r["peak"], r["need"], r["size"]
        return 1, 0, 2
    fn = self.functions[ctx.fn]
    ret_ty = fn["ret"]["name"] if fn["ret"] else None
    if ret_ty is None:
        if m["expr"] is not None:
            self.type_expr(m["expr"], env, ctx)
            self.diag("TH021", m["pos"], "void function returns a value")
        return 1, 0, 2
    if m["expr"] is None:
        self.diag("TH021", m["pos"], "missing return value")
        return 1, 0, 2
    r = self.type_expr(m["expr"], env, ctx)
    if r["type"] != ret_ty and r["type"] != "unknown":
        self.diag("TH017", m["expr"]["pos"],
                  f"return type {r['type']} != {ret_ty}")
    return r["peak"], r["need"], r["size"] + 2


def _ck_lookup(self, env, name):
    for scope in reversed(env):
        if name in scope:
            return scope[name]
    return None


def _ck_declare_check(self, name, pos, env, ctx):
    if name in PROTECTED or name in self.functions or \
            self._lookup(env, name) is not None or \
            (ctx.kind not in ("prep", "top") and name in self.globals) or \
            (ctx.kind in ("prep", "top") and name in self.globals and
             self._lookup(env, name) is None and
             getattr(self, "_declaring_global", False) is False and
             ctx.fn is None and not getattr(self, "_in_prep_direct", False)):
        self.diag("TH011", pos, f"duplicate/shadowing identifier {name}")
        return False
    return True


def _ck_type_name(self, ty, ctx, role="var"):
    """Validate a TypeName; return type string."""
    name = ty["name"]
    if name in SCALARS:
        return name
    if name == "tape":
        if ty.get("elem") is not None:
            elem = ty["elem"]
            if elem["name"] not in SCALARS and elem["name"] not in GEO_TYPES \
                    and elem["name"] != "tape":
                self.diag("TH051", elem["pos"], f"unknown type {elem['name']}")
                return "unknown"
            if elem["name"] in GEO_TYPES and ctx.kind in ("prep", "fpgm",
                                                          "top"):
                self.diag("TH022", elem["pos"], "geometric type in prep/fpgm")
                return "unknown"
            if ty.get("length") is not None:
                self.type_expr(ty["length"], [{}], ctx)
        return "tape"
    if name in GEO_TYPES:
        if ctx.composite:
            self.diag("TH032", ty["pos"], "geometric type in composite")
        elif ctx.kind in ("prep", "fpgm", "top"):
            self.diag("TH022", ty["pos"], "geometric type in prep/fpgm")
        return name
    self.diag("TH051", ty["pos"], f"unknown type {name}")
    return "unknown"


def _ck_walk_vardecl(self, m, env, ctx, global_=False):
    name = m["name"]
    # shadowing: protected / function / visible / global (3.7, U09/U14)
    shadow = name in PROTECTED or name in self.functions or \
        self._lookup(env, name) is not None or \
        (not global_ and name in self.globals) or \
        (global_ and name in self.globals)
    if shadow:
        self.diag("TH011", m["pos"], f"duplicate/shadowing {name}")
    ann_ty = None
    if m["ann"] is not None:
        ann_ty = self._type_name(m["ann"], ctx)
        if ann_ty == "tape":
            self.diag("TH104", m["ann"]["pos"], "tape as variable type")
        if ann_ty in GEO_TYPES and m["flavor"] == "var" and \
                ctx.kind in ("glyph", "compute") and not ctx.composite:
            self.diag("TH054", m["ann"]["pos"],
                      "geometric handle in var (non-storable)")
    r = self.type_expr(m["expr"], env, ctx,
                       expect_tokenref=(ann_ty == "TokenRef"))
    declared = ann_ty if ann_ty not in (None, "unknown") else r["type"]
    if ann_ty in SCALARS and r["type"] not in (ann_ty, "unknown"):
        self.diag("TH104", m["pos"], "initializer type mismatch")
    if ann_ty in GEO_TYPES and r["type"] not in ("unknown",) and \
            not _is_subtype(r["type"], ann_ty):
        self.diag("TH104", m["pos"], "alias type mismatch")
    if ann_ty is None and r["type"] in GEO_TYPES | {"TokenRef"} and \
            m["flavor"] == "var" and ctx.kind in ("glyph", "compute"):
        self.diag("TH054", m["pos"], "geometric handle in var")
    if r["type"] == "void":
        self.diag("TH104", m["expr"]["pos"], "void value used")
    decl = {"kind": "alias" if declared in GEO_TYPES | {"TokenRef"}
            else "var", "type": declared, "flavor": m["flavor"],
            "alias": r["alias"], "const_val": r["val"] if r["const"]
            else None, "pos": m["pos"]}
    env[-1][name] = decl
    if global_:
        if name not in self.globals:
            self.globals[name] = decl
    elif ctx.kind == "prep":
        self.prep_local_names.add(name)
    elif ctx.fn is not None:
        if declared in SCALARS:
            self.fn_data[ctx.fn]["locals"].add(name)
    elif ctx.glyph is not None:
        if declared in SCALARS:
            self.glyph_data[ctx.glyph]["locals"].add(name)
    if r["const"] and declared in SCALARS:
        key = f"{ctx.glyph or ctx.fn or 'prep'}:{name}"
        self.scalar_inits[key] = (declared, r["val"])
        self.const_values[key] = r["val"]
    return max(r["peak"], 1 + r["peak"] - 1), r["need"], r["size"] + 3


def _is_subtype(sub, sup):
    if sub == sup:
        return True
    if sup == "Selector":
        return sub in GEO_TYPES - {"TokenRef", "Selector"}
    if sup == "StemPair":
        return sub in ("VerticalStemPair", "HorizontalStemPair")
    return False


def _ck_walk_tape(self, m, env, ctx, global_=False):
    name = m["name"]
    shadow = name in PROTECTED or name in self.functions or \
        self._lookup(env, name) is not None or \
        (not global_ and name in self.globals) or \
        (global_ and name in self.globals)
    if shadow:
        self.diag("TH011", m["pos"], f"duplicate/shadowing {name}")
    elem = m["elem"]
    # priority TH051 > TH022 > TH045 > TH103/TH054 > length (3.3)
    if elem["name"] not in SCALARS and elem["name"] not in GEO_TYPES:
        self._type_name(elem, ctx)   # emits TH051 (or tape handling)
        if elem["name"] == "tape":
            # nested tape element: scope first in fn/control/unsafe
            if not ctx.tape_ok:
                self.diag("TH045", m["pos"], "tape in invalid scope")
            else:
                self.diag("TH103", elem["pos"], "invalid tape element type")
        self.type_expr(m["length"], env, ctx)
        env[-1][name] = {"kind": "tape", "type": "tape", "flavor": "var",
                         "tape_len": None, "elem": "int"}
        return 1, 0, 2
    if elem["name"] in GEO_TYPES:
        if ctx.composite:
            self.diag("TH032", elem["pos"], "geometric tape in composite")
        elif ctx.kind in ("prep", "fpgm", "top"):
            self.diag("TH022", elem["pos"], "geometric tape element")
        elif not ctx.tape_ok:
            self.diag("TH045", m["pos"], "tape in invalid scope")
        else:
            self.diag("TH054", elem["pos"], "geometric tape element")
        self.type_expr(m["length"], env, ctx)
        env[-1][name] = {"kind": "tape", "type": "tape", "flavor": "var",
                         "tape_len": None, "elem": "int"}
        return 1, 0, 2
    if not ctx.tape_ok:
        self.diag("TH045", m["pos"], "tape in invalid scope")
        self.type_expr(m["length"], env, ctx)
        env[-1][name] = {"kind": "tape", "type": "tape", "flavor": "var",
                         "tape_len": None, "elem": elem["name"]}
        return 1, 0, 2
    r = self.type_expr(m["length"], env, ctx)
    n = None
    if not r["const"]:
        self.diag("TH044", m["length"]["pos"],
                  "tape length must be ConstExpr")
    elif r["type"] != "int":
        self.diag("TH104", m["length"]["pos"], "tape length must be int")
    elif r["val"] is None or r["val"] <= 0 or r["val"] > 65534:
        self.diag("TH031", m["length"]["pos"],
                  "tape length outside 1..65534")
    else:
        n = r["val"]
    env[-1][name] = {"kind": "tape", "type": "tape", "flavor": "var",
                     "tape_len": n, "elem": elem["name"]}
    if n:
        if global_:
            self.global_tape_len += n
            self.globals.setdefault(name, env[-1][name])
        elif ctx.glyph is not None:
            self.glyph_data[ctx.glyph]["tape_len"] += n
        if n > 16:
            k = (n // 16).bit_length() - 1
            root = ctx.root
            self.tz_refs[root] = max(self.tz_refs.get(root, -1), k)
    return 3, 0, 8


def _ck_walk_assign(self, m, env, ctx):
    lhs, rhs = m["lhs"], m["rhs"]
    lt = self.type_expr(lhs, env, ctx, lvalue=True)
    rt = self.type_expr(rhs, env, ctx)
    # lvalue validity
    decl = None
    if lhs["kind"] == "ident":
        decl = self._lookup(env, lhs["name"]) or \
            self.globals.get(lhs["name"])
        if decl is not None and decl.get("flavor") == "val":
            self.diag("TH009", m["pos"], "reassignment to val")
        elif decl is not None and decl.get("kind") in ("tape", "alias"):
            self.diag("TH008", m["pos"], "invalid lvalue")
        elif decl is None and lhs["name"] not in self.functions:
            pass  # TH010 already
    elif lhs["kind"] == "index" and lt["type"] in SCALARS:
        pass
    else:
        if not any(d.pos == lhs["pos"] and d.code in
                   ("TH022", "TH032", "TH007") for d in self.diags):
            self.diag("TH008", m["pos"], "invalid lvalue")
    if lt["type"] in SCALARS and rt["type"] == "void":
        self.diag("TH104", m["pos"], "void assigned")
    elif m["op"] == "=":
        if lt["type"] in SCALARS and rt["type"] in SCALARS and \
                lt["type"] != rt["type"]:
            self.diag("TH104", m["pos"], "assignment type mismatch")
    else:
        res = self._binop_type(m["op"][:-1], lt["type"], rt["type"],
                               lhs, rhs, m["pos"], ctx, rt, lt)
        if res is not None and lt["type"] in SCALARS and res != lt["type"]:
            self.diag("TH104", m["pos"],
                      "compound assignment result type mismatch")
    # shadow-write tracking (glyph context writes to globals)
    if ctx.glyph is not None or (ctx.fn is not None):
        target = None
        if lhs["kind"] == "ident" and lhs["name"] in self.globals:
            target = lhs["name"]
        if lhs["kind"] == "index" and lhs["obj"]["kind"] == "ident" and \
                lhs["obj"]["name"] in self.globals:
            target = lhs["obj"]["name"]
        if target:
            if ctx.glyph is not None:
                self.shadow_writes.add(target)
            elif ctx.fn is not None:
                self.fn_data[ctx.fn].setdefault("global_writes",
                                                set()).add(target)
    need = rt["need"]
    if m["op"] != "=" and rt["mayleak"]:
        need += 2 if lhs["kind"] == "index" else 1
    elif m["op"] == "=" and lhs["kind"] == "index" and rt["mayleak"]:
        need += 1
    peak = max(lt["peak"], 1 + rt["peak"])
    return peak, need, lt["size"] + rt["size"] + 3


def _ck_walk_compose(self, m, env, ctx):
    if ctx.glyph is None:
        self.diag("TH001", m["pos"], "compose outside glyph", phase=PH_SYN)
        return 1, 0, 0
    data = self.glyph_data[ctx.glyph]
    if data["compose"]:
        self.diag("TH050", m["pos"], "duplicate compose in glyph")
    data["compose"].append(m)
    size = 4
    for c in m["comps"]:
        if c["name"] not in self.glyph_names and c["name"] != ".notdef":
            self.diag("TH028", c["pos"],
                      f"component {c['name']!r} not declared")
        if c["off"]:
            sub = self._sub(ctx, design=True, const_ctx="compose")
            for e in c["off"]:
                r = self.type_expr(e, env, sub)
                if _contains_geo(e):
                    pass  # TH032 emitted in type_expr via composite ctx
                elif not r["const"]:
                    self.diag("TH041", e["pos"],
                              "compose offset must be constant")
                elif r["type"] != "funits":
                    self.diag("TH104", e["pos"],
                              "compose offset must be funits")
                elif r["val"] is not None and \
                        not (-32768 <= r["val"] <= 32767):
                    self.diag("TH063", e["pos"],
                              "compose offset outside int16")
                size += r["size"]
    return 1, 0, size


def _contains_geo(e):
    if isinstance(e, dict):
        if e.get("kind") == "ident" and e.get("name") in \
                SELECTOR_BASES | {"raw_pt"}:
            return True
        return any(_contains_geo(v) for v in e.values())
    if isinstance(e, (list, tuple)):
        return any(_contains_geo(v) for v in e)
    return False


# --- Checker2: expressions --------------------------------------------------
def _ck_geo_context_diag(self, pos, ctx, what="geometric operation"):
    """Emit context prohibition if any; return True if emitted.
    Priority TH022 > TH032 (placement) -- compute/control handled by
    caller for static ops (TH056)."""
    if ctx.kind in ("prep", "fpgm", "top"):
        self.diag("TH022", pos, f"{what} in prep/fpgm/top")
        return True
    if ctx.composite:
        self.diag("TH032", pos, f"{what} in composite glyph")
        return True
    return False


def _ck_selector_info(self, selector, pos, ctx):
    """Resolve a selector name in ctx.glyph -> alias dict or None.
    Emits TH004/TH067/TH108 or notes undetermined."""
    if ctx.glyph is None:
        return None
    contours = self.contours_of(ctx.glyph)
    if contours is None:
        if self.outline_supplied:
            pass  # TH071 emitted in profile phase check
        else:
            self.note(f"glyph {ctx.glyph!r}: selector {selector} "
                      "extraction needs outline input")
        return {"selector": selector, "verts": (), "rep": None,
                "axis": "x" if selector.startswith("Vertical") else "y",
                "type": "unknown", "unknown_outline": True}
    band = self.profile.get("band") if self.modify else None
    r = extract2(contours, selector, upem=self.upem,
                 cap_ref=self.cap_ref, band=band)
    if r["status"] == "undetermined":
        self.note(f"glyph {ctx.glyph!r} {selector}: {r['message']}")
        return {"selector": selector, "verts": (), "rep": None,
                "axis": r["axis"], "type": r["type"] or "unknown",
                "unknown_outline": True}
    if r["status"] != "ok":
        self.diag(r["status"], pos, f"{selector}: {r['message']}")
        # Extraction failure suppresses the DoF TH002 for this glyph
        # (the guard in _ck_glyph_geometry); without this the TH002
        # at the glyph position outranked the TH004/TH067 here.
        if ctx.glyph in self.glyph_data:
            self.glyph_data[ctx.glyph]["geo_diag"] = True
        return {"selector": selector, "verts": (), "rep": None,
                "axis": r["axis"], "type": r["type"] or "unknown",
                "failed": True}
    info = {"selector": selector, "verts": r["verts"], "rep": r["rep"],
            "axis": r["axis"], "type": r["type"], "edges": r["edges"]}
    if r["type"] in ("VerticalStemPair", "HorizontalStemPair"):
        info["outer"], info["inner"] = r["edges"][0], r["edges"][1]
        # low/high by coordinate: outer/inner known; left=low etc.
        # recompute low/high from vertex coords
        flat = [p for c in contours for p in c]
        ai = 0 if r["axis"] == "x" else 1
        def avg(vs):
            return sum(flat[v][ai] for v in vs) / max(len(vs), 1)
        if avg(info["outer"]) <= avg(info["inner"]):
            info["low"], info["high"] = info["outer"], info["inner"]
        else:
            info["low"], info["high"] = info["inner"], info["outer"]
    return info


def _ck_type_expr(self, n, env, ctx, stmt=False, lvalue=False,
                  expect_tokenref=False):
    k = n["kind"]
    if k == "intlit":
        if n["mag"] > INT_MAX:
            self.diag("TH049", n["pos"], "integer literal overflow")
        return _t("int", n["mag"], True, size=2)
    if k == "unitlit":
        if n["mag"] > INT_MAX:
            self.diag("TH049", n["pos"], "literal overflow")
        return _t(n["unit"], n["mag"], True, size=2)
    if k == "boollit":
        return _t("bool", n["value"], True, size=2)
    if k == "ppem":
        return _t("int", None, False, size=1)
    if k == "paren":
        r = self.type_expr(n["inner"], env, ctx,
                           expect_tokenref=expect_tokenref)
        return r
    if k == "ident":
        return self._ident_type(n, env, ctx, expect_tokenref)
    if k == "member":
        return self._member_type(n, env, ctx, expect_tokenref)
    if k == "index":
        return self._index_type(n, env, ctx)
    if k == "call":
        return self._call_type(n, env, ctx, stmt)
    if k == "cast":
        return self._cast_type(n, env, ctx)
    if k == "unary":
        return self._unary_type(n, env, ctx)
    if k == "bin":
        return self._bin_type(n, env, ctx)
    return _t("unknown")


def _ck_ident_type(self, n, env, ctx, expect_tokenref=False):
    name = n["name"]
    decl = self._lookup(env, name)
    if decl is not None:
        if decl.get("kind") == "tape":
            self.diag("TH104", n["pos"], "tape used as value")
            return _t("unknown")
        if ctx.fn is not None and name in self.globals:
            self.fn_data[ctx.fn]["global_refs"].add(name)
        return _t(decl["type"], None, False, alias=decl.get("alias"))
    if name in self.globals:
        decl = self.globals[name]
        if decl.get("kind") == "tape":
            self.diag("TH104", n["pos"], "tape used as value")
            return _t("unknown")
        if ctx.kind == "prep" and ctx.fn is None:
            # direct prep reference before declaration completes
            self.diag("TH010", n["pos"],
                      f"global {name} referenced before declaration")
            return _t(decl["type"])
        if ctx.fn is not None:
            self.fn_data[ctx.fn]["global_refs"].add(name)
        return _t(decl["type"], None, False, alias=decl.get("alias"))
    if name in getattr(self, "globals_pre", {}):
        decl = self.globals_pre[name]
        if ctx.kind == "prep" and ctx.fn is None:
            self.diag("TH010", n["pos"],
                      f"global {name} referenced before declaration")
            return _t(decl["type"])
        if decl.get("kind") == "tape":
            self.diag("TH104", n["pos"], "tape used as value")
            return _t("unknown")
        if ctx.fn is not None:
            self.fn_data[ctx.fn]["global_refs"].add(name)
        return _t(decl["type"], None, False)
    if name in ("Baseline", "CapHeight"):
        if self._geo_context_diag(n["pos"], ctx, name):
            return _t("EdgeRef", alias={"selector": name, "verts": (),
                                        "axis": "y", "type": "EdgeRef"})
        info = self._selector_info(name, n["pos"], ctx)
        return _t("EdgeRef", alias=info)
    if name in SELECTOR_BASES or name == "Tokens":
        if name != "Tokens" and self._geo_context_diag(n["pos"], ctx, name):
            return _t("unknown")
        self.diag("TH014", n["pos"],
                  f"intermediate entity {name} used as value")
        return _t("unknown")
    if name == "raw_pt":
        self.diag("TH014", n["pos"], "raw_pt used as value")
        return _t("unknown")
    if name in self.functions:
        self.diag("TH058", n["pos"], "function used as value")
        return _t("unknown")
    if name in GEO_TYPES or name in GEO_METHODS or name in PROTECTED:
        self.diag("TH014", n["pos"], f"{name} used as value")
        return _t("unknown")
    self.diag("TH010", n["pos"], f"undefined variable {name}")
    return _t("unknown")


def _ck_member_type(self, n, env, ctx, expect_tokenref=False):
    obj, member = n["obj"], n["name"]
    # Tokens.X
    if obj["kind"] == "ident" and obj["name"] == "Tokens" and \
            self._lookup(env, "Tokens") is None:
        if ctx.kind in ("prep", "fpgm") or ctx.glyph is not None or \
                ctx.design:
            pass
        if member in self.tokens_const:
            ty, val = self.tokens_const[member]
            return _t(ty, val, True,
                      alias={"token": member, "const_token": True})
        if member in self.tokens_val:
            val, _ = self.tokens_val[member]
            if expect_tokenref:
                return _t("TokenRef", alias={"token": member})
            if ctx.design:
                return _t("funits", val, True, alias={"token": member})
            return _t("px", None, False, size=4,
                      alias={"token": member})
        self.diag("TH005", n["pos"], f"undefined token {member}")
        return _t("unknown")
    # VerticalPair.Leftmost / HorizontalBar.Middle
    if obj["kind"] == "ident" and obj["name"] in ("VerticalPair",
                                                  "HorizontalBar") and \
            self._lookup(env, obj["name"]) is None:
        base = obj["name"]
        valid = ("Leftmost", "Rightmost") if base == "VerticalPair" \
            else ("Middle",)
        if self._geo_context_diag(obj["pos"], ctx, base):
            return _t("VerticalStemPair" if base == "VerticalPair"
                      else "HorizontalStemPair",
                      alias={"selector": f"{base}.{member}", "verts": ()})
        if member not in valid:
            self.diag("TH014", n["name_pos"],
                      f"inapplicable member {base}.{member}")
            return _t("unknown")
        info = self._selector_info(f"{base}.{member}", obj["pos"], ctx)
        return _t(info["type"] if info else "unknown", alias=info)
    # Contour[i].Extremes / .Extremes.Top handled via index type alias
    ot = self.type_expr(obj, env, ctx)
    info = ot["alias"]
    if ot["type"] == "ContourIndex":
        if member == "Extremes":
            return _t("Extremes", alias=info)
        self.diag("TH014", n["name_pos"], "Contour[i] needs .Extremes.*")
        return _t("unknown")
    if ot["type"] == "Extremes":
        if member in ("Top", "Bottom", "Left", "Right"):
            sel = f"Contour[{info['index']}].Extremes.{member}"
            if self._geo_context_diag(n["pos"], ctx, sel):
                return _t("PointRef", alias={"selector": sel, "verts": ()})
            sinfo = self._selector_info(sel, n["pos"], ctx)
            return _t("PointRef", alias=sinfo)
        self.diag("TH014", n["name_pos"], "bad Extremes member")
        return _t("unknown")
    if ot["type"] in ("VerticalStemPair", "HorizontalStemPair",
                      "StemPair", "Selector", "EdgeRef", "PointRef"):
        return self._geo_member(ot, member, n, ctx)
    if member == "length" and obj["kind"] == "ident":
        decl = self._lookup(env, obj["name"]) or \
            self.globals.get(obj["name"])
        if decl is not None and decl.get("kind") == "tape":
            return _t("int", decl.get("tape_len"),
                      decl.get("tape_len") is not None, size=2)
    if ot["type"] in SCALARS or ot["type"] == "tape":
        self.diag("TH059", n["name_pos"], f"undefined member {member}")
        return _t("unknown")
    if ot["type"] == "unknown":
        return _t("unknown")
    self.diag("TH059", n["name_pos"], f"undefined member {member}")
    return _t("unknown")


def _ck_geo_member(self, ot, member, n, ctx):
    info = dict(ot["alias"] or {})
    typ = ot["type"]
    if typ == "Selector":
        self.diag("TH014", n["name_pos"],
                  "abstract Selector has no members")
        return _t("unknown")
    if typ in ("VerticalStemPair", "HorizontalStemPair", "StemPair"):
        axis = info.get("axis", "x" if typ == "VerticalStemPair" else "y")
        edge_members = {"Outer": "outer", "Inner": "inner"}
        if typ == "VerticalStemPair":
            edge_members.update({"Left": "low", "Right": "high"})
        if typ == "HorizontalStemPair":
            edge_members.update({"Bottom": "low", "Top": "high"})
        if member in edge_members:
            verts = info.get(edge_members[member], ())
            einfo = {"selector": info.get("selector"), "verts": verts,
                     "rep": min(verts) if verts else None, "axis": axis,
                     "type": "EdgeRef", "stem": info, "edge": member}
            return _t("EdgeRef", alias=einfo)
        if member in ("Width", "Height"):
            want = "Width" if typ == "VerticalStemPair" else "Height"
            if typ == "StemPair" or member != want:
                self.diag("TH014", n["name_pos"],
                          f"{typ}.{member} inapplicable")
                return _t("unknown")
            return _t("StemWidth", alias=info)
        self.diag("TH014", n["name_pos"],
                  f"inapplicable member {typ}.{member}")
        return _t("unknown")
    # EdgeRef / PointRef: no value members (methods handled in call)
    self.diag("TH014", n["name_pos"],
              f"inapplicable member {typ}.{member}")
    return _t("unknown")


def _ck_index_type(self, n, env, ctx):
    obj = n["obj"]
    if obj["kind"] == "ident" and obj["name"] == "Contour" and \
            self._lookup(env, "Contour") is None:
        if self._geo_context_diag(obj["pos"], ctx, "Contour"):
            self.type_expr(n["index"], env, ctx)
            return _t("ContourIndex", alias={"index": 0})
        r = self.type_expr(n["index"], env, ctx)
        idx = r["val"] if r["const"] else None
        if not r["const"]:
            self.diag("TH044", n["index"]["pos"],
                      "Contour index must be ConstExpr")
        elif r["type"] != "int":
            self.diag("TH104", n["index"]["pos"],
                      "Contour index must be int")
        elif idx is not None and ctx.glyph is not None:
            contours = self.contours_of(ctx.glyph)
            if contours is not None and not (0 <= idx < len(contours)):
                self.diag("TH108", n["index"]["pos"],
                          "contour index out of bounds")
            elif contours is None and not self.outline_supplied:
                self.note(f"glyph {ctx.glyph!r}: Contour[{idx}] bounds "
                          "need outline input")
        return _t("ContourIndex", alias={"index": idx or 0})
    decl = None
    if obj["kind"] == "ident":
        decl = self._lookup(env, obj["name"]) or \
            self.globals.get(obj["name"]) or \
            getattr(self, "globals_pre", {}).get(obj["name"])
    if decl is not None and decl.get("kind") == "tape":
        ot = _t("tape")
    else:
        ot = self.type_expr(obj, env, ctx)
    r = self.type_expr(n["index"], env, ctx)
    if decl is not None and decl.get("kind") == "tape":
        if r["type"] != "int" and r["type"] != "unknown":
            self.diag("TH104", n["index"]["pos"],
                      "tape index must be int")
        if r["const"] and r["val"] is not None and \
                decl.get("tape_len") is not None and \
                not (0 <= r["val"] < decl["tape_len"]):
            self.diag("TH025", n["index"]["pos"],
                      "tape index out of bounds")
        return _t(decl.get("elem", "int"), None, False,
                  peak=max(r["peak"], 2), need=r["need"],
                  mayleak=r["mayleak"], size=r["size"] + 6)
    if ot["type"] != "unknown":
        self.diag("TH066", n["pos"], "not indexable")
    return _t("unknown", peak=r["peak"], need=r["need"])


def _ck_cast_type(self, n, env, ctx):
    ty = self._type_name(n["ty"], ctx, role="cast")
    r = self.type_expr(n["expr"], env, ctx)
    et = r["type"]
    allowed = {("px", "funits"), ("funits", "px"), ("px", "int"),
               ("int", "funits"), ("int", "frames"), ("int", "px"),
               ("funits", "int"), ("frames", "int"), ("int", "bool"),
               ("bool", "int")}
    if ty in SCALARS and et in SCALARS and ty != et and \
            (ty, et) not in allowed:
        self.diag("TH104", n["pos"], f"cast<{ty}>({et}) not allowed")
        return _t("unknown", peak=r["peak"], need=r["need"])
    if ty not in SCALARS or et not in SCALARS:
        if ty != "unknown" and et != "unknown":
            self.diag("TH104", n["pos"], "cast of non-scalar")
        return _t("unknown", peak=r["peak"], need=r["need"])
    # ppem-dependent casts
    if (ty, et) in (("px", "funits"), ("funits", "px")):
        self._helper_ref(ctx, "cast_px" if ty == "px" else "cast_funits")
        # TH074: static ppem interval outside 1..65535
        if ctx.ppem_hi < 1 or ctx.ppem_lo > 65535 or \
                (ctx.ppem_lo == ctx.ppem_hi and
                 not (1 <= ctx.ppem_lo <= 65535)):
            if not ((ty, et) == ("funits", "px") and
                    ctx.ppem_lo == ctx.ppem_hi == 0):
                self.diag("TH074", n["pos"],
                          "cast under statically out-of-range PPEM")
        urel = 6 if ty == "px" else 7
        return _t(ty, None, False, peak=max(r["peak"], 1 + urel),
                  need=r["need"], mayleak=r["mayleak"],
                  size=r["size"] + 8)
    if (ty, et) == ("int", "px") and not r["const"]:
        self._helper_ref(ctx, "signed_tdiv")
    if r["const"] and r["val"] is not None:
        v = r["val"]
        if (ty, et) == ("px", "int"):
            v = v * 64
            if not (-INT_MIN_MAG <= v <= INT_MAX):
                self.diag("TH049", n["pos"], "cast<px>(int) overflow")
                v = None
        elif (ty, et) == ("int", "px"):
            v = abs(v) // 64
            if r["val"] < 0:
                v = -v
        elif ty == "bool":
            v = bool(v)
        elif et == "bool":
            v = 1 if v else 0
        return _t(ty, v, True, peak=r["peak"], need=r["need"],
                  size=r["size"] + 2)
    urel = {"int": 5}.get(ty, 0) if et == "px" else \
        (1 if (ty, et) in (("bool", "int"), ("px", "int")) else 0)
    return _t(ty, None, r["const"], peak=max(r["peak"], 1 + urel),
              need=r["need"], mayleak=r["mayleak"], size=r["size"] + 4)


def _ck_helper_ref(self, ctx, helper):
    if ctx.const_ctx is not None:
        return
    self.helper_refs.setdefault(ctx.root, set()).add(helper)


def _ck_unary_type(self, n, env, ctx):
    op, operand = n["op"], n["operand"]
    direct = op == "-" and operand["kind"] in ("intlit", "unitlit")
    if direct:
        mag = operand["mag"] if operand["kind"] == "intlit" \
            else operand["mag"]
        ty = "int" if operand["kind"] == "intlit" else operand["unit"]
        if mag > INT_MIN_MAG:
            self.diag("TH049", operand["pos"], "literal overflow")
        return _t(ty, -mag, True, size=3)
    r = self.type_expr(operand, env, ctx)
    ty = r["type"]
    if op in "+-":
        if ty in SCALARS and ty != "bool":
            if r["const"] and r["val"] is not None:
                v = r["val"] if op == "+" else -r["val"]
                if not (-INT_MIN_MAG <= v <= INT_MAX):
                    self.diag("TH049", n["pos"], "folding overflow")
                    v = None
                return _t(ty, v, True, peak=r["peak"], need=r["need"],
                          size=r["size"] + 1)
            return _t(ty, None, r["const"], peak=r["peak"],
                      need=r["need"], mayleak=r["mayleak"],
                      size=r["size"] + 1)
        if ty != "unknown":
            self.diag("TH024", n["pos"], f"unary {op} on {ty}")
        return _t("unknown", peak=r["peak"], need=r["need"])
    if op == "!":
        if ty == "bool":
            v = (not r["val"]) if r["const"] and r["val"] is not None \
                else None
            return _t("bool", v, r["const"], peak=r["peak"],
                      need=r["need"], mayleak=r["mayleak"],
                      size=r["size"] + 1)
        if ty != "unknown":
            self.diag("TH024", n["pos"], "! on non-bool")
        return _t("unknown", peak=r["peak"], need=r["need"])
    if op == "~":
        if ty == "int":
            v = ~r["val"] if r["const"] and r["val"] is not None else None
            return _t("int", v, r["const"],
                      peak=max(r["peak"], 2), need=r["need"],
                      mayleak=r["mayleak"], size=r["size"] + 4)
        if ty != "unknown":
            self.diag("TH024", n["pos"], "~ on non-int")
        return _t("unknown", peak=r["peak"], need=r["need"])
    return _t("unknown")


def _ck_binop_type(self, op, lt, rt, lnode, rnode, pos, ctx, rr=None,
                   lr=None):
    if op in ("==", "!=", "<", "<=", ">", ">="):
        if lt == "unknown" or rt == "unknown":
            return "bool"
        if lt in UNITS and rt == "int":
            if is_zero_poly(rnode):
                return "bool"
            self.diag("TH038", pos, "unit vs non-zero-poly int")
            return None
        if rt in UNITS and lt == "int":
            if is_zero_poly(lnode):
                return "bool"
            self.diag("TH038", pos, "unit vs non-zero-poly int")
            return None
        if lt == rt:
            if lt == "bool" and op not in ("==", "!="):
                self.diag("TH023", pos, "bool order comparison")
                return None
            if lt in SCALARS:
                return "bool"
            self.diag("TH023", pos, "comparison of non-scalar")
            return None
        self.diag("TH023", pos, f"comparison {lt} vs {rt}")
        return None
    if op in ("&&", "||"):
        if lt == rt == "bool":
            return "bool"
        if "unknown" not in (lt, rt):
            self.diag("TH104", pos, "logical op on non-bool")
        return None
    if op in ("&", "|", "^", "<<", ">>"):
        if lt == rt == "int":
            return "int"
        if "unknown" not in (lt, rt):
            self.diag("TH104", pos, "bitwise/shift on non-int")
        return None
    if lt == "unknown" or rt == "unknown":
        return None
    if lt not in SCALARS or rt not in SCALARS or lt == "bool" or \
            rt == "bool":
        self.diag("TH104", pos, "arithmetic on non-numeric")
        return None
    if op in "+-":
        if lt == rt:
            return lt
    elif op == "*":
        if lt == rt == "int":
            return "int"
        if lt in UNITS and rt == "int":
            return lt
        if rt in UNITS and lt == "int":
            return rt
    elif op in "/%":
        if lt == rt:
            return "int" if op == "/" else lt
        if lt in UNITS and rt == "int":
            return lt
    self.diag("TH104", pos, f"undefined operation {lt} {op} {rt}")
    return None


def _ck_bin_type(self, n, env, ctx):
    lr = self.type_expr(n["left"], env, ctx)
    rr = self.type_expr(n["right"], env, ctx)
    op = n["op"]
    res = self._binop_type(op, lr["type"], rr["type"], n["left"],
                           n["right"], n["op_pos"], ctx, rr, lr)
    if res is None:
        return _t("unknown", peak=max(lr["peak"], 1 + rr["peak"]),
                  need=max(lr["need"], rr["need"]))
    is_const = lr["const"] and rr["const"]
    # constant shift amount range even with dynamic left (3.4/5.5.8)
    if op in ("<<", ">>") and rr["const"] and rr["val"] is not None and \
            not (0 <= rr["val"] <= 31):
        self.diag("TH061", n["op_pos"], "shift amount outside 0..31")
    if not is_const:
        if ctx.const_ctx is None:
            if op == "/":
                self._helper_ref(ctx, "signed_tdiv")
            elif op == "%":
                self._helper_ref(ctx, "signed_mod")
            elif op in ("&", "|", "^"):
                self._helper_ref(ctx, "bitop")
            elif op == ">>":
                self._helper_ref(ctx, "ashr")
            elif op == "<<" and not rr["const"]:
                self._helper_ref(ctx, "shl")
        oprel = OP_REL_PEAK.get(op, 0)
        if op == "<<" and rr["const"]:
            oprel = 0
        if op in ("&&", "||"):
            peak = max(lr["peak"] + 1, rr["peak"])
            need = max(lr["need"], rr["need"])
        else:
            peak = max(lr["peak"], 1 + rr["peak"], 2 + oprel)
            need = max(lr["need"],
                       (1 + rr["need"]) if rr["mayleak"] else rr["need"])
        return _t(res, None, False, peak=peak, need=need,
                  mayleak=lr["mayleak"] or rr["mayleak"],
                  size=lr["size"] + rr["size"] + 4)
    if lr["val"] is None or rr["val"] is None:
        return _t(res, None, True, peak=max(lr["peak"], 1 + rr["peak"]),
                  need=max(lr["need"], rr["need"]),
                  size=lr["size"] + rr["size"] + 2)
    v = self._fold(op, lr["val"], rr["val"], n)
    return _t(res, v, True, peak=max(lr["peak"], 1 + rr["peak"]),
              need=max(lr["need"], rr["need"]),
              size=lr["size"] + rr["size"] + 2)


def _ck_fold(self, op, lv, rv, n):
    pos = n["op_pos"]
    try:
        if op == "+":
            v = lv + rv
        elif op == "-":
            v = lv - rv
        elif op == "*":
            v = lv * rv
        elif op == "/":
            if rv == 0 or (lv == -INT_MIN_MAG and rv == -1):
                self.diag("TH106", pos, "constant division by zero/overflow")
                return None
            v = abs(lv) // abs(rv)
            if (lv < 0) != (rv < 0):
                v = -v
        elif op == "%":
            if rv == 0:
                self.diag("TH106", pos, "constant modulo by zero")
                return None
            if lv == -INT_MIN_MAG and rv == -1:
                return 0
            v = abs(lv) % abs(rv)
            if lv < 0:
                v = -v
        elif op in ("<<", ">>"):
            if not (0 <= rv <= 31):
                return None     # TH061 already emitted
            v = lv << rv if op == "<<" else lv >> rv
        elif op == "&":
            v = lv & rv
        elif op == "|":
            v = lv | rv
        elif op == "^":
            v = lv ^ rv
        elif op == "&&":
            return bool(lv and rv)
        elif op == "||":
            return bool(lv or rv)
        elif op == "==":
            return lv == rv
        elif op == "!=":
            return lv != rv
        elif op == "<":
            return lv < rv
        elif op == "<=":
            return lv <= rv
        elif op == ">":
            return lv > rv
        elif op == ">=":
            return lv >= rv
        else:
            return None
    except Exception:
        return None
    if isinstance(v, int) and not isinstance(v, bool) and \
            not (-INT_MIN_MAG <= v <= INT_MAX):
        self.diag("TH049", pos, "constant folding overflow")
        return None
    return v


# --- Checker2: calls / geometric methods ------------------------------------
def _ck_record_call(self, callee, pos, ctx):
    if ctx.fn is not None:
        self.call_edges.setdefault(ctx.fn, {}).setdefault(callee,
                                                          []).append(pos)
    elif ctx.const_ctx is None:
        self.root_calls.setdefault(ctx.root, []).append((callee, pos))
    else:
        # const-context call: recursion edge only (U07), via pseudo root
        self.root_calls.setdefault("const", []).append((callee, pos))


def _ck_call_type(self, n, env, ctx, stmt=False):
    func = n["func"]
    if func["kind"] == "member":
        return self._method_call(n, env, ctx)
    if func["kind"] == "ident":
        name = func["name"]
        if name == "raw_pt" and self._lookup(env, name) is None:
            return self._raw_pt_call(n, env, ctx)
        if name in SELECTOR_BASES and self._lookup(env, name) is None:
            self._geo_context_diag(func["pos"], ctx, name)
            self.diag("TH014", func["pos"], "selector base not callable")
            for a in n["args"]:
                self.type_expr(a, env, ctx)
            return _t("unknown")
        decl = self._lookup(env, name) or self.globals.get(name)
        if decl is not None:
            for a in n["args"]:
                self.type_expr(a, env, ctx)
            self.diag("TH065", func["pos"], "not callable")
            return _t("unknown")
        if name in self.functions:
            self._record_call(name, func["pos"], ctx)
            fn = self.functions[name]
            args = [self.type_expr(a, env, ctx) for a in n["args"]]
            if len(args) != len(fn["params"]):
                self.diag("TH016", func["pos"], "argument count mismatch")
            else:
                for (pname, pty, _), ar, anode in zip(fn["params"], args,
                                                      n["args"]):
                    if ar["type"] != pty["name"] and \
                            ar["type"] != "unknown":
                        self.diag("TH104", anode["pos"],
                                  "argument type mismatch")
            if ctx.kind == "prep" and ctx.fn is None:
                self._check_th060(name, func["pos"])
            ret = fn["ret"]["name"] if fn["ret"] else "void"
            nargs = len(args)
            peak = max([a["peak"] + (nargs - 1 - i)
                        for i, a in enumerate(args)] + [nargs + 1])
            spill = nargs >= 2 and (any(a["mayleak"] for a in args) or
                                    any(_contains_call_or_global(a)
                                        for a in n["args"][1:]))
            if spill:
                need = max([i + args[i]["need"] for i in range(nargs - 1)]
                           + [(nargs - 1) + args[-1]["need"]] + [0])
            else:
                need = max([a["need"] for a in args] + [0])
            return _t(ret if ret in SCALARS else "void", None, False,
                      peak=peak, need=need,
                      mayleak=self.fn_has_asm.get(name, False),
                      size=sum(a["size"] for a in args) + 6)
        for a in n["args"]:
            self.type_expr(a, env, ctx)
        if name in PROTECTED:
            self.diag("TH014", func["pos"], f"{name} not callable")
        else:
            self.diag("TH057", func["pos"], f"undefined function {name}")
        return _t("unknown")
    self.type_expr(func, env, ctx)
    for a in n["args"]:
        self.type_expr(a, env, ctx)
    self.diag("TH065", func["pos"], "not callable")
    return _t("unknown")


def _contains_call_or_global(e):
    return _contains_kind(e, "call") or _contains_kind(e, "index")


def _ck_check_th060(self, callee, pos):
    # transitive global refs of callee vs globals declared so far in prep
    seen, stack, refs = set(), [callee], set()
    while stack:
        f = stack.pop()
        if f in seen or f not in self.functions:
            continue
        seen.add(f)
        refs |= self.fn_data.get(f, {}).get("global_refs", set())
        refs |= _global_names_in(self.functions[f]["body"], self)
        stack.extend(_called_names(self.functions[f]["body"]))
    # globals declared after this point in prep are not yet in
    # self.globals during the prep walk (top-level decls may precede)
    for g in refs:
        if g not in self.globals and g in self._all_global_names():
            self.diag("TH060", pos,
                      f"call reaches global {g} before its declaration")
            return


def _global_names_in(body, checker):
    names = checker._all_global_names()
    found = set()
    def walk(n):
        if isinstance(n, dict):
            if n.get("kind") == "ident" and n.get("name") in names:
                found.add(n["name"])
            for v in n.values():
                walk(v)
        elif isinstance(n, (list, tuple)):
            for v in n:
                walk(v)
    walk(body)
    return found


def _ck_all_global_names(self):
    if hasattr(self, "_global_names_cache"):
        return self._global_names_cache
    names = set()
    for it in self.items:
        if it["kind"] in ("vardecl", "tape"):
            names.add(it["name"])
        if it["kind"] == "prep":
            for m in it["members"]:
                if m["kind"] in ("vardecl", "tape"):
                    names.add(m["name"])
    self._global_names_cache = names
    return names


def _ck_raw_pt_call(self, n, env, ctx):
    func = n["func"]
    context_bad = self._geo_context_diag(func["pos"], ctx, "raw_pt")
    args = [self.type_expr(a, env, ctx) for a in n["args"]]
    if not context_bad and ctx.when:
        self.diag("TH014", func["pos"], "raw_pt in when action")
        context_bad = True
    if len(args) != 1:
        if not context_bad:
            self.diag("TH016", func["pos"], "raw_pt takes 1 argument")
        return _t("PointRef", alias={"selector": "raw_pt", "verts": (),
                                     "axis": None, "type": "PointRef"})
    r = args[0]
    if not context_bad:
        if ctx.control and False:
            pass
        if "RawPoints" not in ctx.flags:
            # static-op-in-compute priority handled at method level;
            # bare raw_pt in compute still needs the flag (5.3 table:
            # compute raw_pt Shift is dynamic, flag required)
            self.diag("TH007", func["pos"],
                      "raw_pt needs unsafe(RawPoints)")
    if not r["const"]:
        self.diag("TH044", n["args"][0]["pos"],
                  "raw_pt index must be ConstExpr")
    elif r["type"] != "int":
        self.diag("TH104", n["args"][0]["pos"],
                  "raw_pt index must be int")
    idx = r["val"] if r["const"] else None
    verts = ()
    if idx is not None and ctx.glyph is not None:
        contours = self.contours_of(ctx.glyph)
        total = sum(len(c) for c in contours) if contours else None
        if total is not None and 0 <= idx < total:
            verts = (idx,)
    return _t("PointRef", alias={"selector": f"raw_pt({idx})",
                                 "verts": verts, "axis": None,
                                 "type": "PointRef", "raw_index": idx})


def _ck_method_call(self, n, env, ctx):
    func = n["func"]
    method = func["name"]
    # Width.ConstrainTo / Height.ConstrainTo
    if method == "ConstrainTo":
        ot = self.type_expr(func["obj"], env, ctx)
        args = [self.type_expr(a, env, ctx, expect_tokenref=True)
                for a in n["args"]]
        if ot["type"] != "StemWidth":
            if ot["type"] not in ("unknown",):
                self.diag("TH014", func["name_pos"],
                          "ConstrainTo only on StemPair.Width/Height")
            return _t("void")
        return self._geo_op("ConstrainTo", ot, args, n, ctx)
    if method in GEO_METHODS:
        ot = self.type_expr(func["obj"], env, ctx)
        args = [self.type_expr(a, env, ctx) for a in n["args"]]
        if ot["type"] not in ("VerticalStemPair", "HorizontalStemPair",
                              "StemPair", "EdgeRef", "PointRef",
                              "Selector", "unknown"):
            self.diag("TH014", func["name_pos"],
                      f"{method} on non-selector {ot['type']}")
            return _t("void")
        return self._geo_op(method, ot, args, n, ctx)
    # unknown member call
    ot = self.type_expr(func["obj"], env, ctx)
    for a in n["args"]:
        self.type_expr(a, env, ctx)
    if ot["type"] in GEO_TYPES or ot["type"] in ("StemWidth", "Extremes",
                                                 "ContourIndex"):
        self.diag("TH014", func["name_pos"],
                  f"inapplicable selector method {method}")
    elif ot["type"] in SCALARS or ot["type"] == "tape":
        self.diag("TH059", func["name_pos"], f"undefined member {method}")
    elif ot["type"] != "unknown":
        self.diag("TH059", func["name_pos"], f"undefined member {method}")
    return _t("unknown")


def _ck_geo_op(self, method, ot, args, n, ctx):
    """Validate + record a geometric operation.  Returns void _t."""
    pos = n["func"]["name_pos"]
    info = ot["alias"] or {}
    typ = ot["type"]
    # context priorities: TH022 > TH032 > TH056(static in compute) >
    # TH014(when non-shift / inapplicable)
    if ctx.kind in ("prep", "fpgm", "top"):
        self.diag("TH022", pos, f"{method} in prep/fpgm/top")
        return _t("void")
    if ctx.composite:
        self.diag("TH032", pos, f"{method} in composite glyph")
        return _t("void")
    if typ == "unknown" and (info.get("failed") or
                             info.get("unknown_outline")):
        return _t("void")  # extraction/profile diag already reported
    static = method in ("AlignToGrid", "ConstrainTo", "InterpolateBetween")
    if ctx.when and method not in ("Shift", "ShiftX", "ShiftY"):
        self.diag("TH014", pos, f"{method} in when action")
        return _t("void")
    if static and ctx.control:
        self.diag("TH056", pos, f"static {method} in compute/control")
        return _t("void")
    # applicability
    ok = True
    if typ == "Selector":
        ok = False
    elif method == "AlignToGrid":
        ok = typ in ("VerticalStemPair", "HorizontalStemPair", "StemPair",
                     "EdgeRef", "PointRef")
    elif method == "ConstrainTo":
        ok = typ == "StemWidth"
    elif method == "Shift":
        ok = typ == "EdgeRef"
    elif method in ("ShiftX", "ShiftY"):
        ok = typ in ("EdgeRef", "PointRef")
    elif method == "InterpolateBetween":
        ok = typ == "PointRef"
    if not ok:
        self.diag("TH014", pos, f"{method} inapplicable on {typ}")
        return _t("void")
    # argument checks
    want = {"AlignToGrid": 0, "ConstrainTo": 1, "Shift": 1, "ShiftX": 1,
            "ShiftY": 1, "InterpolateBetween": 2}[method]
    if len(args) != want:
        self.diag("TH016", pos, f"{method} argument count")
        return _t("void")
    data = self.glyph_data.get(ctx.glyph) if ctx.glyph else None
    verts = tuple(info.get("verts", ()))
    axis = info.get("axis")
    if method in ("Shift", "ShiftX", "ShiftY"):
        r = args[0]
        if ctx.when:
            if not r["const"]:
                self.diag("TH044", n["args"][0]["pos"],
                          "when displacement must be ConstExpr")
            elif r["type"] != "px":
                self.diag("TH104", n["args"][0]["pos"],
                          "when displacement must be px")
        elif r["type"] != "px" and r["type"] != "unknown":
            self.diag("TH104", n["args"][0]["pos"],
                      "shift amount must be px")
        saxis = axis if method == "Shift" else \
            ("x" if method == "ShiftX" else "y")
        if data is not None and not ctx.when:
            data["shifts"].append({
                "verts": verts, "axis": saxis, "pos": pos,
                "conditional": ctx.control and ctx.loop >= 0 and
                _in_control(ctx), "method": method,
                "selector": info.get("selector")})
            data["ops"].append({"phase": 3, "kind": method,
                                "verts": verts, "axis": saxis, "pos": pos,
                                "selector": info.get("selector")})
        need = max(r["need"], 1) if typ == "EdgeRef" else r["need"]
        return _t("void", peak=max(r["peak"] + 1,
                                   min(len(verts), 254) + 1 if verts else 2),
                  need=need, size=6 + 3 * max(len(verts), 1))
    if method == "ConstrainTo":
        r = args[0]
        token = None
        if r["alias"] and r["alias"].get("const_token"):
            self.diag("TH036", n["args"][0]["pos"],
                      "const token in CVT context")
        elif r["type"] == "TokenRef" and r["alias"]:
            token = r["alias"].get("token")
        elif r["type"] != "unknown":
            self.diag("TH104", n["args"][0]["pos"],
                      "ConstrainTo needs TokenRef")
        if data is not None:
            outer, inner = info.get("outer", ()), info.get("inner", ())
            data["constraints"].append(
                {"kind": "constrain", "verts": inner, "inner": inner,
                 "axis": axis,
                 "token": token, "pos": pos, "outer": outer,
                 "selector": info.get("selector")})
            data["ops"].append({"phase": 2, "kind": "ConstrainTo",
                                "verts": verts, "axis": axis, "pos": pos,
                                "selector": info.get("selector"),
                                "token": token})
        return _t("void", peak=3, size=10 + 3 * len(verts))
    if method == "AlignToGrid":
        if data is not None:
            if typ in ("VerticalStemPair", "HorizontalStemPair",
                       "StemPair"):
                data["constraints"].append(
                    {"kind": "stem_align", "verts": verts, "axis": axis,
                     "pos": pos, "outer": info.get("outer", ()),
                     "inner": info.get("inner", ()),
                     "selector": info.get("selector")})
            else:
                axes = [axis] if axis else ["x", "y"]
                for ax in axes:
                    data["constraints"].append(
                        {"kind": "align", "verts": verts, "axis": ax,
                         "pos": pos, "selector": info.get("selector")})
            data["ops"].append({"phase": 2, "kind": "AlignToGrid",
                                "verts": verts, "axis": axis, "pos": pos,
                                "selector": info.get("selector")})
        return _t("void", peak=min(len(verts), 254) + 1 if verts else 2,
                  size=6 + 3 * max(len(verts), 1))
    if method == "InterpolateBetween":
        refs = []
        for ar, anode in zip(args, n["args"]):
            if ar["type"] != "PointRef" and ar["type"] != "unknown":
                self.diag("TH104", anode["pos"],
                          "InterpolateBetween needs PointRef")
            refs.append(ar["alias"] or {})
        if data is not None:
            data["interp"].append({"target": info, "refs": refs,
                                   "pos": pos})
            data["ops"].append({"phase": 5, "kind": "InterpolateBetween",
                                "verts": verts, "axis": axis, "pos": pos,
                                "selector": info.get("selector")})
        return _t("void", peak=4, size=8)
    return _t("void")


def _in_control(ctx):
    # shifts recorded with conditional=True when inside if/while/for;
    # compute-direct shifts are unconditional for DoF (5.3).  ctx.control
    # is set for both; loop>0 or glyph_direct False distinguishes only
    # partially -- the walker sets ctx.conditional via _sub in control.
    return getattr(ctx, "conditional", False)


# --- Checker2: when / stab / asm ---------------------------------------------
def _range_set(rng):
    """MatchRange -> (lo,hi) inclusive over ppem>=1, hi may be inf."""
    INF = 10 ** 9
    if rng[0] == "in":
        return rng[1][0], rng[2][0]
    op, v = rng[0], rng[1][0]
    return {"<": (1, v - 1), "<=": (1, v), ">": (v + 1, INF),
            ">=": (v, INF), "==": (v, v)}[op]


def _subtract(intervals, cut):
    out = []
    for lo, hi in intervals:
        if cut[1] < lo or cut[0] > hi:
            out.append((lo, hi))
            continue
        if lo < cut[0]:
            out.append((lo, cut[0] - 1))
        if hi > cut[1]:
            out.append((cut[1] + 1, hi))
    return [(lo, hi) for lo, hi in out if lo <= hi]


def _intersect(intervals, band):
    out = []
    for lo, hi in intervals:
        lo2, hi2 = max(lo, band[0]), min(hi, band[1])
        if lo2 <= hi2:
            out.append((lo2, hi2))
    return out


def _ck_walk_when(self, m, env, ctx):
    if ctx.kind in ("prep", "fpgm", "top"):
        self.diag("TH022", m["pos"], "when in prep/fpgm/top")
    elif ctx.composite:
        self.diag("TH032", m["pos"], "when in composite glyph")
    elif not ctx.glyph_direct:
        self.diag("TH056", m["pos"], "when in compute/control")
    data = self.glyph_data.get(ctx.glyph) if ctx.glyph else None
    sub = self._sub(ctx, when=True, const_ctx="when")
    seen = []          # ppem intervals consumed by earlier arms
    block = {"pos": m["pos"], "arms": []}
    size = 4
    for arm in m["arms"]:
        # literal overflow in MatchRange
        vals = [arm["range"][1], arm["range"][2]] \
            if arm["range"][0] == "in" else [arm["range"][1]]
        for v, vpos, _txt in vals:
            if v > INT_MAX:
                self.diag("TH049", vpos, "MatchRange literal overflow")
        lo, hi = _range_set(arm["range"])
        effective = _subtract([(max(lo, 1), hi)] if hi >= 1 and hi >= lo
                              else [], (0, 0))
        for cut in seen:
            effective = _subtract(effective, cut)
        if lo <= hi and hi >= 1:
            seen.append((max(lo, 1), hi))
        dead = not effective
        if dead:
            self.warn("TH235", arm["pos"], "dead when arm")
        actions = []
        for act in arm["actions"]:
            before = len(self.glyph_data[ctx.glyph]["shifts"]) \
                if data else 0
            r = self.type_expr(act, env, sub)
            # extract shift details from the action shape
            det = self._when_action_detail(act, env, ctx)
            if det is None:
                if not any(d.pos == act["pos"] for d in self.diags):
                    self.diag("TH014", act["pos"],
                              "when action must be a shift")
            else:
                det["effective"] = effective
                det["dead"] = dead
                det["pos"] = act["pos"]
                actions.append(det)
                if not dead:
                    self._when_warnings(det, act["pos"])
            size += r["size"] + 6
        block["arms"].append({"range": arm["range"],
                              "effective": effective, "dead": dead,
                              "actions": actions, "pos": arm["pos"]})
    if data is not None:
        # TH203: overlap with earlier blocks / same arm, same vertex+axis
        for arm in block["arms"]:
            for det in arm["actions"]:
                if det["dead"] or det["delta"] == 0:
                    continue
                for prev_block in data["whens"]:
                    for parm in prev_block["arms"]:
                        for pdet in parm["actions"]:
                            if pdet["dead"] or pdet["delta"] == 0:
                                continue
                            if pdet["axis"] == det["axis"] and \
                                    set(pdet["verts"]) & set(det["verts"]) \
                                    and _intersect(det["effective"],
                                                   (pdet["effective"][0][0],
                                                    pdet["effective"][0][1])
                                                   if pdet["effective"]
                                                   else (0, -1)):
                                self.warn("TH203", det["pos"],
                                          "multiple when displacements "
                                          "add on same vertex/axis")
                # same-arm duplicates
                same = [d for d in arm["actions"] if d is not det]
                for pdet in same:
                    if pdet["axis"] == det["axis"] and \
                            set(pdet["verts"]) & set(det["verts"]) and \
                            det["delta"] and pdet["delta"]:
                        self.warn("TH203", det["pos"],
                                  "multiple when displacements in arm")
                        break
        data["whens"].append(block)
        for arm in block["arms"]:
            for det in arm["actions"]:
                if det["dead"]:
                    continue
                cls = classify_when(det["delta"], det["effective"])
                data["ops"].append({"phase": 4, "kind": "when",
                                    "verts": det["verts"],
                                    "axis": det["axis"], "pos": det["pos"],
                                    "selector": det["selector"],
                                    "delta": det["delta"],
                                    "effective": det["effective"],
                                    "encoding": cls})
    return 4, 1, size


def classify_when(delta, effective):
    """DELTAP/SHPIX split (5.4(5)). -> dict with ppem interval lists."""
    if delta == 0 or not effective:
        return {"deltap": [], "shpix": [], "zero": delta == 0}
    band = _intersect(effective, (9, 56))
    outside = effective
    for cut in band:
        outside = _subtract(outside, cut)
    native_ok = abs(delta) <= 64 and delta % 8 == 0
    if native_ok:
        return {"deltap": band, "shpix": outside, "zero": False}
    return {"deltap": [], "shpix": effective, "zero": False}


def _ck_when_warnings(self, det, pos):
    delta, eff = det["delta"], det["effective"]
    if delta == 0 or not eff:
        return
    if _subtract(eff, (9, 56)):
        self.warn("TH206", pos, "when ppem outside DELTAP band 9..56")
    if abs(delta) > 64 or delta % 8 != 0:
        self.warn("TH237", pos, "when delta promoted to SHPIX")


def _ck_when_action_detail(self, act, env, ctx):
    """act already type-checked; pull verts/axis/delta from shape.
    Re-resolves selector (no new diags: extraction is pure here, but
    _selector_info may re-emit; use alias from a silent re-walk)."""
    if act["kind"] != "call" or act["func"]["kind"] != "member":
        return None
    method = act["func"]["name"]
    if method not in ("Shift", "ShiftX", "ShiftY"):
        return None
    # silent alias resolution: temporarily suppress diags/undet
    saved_diags, saved_undet = self.diags, self.undet
    self.diags, self.undet = [], []
    ot = self.type_expr(act["func"]["obj"], env, ctx)
    self.diags, self.undet = saved_diags, saved_undet
    info = ot["alias"] or {}
    delta = None
    if act["args"]:
        r = self._fold_only_px(act["args"][0], env, ctx)
        delta = r
    axis = info.get("axis") if method == "Shift" else \
        ("x" if method == "ShiftX" else "y")
    return {"verts": tuple(info.get("verts", ())), "axis": axis,
            "delta": delta if delta is not None else 0,
            "selector": info.get("selector"), "method": method}


def _ck_fold_only_px(self, e, env, ctx):
    saved = self.diags
    self.diags = []
    r = self.type_expr(e, env, self._sub(ctx, const_ctx="when"))
    self.diags = saved
    return r["val"] if r["const"] else None


def _ck_walk_stab(self, m, env, ctx):
    if ctx.kind in ("prep", "fpgm", "top"):
        # Spec 5.6.2(1) priority: stab outside a glyph body
        # (prep/fpgm/top, including nested control/unsafe) is
        # TH022; TH046 is only composite-excluded placement
        # inside a glyph (compute/control) or multiple stab.
        self.diag("TH022", m["pos"], "stab in prep/fpgm/top")
    elif ctx.composite:
        self.diag("TH032", m["pos"], "stab in composite glyph")
    elif not ctx.glyph_direct:
        self.diag("TH046", m["pos"], "stab in compute/control")
    data = self.glyph_data.get(ctx.glyph) if ctx.glyph else None
    if data is not None and data["stab"] is not None:
        self.diag("TH046", m["pos"], "multiple stab in glyph")
    if "AllowCorruptor" not in ctx.flags:
        self.diag("TH047", m["pos"], "stab needs unsafe(AllowCorruptor)")
    stab = {"pos": m["pos"], "interval": None, "select": "All",
            "stepping": "Discrete", "glitch": False, "default": 0,
            "exceptions": []}
    seen = set()
    sub = self._sub(ctx, const_ctx="stab")
    for p in m["props"]:
        if p["name"] in seen:
            self.diag("TH050", p["pos"], f"duplicate stab {p['name']}")
        seen.add(p["name"])
        if p["name"] == "interval":
            r = self.type_expr(p["expr"], env, sub)
            if not r["const"]:
                self.diag("TH044", p["expr"]["pos"],
                          "stab interval must be ConstExpr")
            elif r["type"] != "frames":
                self.diag("TH104", p["expr"]["pos"],
                          "stab interval must be frames")
            elif r["val"] is not None and r["val"] <= 0:
                self.diag("TH052", p["expr"]["pos"],
                          "stab interval must be positive")
            stab["interval"] = r["val"]
        elif p["name"] in ("select", "stepping"):
            stab[p["name"]] = p["value"]
        elif p["name"] == "inject_bytecode_glitch":
            r = self.type_expr(p["expr"], env, sub)
            if not r["const"]:
                self.diag("TH044", p["expr"]["pos"],
                          "inject_bytecode_glitch must be ConstExpr")
            elif r["type"] != "bool":
                self.diag("TH104", p["expr"]["pos"],
                          "inject_bytecode_glitch must be bool")
            elif r["val"]:
                stab["glitch"] = True
                if "AllowStackGlitch" not in ctx.flags:
                    self.diag("TH048", p["pos"],
                              "glitch needs unsafe(AllowStackGlitch)")
        elif p["name"] == "displacement":
            dseen = set()
            for d in p["dprops"]:
                if d["name"] in dseen:
                    self.diag("TH050", d["pos"],
                              "duplicate displacement property")
                dseen.add(d["name"])
                if d["name"] == "default":
                    r = self.type_expr(d["expr"], env, sub)
                    if not r["const"]:
                        self.diag("TH044", d["expr"]["pos"],
                                  "stab default must be ConstExpr")
                    elif r["type"] != "px":
                        self.diag("TH104", d["expr"]["pos"],
                                  "stab default must be px")
                    stab["default"] = r["val"] or 0
                else:
                    for exc in d["exc"]:
                        lt = self.type_expr(exc["lhs"], env, ctx)
                        if lt["type"] not in ("EdgeRef", "PointRef",
                                              "unknown"):
                            self.diag("TH014", exc["lhs"]["pos"],
                                      "stab exception target must be "
                                      "EdgeRef/PointRef")
                        r = self.type_expr(exc["expr"], env, sub)
                        if not r["const"]:
                            self.diag("TH044", exc["expr"]["pos"],
                                      "stab exception value ConstExpr")
                        elif r["type"] != "px":
                            self.diag("TH104", exc["expr"]["pos"],
                                      "stab exception value must be px")
                        info = lt["alias"] or {}
                        stab["exceptions"].append(
                            {"verts": tuple(info.get("verts", ())),
                             "axis": info.get("axis"),
                             "value": r["val"], "pos": exc["pos"],
                             "selector": info.get("selector")})
    if "interval" not in seen:
        self.diag("TH053", m["pos"], "stab interval is required")
    # duplicate exception vertices -> TH203
    seen_v = set()
    for exc in stab["exceptions"]:
        for v in exc["verts"]:
            if v in seen_v:
                self.warn("TH203", exc["pos"],
                          "duplicate stab exception vertex")
            seen_v.add(v)
    if data is not None and data["stab"] is None:
        data["stab"] = stab
        contours = data["contours"]
        total = sum(len(c) for c in contours) if contours else 0
        data["ops"].append({"phase": 7, "kind": "stab",
                            "verts": tuple(range(total)), "axis": None,
                            "pos": m["pos"], "selector": "stab"})
    return 9, 0, 200


def _ck_walk_asm(self, m, env, ctx):
    if "AllowStackGlitch" not in ctx.flags:
        self.diag("TH048", m["pos"], "asm needs unsafe(AllowStackGlitch)")
    if ctx.composite:
        pass  # pure asm allowed in composite (compute-like)
    stack = []          # const int or None(unknown)
    regs = {"ZP0": 1, "ZP1": 1, "ZP2": 1, "loop": 1}
    peak = 0
    unknown_effect = None
    if_depth = []
    branch_stacks = []
    ws_rs = []
    zone0 = 0
    size = 0
    for ins in m["instrs"]:
        name, flags, args = ins["name"], ins["flags"], ins["args"]
        pos = ins["pos"]
        size += 1 + len(args)
        if name == "BYTE":
            if not args or any(not (0 <= a <= 255) for a in args):
                self.diag("TH001", pos, "BYTE args must be 0..255",
                          phase=PH_SYN)
            unknown_effect = unknown_effect or "BYTE undecodable here"
            # try decode simple pushes in BYTE stream
            i = 0
            while i < len(args):
                op = args[i]
                if 0xB0 <= op <= 0xB7:
                    cnt = op - 0xB0 + 1
                    for j in range(cnt):
                        stack.append(args[i + 1 + j]
                                     if i + 1 + j < len(args) else None)
                    i += 1 + cnt
                elif op == 0x22:      # CLEAR
                    stack = []
                    i += 1
                else:
                    i += 1
            peak = max(peak, len(stack))
            continue
        if name not in TT_MNEMONICS and name not in ("NPUSHB", "NPUSHW"):
            self.diag("TH001", pos, f"unknown asm mnemonic {name}",
                      phase=PH_SYN)
            continue
        # flags validation
        if name in ASM_FLAG_MAX:
            if isinstance(flags, int) and flags > ASM_FLAG_MAX[name]:
                self.diag("TH001", pos, f"{name} flag out of range",
                          phase=PH_SYN)
        elif isinstance(flags, int):
            self.diag("TH001", pos, f"{name} takes no flag", phase=PH_SYN)
        if name in ("PUSHB", "PUSHW"):
            cnt = (flags + 1) if isinstance(flags, int) else None
            if cnt is None or len(args) != cnt:
                self.diag("TH001", pos, f"{name}[n] arg count mismatch",
                          phase=PH_SYN)
            lim = (0, 255) if name == "PUSHB" else (-32768, 65535)
            if any(not (lim[0] <= a <= lim[1]) for a in args):
                self.diag("TH001", pos, f"{name} arg out of range",
                          phase=PH_SYN)
            stack.extend(args)
            peak = max(peak, len(stack))
            continue
        if name in ("NPUSHB", "NPUSHW"):
            if not (1 <= len(args) <= 255):
                self.diag("TH001", pos, f"{name} needs 1..255 args",
                          phase=PH_SYN)
            stack.extend(args)
            peak = max(peak, len(stack))
            continue
        if args:
            self.diag("TH001", pos, f"{name} takes no immediate args",
                      phase=PH_SYN)
        if name in ("CALL", "LOOPCALL"):
            if self.modify:
                ws_rs.append(("CALL", None, pos))
            else:
                unknown_effect = unknown_effect or "absolute CALL"
            # pop fid (+count for LOOPCALL), unknown pushes
            pops = 2 if name == "LOOPCALL" else 1
            for _ in range(pops):
                if stack:
                    stack.pop()
            continue
        if name in ("JMPR", "JROT", "JROF", "FDEF", "ENDF", "IDEF",
                    "DEBUG", "GETVARIATION"):
            unknown_effect = unknown_effect or name
            continue
        if name == "CLEAR":
            stack = []
            continue
        if name == "IF":
            if not stack:
                unknown_effect = unknown_effect or "IF underflow"
            else:
                stack.pop()
            if_depth.append(len(stack))
            branch_stacks.append(None)
            continue
        if name == "ELSE":
            if not if_depth:
                unknown_effect = unknown_effect or "ELSE without IF"
            else:
                branch_stacks[-1] = list(stack)
                stack = [None] * if_depth[-1]
            continue
        if name == "EIF":
            if not if_depth:
                unknown_effect = unknown_effect or "EIF without IF"
            else:
                base = if_depth.pop()
                other = branch_stacks.pop()
                if other is not None and len(other) != len(stack):
                    unknown_effect = unknown_effect or \
                        "IF branch stack mismatch"
                if len(stack) != base and other is None:
                    # no ELSE: fallthrough keeps base depth
                    if len(stack) != base:
                        unknown_effect = unknown_effect or \
                            "IF branch stack mismatch"
            continue
        if name in ("SHP", "SHPIX", "IP", "ALIGNRP", "FLIPPT", "UTP",
                    "MDAP", "MDRP", "MIRP", "MIAP", "MSIRP"):
            loop = regs["loop"]
            if name == "SHPIX":
                pops = (loop + 1) if isinstance(loop, int) else None
            elif name in ("SHP", "IP", "ALIGNRP", "FLIPPT"):
                pops = loop if isinstance(loop, int) else None
            elif name in ("MIAP", "MSIRP", "MIRP"):
                pops = 2
            else:
                pops = 1
            if pops is None:
                unknown_effect = unknown_effect or f"{name} loop unknown"
                continue
            pts = []
            for _ in range(pops):
                pts.append(stack.pop() if stack else None)
            if name != "SHPIX":
                pts = pts[:pops]
            else:
                pts = pts[1:]
            zp = regs["ZP2"] if name in ("SHP", "SHPIX", "IP", "MIRP",
                                         "MDRP", "MSIRP") else regs["ZP0"]
            if zp == 0:
                for p in pts:
                    if isinstance(p, int) and p >= 0:
                        zone0 = max(zone0, p + 1)
            peak = max(peak, len(stack) + pops)
            continue
        if name in ("DELTAP1", "DELTAP2", "DELTAP3", "DELTAC1",
                    "DELTAC2", "DELTAC3"):
            if not stack or not isinstance(stack[-1], int):
                unknown_effect = unknown_effect or "delta count unknown"
                continue
            cnt = stack.pop()
            if cnt < 0:
                unknown_effect = unknown_effect or "delta count negative"
                continue
            for _ in range(2 * cnt):
                if stack:
                    stack.pop()
                else:
                    unknown_effect = unknown_effect or "delta underflow"
            continue
        pops, pushes = ASM_STACK.get(name, (0, 0))
        popped = []
        for _ in range(pops):
            if stack:
                popped.append(stack.pop())
            else:
                unknown_effect = unknown_effect or f"{name} underflow"
                popped.append(None)
        if name in ("SZP0", "SZP1", "SZP2", "SZPS", "SLOOP"):
            v = popped[0] if popped else None
            if name == "SZPS":
                regs["ZP0"] = regs["ZP1"] = regs["ZP2"] = v
            elif name == "SLOOP":
                regs["loop"] = v
                if not isinstance(v, int) or v < 1:
                    unknown_effect = unknown_effect or "SLOOP count"
            else:
                regs[name] = v
        if name == "WS":
            slot = popped[1] if len(popped) > 1 else None
            ws_rs.append(("WS", slot, pos))
        if name == "RS":
            slot = popped[0] if popped else None
            ws_rs.append(("RS", slot, pos))
        if name in ("CINDEX", "MINDEX"):
            unknown_effect = unknown_effect or f"{name} index"
        for _ in range(pushes):
            stack.append(None)
        peak = max(peak, len(stack))
    if if_depth:
        unknown_effect = unknown_effect or "unclosed IF"
    if unknown_effect is not None:
        # Modify CALL is TH073 (profile), not TH115
        if not (self.modify and unknown_effect == "absolute CALL"):
            self.diag("TH115", m["pos"],
                      f"asm stack effect not statically zero: "
                      f"{unknown_effect}")
    elif stack:
        self.diag("TH115", m["pos"],
                  f"asm stack leak of {len(stack)}")
    self.zone0 = max(self.zone0, zone0)
    self.asm_blocks.append({"pos": m["pos"], "ctx_root": ctx.root,
                            "glyph": ctx.glyph, "fn": ctx.fn,
                            "ws_rs": ws_rs, "zone0": zone0,
                            "peak": peak})
    if ctx.glyph is not None:
        data = self.glyph_data[ctx.glyph]
        data["ops"].append({"phase": 3, "kind": "asm", "verts": (),
                            "axis": None, "pos": m["pos"],
                            "selector": "asm"})
    return max(peak, 1), 0, size


# --- Checker2: final checks ---------------------------------------------------
def _ck_check_recursion(self):
    graph = {f: set(self.call_edges.get(f, {})) for f in self.functions}
    cyclic_edges = []
    # reachability per node (graphs in tests are modest; cap work)
    reach = {}
    for f in graph:
        seen, stack = set(), list(graph[f])
        while stack:
            x = stack.pop()
            if x in seen or x not in graph:
                continue
            seen.add(x)
            stack.extend(graph[x])
        reach[f] = seen
    for f, callees in self.call_edges.items():
        for callee, positions in callees.items():
            if callee in graph and f in reach.get(callee, set()):
                cyclic_edges += positions
    if cyclic_edges:
        self.diag("TH019", min(cyclic_edges), "recursive call cycle")


def _ck_check_geometry_final(self):
    # compose cycle TH026
    comp = {}
    for name, data in self.glyph_data.items():
        deps = []
        for m in data["compose"]:
            deps += [c["name"] for c in m["comps"]]
        comp[name] = deps
    for name in comp:
        seen, stack = set(), list(comp[name])
        while stack:
            x = stack.pop()
            if x == name:
                pos = self.glyph_data[name]["item"]["pos"]
                self.diag("TH026", pos, "circular composition")
                break
            if x in seen:
                continue
            seen.add(x)
            stack.extend(comp.get(x, []))
    for name, data in self.glyph_data.items():
        if data["composite"]:
            continue
        contours = data["contours"]
        if contours is None:
            if not self.outline_supplied and (data["ops"] or
                                              data["constraints"]):
                pass  # already noted
            continue
        if len(contours) == 0:
            continue
        self._glyph_geometry(name, data, contours)


def _ck_glyph_geometry(self, name, data, contours):
    # Constraint map (vertex,axis) -> entries
    # (kind, pos, token, op_index, is_primary).  Spec 3.6.1 item 1 /
    # 5.3: MDAP/MDRP/MIRP target only the representative point
    # (smallest constituent index) of each edge; the remaining
    # constituents are SHP follow touches, not independent static
    # constraints of the same kind.  Entries therefore keep the
    # constraint family of their edge (mdap/mdap0 outer, mdrp/mirp
    # inner) for cross-operation conflict detection, but mark
    # whether the vertex is the edge representative (primary) or an
    # SHP follower.  Within one StemPair.AlignToGrid/ConstrainTo
    # operation the canonical sequence is MDAP outer rep, SHP[1]
    # outer followers, MDRP/MIRP inner rep, SHP[0] inner followers
    # (5.3), so constituent overlap inside that single operation is
    # not by itself TH068:
    #   - inner rep among outer followers: SHP[1] moves it before
    #     MDRP/MIRP, which then sets it from the original/CVT
    #     distance; neither the distance target nor the reference
    #     points' final state changes (curved-stem apex case).
    #   - shared non-representative vertex: SHP[1] then SHP[0]
    #     leaves it following the inner edge, deterministically.
    #   - outer rep among inner followers, or outer rep == inner
    #     rep: SHP[0]/MDRP would move the reference point itself
    #     after MDAP, changing the reference final state -> TH068
    #     (5.3 overlap clause).
    # Across different operations the previous family rules stand:
    # mdap vs mdrp/mirp, mdrp vs mirp, or mirp with different
    # tokens on the same vertex+axis is TH068; mdap vs mdap0 is
    # the Outer.AlignToGrid + Width.ConstrainTo merge (3.6.1).
    # Different axes never conflict (3.6: same vertex, same axis).
    cmap = {}
    def add(verts, axis, kind, pos, token, op):
        if not verts:
            return
        rep = min(verts)
        for v in verts:
            cmap.setdefault((v, axis), []).append(
                (kind, pos, token, op, v == rep))
    for op, c in enumerate(data["constraints"]):
        if c["kind"] == "stem_align":
            add(c["outer"], c["axis"], "mdap", c["pos"], None, op)
            add(c["inner"], c["axis"], "mdrp", c["pos"], None, op)
        elif c["kind"] == "constrain":
            add(c["outer"], c["axis"], "mdap0", c["pos"], None, op)
            add(c["inner"], c["axis"], "mirp", c["pos"],
                c["token"], op)
        else:
            add(c["verts"], c["axis"], "mdap", c["pos"], None, op)
    def incompatible(k1, k2):
        return {k1, k2} in ({"mdap", "mdrp"}, {"mdap", "mirp"},
                            {"mdrp", "mirp"})
    conflict_pos = None
    for (v, axis), kinds in cmap.items():
        for i in range(len(kinds)):
            for j in range(i + 1, len(kinds)):
                k1, p1, t1, op1, prim1 = kinds[i]
                k2, p2, t2, op2, prim2 = kinds[j]
                if op1 == op2:
                    # Outer representative (mdap/mdap0 primary)
                    # reached again as an inner constituent, or
                    # coincident representatives: TH068.  Inner
                    # representative among outer followers and
                    # shared followers: canonical, accepted.
                    bad = (prim1 and k1 in ("mdap", "mdap0")
                           and k2 in ("mdrp", "mirp")) or \
                        (prim2 and k2 in ("mdap", "mdap0")
                         and k1 in ("mdrp", "mirp"))
                else:
                    bad = incompatible(k1, k2) or (
                        k1 == k2 == "mirp" and t1 != t2)
                if bad:
                    pos = max(p1, p2)
                    conflict_pos = pos if conflict_pos is None else \
                        min(conflict_pos, pos)
    # interpolate checks
    interp_targets = {}
    for it in data["interp"]:
        tinfo, refs = it["target"], it["refs"]
        tverts = tinfo.get("verts", ())
        axis = tinfo.get("axis")
        ref_verts = [r.get("verts", ()) for r in refs]
        if len(ref_verts) == 2 and ref_verts[0] and \
                ref_verts[0] == ref_verts[1]:
            conflict_pos = it["pos"] if conflict_pos is None else \
                min(conflict_pos, it["pos"])
        if tverts and any(set(tverts) & set(rv) for rv in ref_verts):
            conflict_pos = it["pos"] if conflict_pos is None else \
                min(conflict_pos, it["pos"])
        axes = [axis] if axis else ["x", "y"]
        for ax in axes:
            for v in tverts:
                if (v, ax) in cmap:
                    conflict_pos = it["pos"] if conflict_pos is None else \
                        min(conflict_pos, it["pos"])
                if (v, ax) in interp_targets:
                    conflict_pos = it["pos"] if conflict_pos is None else \
                        min(conflict_pos, it["pos"])
                interp_targets[(v, ax)] = it
    # cycle TH064 (same-axis dependency among interp targets)
    for ax in ("x", "y"):
        graph = {}
        for it in data["interp"]:
            if it["target"].get("axis") not in (ax, None):
                continue
            for v in it["target"].get("verts", ()):
                graph.setdefault(v, set())
                for r in it["refs"]:
                    graph[v] |= set(r.get("verts", ()))
        for v in graph:
            seen, stack = set(), list(graph[v])
            while stack:
                x = stack.pop()
                if x == v:
                    self.diag("TH064", data["item"]["pos"],
                              "circular interpolation")
                    stack = []
                    break
                if x in seen:
                    continue
                seen.add(x)
                stack.extend(graph.get(x, ()))
    # constrained predicate for TH055
    def constrained(v, axis, seen_interp=()):
        if (v, axis) in cmap:
            return True
        for s in data["shifts"]:
            if not s["conditional"] and s["axis"] == axis and \
                    v in s["verts"]:
                return True
        it = interp_targets.get((v, axis))
        if it is not None and id(it) not in seen_interp:
            return all(any(constrained(rv, axis, seen_interp + (id(it),))
                           for rv in r.get("verts", ()))
                       for r in it["refs"])
        return False
    for it in data["interp"]:
        axis = it["target"].get("axis")
        axes = [axis] if axis else None
        if axes is None:
            # raw_pt: common constrained axis of both refs
            common = [ax for ax in ("x", "y")
                      if all(any(constrained(rv, ax)
                                 for rv in r.get("verts", ()))
                             for r in it["refs"])]
            if not common:
                self.diag("TH055", it["pos"],
                          "no common constrained axis for raw_pt interp")
            it["axes"] = common
        else:
            it["axes"] = axes
            for r in it["refs"]:
                if not any(constrained(rv, axis)
                           for rv in r.get("verts", ())):
                    if r.get("verts"):
                        self.diag("TH055", it["pos"],
                                  "unconstrained reference point")
    # TH062: Phase3 shift vs interp target same vertex/axis
    for s in data["shifts"]:
        for it in data["interp"]:
            axes = it.get("axes") or ([it["target"].get("axis")]
                                      if it["target"].get("axis")
                                      else ["x", "y"])
            if s["axis"] in axes and \
                    set(s["verts"]) & set(it["target"].get("verts", ())):
                self.diag("TH062", s["pos"],
                          "dynamic shift conflicts with interpolation")
    if conflict_pos is not None:
        self.diag("TH068", conflict_pos, "constraint conflict")
        return  # TH068 > TH002 in same glyph
    if data.get("geo_diag"):
        return  # extraction/interp diagnostic already reported
    # DoF TH002
    if any(d.code in ("TH055", "TH062", "TH064") for d in self.diags):
        return
    if "IgnoreDof" in data["flags"]:
        return
    base = 0
    touched = set()
    for (v, axis) in cmap:
        touched.add((v, axis))
    for s in data["shifts"]:
        if not s["conditional"]:
            for v in s["verts"]:
                touched.add((v, s["axis"]))
    for it in data["interp"]:
        for ax in it.get("axes", []):
            for v in it["target"].get("verts", ()):
                touched.add((v, ax))
    for ci, contour in enumerate(contours):
        verts = range(base, base + len(contour))
        for axis in ("x", "y"):
            if not any((v, axis) in touched for v in verts):
                self.diag("TH002", data["item"]["pos"],
                          f"contour {ci} {axis}-axis unresolved DoF")
                return
        base += len(contour)


def _ck_reachable(self):
    roots = []
    for root, calls in self.root_calls.items():
        if root == "const":
            continue
        if root.startswith("glyph:"):
            g = root[6:]
            data = self.glyph_data.get(g)
            if data and data["contours"] is not None and \
                    len(data["contours"]) == 0 and not data["composite"]:
                continue
        roots += [c for c, _ in calls]
    seen, stack = set(), roots
    while stack:
        f = stack.pop()
        if f in seen or f not in self.functions:
            continue
        seen.add(f)
        stack.extend(self.call_edges.get(f, {}))
    return seen


def _ck_helpers_closure(self, reachable):
    direct = set()
    for root, hs in self.helper_refs.items():
        if root.startswith("fn:"):
            if root[3:] in reachable:
                direct |= hs
        elif root != "const":
            if root.startswith("glyph:"):
                data = self.glyph_data.get(root[6:])
                if data and data["contours"] is not None and \
                        len(data["contours"]) == 0 and \
                        not data["composite"]:
                    continue
            direct |= hs
    # tape zero-init helpers
    tz_max = -1
    for root, k in self.tz_refs.items():
        if root.startswith("fn:") and root[3:] not in reachable:
            continue
        tz_max = max(tz_max, k)
    # stab helpers
    stab_body = False
    for data in self.glyph_data.values():
        st = data["stab"]
        if st and not (st["glitch"] and st["default"] == 0 and
                       not st["exceptions"]):
            if data["contours"] is not None and \
                    len(data["contours"]) == 0:
                continue
            stab_body = True
    if stab_body:
        direct |= {"tdiv_pos", "signed_tdiv", "signed_mod", "schrage",
                   "mod_mul_div", "lerp32", "bitop"}
    closure = set(direct)
    changed = True
    while changed:
        changed = False
        for h in list(closure):
            for d in HELPER_DEPS.get(h, ()):
                if d not in closure:
                    closure.add(d)
                    changed = True
    tz = [f"tz_{i}" for i in range(tz_max + 1)] if tz_max >= 0 else []
    return closure, tz, stab_body


def _ck_check_resources(self):
    reachable = self._reachable()
    helpers, tz, stab_body = self._helpers_closure(reachable)
    self._reachable_set = reachable
    self._helpers = helpers
    self._tz = tz
    # shadow set size |S|: glyph-context global writes (+ fn writes
    # reachable from glyphs); unknown asm WS in glyph ctx -> all globals
    shadow = set(self.shadow_writes)
    glyph_reachable = set()
    stack = [c for root, calls in self.root_calls.items()
             if root.startswith("glyph:") for c, _ in calls]
    while stack:
        f = stack.pop()
        if f in glyph_reachable or f not in self.functions:
            continue
        glyph_reachable.add(f)
        stack.extend(self.call_edges.get(f, {}))
    for f in glyph_reachable:
        shadow |= self.fn_data.get(f, {}).get("global_writes", set())
    for blk in self.asm_blocks:
        if blk["glyph"] is not None or blk["fn"] in glyph_reachable:
            if any(kind == "WS" and slot is None
                   for kind, slot, _ in blk["ws_rs"]):
                shadow = set(self.globals)
    shadow &= set(self.globals)
    self._shadow = shadow
    # storage
    global_scalars = sum(1 for d in self.globals.values()
                         if d.get("kind") != "tape")
    locals_prep = global_scalars + len(self.prep_local_names) + \
        self.need_root.get("prep", 0) + len(shadow)
    # need per root was accumulated in walk via return values; recompute
    # from stored peaks/needs where available
    max_glyph = 0
    glyph_storage = {}
    for name, data in self.glyph_data.items():
        stab_reserve = 0
        if data["stab"]:
            total = sum(len(c) for c in data["contours"]) \
                if data["contours"] else 0
            # Spec 5.6.2(8) as revised in 7.1 (K06 round2): the
            # stab reservation is a flat 20 slots regardless of
            # stepping/select/P (parallel-RNG generation).
            stab_reserve = 20
        locals_g = len(data["locals"]) + data["need"] + stab_reserve
        glyph_storage[name] = locals_g + data["tape_len"]
        max_glyph = max(max_glyph, glyph_storage[name])
        data["stab_reserve"] = stab_reserve
        data["locals_g"] = locals_g
    # frame allocation: max chain sum of funcStorage (user + helpers)
    def fn_storage(f):
        d = self.fn_data[f]
        return len(self.functions[f]["params"]) + len(d["locals"]) + \
            d["need"]
    memo = {}
    def chain(f, visiting=()):
        if f in memo:
            return memo[f]
        if f in visiting:
            return 0
        best = 0
        for c in self.call_edges.get(f, {}):
            if c in reachable:
                best = max(best, chain(c, visiting + (f,)))
        # helpers used directly by f sit below it
        hbest = 0
        for h in self.helper_refs.get(f"fn:{f}", ()):
            hbest = max(hbest, _helper_chain_storage(h))
        memo[f] = fn_storage(f) + max(best, hbest)
        return memo[f]
    alloc = 0
    for root, calls in self.root_calls.items():
        if root == "const":
            continue
        for c, _ in calls:
            if c in reachable:
                alloc = max(alloc, chain(c))
    root_helper_storage = 0
    for root, hs in self.helper_refs.items():
        if not root.startswith("fn:") and root != "const":
            for h in hs:
                root_helper_storage = max(root_helper_storage,
                                          _helper_chain_storage(h))
    if stab_body:
        root_helper_storage = max(root_helper_storage,
                                  _helper_chain_storage("lerp32"))
    alloc = max(alloc, root_helper_storage)
    s_prog = 1 + locals_prep + self.global_tape_len + max_glyph + alloc
    offsets = self._offsets()
    base_storage = offsets.get("storage", 0)
    s_total = base_storage + (s_prog - 1) if base_storage else s_prog
    if self.modify and stab_body and \
            self.profile.get("stab_host_time") == "relocate" and \
            base_storage > 0:
        s_total += 1
    self._resources = {
        "storage_prog": s_prog, "storage_total": s_total,
        "locals_prep": locals_prep, "global_tape_len":
        self.global_tape_len, "max_glyph_storage": max_glyph,
        "glyph_storage": glyph_storage, "alloc_frames": alloc,
        "shadow": sorted(shadow), "cvt": len(self.tokens_val),
        "fdef": len(reachable) + len(helpers) + len(tz),
        "helpers": sorted(helpers), "tz": tz,
        "reachable": sorted(reachable)}
    if s_prog > 65535:
        self.diag("TH101", 0, f"Storage S_prog {s_prog} > 65535")
    elif s_total > 65535:
        self.diag("TH113", 0, f"Storage S_total {s_total} > 65535")
    if len(self.tokens_val) > 65535:
        self.diag("TH105", 0, "CVT entries > 65535")
    elif offsets.get("cvt", 0) + len(self.tokens_val) > 65535:
        self.diag("TH113", 0, "CVT with BaseCVT offset > 65535")
    fdef = self._resources["fdef"]
    if fdef > 65535:
        self.diag("TH110", 0, f"FDEF count {fdef} > 65535")
    elif offsets.get("fdef", 0) + fdef > 65535:
        self.diag("TH113", 0, "FDEF with BaseFDEF offset > 65535")
    # depth
    depth = self._call_depth(reachable, helpers, tz, stab_body)
    self._resources["depth"] = depth
    if depth > 32:
        self.diag("TH112", 0, f"call depth {depth} > 32")
    # stack peak
    peak = self._stack_peak(reachable, stab_body)
    self._resources["peak"] = peak
    if peak > 256:
        self.diag("TH102", 0, f"stack peak {peak} > 256")
    if self.zone0 > 65535:
        self.diag("TH109", 0, f"twilight points {self.zone0} > 65535")
    self._resources["twilight"] = self.zone0
    # bytecode length estimates
    sizes = {}
    sizes["prep"] = self.size_root.get("prep", 0)
    fpgm_size = sum(self.fn_data[f]["size"] for f in reachable) + \
        sum(HELPER_SIZE[h] for h in helpers) + \
        (116 + 10 * max(len(tz) - 1, 0) if tz else 0)
    sizes["fpgm"] = fpgm_size
    for name, data in self.glyph_data.items():
        sizes[f"glyph:{name}"] = data["size"]
    self._resources["bytecode"] = sizes
    for key, size in sizes.items():
        if size > 65535:
            self.diag("TH111", 0,
                      f"bytecode length estimate {key} {size} > 65535")
            break
    # TH116 asm WS/RS classification
    for blk in self.asm_blocks:
        if blk["fn"] is not None and blk["fn"] not in reachable and \
                blk["glyph"] is None:
            continue
        for kind, slot, pos in blk["ws_rs"]:
            if kind == "WS" and isinstance(slot, int):
                if slot == 0 or slot < 0 or slot >= max(s_total, 1) or \
                        (self.modify and 0 <= slot < base_storage):
                    self.diag("TH116", pos,
                              f"asm WS to forbidden slot {slot}")
            if kind == "RS" and isinstance(slot, int):
                if slot < 0 or slot >= max(s_total, 1):
                    self.diag("TH116", pos,
                              f"asm RS outside [0,{s_total})")
    # TH063 binary fields: outline coords, counts, metrics final
    for gname in self.coord_overflow:
        pos = self.glyph_data[gname]["item"]["pos"] \
            if gname in self.glyph_data else 0
        self.diag("TH063", pos, "outline coordinate outside int16")
    if len(self.glyph_names) + 1 > 65535:
        self.diag("TH063", 0, "numGlyphs > 65535")
    for name, data in self.glyph_data.items():
        contours = data["contours"]
        if contours:
            total = sum(len(c) for c in contours)
            if total > 65535 or len(contours) > 65535:
                self.diag("TH063", data["item"]["pos"],
                          "point/contour count > 65535")
    self._metrics_final()


def _helper_chain_storage(h):
    total = HELPER_STORAGE.get(h, 0)
    deps = HELPER_DEPS.get(h, ())
    if deps:
        total += max(_helper_chain_storage(d) for d in deps)
    return total


def _ck_offsets(self):
    if not self.modify:
        return {"storage": 0, "fdef": 0, "cvt": 0}
    mode = self._effective_mode()
    if mode == "replace":
        return {"storage": 0, "fdef": 0, "cvt": 0}
    off = self.profile.get("offsets", {}) or {}
    return {"storage": off.get("storage", off.get("base_storage", 0)),
            "fdef": off.get("fdef", off.get("base_fdef", 0)),
            "cvt": off.get("cvt", off.get("base_cvt", 0))}


def _ck_effective_mode(self, component=None):
    comps = self.profile.get("components", {}) or {}
    if component and component in comps:
        return comps[component]
    return self.profile.get("mode", "keep-append")


def _ck_call_depth(self, reachable, helpers, tz, stab_body):
    memo = {}
    def fn_depth(f, visiting=()):
        if f in memo:
            return memo[f]
        if f in visiting:
            return 0
        best = 0
        for c in self.call_edges.get(f, {}):
            if c in self.functions:
                best = max(best, fn_depth(c, visiting + (f,)))
        for h in self.helper_refs.get(f"fn:{f}", ()):
            best = max(best, HELPER_DEPTH[h])
        k = self.tz_refs.get(f"fn:{f}", -1)
        if k >= 0:
            best = max(best, k + 1)
        memo[f] = 1 + best
        return memo[f]
    depth = 0
    for root, calls in self.root_calls.items():
        if root == "const":
            continue
        if root.startswith("glyph:"):
            data = self.glyph_data.get(root[6:])
            if data and data["contours"] is not None and \
                    len(data["contours"]) == 0 and not data["composite"]:
                continue
        for c, _ in calls:
            if c in reachable:
                depth = max(depth, fn_depth(c))
    for root, hs in self.helper_refs.items():
        if root.startswith("fn:") or root == "const":
            continue
        for h in hs:
            depth = max(depth, HELPER_DEPTH[h])
    for root, k in self.tz_refs.items():
        if root.startswith("fn:"):
            continue
        depth = max(depth, k + 1)
    if stab_body:
        depth = max(depth, 3)
    return depth


def _ck_stack_peak(self, reachable, stab_body):
    peak = self.peak_root.get("prep", 1)
    for name, data in self.glyph_data.items():
        if data["contours"] is not None and len(data["contours"]) == 0 \
                and not data["composite"]:
            continue
        p = data["peak"]
        if data["stab"]:
            p = max(p, 9 if stab_body else 2)
        peak = max(peak, p)
    for f in reachable:
        peak = max(peak, self.fn_data[f]["peak"])
    return peak


def _ck_metrics_final(self):
    """Final metrics completion + TH063/TH201/TH202 (simplified 5.2.2)."""
    self._metrics_out = {}
    for name in self.glyph_names:
        data = self.glyph_data.get(name)
        contours = data["contours"] if data else None
        item = self.metrics.get(name)
        props = {}
        if item:
            for p in item["props"]:
                props[p["name"]] = p.get("value")
        if contours:
            xs = [x for c in contours for x, _, _ in c]
            xmin, xmax = min(xs), max(xs)
            width = xmax - xmin
        elif contours is not None:
            xmin = xmax = width = 0
        else:
            continue
        lsb = props.get("lsb")
        if lsb is None:
            lsb = xmin if contours else 0
        advance = props.get("advance")
        rsb = props.get("rsb")
        if advance is None:
            if rsb is not None:
                advance = lsb + width + rsb
            elif contours:
                advance = min(65535, max(0, lsb + width +
                                         min(abs(lsb), 32767)))
            else:
                cp = self._unicode_of(name)
                advance = 0 if cp in (0x200B, 0x200C, 0x200D, 0x2060,
                                      0xFEFF) else \
                    512 if cp in (0x20, 0xA0) else 2048
        rsb_geom = advance - lsb - width
        if rsb is None:
            rsb = rsb_geom
        pos = item["pos"] if item else data["item"]["pos"]
        if not (0 <= advance <= 65535) or \
                not (-32768 <= lsb <= 32767) or \
                (props.get("rsb") is not None and
                 not (-32768 <= rsb <= 32767)) or \
                (contours and not (-32768 <= rsb_geom <= 32767)):
            self.diag("TH063", pos, "metrics outside binary field range")
        self._metrics_out[name] = {"advance": advance, "lsb": lsb,
                                   "rsb": rsb, "rsb_geom": rsb_geom,
                                   "width": width}
        if item is not None:
            zero_width_ok = props.get("advance") == 0 and \
                (props.get("rsb") is None or rsb == rsb_geom)
            if not zero_width_ok and (lsb < 0 or rsb < 0 or
                                      advance < lsb + width + rsb):
                self.warn("TH201", pos, "metric overlap")
            if props.get("rsb") is not None and rsb != rsb_geom:
                self.warn("TH202", pos, "inconsistent rsb")


# --- Checker2: profile (1.1.2 outline + 5.7 Modify) --------------------------
def _ck_check_profile_static(self):
    for code, msg in self.outline_diags:
        self.diag(code, 0, msg)
    if not self.modify:
        return
    p = self.profile
    fmt = p.get("format", "ttf")
    tables = set(p.get("tables", ["head", "maxp", "hhea", "hmtx", "cmap",
                                  "post", "glyf", "loca"]))
    bad = None
    if fmt in ("cff", "cff2", "OTTO") or tables & {"CFF ", "CFF2"}:
        bad = "CFF/CFF2 outlines unsupported"
    elif fmt in ("ttc", "ttcf"):
        bad = "font collection unsupported"
    elif fmt in ("woff", "woff2", "wOFF", "wOF2"):
        bad = "WOFF/WOFF2 unsupported"
    elif "fvar" in tables:
        bad = "variable font unsupported"
    elif not {"glyf", "loca", "head", "maxp", "hhea", "hmtx", "cmap",
              "post"} <= tables:
        bad = "required table missing"
    elif not (16 <= self.upem <= 16384):
        bad = "unitsPerEm outside 16..16384"
    elif p.get("corrupt"):
        bad = "corrupt sfnt structure"
    elif p.get("checksum_ok") is False and not p.get("allow_checksum"):
        bad = "checksum mismatch"
    if bad:
        self.diag("TH070", 0, bad)
    if p.get("input_path") and p.get("input_path") == p.get("output_path"):
        self.diag("TH073", 0, "output path equals input path")
    if p.get("mode") not in (None, "replace", "keep-append"):
        self.diag("TH073", 0, f"unknown mode {p.get('mode')}")
    for comp, val in (p.get("components", {}) or {}).items():
        allowed = {"keep", "replace"} if comp == "gasp" else \
            {"keep", "replace", "keep-append"}
        if val not in allowed:
            self.diag("TH073", 0, f"invalid component mode {comp}={val}")
    if p.get("conflict"):
        self.diag("TH073", 0, "unresolvable option conflict")


def _ck_check_profile_final(self):
    # outline mapping (1.1.2): missing / composite-with-outline
    if self.outline_supplied:
        for name, data in self.glyph_data.items():
            has_item = name in self.outline_glyphs or \
                None in self.outline_glyphs
            contours = self.contours_of(name)
            if data["composite"]:
                if contours:
                    self.diag("TH072", data["item"]["pos"],
                              "composite glyph given non-empty outline")
            elif not has_item:
                self.diag("TH071", data["item"]["pos"],
                          f"no outline item for glyph {name!r}")
            elif contours is None:
                pass  # TH070 already
    if not self.modify:
        return
    p = self.profile
    glyphs = p.get("glyphs", []) or []
    num = p.get("num_glyphs")
    by_name = {}
    for g in glyphs:
        if isinstance(g, dict) and g.get("name") is not None:
            by_name.setdefault(g["name"], []).append(g)
    # target mapping validation (5.7.3)
    targets = p.get("targets")
    if targets is None:
        targets = [{"name": n} for n in self.glyph_names]
    seen_targets = {}
    for t in targets:
        if not isinstance(t, dict):
            continue
        gids = set()
        if "gid" in t:
            if num is not None and not (0 <= t["gid"] < num):
                self.diag("TH071", 0, f"gid {t['gid']} out of range")
            gids.add(t["gid"])
        if "name" in t:
            matches = by_name.get(t["name"], [])
            if not matches and glyphs:
                self.diag("TH071", 0,
                          f"target glyph {t['name']!r} not in font")
            elif len(matches) > 1:
                self.diag("TH072", 0,
                          f"ambiguous glyph name {t['name']!r}")
            elif matches and "gid" in matches[0]:
                gids.add(matches[0]["gid"])
        if "unicode" in t:
            matches = [g for g in glyphs if isinstance(g, dict)
                       and g.get("unicode") == t["unicode"]]
            if not matches and glyphs:
                self.diag("TH071", 0,
                          f"unicode U+{t['unicode']:04X} not in cmap")
            elif len(matches) > 1:
                self.diag("TH072", 0, "unicode maps to multiple glyphs")
            elif matches and "gid" in matches[0]:
                gids.add(matches[0]["gid"])
        if len(gids) > 1:
            self.diag("TH072", 0, "target specifiers disagree")
        key = next(iter(gids), t.get("name"))
        if key in seen_targets and seen_targets[key] != t.get("mode"):
            self.diag("TH073", 0, "duplicate target with differing mode")
        seen_targets[key] = t.get("mode")
    # orphan references on replace (5.7.6.1)
    if p.get("orphan_refs") and (
            self._effective_mode("fpgm") == "replace" or
            self._effective_mode("cvt") == "replace"):
        self.diag("TH073", 0, "replace would orphan existing references")
    # stab host time coexistence (5.7.7.4)
    has_stab = any(d["stab"] for d in self.glyph_data.values())
    base_storage = self._offsets().get("storage", 0)
    if has_stab and base_storage > 0 and \
            p.get("stab_host_time", "forbid") != "relocate":
        self.diag("TH073", 0, "stab Storage[0] coexistence forbidden")
    # asm absolute references (5.7.7.2): CALL etc -> TH073 (WS/RS known
    # forbidden already TH116; other WS/RS absolute -> TH073)
    for blk in self.asm_blocks:
        for kind, slot, pos in blk["ws_rs"]:
            if kind == "CALL":
                self.diag("TH073", pos,
                          "asm absolute CALL not relocatable in Modify")
            elif kind in ("WS", "RS") and isinstance(slot, int) and \
                    not any(d.code == "TH116" and d.pos == pos
                            for d in self.diags):
                self.diag("TH073", pos,
                          "asm absolute Storage reference in Modify")
    # glyph instruction length offset (existing + added)
    for g in glyphs:
        if not isinstance(g, dict):
            continue
        name = g.get("name")
        existing = g.get("existing_instr_len", 0)
        if name in self.glyph_data and existing:
            added = self.glyph_data[name]["size"]
            if self._effective_mode("glyph_instr") != "replace" and \
                    added <= 65535 and existing + added > 65535:
                self.diag("TH113", 0,
                          "glyph instruction existing+added > 65535")


# attach methods
Checker2._walk_members = _ck_walk_members
Checker2._sub = _ck_sub
Checker2._walk_member = _ck_walk_member
Checker2._walk_control = _ck_walk_control
Checker2._ppem_interval = _ck_ppem_interval
Checker2._fold_only = _ck_fold_only
Checker2._condition_check = _ck_condition_check
Checker2._is_call_like = _ck_is_call_like
Checker2._walk_exprstmt = _ck_walk_exprstmt
Checker2._walk_return = _ck_walk_return
Checker2._lookup = _ck_lookup
Checker2._declare_check = _ck_declare_check
Checker2._type_name = _ck_type_name
Checker2._walk_vardecl = _ck_walk_vardecl
Checker2._walk_tape = _ck_walk_tape
Checker2._walk_assign = _ck_walk_assign
Checker2._walk_compose = _ck_walk_compose
Checker2._geo_context_diag = _ck_geo_context_diag
Checker2._selector_info = _ck_selector_info
Checker2.type_expr = _ck_type_expr
Checker2._ident_type = _ck_ident_type
Checker2._member_type = _ck_member_type
Checker2._geo_member = _ck_geo_member
Checker2._index_type = _ck_index_type
Checker2._cast_type = _ck_cast_type
Checker2._helper_ref = _ck_helper_ref
Checker2._unary_type = _ck_unary_type
Checker2._binop_type = _ck_binop_type
Checker2._bin_type = _ck_bin_type
Checker2._fold = _ck_fold
Checker2._record_call = _ck_record_call
Checker2._call_type = _ck_call_type
Checker2._check_th060 = _ck_check_th060
Checker2._all_global_names = _ck_all_global_names
Checker2._raw_pt_call = _ck_raw_pt_call
Checker2._method_call = _ck_method_call
Checker2._geo_op = _ck_geo_op
Checker2._walk_when = _ck_walk_when
Checker2._when_warnings = _ck_when_warnings
Checker2._when_action_detail = _ck_when_action_detail
Checker2._fold_only_px = _ck_fold_only_px
Checker2._walk_stab = _ck_walk_stab
Checker2._walk_asm = _ck_walk_asm
Checker2._check_recursion = _ck_check_recursion
Checker2._check_geometry_final = _ck_check_geometry_final
Checker2._glyph_geometry = _ck_glyph_geometry
Checker2._reachable = _ck_reachable
Checker2._helpers_closure = _ck_helpers_closure
Checker2._check_resources = _ck_check_resources
Checker2._offsets = _ck_offsets
Checker2._effective_mode = _ck_effective_mode
Checker2._call_depth = _ck_call_depth
Checker2._stack_peak = _ck_stack_peak
Checker2._metrics_final = _ck_metrics_final
Checker2._check_profile_static = _ck_check_profile_static
Checker2._check_profile_final = _ck_check_profile_final


def _run_checker(source, outline, profile):
    lexer = Lexer(source)
    toks, lex_diags = lexer.run()
    if lex_diags:
        d = min(lex_diags, key=lambda d: (d.pos, d.code))
        return None, Result2(False, d.code, d.pos, d.message)
    parser = Parser2(toks)
    try:
        items = parser.parse_program()
    except SyntaxFailure as e:
        return None, Result2(False, e.diag.code, e.diag.pos, e.diag.message)
    checker = Checker2(items, outline, profile)
    result = checker.run()
    return checker, result


def check2(source, outline=None, profile=None):
    """See module docstring / reports/a01-blind2.md."""
    _, result = _run_checker(source, outline, profile)
    return result


def predict(source, outline=None, profile=None):
    """Generation-semantics prediction for accepted programs.

    Returns dict with keys: accepted/code/warnings/undetermined (the
    check2 verdict), glyphs {name: {ops: [ {phase, kind, verts, axis,
    selector, ...} in Phase order ], when: [...], stab, metrics}},
    resources {storage_prog, storage_total, cvt, fdef, helpers, tz,
    depth, peak, twilight, bytecode{...}, shadow, ...},
    const_values {name: value}, scalar_inits {ctx:name: (type, value)}.
    Phase order: 1 setup, 2a Y-static, 2b X-static, 3 dynamic (source
    order), 4a Y-when, 4b X-when, 5a Y-interp (+post-IP when), 5b
    X-interp, 6 IUP, 7 stab.  When ops carry delta/effective/encoding
    ({deltap:[intervals], shpix:[intervals]}).  Bytecode lengths are
    canonical-form estimates, not byte-identity claims."""
    checker, result = _run_checker(source, outline, profile)
    out = {"accepted": result.accepted, "code": result.code,
           "position": result.position, "message": result.message,
           "warnings": result.warnings,
           "undetermined": result.undetermined,
           "glyphs": {}, "resources": {}, "const_values": {},
           "scalar_inits": {}}
    if checker is None or result.accepted is not True:
        return out
    out["resources"] = dict(getattr(checker, "_resources", {}))
    out["const_values"] = dict(checker.const_values)
    out["scalar_inits"] = dict(checker.scalar_inits)
    for name, data in checker.glyph_data.items():
        ops = []
        contours = data["contours"]
        total = sum(len(c) for c in contours) if contours else 0
        if contours and (data["ops"] or data["preserve"]):
            ops.append({"phase": 1, "kind": "Setup", "verts": (),
                        "axis": None, "selector": None})
        def phase_key(op):
            ph = op["phase"]
            sub = 0
            if ph == 2:
                sub = 0 if op.get("axis") == "y" else 1
            elif ph == 4:
                sub = 0 if op.get("axis") == "y" else 1
            elif ph == 5:
                sub = 0 if op.get("axis") in ("y", None) else 1
            return (ph, sub, op.get("pos", 0))
        body = sorted(data["ops"], key=phase_key)
        # post-IP when: when op on interp target same axis moves to 5
        interp_targets = {(v, ax) for it in data["interp"]
                          for ax in (it.get("axes") or [])
                          for v in it["target"].get("verts", ())}
        adjusted = []
        for op in body:
            op = dict(op)
            if op["phase"] == 4 and any((v, op.get("axis")) in
                                        interp_targets
                                        for v in op["verts"]):
                op["phase"] = 5
                op["post_ip"] = True
            adjusted.append(op)
        ops += sorted(adjusted, key=phase_key)
        if contours and not data["composite"] and \
                (data["ops"] or data["preserve"]):
            ops.append({"phase": 6, "kind": "IUP",
                        "verts": tuple(range(total)), "axis": None,
                        "selector": None})
        # stab already phase 7 in ops; ensure it is last
        ops.sort(key=lambda o: (o["phase"], 0 if o["kind"] != "stab"
                                else 1))
        out["glyphs"][name] = {
            "ops": ops, "when": data["whens"], "stab": data["stab"],
            "metrics": checker._metrics_out.get(name),
            "composite": data["composite"],
            "contours": len(contours) if contours else 0,
            "points": total}
    return out


# --- self test ----------------------------------------------------------------
def _outline(glyphs):
    return {"unitsPerEm": 2048, "glyphs": {
        name: {"contours": [[{"x": x, "y": y, "onCurve": on}
                             for x, y, on in contour]
                            for contour in contours]}
        for name, contours in glyphs.items()}}


_RECT = [[(100, 0, True), (500, 0, True), (500, 1400, True),
          (100, 1400, True)]]
_RECT2 = _RECT + [[(200, 200, True), (400, 200, True), (400, 600, True),
                   (200, 600, True)]]
_STACKED = [[(100, 0, True), (300, 0, True), (300, 600, True),
             (100, 600, True)],
            [(100, 800, True), (300, 800, True), (300, 1400, True),
             (100, 1400, True)]]
_CURVED = [[(100, 0, True), (60, 700, False), (100, 1400, True),
            (500, 1400, True), (540, 700, False), (500, 0, True)]]
_OA = _outline({"A": _RECT})
_GLYPH_OK = ('glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
             'HorizontalBar.Middle.AlignToGrid(); }')
_MOD = {"kind": "modify", "format": "ttf",
        "tables": ["head", "maxp", "hhea", "hmtx", "cmap", "post",
                   "glyf", "loca"],
        "unitsPerEm": 2048, "mode": "keep-append", "num_glyphs": 10,
        "glyphs": [{"name": "A", "gid": 1, "unicode": 65,
                    "contours": _RECT}]}


def _cases():
    big_tokens = "tokens { " + " ".join(
        f"val t{i} = 1.funits;" for i in range(65536)) + " }"
    big_fns = "fpgm { " + " ".join(
        f"fn f{i}() {{ }}" for i in range(65536)) + " } prep { " + \
        " ".join(f"f{i}();" for i in range(65536)) + " }"
    chain33 = "fpgm { " + " ".join(
        f"fn g{i}() {{ {'g%d();' % (i + 1) if i < 32 else ''} }}"
        for i in range(33)) + " } prep { g0(); }"
    big_asm = ('prep { unsafe(AllowStackGlitch) { asm { ' +
               "PUSHB[0] 1; POP; " * 40000 + "} } }")
    deep_shift = "prep { var x: int = " + "ppem >> (" * 210 + "ppem" + \
        ")" * 210 + "; }"
    return [
        # code, source, outline, profile
        ("TH001", "prep { var x: int = ; }", None, None),
        ("TH002", 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); }',
         _OA, None),
        ("TH004", 'unsafe(IgnoreDof) glyph("A") { '
                  'Baseline.AlignToGrid(); }',
         _outline({"A": []}), None),
        ("TH005", "prep { var x: px = Tokens.Nope; }", None, None),
        ("TH007", 'glyph("A") { raw_pt(0).ShiftX(1.px); }', _OA, None),
        ("TH008", "prep { var x: int = 1; 1 = 2; }", None, None),
        ("TH009", "prep { val x: int = 1; x = 2; }", None, None),
        ("TH010", "prep { var x: int = y; }", None, None),
        ("TH011", "prep { var x: int = 1; var x: int = 2; }", None, None),
        ("TH012", 'unsafe(NoSuchFlag) glyph("A") { }',
         _outline({"A": []}), None),
        ("TH013", "prep { break; }", None, None),
        ("TH014", 'tokens { val w = 80.funits; } glyph("A") { VerticalPair.Leftmost.Height.'
                  'ConstrainTo(Tokens.w); }', _OA, None),
        ("TH015", "prep { return 1; }", None, None),
        ("TH016", "fpgm { fn f(a: int) -> int { return a; } } "
                  "prep { var x: int = f(); }", None, None),
        ("TH017", "fpgm { fn f() -> int { return true; } }", None, None),
        ("TH018", "fpgm { fn f() { } fn f() { } }", None, None),
        ("TH019", "fpgm { fn f() { f(); } }", None, None),
        ("TH020", "fpgm { fn f() -> int { var x: int = 1; } }",
         None, None),
        ("TH021", "fpgm { fn f() { return 1; } }", None, None),
        ("TH022", "prep { Baseline.AlignToGrid(); }", None, None),
        ("TH023", "prep { var b: bool = true < false; }", None, None),
        ("TH024", "prep { var x: int = !1; }", None, None),
        ("TH025", "prep { tape<int, 4> t; var x: int = t[4]; }",
         None, None),
        ("TH026", 'glyph("A") { compose("B"); } '
                  'glyph("B") { compose("A"); }',
         _outline({}), None),
        ("TH027", "prep { 1 + 2; }", None, None),
        ("TH028", 'glyph("A") { compose("ZZZ"); }', _outline({}), None),
        ("TH029", "prep { var x: int = 1.5; }", None, None),
        ("TH030", "[Render(gaspBehavior=3)] " + _GLYPH_OK, _OA, None),
        ("TH031", "prep { tape<int, 0> t; }", None, None),
        ("TH032", 'glyph("A") { compose("B"); Baseline.AlignToGrid(); } '
                  'glyph("B") { }',
         _outline({"B": []}), None),
        ("TH033", 'kerning { pair("A", "B") => -10.funits; } '
                  'glyph("A") { }', _outline({"A": []}), None),
        ("TH034", "prep { var x: int = 1; } /* unterminated", None, None),
        ("TH036", "tokens { const w = 80.funits; } "
                  'glyph("A") { VerticalPair.Leftmost.Width.'
                  'ConstrainTo(Tokens.w); }', _OA, None),
        ("TH038", "prep { var b: bool = 10.px == 3; }", None, None),
        ("TH039", "[Render(GridFit=true)] [Render(GridFit=true)] " +
                  _GLYPH_OK, _OA, None),
        ("TH040", 'glyph("acute") { } glyph("\\u{00B4}") { }',
         _outline({"acute": [], "\u00b4": []}), None),
        ("TH041", 'glyph("A") { compose("B" @ (ppem, 0)); } '
                  'glyph("B") { }', _outline({"B": []}), None),
        ("TH042", 'metrics("ZZZ") { advance = 100.funits; }',
         None, None),
        ("TH043", 'glyph("' + "A" * 64 + '") { }',
         _outline({"A" * 64: []}), None),
        ("TH044", "prep { tape<int, ppem> t; }", None, None),
        ("TH045", "fpgm { fn f() { tape<int, 4> t; } }", None, None),
        # TH046 trigger: stab nested in compute inside a glyph
        # (spec 5.6.2(1)).  A prep-level stab is TH022, not
        # TH046, so it cannot serve as this case's trigger.
        ("TH046", 'unsafe(AllowCorruptor) glyph("A") { '
                  'VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'compute { stab { interval = 10.frames; } } }',
         _OA, None),
        ("TH047", 'glyph("A") { stab { interval = 10.frames; } }', _OA, None),
        ("TH048", "prep { asm { PUSHB[0] 1; POP; } }", None, None),
        ("TH049", "prep { var x: int = 2147483647 + 1; }", None, None),
        ("TH050", 'glyph("A") { } glyph("A") { }',
         _outline({"A": []}), None),
        ("TH051", "prep { var x: nosuch = 1; }", None, None),
        ("TH052", 'unsafe(AllowCorruptor) glyph("A") { '
                  'stab { interval = 0.frames; } }', _OA, None),
        ("TH053", 'unsafe(AllowCorruptor) glyph("A") { stab { } }',
         _OA, None),
        ("TH054", 'glyph("A") { var e = Baseline; }', _OA, None),
        ("TH055", 'unsafe(RawPoints) glyph("A") { '
                  'Baseline.AlignToGrid(); raw_pt(0).ShiftX(0.px); '
                  'raw_pt(4).ShiftX(0.px); raw_pt(4).ShiftY(0.px); '
                  'raw_pt(5).InterpolateBetween(raw_pt(6), raw_pt(7)); }',
         _outline({"A": _RECT2}), None),
        ("TH056", 'glyph("A") { compute { Baseline.AlignToGrid(); } }',
         _OA, None),
        ("TH057", "prep { nosuch(); }", None, None),
        ("TH058", "fpgm { fn f() { } } prep { var x = f; }", None, None),
        ("TH059", "prep { var x: int = 10.foo; }", None, None),
        ("TH060", "prep { f(); } fpgm { fn f() { x = 1; } } "
                  "var x: int = 0;", None, None),
        ("TH061", "prep { var x: int = 1 << 32; }", None, None),
        ("TH062", 'unsafe(RawPoints) glyph("A") { '
                  'VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'raw_pt(2).ShiftY(1.px); '
                  'Contour[0].Extremes.Top.InterpolateBetween('
                  'Contour[0].Extremes.Left, Contour[0].Extremes.Right); }',
         _OA, None),
        ("TH063", "tokens { val w = 40000.funits; }", None, None),
        ("TH064", 'unsafe(RawPoints) glyph("A") { '
                  'Baseline.AlignToGrid(); raw_pt(0).ShiftX(0.px); '
                  'raw_pt(4).ShiftX(0.px); raw_pt(4).ShiftY(0.px); '
                  'raw_pt(5).InterpolateBetween(raw_pt(6), raw_pt(7)); '
                  'raw_pt(6).InterpolateBetween(raw_pt(5), raw_pt(7)); }',
         _outline({"A": _RECT2}), None),
        ("TH065", "prep { var x: int = 1; x(); }", None, None),
        ("TH066", "prep { var x: int = 1; var y: int = x[0]; }",
         None, None),
        ("TH067", 'unsafe(IgnoreDof) glyph("A") { '
                  'VerticalPair.Leftmost.AlignToGrid(); }',
         _outline({"A": _STACKED}), None),
        ("TH068", "tokens { val w = 80.funits; } "
                  'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
                  'VerticalPair.Leftmost.Width.ConstrainTo(Tokens.w); }',
         _OA, None),
        ("TH069", 'glyph("A") { compute { var x: int = 1; } }',
         _outline({"A": []}), None),
        ("TH070", _GLYPH_OK, _OA, dict(_MOD, format="cff")),
        ("TH071", _GLYPH_OK, _outline({}), None),
        ("TH072", _GLYPH_OK,
         {"unitsPerEm": 2048, "glyphs": [
             ["A", _outline({"A": _RECT})["glyphs"]["A"]],
             ["A", _outline({"A": _RECT})["glyphs"]["A"]]]},
         None),
        ("TH073", _GLYPH_OK, _OA,
         dict(_MOD, input_path="in.ttf", output_path="in.ttf")),
        ("TH074", "prep { if (ppem < 1) { "
                  "var x: px = cast<px>(10.funits); } }", None, None),
        ("TH101", "prep { tape<int, 65534> t; tape<int, 100> u; }",
         None, None),
        ("TH102", deep_shift, None, None),
        ("TH103", "prep { tape<tape<int, 2>, 4> t; }", None, None),
        ("TH104", "prep { var x: int = true; }", None, None),
        ("TH105", big_tokens, None, None),
        ("TH106", "prep { var x: int = 1 / 0; }", None, None),
        ("TH107", "prep { if (1) { } }", None, None),
        ("TH108", 'unsafe(IgnoreDof) glyph("A") { '
                  'Contour[5].Extremes.Top.AlignToGrid(); }', _OA, None),
        ("TH109", 'unsafe(AllowStackGlitch) glyph("A") { '
                  'VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'asm { PUSHB[0] 0; SZPS[]; PUSHW[0] 65535; SHP[0]; } }', _OA, None),
        ("TH110", big_fns, None, None),
        ("TH111", big_asm, None, None),
        ("TH112", chain33, None, None),
        ("TH113", "prep { tape<int, 100> t; } " + _GLYPH_OK, _OA,
         dict(_MOD, offsets={"storage": 65530})),
        ("TH115", "prep { unsafe(AllowStackGlitch) { "
                  "asm { PUSHB[0] 1; } } }", None, None),
        ("TH116", "prep { unsafe(AllowStackGlitch) { "
                  "asm { PUSHB[0] 0; PUSHB[0] 1; WS[]; } } }", None, None),
        ("TH201", 'metrics("A") { advance = 100.funits; '
                  'lsb = 100.funits; } ' + _GLYPH_OK, _OA, None),
        ("TH202", 'metrics("A") { advance = 600.funits; '
                  'lsb = 100.funits; rsb = 50.funits; } ' + _GLYPH_OK,
         _OA, None),
        ("TH203", 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'when(ppem) { in 9..20 => Baseline.Shift(0.125.px); } '
                  'when(ppem) { in 10..30 => Baseline.Shift(0.125.px); } }',
         _OA, None),
        ("TH206", 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'when(ppem) { in 9..60 => Baseline.Shift(0.125.px); } }',
         _OA, None),
        ("TH235", 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'when(ppem) { in 9..20 => Baseline.Shift(0.125.px); '
                  'in 10..15 => Baseline.Shift(0.25.px); } }', _OA, None),
        ("TH237", 'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
                  'HorizontalBar.Middle.AlignToGrid(); '
                  'when(ppem) { in 9..20 => Baseline.Shift(2.px); } }',
         _OA, None),
    ]


def self_test():
    sys.setrecursionlimit(100000)
    failures = []
    covered = set()
    for code, source, outline, profile in _cases():
        try:
            r = check2(source, outline, profile)
        except Exception as e:  # noqa: BLE001 - report, do not hide
            print(f"FAIL {code}: exception {type(e).__name__}: {e}")
            failures.append(code)
            continue
        if code in WARNING_CODES:
            ok = r.accepted is True and any(w[0] == code
                                            for w in r.warnings)
            detail = f"accepted={r.accepted} warnings={r.warnings}"
        else:
            ok = r.accepted is False and r.code == code
            detail = f"accepted={r.accepted} code={r.code} {r.message}"
        print(f"{'PASS' if ok else 'FAIL'} {code}: {detail}")
        if ok:
            covered.add(code)
        else:
            failures.append(code)
    # accepted cases
    accepted_cases = [
        ("empty", "", None, None),
        ("prep-scalar", "prep { var x: int = 1 + 2; }", None, None),
        ("glyph-rect", _GLYPH_OK, _OA, None),
        ("glyph-curved",
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }', _outline({"A": _CURVED}), None),
        ("when-deltap",
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); '
         'when(ppem) { in 9..20 => Baseline.Shift(0.125.px); } }',
         _OA, None),
        ("modify-keep-append", _GLYPH_OK, _OA, _MOD),
        ("fn-tape-compute",
         "fpgm { fn f(a: int) -> int { return a + 1; } } "
         "prep { tape<int, 4> t; var x: int = f(2); }", None, None),
    ]
    for name, source, outline, profile in accepted_cases:
        r = check2(source, outline, profile)
        ok = r.accepted is True
        print(f"{'PASS' if ok else 'FAIL'} accepted:{name}: "
              f"accepted={r.accepted} code={r.code} {r.message} "
              f"warnings={r.warnings} undetermined={r.undetermined}")
        if not ok:
            failures.append(f"accepted:{name}")
    # extraction cases
    extract_cases = [
        ("rect-leftmost", _RECT, "VerticalPair.Leftmost", {}, "ok"),
        ("curved-leftmost", _CURVED, "VerticalPair.Leftmost", {}, "ok"),
        ("stacked-ambiguous", _STACKED, "VerticalPair.Leftmost", {},
         "TH067"),
        ("empty-baseline", [], "Baseline", {}, "TH004"),
        ("baseline-union", _RECT, "Baseline", {}, "ok"),
        ("capheight-ref", _RECT, "CapHeight", {"cap_ref": 1400}, "ok"),
        ("extremes-top", _RECT, "Contour[0].Extremes.Top", {}, "ok"),
        ("extremes-oob", _RECT, "Contour[9].Extremes.Top", {}, "TH108"),
        ("bar-middle", _RECT, "HorizontalBar.Middle", {}, "ok"),
    ]
    for name, contours, selector, kw, want in extract_cases:
        res = extract2(contours, selector, **kw)
        ok = res["status"] == want
        print(f"{'PASS' if ok else 'FAIL'} extract:{name}: {res}")
        if not ok:
            failures.append(f"extract:{name}")
    # predict smoke
    pred = predict(_GLYPH_OK, _OA)
    ok = pred["accepted"] is True and pred["glyphs"]["A"]["ops"] and \
        pred["resources"]["storage_prog"] >= 1
    print(f"{'PASS' if ok else 'FAIL'} predict:glyph-rect: "
          f"ops={[(o['phase'], o['kind']) for o in pred['glyphs'].get('A', {}).get('ops', [])]} "
          f"resources={pred['resources']}")
    if not ok:
        failures.append("predict:glyph-rect")
    missing = [c for c in REGISTERED if c not in covered]
    print(f"coverage: {len(covered)}/{len(REGISTERED)} codes fired; "
          f"unreached={missing}")
    print(f"failures: {failures}")
    return 0 if not failures and not missing else 1


if __name__ == "__main__":
    raise SystemExit(self_test())
