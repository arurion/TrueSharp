#!/usr/bin/env python3
"""TrueSharp 7.0.0-rc64 A01 blind checker (independent implementation).

Written ONLY from:
  spec/truesharp-spec-7.0.0-rc64-draft.md
Existing kit/modify implementations were not read.

Scope (per task): lexical boundaries, zero-polymorphism / unary-minus
exception, unit-comparison diagnostics, recursion TH019 (direct / indirect /
Dead), call depth 32/33 (TH112), tape length limit, total Storage limit
(TH101/TH113), composite-glyph geometry TH032, and the uniquely-determined
part of ambiguous extraction TH067.

IMPORTANT: ``accepted=True`` means "no fatal diagnostic inside the checked
scope above".  It is NOT a claim that a full TrueSharp compilation succeeds
(DoF, code generation, most type/name rules, binary synthesis, ... are out
of scope).  ``accepted=None`` means the spec/input given does not uniquely
determine the answer within this scope (see ``undetermined``).

Input : TrueSharp source as ``bytes`` (preferred; enables BOM / invalid
        UTF-8 checks) or ``str``, plus optionally an outline mapping.
Output: ``Result(accepted, code, position, message, undetermined)`` where
        ``code`` is the first fatal diagnostic (phase order, then source
        order, per spec 7.1) or ``None``.

Outline JSON format accepted by this checker (the spec does not fix an
outline JSON schema -- see UNDETERMINED_SPEC_POINTS):
  {"contours": [[[x, y], [x, y, on_curve], ...], ...]}          # one glyph
  {"glyphs": {"A": {"contours": [...]}, ...}}                    # per glyph
  points may also be {"x": .., "y": .., "on": bool} dicts.
Only all-on-curve (straight-line) outlines are extracted; curved outlines
are reported as undetermined rather than guessed.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from math import gcd

# --------------------------------------------------------------------------
# Spec points that do NOT uniquely determine an answer in this scope.
# These are findings, not excuses: each names the ambiguity precisely.
# --------------------------------------------------------------------------
UNDETERMINED_SPEC_POINTS = [
    "U01 outline JSON schema: the spec never fixes an outline input format, "
    "coordinate units, on/off-curve encoding, or Phantom Point marking; "
    "this checker defines its own (see module docstring).",
    "U02 TH067 curved outlines: 3.6.1(5) material identity is defined "
    "mathematically (nonzero winding of true quadratic curves, coverage "
    ">= 1/2-1e-9) but no finite decision procedure / numeric tolerance for "
    "boundary cases is given; off-curve outlines are undetermined here.",
    "U03 TH067 Baseline/CapHeight ambiguity: 3.6.1(9) defines the vertex "
    "set as a union, so what counts as a tie/ambiguity (TH067) vs one "
    "union candidate for Baseline/CapHeight is not stated; only "
    "VerticalPair/HorizontalBar ties are decided here.",
    "U04 TH067 HorizontalBar.Middle tie beyond (overlap, distance to "
    "centre): 3.6.1(6) gives no further key; 3.6.1(7) then implies TH067 "
    "when vertex sets differ (assumed here), but whether equal-overlap + "
    "equal-distance on opposite sides is intended as TH067 is not explicit.",
    "U05 Storage scratch accounting: 5.2 requires compiler scratch slots "
    "(operand spill, compound-assign temporaries, helper frames, shadow "
    "slots) in locals, but the exact count for arbitrary expressions is "
    "spread over 5.2/5.5.1/5.5.3/7.3 and not reducible to a closed form "
    "from the sections governing this scope; this checker counts reserved "
    "slot 0 + user locals + tapes + user function frames only, so totals "
    "within scratch-distance of 65535 are a lower bound, not exact.",
    "U06 helper call depth: which operations actually reference which "
    "shared helper (e.g. int*int, unit division with constant operands, "
    "bitwise ops on constants) after constant folding is not tabulated "
    "per operation; only the helper depths themselves are (5.5.3(9)). "
    "This checker adds helper depth only for non-constant /, %, &, |, ^, "
    "<<, >>, cast<px>/<funits> and tape zero-init tz_k.",
    "U07 call-depth roots: 5.5.3(9) roots depth at prep and glyphs; "
    "whether a top-level variable initializer call, tokens/metrics/"
    "kerning expression call, or compose-offset call is a depth root "
    "(or instead only TH044/TH041) is not stated. Such calls still form "
    "recursion-graph edges (5.5.3 preamble).",
    "U08 TH019 position / ordering: when several cycles or a cycle plus "
    "another type-phase diagnostic coexist, which call site is 'the' "
    "TH019 position for 7.1 source ordering is not defined; this checker "
    "uses the earliest call site participating in any cycle. Likewise "
    "TH019 vs a context diagnostic on the same call (e.g. TH044 in a tape "
    "length) has no stated local priority.",
    "U09 shadowing of function names: whether a local variable may shadow "
    "a fpgm function name and thereby remove a call-graph edge (x() on a "
    "variable = TH065) is not explicitly settled in the read sections; "
    "this checker treats a visible variable as shadowing.",
    "U10 lexical details: lone CR / control characters / non-leading BOM "
    "inside comments, and a BOM inside a string literal, are not "
    "explicitly classified (2.1/2.2 speak of source text generally); this "
    "checker reports TH001 for CR/control/BOM inside comments and allows "
    "BOM as string content. Error position of an unterminated string "
    "(start vs EOF) is also unstated; start is used.",
    "U11 broken-number corners: '10.5abc', '10.5.', '0x10.'-style forms "
    "are not individually classified; this checker uses TH001 (broken "
    "number) except where 2.6.1 explicitly assigns TH029/TH059.",
    "U12 invalid unit suffix vs member access: 2.1 calls an invalid unit "
    "suffix TH001, but 2.6.1 makes '10.foo'/'10.px_foo' a member access "
    "(TH059); the specific rule is followed here, the tension remains.",
    "U13 composite determination timing: whether geometry textually "
    "before the compose statement, or inside a compose offset expression, "
    "is TH032 (glyph is composite as a whole) vs judged at its position "
    "is not explicit; this checker judges the whole glyph.",
    "U14 tape/var storage identity: whether top-level var and prep var of "
    "the same name share a slot, and whether scalar 'val' consumes a "
    "Storage slot like 'var', is not closed-form in the read sections; "
    "this checker counts unique scalar var/val names per context.",
    "U15 selector use without outline input: TH004/TH067/DoF cannot be "
    "decided from source alone; accepted=None is returned instead of "
    "guessing. The same applies to glyphs whose outline is absent from "
    "a per-glyph outline mapping.",
]

KEYWORDS = set(
    """advance default funits pair tape asm displacement glyph ppem tokens
    bool else if prep true break exceptions in px unsafe cast false
    inject_bytecode_glitch return val compose fn int rsb var compute for
    interval select when const fpgm kerning stab while continue frames lsb
    stepping metrics""".split()
)
UNITS = {"funits", "px", "frames"}
SCALARS = {"int", "bool", "funits", "px", "frames"}
GEO_TYPES = {"Selector", "PointRef", "EdgeRef", "StemPair",
             "VerticalStemPair", "HorizontalStemPair", "TokenRef"}
SELECTOR_BASES = {"VerticalPair", "HorizontalBar", "Contour", "Baseline",
                  "CapHeight"}
GEO_METHODS = {"AlignToGrid", "ConstrainTo", "InterpolateBetween",
               "Shift", "ShiftX", "ShiftY"}
INT_MAX = 2147483647
INT_MIN_MAG = 2147483648

# diagnostic phases, spec 7.1
PH_LEX, PH_SYN, PH_NAME, PH_TYPE, PH_GEO, PH_RES, PH_PROF = range(7)


@dataclass
class Diag:
    code: str
    pos: int
    phase: int
    message: str = ""


@dataclass
class Result:
    accepted: bool | None          # None = undetermined in this scope
    code: str | None = None        # first fatal diagnostic code
    position: int | None = None    # byte offset of that diagnostic
    message: str = ""
    undetermined: tuple = ()

    def __repr__(self):
        return (f"Result(accepted={self.accepted}, code={self.code}, "
                f"position={self.position}, message={self.message!r}, "
                f"undetermined={list(self.undetermined)!r})")


# --------------------------------------------------------------------------
# Lexer
# --------------------------------------------------------------------------
@dataclass
class Tok:
    kind: str        # IDENT KW INT UNIT STRING OP EOF
    text: str
    pos: int         # byte offset
    value: object = None   # INT: magnitude; UNIT: (unit, magnitude); STRING: str


def _decode(source):
    """Return (text, byte_offset_of_char list, [Diag])."""
    diags = []
    if isinstance(source, str):
        raw = None
        text = source
        # lone surrogates cannot be UTF-8 source
        for i, ch in enumerate(text):
            if 0xD800 <= ord(ch) <= 0xDFFF:
                diags.append(Diag("TH001", i, PH_LEX, "invalid UTF-8 (surrogate)"))
                break
        offsets = []
        b = 0
        for ch in text:
            offsets.append(b)
            b += len(ch.encode("utf-8", "replace"))
        offsets.append(b)
        return text, offsets, diags
    raw = bytes(source)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        diags.append(Diag("TH001", e.start, PH_LEX, "invalid UTF-8"))
        text = raw.decode("utf-8", "replace")
    offsets = []
    b = 0
    for ch in text:
        offsets.append(b)
        b += len(ch.encode("utf-8", "replace"))
    offsets.append(b)
    # If replacement chars shifted offsets, byte positions after the first
    # invalid byte are approximate; the invalid byte itself is exact and is
    # the earliest possible lexical error at/after that point.
    return text, offsets, diags


def _is_ident_start(ch):
    return ch == "_" or ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def _is_ident_char(ch):
    return _is_ident_start(ch) or ch.isdigit() and ch.isascii()


class Lexer:
    def __init__(self, source):
        self.text, self.offsets, self.diags = _decode(source)
        self.i = 0
        self.toks = []

    def pos(self, i=None):
        return self.offsets[self.i if i is None else i]

    def err(self, code, i, msg):
        self.diags.append(Diag(code, self.pos(i), PH_LEX, msg))

    def peek(self, k=0):
        j = self.i + k
        return self.text[j] if j < len(self.text) else ""

    def run(self):
        t = self.text
        # BOM: one at file head only (2.1)
        if t.startswith("\ufeff"):
            self.i = 1
            if self.peek() == "\ufeff":
                self.err("TH001", self.i, "duplicate BOM")
        while self.i < len(t):
            ch = t[self.i]
            start = self.i
            if ch in " \t\n":
                self.i += 1
            elif ch == "\r":
                if self.peek(1) == "\n":
                    self.i += 2
                else:
                    self.err("TH001", start, "lone CR")
                    self.i += 1
            elif ch == "/" and self.peek(1) == "/":
                self._line_comment()
            elif ch == "/" and self.peek(1) == "*":
                self._block_comment()
            elif ch == '"':
                self._string()
            elif _is_ident_start(ch):
                j = self.i
                while j < len(t) and _is_ident_char(t[j]):
                    j += 1
                word = t[self.i:j]
                self.i = j
                kind = "KW" if word in KEYWORDS else "IDENT"
                self.toks.append(Tok(kind, word, self.pos(start)))
            elif ch.isascii() and ch.isdigit():
                self._number()
            elif ord(ch) < 0x20 or ord(ch) == 0x7F or ch == "\ufeff" \
                    or ch in "\u00a0\u1680\u2000\u2001\u2002\u2003\u2004" \
                    "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029" \
                    "\u202f\u205f\u3000":
                self.err("TH001", start, f"illegal whitespace/control U+{ord(ch):04X}")
                self.i += 1
            else:
                self._operator()
        self.toks.append(Tok("EOF", "", self.pos(len(t))))
        return self.toks, self.diags

    def _check_comment_text(self, a, b):
        t = self.text
        i = a
        while i < b:
            ch = t[i]
            if ch == "\r":
                if i + 1 < b and t[i + 1] == "\n":
                    i += 2
                    continue
                self.err("TH001", i, "lone CR in comment")
            elif ch == "\ufeff":
                self.err("TH001", i, "BOM not at file head")
            elif (ord(ch) < 0x20 and ch not in "\t\n") or ord(ch) == 0x7F:
                self.err("TH001", i, "control character in comment")
            i += 1

    def _line_comment(self):
        start = self.i
        j = self.text.find("\n", self.i)
        if j == -1:
            j = len(self.text)
        self._check_comment_text(start, j)
        self.i = j

    def _block_comment(self):
        start = self.i
        j = self.text.find("*/", self.i + 2)   # no nesting (2.3)
        if j == -1:
            self._check_comment_text(start, len(self.text))
            # TH034 at comment start; 2.1: wins over later lexical errors
            self.err("TH034", start, "unterminated comment")
            self.i = len(self.text)
        else:
            self._check_comment_text(start, j + 2)
            self.i = j + 2

    def _string(self):
        t = self.text
        start = self.i
        self.i += 1
        out = []
        while True:
            if self.i >= len(t):
                self.err("TH001", start, "unterminated string")
                break
            ch = t[self.i]
            if ch == '"':
                self.i += 1
                break
            if ch in "\n\r":
                self.err("TH001", start, "unterminated string (raw newline)")
                break
            if (ord(ch) < 0x20 and ch != "\t") or ord(ch) == 0x7F:
                self.err("TH001", self.i, "control character in string")
                self.i += 1
                continue
            if ch == "\\":
                esc = self.i
                nxt = self.peek(1)
                if nxt in "nt\"\\":
                    out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}[nxt])
                    self.i += 2
                elif nxt == "u" and self.peek(2) == "{":
                    j = t.find("}", self.i + 3)
                    hexs = t[self.i + 3:j] if j != -1 else ""
                    if j == -1 or not (1 <= len(hexs) <= 6) or \
                            any(c not in "0123456789abcdefABCDEF" for c in hexs):
                        self.err("TH001", esc, "bad \\u{...} escape")
                        self.i = (j + 1) if j != -1 else len(t)
                    else:
                        v = int(hexs, 16)
                        if v > 0x10FFFF or 0xD800 <= v <= 0xDFFF:
                            self.err("TH001", esc, "\\u{...} not a scalar value")
                        else:
                            out.append(chr(v))
                        self.i = j + 1
                else:
                    self.err("TH001", esc, "unsupported escape")
                    self.i += 2
                continue
            out.append(ch)
            self.i += 1
        self.toks.append(Tok("STRING", t[start:self.i], self.pos(start),
                             "".join(out)))

    def _read_ident(self):
        j = self.i
        while j < len(self.text) and _is_ident_char(self.text[j]):
            j += 1
        word = self.text[self.i:j]
        self.i = j
        return word

    def _number(self):
        t = self.text
        start = self.i
        # hex
        if t[self.i] == "0" and self.peek(1) in "xX":
            if self.peek(1) == "X":
                self.err("TH001", start, "0X not allowed (only 0x)")
                self.i += 2
                while self.i < len(t) and _is_ident_char(t[self.i]):
                    self.i += 1
                self.toks.append(Tok("INT", t[start:self.i], self.pos(start), 0))
                return
            self.i += 2
            j = self.i
            while j < len(t) and t[j] in "0123456789abcdefABCDEF":
                j += 1
            if j == self.i:
                self.err("TH001", start, "0x without digits")
                while self.i < len(t) and _is_ident_char(t[self.i]):
                    self.i += 1
                self.toks.append(Tok("INT", t[start:self.i], self.pos(start), 0))
                return
            mag = int(t[self.i:j], 16)
            self.i = j
            self._number_tail(start, mag, hex_=True)
            return
        j = self.i
        while j < len(t) and t[j].isascii() and t[j].isdigit():
            j += 1
        intpart = t[self.i:j]
        self.i = j
        # FloatPrefix: DecDigits '.' DecDigits (but not '..')
        if self.peek() == "." and self.peek(1).isascii() and self.peek(1).isdigit():
            self.i += 1
            k = self.i
            while k < len(t) and t[k].isascii() and t[k].isdigit():
                k += 1
            frac = t[self.i:k]
            self.i = k
            value = Fraction(int(intpart)) + Fraction(int(frac), 10 ** len(frac))
            if self.peek() == "." and _is_ident_start(self.peek(1)):
                self.i += 1
                word = self._read_ident()
                if word == "px":
                    mag = int(value * 64 + Fraction(1, 2))  # round half away (mag>=0)
                    self.toks.append(Tok("UNIT", t[start:self.i],
                                         self.pos(start), ("px", mag)))
                else:
                    self.err("TH029", start,
                             f"float literal with .{word} (only .px allowed)")
                    self.toks.append(Tok("UNIT", t[start:self.i],
                                         self.pos(start), ("px", 0)))
                return
            self.err("TH029", start, "bare float literal (only N.px allowed)")
            self.toks.append(Tok("UNIT", t[start:self.i], self.pos(start),
                                 ("px", 0)))
            return
        self._number_tail(start, int(intpart), hex_=False)

    def _number_tail(self, start, mag, hex_):
        t = self.text
        if self.peek() == "." and self.peek(1) == ".":
            self.toks.append(Tok("INT", t[start:self.i], self.pos(start), mag))
            return                      # '..' is its own token
        if self.peek() == ".":
            if _is_ident_start(self.peek(1)):
                save = self.i
                self.i += 1
                word = self._read_ident()
                if word in UNITS:
                    m = mag * 64 if word == "px" else mag
                    self.toks.append(Tok("UNIT", t[start:self.i],
                                         self.pos(start), (word, m)))
                else:
                    # IntLiteral '.' Ident -> member access (TH059 later)
                    self.i = save
                    self.toks.append(Tok("INT", t[start:self.i],
                                         self.pos(start), mag))
                return
            if hex_ and self.peek(1).isascii() and self.peek(1).isdigit():
                self.err("TH001", start, "hex float not allowed")
                self.i += 1
                while self.i < len(t) and _is_ident_char(t[self.i]):
                    self.i += 1
                self.toks.append(Tok("INT", t[start:self.i], self.pos(start), mag))
                return
            # '.' followed by neither unit nor ident: leave '.' to parser,
            # which reports TH001 (member access without a member).
            self.toks.append(Tok("INT", t[start:self.i], self.pos(start), mag))
            return
        if _is_ident_start(self.peek()) or self.peek() == "_":
            # 1e3, 123abc, 1_000, 0x10g ...
            self.err("TH001", start, "broken numeric literal")
            while self.i < len(t) and _is_ident_char(t[self.i]):
                self.i += 1
            self.toks.append(Tok("INT", t[start:self.i], self.pos(start), mag))
            return
        self.toks.append(Tok("INT", t[start:self.i], self.pos(start), mag))

    def _operator(self):
        t = self.text
        start = self.i
        for op in ("<<=", ">>=", "..", "->", "=>", "==", "!=", "<=", ">=",
                   "&&", "||", "<<", ">>", "+=", "-=", "*=", "/=", "%=",
                   "&=", "|=", "^="):
            if t.startswith(op, self.i):
                self.i += len(op)
                self.toks.append(Tok("OP", op, self.pos(start)))
                return
        ch = t[self.i]
        if ch in "+-*/%^&|~!<>=(){}[];,. :@".replace(" ", ""):
            self.i += 1
            self.toks.append(Tok("OP", ch, self.pos(start)))
            return
        self.err("TH001", start, f"illegal character {ch!r}")
        self.i += 1


# --------------------------------------------------------------------------
# Parser (subset grammar sufficient for the checked scope; spec ch.4)
# Node: dict(kind, pos, ...) ; expressions keep paren/unary shape because
# zero-polymorphism and the unary-minus exception are token-shape rules.
# --------------------------------------------------------------------------
class SyntaxFailure(Exception):
    def __init__(self, pos, msg="syntax error"):
        self.diag = Diag("TH001", pos, PH_SYN, msg)


def node(kind, pos, **kw):
    d = {"kind": kind, "pos": pos}
    d.update(kw)
    return d


class Parser:
    def __init__(self, toks):
        self.toks = toks
        self.i = 0
        self.no_gt = False   # inside tape<...> length: '>' terminates (4.3)

    def cur(self):
        return self.toks[self.i]

    def peek(self, k=1):
        return self.toks[min(self.i + k, len(self.toks) - 1)]

    def at(self, text):
        return self.cur().text == text and self.cur().kind in ("OP", "KW")

    def eat(self, text=None):
        tok = self.cur()
        if text is not None and not self.at(text):
            raise SyntaxFailure(tok.pos, f"expected {text!r}, got {tok.text!r}")
        self.i += 1
        return tok

    def expect_ident(self):
        tok = self.cur()
        if tok.kind != "IDENT":
            raise SyntaxFailure(tok.pos, f"expected identifier, got {tok.text!r}")
        self.i += 1
        return tok

    # -- top level ---------------------------------------------------------
    def parse_program(self):
        items = []
        while self.cur().kind != "EOF":
            items.append(self.parse_top())
        return items

    def parse_top(self):
        tok = self.cur()
        if self.at("["):
            return self._skip_attribute()
        if self.at("tokens"):
            self.eat(); self.eat("{")
            binds = []
            while not self.at("}"):
                kw = self.cur()
                if kw.text not in ("val", "const"):
                    raise SyntaxFailure(kw.pos, "expected val/const in tokens")
                self.eat()
                name = self.expect_ident()
                self.eat("=")
                expr = self.parse_expr()
                self.eat(";")
                binds.append(node("tokenbind", kw.pos, flavor=kw.text,
                                  name=name.text, expr=expr))
            self.eat("}")
            return node("tokens", tok.pos, binds=binds)
        if self.at("metrics"):
            self.eat(); self.eat("(")
            name = self.cur()
            if name.kind != "STRING":
                raise SyntaxFailure(name.pos, "metrics needs a string")
            self.eat(); self.eat(")"); self.eat("{")
            props = []
            while not self.at("}"):
                p = self.cur()
                if p.text not in ("advance", "lsb", "rsb"):
                    raise SyntaxFailure(p.pos, "bad metrics property")
                self.eat(); self.eat("=")
                props.append(node("metric", p.pos, name=p.text,
                                  expr=self.parse_expr()))
                self.eat(";")
            self.eat("}")
            return node("metrics", tok.pos, name=name.value, props=props)
        if self.at("kerning"):
            self.eat(); self.eat("{")
            pairs = []
            while not self.at("}"):
                p = self.eat("pair"); self.eat("(")
                a = self.cur(); self.eat(); self.eat(",")
                b = self.cur(); self.eat(); self.eat(")"); self.eat("=>")
                pairs.append(node("kernpair", p.pos, expr=self.parse_expr()))
                self.eat(";")
            self.eat("}")
            return node("kerning", tok.pos, pairs=pairs)
        if self.at("prep"):
            self.eat(); self.eat("{")
            members = self.parse_members("}")
            self.eat("}")
            return node("prep", tok.pos, members=members)
        if self.at("fpgm"):
            self.eat(); self.eat("{")
            fns = []
            while not self.at("}"):
                fns.append(self.parse_fn())
            self.eat("}")
            return node("fpgm", tok.pos, fns=fns)
        if self.at("glyph") or self.at("unsafe"):
            return self.parse_glyph()
        if self.at("tape"):
            return self.parse_tape()
        if self.at("var") or self.at("val"):
            return self.parse_vardecl()
        raise SyntaxFailure(tok.pos, f"unexpected top-level {tok.text!r}")

    def _skip_attribute(self):
        start = self.eat("[")
        name = self.cur()
        if name.kind != "IDENT":
            raise SyntaxFailure(name.pos, "bad attribute")
        self.eat()
        if name.text == "PreserveNativeOutlines" and self.at("]"):
            self.eat("]")
            return node("attr", start.pos, name=name.text)
        if name.text not in ("Render", "PreserveNativeOutlines"):
            raise SyntaxFailure(name.pos, f"unknown attribute {name.text}")
        # [Render(...)] : skip balanced parens, then ]
        if self.at("("):
            depth = 0
            while True:
                t = self.cur()
                if t.kind == "EOF":
                    raise SyntaxFailure(t.pos, "unterminated attribute")
                self.eat()
                if t.text == "(":
                    depth += 1
                elif t.text == ")":
                    depth -= 1
                    if depth == 0:
                        break
        self.eat("]")
        if name.text == "PreserveNativeOutlines":
            # attribute directly before a glyph decl
            g = self.parse_glyph()
            g["preserve"] = True
            return g
        return node("attr", start.pos, name=name.text)

    def parse_fn(self):
        tok = self.eat("fn")
        name = self.expect_ident()
        self.eat("(")
        params = []
        if not self.at(")"):
            while True:
                p = self.expect_ident()
                self.eat(":")
                params.append((p.text, self.parse_typename(), p.pos))
                if self.at(","):
                    self.eat(",")
                    continue
                break
        self.eat(")")
        ret = None
        if self.at("->"):
            self.eat("->")
            ret = self.parse_typename()
        body = self.parse_block()
        return node("fn", tok.pos, name=name.text, params=params, ret=ret,
                    body=body)

    def parse_typename(self):
        tok = self.cur()
        if tok.text in SCALARS or tok.text == "tape":
            self.eat()
            if tok.text == "tape" and self.at("<"):
                self.eat("<")
                elem = self.parse_typename()
                self.eat(",")
                length = self.parse_tape_length()
                self._eat_gt()
                return node("type", tok.pos, name="tape", elem=elem,
                            length=length)
            return node("type", tok.pos, name=tok.text)
        if tok.kind == "IDENT":
            self.eat()
            return node("type", tok.pos, name=tok.text)
        raise SyntaxFailure(tok.pos, f"expected type name, got {tok.text!r}")

    def _eat_gt(self):
        # '>' possibly split from '>>' (spec 4.3 angle-bracket rule)
        tok = self.cur()
        if tok.text == ">":
            self.eat()
        elif tok.text == ">>":
            self.toks[self.i] = Tok("OP", ">", tok.pos + 1)
        elif tok.text == ">>=":
            raise SyntaxFailure(tok.pos, "expected >")
        else:
            raise SyntaxFailure(tok.pos, f"expected >, got {tok.text!r}")

    def parse_tape(self):
        tok = self.eat("tape")
        self.eat("<")
        elem = self.parse_typename()
        self.eat(",")
        length = self.parse_tape_length()
        self._eat_gt()
        name = self.expect_ident()
        self.eat(";")
        return node("tape", tok.pos, elem=elem, length=length, name=name.text)

    def parse_tape_length(self):
        saved, self.no_gt = self.no_gt, True
        try:
            return self.parse_expr()
        finally:
            self.no_gt = saved

    def parse_vardecl(self, semi=True):
        tok = self.cur()
        self.eat()
        name = self.expect_ident()
        ann = None
        if self.at(":"):
            self.eat(":")
            ann = self.parse_typename()
        self.eat("=")
        expr = self.parse_expr()
        if semi:
            self.eat(";")
        return node("vardecl", tok.pos, flavor=tok.text, name=name.text,
                    ann=ann, expr=expr)

    def parse_glyph(self):
        start = self.cur()
        if self.at("unsafe"):
            self.eat("unsafe")
            if self.at("("):
                self._skip_parens()
        self.eat("glyph")
        self.eat("(")
        name = self.cur()
        if name.kind != "STRING":
            raise SyntaxFailure(name.pos, "glyph needs a string name")
        self.eat(); self.eat(")"); self.eat("{")
        members = self.parse_members("}")
        self.eat("}")
        return node("glyph", start.pos, name=name.value, members=members)

    def _skip_parens(self):
        depth = 0
        while True:
            t = self.cur()
            if t.kind == "EOF":
                raise SyntaxFailure(t.pos, "unterminated (...)")
            self.eat()
            if t.text == "(":
                depth += 1
            elif t.text == ")":
                depth -= 1
                if depth == 0:
                    return

    def parse_block(self):
        tok = self.eat("{")
        members = self.parse_members("}")
        self.eat("}")
        return node("block", tok.pos, members=members)

    def parse_members(self, end):
        members = []
        while not self.at(end):
            if self.cur().kind == "EOF":
                raise SyntaxFailure(self.cur().pos, "unexpected EOF")
            members.append(self.parse_member())
        return members

    def parse_member(self):
        tok = self.cur()
        if self.at("tape"):
            return self.parse_tape()
        if self.at("var") or self.at("val"):
            return self.parse_vardecl()
        if self.at("compose"):
            self.eat(); self.eat("(")
            comps = []
            while True:
                s = self.cur()
                if s.kind != "STRING":
                    raise SyntaxFailure(s.pos, "compose component must be a string")
                self.eat()
                off = None
                if self.at("@"):
                    self.eat("@"); self.eat("(")
                    x = self.parse_expr(); self.eat(",")
                    y = self.parse_expr(); self.eat(")")
                    off = (x, y)
                comps.append(node("component", s.pos, name=s.value, off=off))
                if self.at(","):
                    self.eat(",")
                    continue
                break
            self.eat(")"); self.eat(";")
            return node("compose", tok.pos, comps=comps)
        if self.at("compute"):
            self.eat()
            blk = self.parse_block()
            return node("compute", tok.pos, members=blk["members"])
        if self.at("when") or self.at("stab") or self.at("asm"):
            return self._parse_raw_block()
        if self.at("unsafe"):
            self.eat()
            if self.at("("):
                self._skip_parens()
            blk = self.parse_block()
            return node("unsafe", tok.pos, members=blk["members"])
        if self.at("if"):
            self.eat(); self.eat("(")
            cond = self.parse_expr(); self.eat(")")
            then = self.parse_block()
            els = None
            if self.at("else"):
                self.eat()
                els = self.parse_member() if self.at("if") else self.parse_block()
            return node("if", tok.pos, cond=cond, then=then, els=els)
        if self.at("while"):
            self.eat(); self.eat("(")
            cond = self.parse_expr(); self.eat(")")
            return node("while", tok.pos, cond=cond, body=self.parse_block())
        if self.at("for"):
            self.eat(); self.eat("(")
            init = None
            if not self.at(";"):
                if self.at("var") or self.at("val"):
                    init = self.parse_vardecl(semi=False)
                else:
                    init = self._parse_assign_or_expr()
            self.eat(";")
            cond = None if self.at(";") else self.parse_expr()
            self.eat(";")
            upd = None if self.at(")") else self._parse_assign_or_expr()
            self.eat(")")
            return node("for", tok.pos, init=init, cond=cond, upd=upd,
                        body=self.parse_block())
        if self.at("break") or self.at("continue"):
            self.eat(); self.eat(";")
            return node(tok.text, tok.pos)
        if self.at("return"):
            self.eat()
            expr = None if self.at(";") else self.parse_expr()
            self.eat(";")
            return node("return", tok.pos, expr=expr)
        if self.at("{"):
            return self.parse_block()
        stmt = self._parse_assign_or_expr()
        self.eat(";")
        return stmt

    def _parse_raw_block(self):
        """when/stab/asm: capture balanced-brace token span.

        Their inner grammar is out of this checker's scope, but the span
        is kept for TH032 / call-graph / selector scanning.  Literal
        overflow inside is still checked by the caller via tokens.
        """
        tok = self.cur()
        kind = tok.text
        self.eat()
        if kind == "when":
            self.eat("(")
            if not self.at("ppem"):
                raise SyntaxFailure(self.cur().pos, "when needs (ppem)")
            self.eat(); self.eat(")")
        self.eat("{")
        depth = 1
        span = []
        while depth:
            t = self.cur()
            if t.kind == "EOF":
                raise SyntaxFailure(t.pos, f"unterminated {kind} block")
            self.eat()
            if t.text == "{":
                depth += 1
            elif t.text == "}":
                depth -= 1
                if depth == 0:
                    break
            span.append(t)
        return node(kind, tok.pos, span=span)

    def _parse_assign_or_expr(self):
        expr = self.parse_expr()
        tok = self.cur()
        if tok.text in ("=", "+=", "-=", "*=", "/=", "%=", "&=", "|=",
                        "^=", "<<=", ">>="):
            self.eat()
            rhs = self.parse_expr()
            return node("assign", expr["pos"], op=tok.text, lhs=expr, rhs=rhs)
        return node("exprstmt", expr["pos"], expr=expr)

    # -- expressions (precedence per 4.5.1) --------------------------------
    def parse_expr(self):
        return self._bin(0)

    _LEVELS = [("||",), ("&&",), ("|",), ("^",), ("&",),
               ("==", "!="), ("<", "<=", ">", ">="), ("<<", ">>"),
               ("+", "-"), ("*", "/", "%")]

    def _bin(self, level):
        if level >= len(self._LEVELS):
            return self._unary()
        left = self._bin(level + 1)
        while self.cur().text in self._LEVELS[level] and \
                self.cur().kind == "OP" and not (
                    self.no_gt and self.cur().text in (">", ">=", ">>")):
            op = self.eat()
            right = self._bin(level + 1)
            left = node("bin", left["pos"], op=op.text, op_pos=op.pos,
                        left=left, right=right)
        return left

    def _unary(self):
        tok = self.cur()
        if tok.text in ("+", "-", "!", "~") and tok.kind == "OP":
            self.eat()
            operand = self._unary()
            return node("unary", tok.pos, op=tok.text, operand=operand)
        if self.at("cast"):
            self.eat(); self.eat("<")
            ty = self.parse_typename()
            self._eat_gt()
            self.eat("(")
            expr = self.parse_expr()
            self.eat(")")
            return node("cast", tok.pos, ty=ty, expr=expr)
        return self._postfix()

    def _postfix(self):
        expr = self._primary()
        while True:
            tok = self.cur()
            if tok.text == "." and tok.kind == "OP":
                self.eat()
                member = self.cur()
                if member.kind != "IDENT":
                    raise SyntaxFailure(member.pos, "expected member name")
                self.eat()
                expr = node("member", expr["pos"], obj=expr,
                            name=member.text, name_pos=member.pos)
            elif tok.text == "[" and tok.kind == "OP":
                self.eat()
                saved, self.no_gt = self.no_gt, False
                idx = self.parse_expr()
                self.no_gt = saved
                self.eat("]")
                expr = node("index", expr["pos"], obj=expr, index=idx)
            elif tok.text == "(" and tok.kind == "OP":
                self.eat()
                saved, self.no_gt = self.no_gt, False
                args = []
                if not self.at(")"):
                    while True:
                        args.append(self.parse_expr())
                        if self.at(","):
                            self.eat(",")
                            continue
                        break
                self.no_gt = saved
                self.eat(")")
                expr = node("call", expr["pos"], func=expr, args=args)
            else:
                return expr

    def _primary(self):
        tok = self.cur()
        if tok.kind == "INT":
            self.eat()
            return node("intlit", tok.pos, mag=tok.value, text=tok.text)
        if tok.kind == "UNIT":
            self.eat()
            unit, mag = tok.value
            return node("unitlit", tok.pos, unit=unit, mag=mag, text=tok.text)
        if tok.text in ("true", "false"):
            self.eat()
            return node("boollit", tok.pos, value=(tok.text == "true"))
        if tok.text == "ppem":
            self.eat()
            return node("ppem", tok.pos)
        if tok.kind == "IDENT":
            self.eat()
            return node("ident", tok.pos, name=tok.text)
        if tok.text == "(":
            self.eat()
            saved, self.no_gt = self.no_gt, False
            inner = self.parse_expr()
            self.no_gt = saved
            self.eat(")")
            return node("paren", tok.pos, inner=inner)
        raise SyntaxFailure(tok.pos, f"unexpected {tok.text!r} in expression")


# --------------------------------------------------------------------------
# Zero-polymorphism shape (2.6.1) and literal magnitude rules
# --------------------------------------------------------------------------
def _zero_core(n):
    """Zero core: decimal all-zeros or 0x followed by all zeros (int lit)."""
    if n["kind"] != "intlit" or n["mag"] != 0:
        return False
    text = n["text"]
    if text.startswith("0x"):
        return set(text[2:]) == {"0"}
    return set(text) == {"0"}


def is_zero_poly(n):
    """Exactly the token shapes listed in 2.6.1, nothing else."""
    if _zero_core(n):
        return True
    if n["kind"] == "unary" and n["op"] in "+-":
        inner = n["operand"]
        if _zero_core(inner):
            return True
        if inner["kind"] == "paren" and _zero_core(inner["inner"]):
            return True
        return False
    if n["kind"] == "paren":
        inner = n["inner"]
        if _zero_core(inner):
            return True
        if inner["kind"] == "paren" and _zero_core(inner["inner"]):
            return True
    return False


# --------------------------------------------------------------------------
# Semantic checker (scoped)
# --------------------------------------------------------------------------
@dataclass
class Ctx:
    kind: str                 # top prep fpgm glyph compute
    glyph: str | None = None
    composite: bool = False
    fn: str | None = None
    in_compute_or_control: bool = False
    tape_scope_ok: bool = False


class Checker:
    def __init__(self, items, outline, base_storage):
        self.items = items
        self.outline = outline
        self.base_storage = base_storage
        self.diags = []
        self.undetermined = []
        self.functions = {}          # name -> fn node
        self.call_edges = {}         # caller fn -> {callee: [pos]}
        self.root_calls = []         # (callee, pos) from prep/glyphs
        self.helper_depth_fn = {}    # fn -> max helper depth used directly
        self.root_helper_depth = 0
        self.tokens_const = {}       # name -> (type, value)
        self.tokens_val = set()
        self.global_tape_len = 0
        self.prep_locals = set()
        self.glyph_storage = {}      # glyph -> [locals set, tape sum]
        self.fn_frame = {}           # fn -> set of slot names
        self.selector_uses = []      # (glyph, selector, pos)
        self._cur_helper = [0]       # stack of helper-depth accumulators

    def diag(self, code, pos, phase, msg):
        self.diags.append(Diag(code, pos, phase, msg))

    def note_undetermined(self, msg):
        if msg not in self.undetermined:
            self.undetermined.append(msg)

    # -- entry --------------------------------------------------------------
    def run(self):
        # collect functions first (forward references, 5.5.3(1))
        for it in self.items:
            if it["kind"] == "fpgm":
                for fn in it["fns"]:
                    if fn["name"] in self.functions:
                        self.diag("TH018", fn["pos"], PH_NAME,
                                  f"duplicate function {fn['name']}")
                    else:
                        self.functions[fn["name"]] = fn
                        self.call_edges[fn["name"]] = {}
                        self.fn_frame[fn["name"]] = {p[0] for p in fn["params"]}
        for it in self.items:
            self.walk_top(it)
        self._check_recursion()
        self._check_depth_and_storage()
        self._check_selectors()
        if self.diags:
            d = min(self.diags, key=lambda d: (d.phase, d.pos, d.code))
            return Result(False, d.code, d.pos, d.message,
                          tuple(self.undetermined))
        if self.undetermined:
            return Result(None, None, None,
                          "undetermined within checked scope",
                          tuple(self.undetermined))
        return Result(True, None, None, "accepted within checked scope", ())

    # -- top level ------------------------------------------------------------
    def walk_top(self, it):
        k = it["kind"]
        if k == "tokens":
            env = [{}]
            for b in it["binds"]:
                ty, val, is_const = self.type_expr(
                    b["expr"], env, Ctx("top"))
                if b["flavor"] == "const" and is_const and val is not None:
                    self.tokens_const[b["name"]] = (ty, val)
                elif b["flavor"] == "val":
                    self.tokens_val.add(b["name"])
        elif k == "metrics":
            for p in it["props"]:
                self.type_expr(p["expr"], [{}], Ctx("top"))
        elif k == "kerning":
            for p in it["pairs"]:
                self.type_expr(p["expr"], [{}], Ctx("top"))
        elif k == "prep":
            ctx = Ctx("prep", tape_scope_ok=True)
            self.walk_members(it["members"], [{}], ctx,
                              locals_set=self.prep_locals)
        elif k == "fpgm":
            for fn in it["fns"]:
                self.walk_fn(fn)
        elif k == "glyph":
            composite = any(m["kind"] == "compose" for m in it["members"])
            self.glyph_storage.setdefault(it["name"], [set(), 0])
            ctx = Ctx("glyph", glyph=it["name"], composite=composite,
                      tape_scope_ok=True)
            self.walk_members(it["members"], [{}], ctx,
                              locals_set=self.glyph_storage[it["name"]][0])
        elif k == "tape":
            self.walk_tape(it, [{}], Ctx("top", tape_scope_ok=True),
                           global_=True)
        elif k == "vardecl":
            env = [{}]
            self.walk_vardecl(it, env, Ctx("top"), self.prep_locals)
        elif k == "attr":
            pass

    def walk_fn(self, fn):
        for pname, pty, ppos in fn["params"]:
            self._check_type_name(pty, Ctx("fpgm", fn=fn["name"]))
        if fn["ret"] is not None:
            self._check_type_name(fn["ret"], Ctx("fpgm", fn=fn["name"]))
        env = [{p[0]: (p[1]["name"] if p[1]["name"] in SCALARS else "unknown")
                for p in fn["params"]}]
        ctx = Ctx("fpgm", fn=fn["name"], tape_scope_ok=False)
        self._cur_helper.append(0)
        self.walk_members(fn["body"]["members"], env, ctx,
                          locals_set=self.fn_frame.setdefault(fn["name"], set()))
        self.helper_depth_fn[fn["name"]] = self._cur_helper.pop()

    def _check_type_name(self, ty, ctx):
        name = ty["name"]
        if name in SCALARS:
            return name
        if name == "tape":
            if ty.get("elem") is not None:
                self._check_type_name(ty["elem"], ctx)
            return "tape"
        if name in GEO_TYPES:
            if ctx.kind in ("prep", "fpgm", "top"):
                self.diag("TH022", ty["pos"], PH_TYPE,
                          "geometric handle type in prep/fpgm/top")
            return name
        self.diag("TH051", ty["pos"], PH_NAME, f"unknown type {name}")
        return "unknown"

    # -- members / statements ---------------------------------------------------
    def walk_members(self, members, env, ctx, locals_set=None):
        for m in members:
            self.walk_member(m, env, ctx, locals_set)

    def walk_member(self, m, env, ctx, locals_set=None):
        k = m["kind"]
        if k == "tape":
            ok = ctx.tape_scope_ok and not ctx.in_compute_or_control
            sub = Ctx(ctx.kind, ctx.glyph, ctx.composite, ctx.fn,
                      ctx.in_compute_or_control, tape_scope_ok=ok)
            self.walk_tape(m, env, sub, global_=(ctx.kind in ("top", "prep")),
                           glyph=ctx.glyph)
            env[-1][m["name"]] = "tape"
        elif k == "vardecl":
            self.walk_vardecl(m, env, ctx, locals_set)
        elif k == "compose":
            for c in m["comps"]:
                if c["off"]:
                    for e in c["off"]:
                        self.type_expr(e, env, ctx)
        elif k == "compute":
            sub = Ctx("compute", ctx.glyph, ctx.composite, ctx.fn,
                      in_compute_or_control=True, tape_scope_ok=True)
            env.append({})
            self.walk_members(m["members"], env, sub, locals_set)
            env.pop()
        elif k in ("when", "stab", "asm"):
            if ctx.composite:
                self.diag("TH032", m["pos"], PH_TYPE,
                          f"{k} block in composite glyph")
            elif ctx.kind in ("prep", "fpgm", "top") and k in ("when", "stab"):
                self.diag("TH022", m["pos"], PH_TYPE, f"{k} in prep/fpgm")
            self._scan_span(m, ctx)
        elif k == "unsafe":
            sub = Ctx(ctx.kind, ctx.glyph, ctx.composite, ctx.fn,
                      ctx.in_compute_or_control, tape_scope_ok=False)
            env.append({})
            self.walk_members(m["members"], env, sub, locals_set)
            env.pop()
        elif k == "block":
            sub = Ctx(ctx.kind, ctx.glyph, ctx.composite, ctx.fn,
                      ctx.in_compute_or_control, tape_scope_ok=False)
            env.append({})
            self.walk_members(m["members"], env, sub, locals_set)
            env.pop()
        elif k == "if":
            self.type_expr(m["cond"], env, ctx)
            sub = self._control_ctx(ctx)
            env.append({})
            self.walk_members(m["then"]["members"], env, sub, locals_set)
            env.pop()
            if m["els"] is not None:
                if m["els"]["kind"] == "if":
                    self.walk_member(m["els"], env, ctx, locals_set)
                else:
                    env.append({})
                    self.walk_members(m["els"]["members"], env, sub, locals_set)
                    env.pop()
        elif k == "while":
            self.type_expr(m["cond"], env, ctx)
            env.append({})
            self.walk_members(m["body"]["members"], env,
                              self._control_ctx(ctx), locals_set)
            env.pop()
        elif k == "for":
            env.append({})
            sub = self._control_ctx(ctx)
            if m["init"] is not None:
                if m["init"]["kind"] == "vardecl":
                    self.walk_vardecl(m["init"], env, sub, locals_set)
                else:
                    self.walk_member(m["init"], env, sub, locals_set)
            if m["cond"] is not None:
                self.type_expr(m["cond"], env, sub)
            if m["upd"] is not None:
                self.walk_member(m["upd"], env, sub, locals_set)
            self.walk_members(m["body"]["members"], env, sub, locals_set)
            env.pop()
        elif k == "return":
            if m["expr"] is not None:
                self.type_expr(m["expr"], env, ctx)
        elif k in ("break", "continue"):
            pass
        elif k == "assign":
            self._walk_assign(m, env, ctx)
        elif k == "exprstmt":
            self.type_expr(m["expr"], env, ctx)

    def _control_ctx(self, ctx):
        return Ctx(ctx.kind, ctx.glyph, ctx.composite, ctx.fn,
                   in_compute_or_control=True, tape_scope_ok=False)

    def _scan_span(self, m, ctx):
        """when/stab/asm raw span: literal overflow, TH032 selectors,
        recursion edges from plain calls (asm CALL makes no edge)."""
        span = m["span"]
        for idx, tok in enumerate(span):
            prev = span[idx - 1] if idx else None
            nxt = span[idx + 1] if idx + 1 < len(span) else None
            if tok.kind in ("INT", "UNIT"):
                mag = tok.value if tok.kind == "INT" else tok.value[1]
                unary_minus = prev is not None and prev.text == "-" and \
                    (idx < 2 or span[idx - 2].text in
                     ("=", "(", ",", "=>", ";", "{", "+", "-", "*", "/"))
                limit = INT_MIN_MAG if (unary_minus and mag == INT_MIN_MAG) \
                    else INT_MAX
                if mag > limit:
                    self.diag("TH049", tok.pos, PH_TYPE, "integer overflow")
            if m["kind"] == "asm":
                continue
            if tok.kind == "IDENT" and tok.text in SELECTOR_BASES | {"raw_pt"}:
                if ctx.composite:
                    self.diag("TH032", tok.pos, PH_TYPE,
                              f"{tok.text} in composite glyph")
                elif tok.text in ("VerticalPair", "HorizontalBar"):
                    member = None
                    if nxt is not None and nxt.text == "." and \
                            idx + 2 < len(span):
                        member = span[idx + 2].text
                    if member in ("Leftmost", "Rightmost", "Middle"):
                        self.selector_uses.append(
                            (ctx.glyph, f"{tok.text}.{member}", tok.pos))
            if tok.kind == "IDENT" and nxt is not None and nxt.text == "(" \
                    and (prev is None or prev.text != ".") \
                    and tok.text in self.functions:
                self._record_call(tok.text, tok.pos, ctx)

    def _walk_assign(self, m, env, ctx):
        lt, _, _ = self.type_expr(m["lhs"], env, ctx)
        rt, _, _ = self.type_expr(m["rhs"], env, ctx)
        if m["op"] == "=":
            if lt in UNITS and rt == "int":
                # zero-polymorphism does NOT apply to assignment (3.4.2)
                self.diag("TH104", m["pos"], PH_TYPE,
                          "scalar int assigned to unit type")
            elif lt in SCALARS and rt in SCALARS and lt != rt:
                self.diag("TH104", m["pos"], PH_TYPE, "assignment type mismatch")
        else:
            base = m["op"][:-1]
            fake = node("bin", m["pos"], op=base, op_pos=m["pos"],
                        left=m["lhs"], right=m["rhs"])
            # type-check the desugared operation without re-walking sides
            res = self._binop_type(base, lt, rt, m["lhs"], m["rhs"], m["pos"])
            if res is not None and lt in SCALARS and res != lt:
                self.diag("TH104", m["pos"], PH_TYPE,
                          "compound assignment result type mismatch")

    def walk_vardecl(self, m, env, ctx, locals_set):
        ann_ty = None
        if m["ann"] is not None:
            ann_ty = self._check_type_name(m["ann"], ctx)
            if ann_ty == "tape":
                self.diag("TH104", m["ann"]["pos"], PH_TYPE,
                          "tape used as variable type")
        ty, val, is_const = self.type_expr(m["expr"], env, ctx)
        if ann_ty in SCALARS and ty in SCALARS and ann_ty != ty:
            self.diag("TH104", m["pos"], PH_TYPE,
                      "initializer type mismatch (zero-poly does not apply)")
        declared = ann_ty if ann_ty not in (None, "unknown") else ty
        env[-1][m["name"]] = declared
        # storage: scalar var/val names count once per context; geometric
        # aliases consume no slot (3.2)
        if locals_set is not None and declared in SCALARS:
            locals_set.add(m["name"])
        elif locals_set is not None and declared == "unknown" and ty in SCALARS:
            locals_set.add(m["name"])

    def walk_tape(self, m, env, ctx, global_=False, glyph=None):
        elem = m["elem"]
        # priority: TH051 > TH022 > TH045 > TH103 > length (3.3)
        elem_ty = self._check_type_name(elem, ctx)
        length_ty, length_val, length_const = self.type_expr(
            m["length"], env, ctx)
        if elem_ty == "unknown":
            return                      # TH051 already reported
        if elem_ty in GEO_TYPES:
            if ctx.kind in ("glyph", "compute"):
                self.diag("TH054", elem["pos"], PH_TYPE,
                          "geometric tape element in glyph")
            # prep/fpgm/top already TH022 via _check_type_name
            return
        if not ctx.tape_scope_ok:
            self.diag("TH045", m["pos"], PH_TYPE, "tape in invalid scope")
            return
        if elem_ty not in SCALARS:
            self.diag("TH103", elem["pos"], PH_TYPE, "invalid tape element type")
            return
        if not length_const:
            self.diag("TH044", m["length"]["pos"], PH_TYPE,
                      "tape length must be a constant expression")
            return
        if length_ty != "int":
            self.diag("TH104", m["length"]["pos"], PH_TYPE,
                      "tape length must be int")
            return
        n = length_val
        if n is None or n <= 0 or n > 65534:
            self.diag("TH031", m["length"]["pos"], PH_TYPE,
                      "tape length outside 1..65534")
            return
        env[-1][m["name"]] = ("tape", n)
        # zero-init helper depth tz_k for N>16 (3.3); root/fn local
        if n > 16:
            k = 0
            while (16 << (k + 1)) <= n:
                k += 1
            self._note_helper(k + 1, ctx)
        if global_:
            self.global_tape_len += n
        elif glyph is not None:
            self.glyph_storage.setdefault(glyph, [set(), 0])[1] += n

    def _note_helper(self, depth, ctx):
        if ctx.fn is not None:
            if self._cur_helper:
                self._cur_helper[-1] = max(self._cur_helper[-1], depth)
        elif ctx.kind in ("prep", "glyph", "compute"):
            self.root_helper_depth = max(self.root_helper_depth, depth)

    def _record_call(self, callee, pos, ctx):
        if ctx.fn is not None:
            self.call_edges.setdefault(ctx.fn, {}).setdefault(callee, []).append(pos)
        elif ctx.kind in ("prep", "glyph", "compute"):
            self.root_calls.append((callee, pos))

    # -- expressions ------------------------------------------------------------
    # returns (type, const_value_or_None, is_const_expr)
    def type_expr(self, n, env, ctx, unary_minus_direct=False):
        k = n["kind"]
        if k == "intlit":
            self._literal_overflow(n["mag"], n["pos"], unary_minus_direct)
            return "int", n["mag"], True
        if k == "unitlit":
            self._literal_overflow(n["mag"], n["pos"], unary_minus_direct)
            return n["unit"], n["mag"], True
        if k == "boollit":
            return "bool", n["value"], True
        if k == "ppem":
            return "int", None, False
        if k == "paren":
            ty, val, is_const = self.type_expr(n["inner"], env, ctx)
            return ty, val, is_const
        if k == "ident":
            return self._ident_type(n, env, ctx)
        if k == "member":
            return self._member_type(n, env, ctx)
        if k == "index":
            ot, _, _ = self.type_expr(n["obj"], env, ctx)
            self.type_expr(n["index"], env, ctx)
            if isinstance(ot, tuple) and ot[0] == "tape":
                return "int", None, False
            if ot == "Contour":
                return "ContourIndex", None, False
            if ot not in ("unknown",):
                self.diag("TH066", n["pos"], PH_TYPE, "not indexable")
            return "unknown", None, False
        if k == "call":
            return self._call_type(n, env, ctx)
        if k == "cast":
            ty = self._check_type_name(n["ty"], ctx)
            et, ev, ec = self.type_expr(n["expr"], env, ctx)
            if ty in ("px", "funits") and et in ("px", "funits") and ty != et:
                self._note_helper(3, ctx)     # cast_px / cast_funits depth 3
                return ty, None, False        # ppem-dependent: not const
            if ty in SCALARS and ec and ev is not None:
                v = ev
                if ty == "px" and et == "int":
                    v = ev * 64
                    if not (-INT_MIN_MAG <= v <= INT_MAX):
                        self.diag("TH049", n["pos"], PH_TYPE, "cast overflow")
                return ty, v, True
            return (ty if ty in SCALARS else "unknown"), None, False
        if k == "unary":
            return self._unary_type(n, env, ctx)
        if k == "bin":
            return self._bin_type(n, env, ctx)
        return "unknown", None, False

    def _literal_overflow(self, mag, pos, unary_minus_direct):
        if mag > INT_MAX and not (unary_minus_direct and mag == INT_MIN_MAG):
            self.diag("TH049", pos, PH_TYPE, "integer literal overflow")

    def _lookup(self, env, name):
        for scope in reversed(env):
            if name in scope:
                return scope[name]
        return None

    def _ident_type(self, n, env, ctx):
        name = n["name"]
        found = self._lookup(env, name)
        if found is not None:
            if isinstance(found, tuple):        # tape as value
                self.diag("TH104", n["pos"], PH_TYPE, "tape used as value")
                return "unknown", None, False
            return found, None, False
        if name in SELECTOR_BASES:
            self._geometry_use(name, n["pos"], ctx)
            return name, None, False
        if name == "Tokens":
            return "Tokens", None, False
        if name == "raw_pt":
            return "raw_pt", None, False
        if name in self.functions:
            self.diag("TH058", n["pos"], PH_TYPE, "function used as value")
            return "unknown", None, False
        if name in GEO_TYPES or name in GEO_METHODS or name in (
                "Width", "Height", "Extremes", "Leftmost", "Rightmost",
                "Middle", "Outer", "Inner", "Top", "Bottom", "Left",
                "Right", "length"):
            return "unknown", None, False
        self.diag("TH010", n["pos"], PH_NAME, f"undefined identifier {name}")
        return "unknown", None, False

    def _geometry_use(self, name, pos, ctx):
        if ctx.composite:
            self.diag("TH032", pos, PH_TYPE,
                      f"geometric selector {name} in composite glyph")
        elif ctx.kind in ("prep", "fpgm", "top"):
            self.diag("TH022", pos, PH_TYPE,
                      f"geometric selector {name} in prep/fpgm")

    def _member_type(self, n, env, ctx):
        # Tokens.X
        if n["obj"]["kind"] == "ident" and n["obj"]["name"] == "Tokens" \
                and self._lookup(env, "Tokens") is None:
            name = n["name"]
            if name in self.tokens_const:
                ty, val = self.tokens_const[name]
                return ty, val, True
            if name in self.tokens_val:
                return "px", None, False
            self.diag("TH005", n["pos"], PH_NAME, f"undefined token {name}")
            return "unknown", None, False
        # selector bases: VerticalPair.Leftmost etc.
        if n["obj"]["kind"] == "ident" and \
                n["obj"]["name"] in ("VerticalPair", "HorizontalBar") and \
                self._lookup(env, n["obj"]["name"]) is None:
            base = n["obj"]["name"]
            self._geometry_use(base, n["obj"]["pos"], ctx)
            if n["name"] in ("Leftmost", "Rightmost", "Middle"):
                if not ctx.composite and ctx.kind in ("glyph", "compute"):
                    self.selector_uses.append(
                        (ctx.glyph, f"{base}.{n['name']}", n["pos"]))
                return ("VerticalStemPair" if base == "VerticalPair"
                        else "HorizontalStemPair"), None, False
            self.diag("TH014", n["name_pos"], PH_TYPE,
                      f"inapplicable selector member {n['name']}")
            return "unknown", None, False
        ot, ov, oc = self.type_expr(n["obj"], env, ctx)
        if n["name"] == "length":
            # tape length is a const expr (3.4.3(3)); need the tape decl
            if n["obj"]["kind"] == "ident":
                found = self._lookup(env, n["obj"]["name"])
                if isinstance(found, tuple) and found[0] == "tape":
                    return "int", found[1], True
            if ot == "tape":
                return "int", None, True
        if ot in SCALARS or (isinstance(ot, tuple) and ot[0] == "tape"):
            self.diag("TH059", n["name_pos"], PH_TYPE,
                      f"undefined member {n['name']}")
            return "unknown", None, False
        # geometric handle members (Outer/Inner/Width/Extremes/...) and
        # anything unresolved: outside this scope's precise rules
        return "unknown", None, False

    def _call_type(self, n, env, ctx):
        func = n["func"]
        # member call x.f(...): not a user-function edge (5.5.3)
        if func["kind"] == "member":
            ot, _, _ = self.type_expr(func["obj"], env, ctx)
            for a in n["args"]:
                self.type_expr(a, env, ctx)
            if func["name"] in GEO_METHODS:
                if ctx.composite:
                    self.diag("TH032", func["name_pos"], PH_TYPE,
                              "geometric method in composite glyph")
                elif ctx.kind in ("prep", "fpgm", "top"):
                    self.diag("TH022", func["name_pos"], PH_TYPE,
                              "geometric method in prep/fpgm")
                elif ctx.in_compute_or_control and func["name"] in (
                        "AlignToGrid", "ConstrainTo", "InterpolateBetween"):
                    self.diag("TH056", func["name_pos"], PH_TYPE,
                              "static geometric op in compute/control")
            return "void", None, False
        if func["kind"] == "ident":
            name = func["name"]
            if name == "raw_pt" and self._lookup(env, name) is None:
                for a in n["args"]:
                    self.type_expr(a, env, ctx)
                if ctx.composite:
                    self.diag("TH032", func["pos"], PH_TYPE,
                              "raw_pt in composite glyph")
                elif ctx.kind in ("prep", "fpgm", "top"):
                    self.diag("TH022", func["pos"], PH_TYPE,
                              "raw_pt in prep/fpgm")
                return "PointRef", None, False
            if self._lookup(env, name) is not None:
                for a in n["args"]:
                    self.type_expr(a, env, ctx)
                self.diag("TH065", func["pos"], PH_TYPE, "not callable")
                return "unknown", None, False
            if name in self.functions:
                self._record_call(name, func["pos"], ctx)
                for a in n["args"]:
                    self.type_expr(a, env, ctx)
                fn = self.functions[name]
                if len(n["args"]) != len(fn["params"]):
                    self.diag("TH016", func["pos"], PH_TYPE,
                              "argument count mismatch")
                ret = fn["ret"]["name"] if fn["ret"] else "void"
                return (ret if ret in SCALARS else "void"), None, False
            for a in n["args"]:
                self.type_expr(a, env, ctx)
            if name in SELECTOR_BASES:
                self._geometry_use(name, func["pos"], ctx)
                self.diag("TH014", func["pos"], PH_TYPE,
                          "selector base is not callable")
            else:
                self.diag("TH057", func["pos"], PH_NAME,
                          f"undefined function {name}")
            return "unknown", None, False
        self.type_expr(func, env, ctx)
        for a in n["args"]:
            self.type_expr(a, env, ctx)
        return "unknown", None, False

    def _unary_type(self, n, env, ctx):
        op = n["op"]
        operand = n["operand"]
        # unary-minus exception: '-' directly before a bare literal whose
        # (converted) magnitude is exactly 2147483648 (2.6.1)
        direct = op == "-" and operand["kind"] in ("intlit", "unitlit")
        ty, val, is_const = self.type_expr(operand, env, ctx,
                                           unary_minus_direct=direct)
        if op in "+-":
            if ty in SCALARS and ty != "bool":
                if is_const and val is not None:
                    v = val if op == "+" else -val
                    # --2147483648: inner is -2147483648, outer overflows
                    if not (-INT_MIN_MAG <= v <= INT_MAX):
                        self.diag("TH049", n["pos"], PH_TYPE,
                                  "constant folding overflow")
                    return ty, v, True
                return ty, None, is_const
            if ty != "unknown":
                self.diag("TH024", n["pos"], PH_TYPE, "unary +/- on non-numeric")
            return "unknown", None, False
        if op == "!":
            if ty == "bool":
                return "bool", (not val if val is not None else None), is_const
            if ty != "unknown":
                self.diag("TH024", n["pos"], PH_TYPE, "! on non-bool")
            return "unknown", None, False
        if op == "~":
            if ty == "int":
                return "int", (~val if val is not None else None), is_const
            if ty != "unknown":
                self.diag("TH024", n["pos"], PH_TYPE, "~ on non-int")
            return "unknown", None, False
        return "unknown", None, False

    def _binop_type(self, op, lt, rt, lnode, rnode, pos):
        """Result type or None after reporting TH023/TH038/TH104 (3.4)."""
        if op in ("==", "!=", "<", "<=", ">", ">="):
            return self._compare_type(op, lt, rt, lnode, rnode, pos)
        if op in ("&&", "||"):
            if lt == rt == "bool":
                return "bool"
            if "unknown" not in (lt, rt):
                self.diag("TH104", pos, PH_TYPE, "logical op on non-bool")
            return None
        if op in ("&", "|", "^", "<<", ">>"):
            if lt == rt == "int":
                return "int"
            if "unknown" not in (lt, rt):
                self.diag("TH104", pos, PH_TYPE, "bitwise/shift on non-int")
            return None
        # arithmetic + - * / %
        if lt == "unknown" or rt == "unknown":
            return None
        if lt == "bool" or rt == "bool" or lt not in SCALARS or rt not in SCALARS:
            self.diag("TH104", pos, PH_TYPE, "arithmetic on non-numeric")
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
        self.diag("TH104", pos, PH_TYPE,
                  f"undefined operation {lt} {op} {rt}")
        return None

    def _compare_type(self, op, lt, rt, lnode, rnode, pos):
        if lt == "unknown" or rt == "unknown":
            return "bool"
        # zero polymorphism: only the exact shapes of 2.6.1
        if lt in UNITS and rt == "int":
            if is_zero_poly(rnode):
                return "bool"
            self.diag("TH038", pos, PH_TYPE,
                      "unit compared with non-zero-polymorphic int")
            return None
        if rt in UNITS and lt == "int":
            if is_zero_poly(lnode):
                return "bool"
            self.diag("TH038", pos, PH_TYPE,
                      "unit compared with non-zero-polymorphic int")
            return None
        if lt == rt:
            if lt == "bool" and op not in ("==", "!="):
                self.diag("TH023", pos, PH_TYPE, "bool order comparison")
                return None
            if lt in SCALARS:
                return "bool"
            self.diag("TH023", pos, PH_TYPE, "comparison of non-scalar")
            return None
        self.diag("TH023", pos, PH_TYPE,
                  f"comparison of {lt} with {rt}")
        return None

    def _bin_type(self, n, env, ctx):
        lt, lv, lc = self.type_expr(n["left"], env, ctx)
        rt, rv, rc = self.type_expr(n["right"], env, ctx)
        op = n["op"]
        res = self._binop_type(op, lt, rt, n["left"], n["right"], n["op_pos"])
        if res is None:
            return "unknown", None, False
        is_const = lc and rc
        if not is_const:
            if op in "/%" and lt in SCALARS:
                self._note_helper(2, ctx)
            elif op in ("&", "|", "^", "<<", ">>"):
                self._note_helper(1, ctx)
            return res, None, False
        if lv is None or rv is None:
            return res, None, True
        v = self._fold(op, lv, rv, n)
        return res, v, True

    def _fold(self, op, lv, rv, n):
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
                    self.diag("TH106", pos, PH_TYPE, "constant division by zero/overflow")
                    return None
                v = abs(lv) // abs(rv)
                if (lv < 0) != (rv < 0):
                    v = -v
            elif op == "%":
                if rv == 0:
                    self.diag("TH106", pos, PH_TYPE, "constant modulo by zero")
                    return None
                if lv == -INT_MIN_MAG and rv == -1:
                    return 0                    # 3.4 special case
                v = abs(lv) % abs(rv)
                if lv < 0:
                    v = -v
            elif op in ("<<", ">>"):
                if not (0 <= rv <= 31):
                    self.diag("TH061", pos, PH_TYPE, "invalid shift amount")
                    return None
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
            self.diag("TH049", pos, PH_TYPE, "constant folding overflow")
            return None
        return v

    # -- recursion TH019 ---------------------------------------------------------
    def _check_recursion(self):
        # nodes in any directed cycle (SCC size>1 or self-loop), Dead incl.
        graph = {f: set(self.call_edges.get(f, {})) for f in self.functions}
        cyclic = set()
        for f in graph:
            if f in graph[f]:
                cyclic.add(f)
        # Tarjan SCC (iterative to avoid recursion limits on long chains)
        index, low, onstack, stack, counter = {}, {}, set(), [], [0]
        for root in graph:
            if root in index:
                continue
            work = [(root, iter(sorted(graph[root])))]
            index[root] = low[root] = counter[0]; counter[0] += 1
            stack.append(root); onstack.add(root)
            while work:
                v, it = work[-1]
                advanced = False
                for w in it:
                    if w not in graph:
                        continue
                    if w not in index:
                        index[w] = low[w] = counter[0]; counter[0] += 1
                        stack.append(w); onstack.add(w)
                        work.append((w, iter(sorted(graph[w]))))
                        advanced = True
                        break
                    elif w in onstack:
                        low[v] = min(low[v], index[w])
                if advanced:
                    continue
                work.pop()
                if work:
                    parent = work[-1][0]
                    low[parent] = min(low[parent], low[v])
                if low[v] == index[v]:
                    scc = []
                    while True:
                        w = stack.pop(); onstack.discard(w); scc.append(w)
                        if w == v:
                            break
                    if len(scc) > 1:
                        cyclic.update(scc)
        if cyclic:
            positions = [p for f in cyclic
                         for callee, ps in self.call_edges.get(f, {}).items()
                         if callee in cyclic for p in ps]
            self.diag("TH019", min(positions) if positions else 0, PH_TYPE,
                      "recursive call cycle: " + ",".join(sorted(cyclic)))
        self._cyclic = cyclic

    # -- depth TH112 + storage TH101/TH113 ----------------------------------------
    def _reachable(self):
        seen = set()
        stack = [c for c, _ in self.root_calls]
        while stack:
            f = stack.pop()
            if f in seen or f not in self.functions:
                continue
            seen.add(f)
            stack.extend(self.call_edges.get(f, {}))
        return seen

    def _check_depth_and_storage(self):
        reachable = self._reachable()
        # longest call chain from a root; Dead functions excluded (5.2),
        # helper depth counts below the using function (5.5.3(9))
        depth = {}
        # DAG longest path via memoised DFS; cycles already TH019 -> skip
        sys.setrecursionlimit(max(10000, len(self.functions) * 4 + 1000))

        def fn_depth(f, visiting):
            if f in depth:
                return depth[f]
            if f in visiting:
                return 0
            visiting.add(f)
            best = self.helper_depth_fn.get(f, 0)
            for callee in self.call_edges.get(f, {}):
                if callee in self.functions:
                    best = max(best, fn_depth(callee, visiting))
            visiting.discard(f)
            depth[f] = 1 + best
            return depth[f]

        max_depth = self.root_helper_depth
        for callee, _ in self.root_calls:
            if callee in self.functions:
                max_depth = max(max_depth, fn_depth(callee, set()))
        if max_depth > 32:
            self.diag("TH112", 0, PH_RES,
                      f"call depth {max_depth} exceeds 32")
        # Storage: S_prog = 1 + locals_prep + globalTape
        #          + max_g(locals_g + tapeLen_g) + allocated frames
        # Frames of simultaneously-live (ancestor-related) reachable
        # functions must not overlap; others may: allocated = max over
        # root-to-leaf chains of frame-size sums.  Dead excluded.
        frame_memo = {}

        def chain_frame(f, visiting):
            if f in frame_memo:
                return frame_memo[f]
            if f in visiting:
                return 0
            visiting.add(f)
            best = 0
            for callee in self.call_edges.get(f, {}):
                if callee in reachable:
                    best = max(best, chain_frame(callee, visiting))
            visiting.discard(f)
            frame_memo[f] = len(self.fn_frame.get(f, ())) + best
            return frame_memo[f]

        alloc_frames = 0
        for callee, _ in self.root_calls:
            if callee in reachable:
                alloc_frames = max(alloc_frames, chain_frame(callee, set()))
        max_glyph = 0
        for locals_set, tape_sum in self.glyph_storage.values():
            max_glyph = max(max_glyph, len(locals_set) + tape_sum)
        s_prog = 1 + len(self.prep_locals) + self.global_tape_len \
            + max_glyph + alloc_frames
        s_total = s_prog + self.base_storage if self.base_storage else s_prog
        # Modify offset: existing [0, BaseStorage) retained, slot 0 not
        # double-counted: S_total = BaseStorage + (S_prog - 1) when
        # BaseStorage>0 (5.2(2)/(6)); standalone S_total = S_prog.
        if self.base_storage:
            s_total = self.base_storage + (s_prog - 1)
        if s_prog > 65535:
            self.diag("TH101", 0, PH_RES,
                      f"Storage total {s_prog} exceeds 65535")
        elif s_total > 65535:
            self.diag("TH113", 0, PH_PROF,
                      f"Storage total with offset {s_total} exceeds 65535")
        self.storage_total = s_prog
        self.call_depth = max_depth

    # -- TH067 / TH004 -------------------------------------------------------------
    def _check_selectors(self):
        if not self.selector_uses:
            return
        if self.outline is None:
            self.note_undetermined(
                "selector extraction (TH004/TH067) needs outline input")
            return
        for glyph, selector, pos in self.selector_uses:
            contours = _outline_for(self.outline, glyph)
            if contours is None:
                self.note_undetermined(
                    f"no outline supplied for glyph {glyph!r}")
                continue
            code, msg = extract_selector(contours, selector)
            if code == "UNDETERMINED":
                self.note_undetermined(msg)
            elif code is not None:
                self.diag(code, pos, PH_GEO, msg)


def _outline_for(outline, glyph):
    if not isinstance(outline, dict):
        return None
    if "glyphs" in outline:
        g = outline["glyphs"].get(glyph)
        if g is None:
            return None
        return g.get("contours") if isinstance(g, dict) else g
    if "contours" in outline:
        return outline["contours"]
    return None


def _norm_contours(contours):
    """-> list of contours, each [(Fraction x, Fraction y, on)], or None
    if malformed / any off-curve point (curved: undetermined here)."""
    out = []
    try:
        for contour in contours:
            pts = []
            for p in contour:
                if isinstance(p, dict):
                    x, y, on = p["x"], p["y"], p.get("on", True)
                else:
                    x, y = p[0], p[1]
                    on = p[2] if len(p) > 2 else True
                pts.append((Fraction(str(x)), Fraction(str(y)), bool(on)))
            out.append(pts)
    except Exception:
        return None
    return out


def _winding(contours, x, y):
    """Nonzero winding number of point (x,y) wrt straight-line contours."""
    wn = 0
    for contour in contours:
        n = len(contour)
        for i in range(n):
            x1, y1, _ = contour[i]
            x2, y2, _ = contour[(i + 1) % n]
            if y1 <= y:
                if y2 > y and (x2 - x1) * (y - y1) - (x - x1) * (y2 - y1) > 0:
                    wn += 1
            else:
                if y2 <= y and (x2 - x1) * (y - y1) - (x - x1) * (y2 - y1) < 0:
                    wn -= 1
    return wn


def extract_selector(contours_raw, selector):
    """Straight-line subset of 3.6.1. Returns (code|None|'UNDETERMINED', msg).

    code None = unique candidate; TH004 = none; TH067 = tie that changes
    the vertex set.
    """
    contours = _norm_contours(contours_raw)
    if contours is None:
        return "UNDETERMINED", "malformed outline"
    if any(not on for c in contours for _, _, on in c):
        return ("UNDETERMINED",
                "curved (off-curve) outline: TH067 material identity "
                "not decided by this checker (U02)")
    vertical = selector.startswith("VerticalPair")
    # global vertex numbering in contour order
    edges = []   # dict: contour, verts(frozenset), avg, lo, hi (projection)
    base = 0
    for ci, contour in enumerate(contours):
        n = len(contour)
        if n < 2:
            base += n
            continue
        # raw chords, then merge collinear same-direction consecutive runs
        chords = []
        for i in range(n):
            x1, y1, _ = contour[i]
            x2, y2, _ = contour[(i + 1) % n]
            if x1 == x2 and y1 == y2:
                continue
            chords.append([base + i, base + (i + 1) % n, x1, y1, x2, y2])
        merged = []
        for ch in chords:
            if merged:
                p = merged[-1]
                # collinear, same direction, sharing the joint vertex
                d1 = (p[4] - p[2], p[5] - p[3])
                d2 = (ch[4] - ch[2], ch[5] - ch[3])
                if p[1] == ch[0] and d1[0] * d2[1] == d1[1] * d2[0] and \
                        d1[0] * d2[0] + d1[1] * d2[1] > 0:
                    p[1] = ch[1]
                    p[4], p[5] = ch[4], ch[5]
                    p.append(ch[1])
                    continue
            merged.append(ch[:])
        # cyclic merge across contour start/end
        if len(merged) > 1:
            first, last = merged[0], merged[-1]
            d1 = (last[4] - last[2], last[5] - last[3])
            d2 = (first[4] - first[2], first[5] - first[3])
            if last[1] == first[0] and d1[0] * d2[1] == d1[1] * d2[0] and \
                    d1[0] * d2[0] + d1[1] * d2[1] > 0:
                verts = [last[0], last[1]] + last[6:] + [first[1]] + first[6:]
                merged[0] = [last[0], first[1], last[2], last[3],
                             first[4], first[5]] + verts[2:]
                merged.pop()
        for ch in merged:
            x1, y1, x2, y2 = ch[2], ch[3], ch[4], ch[5]
            dx, dy = abs(x2 - x1), abs(y2 - y1)
            if vertical:
                if not (dy > 0 and dx <= dy / 4):
                    continue
                avg, lo, hi = (x1 + x2) / 2, min(y1, y2), max(y1, y2)
            else:
                if not (dx > 0 and dy <= dx / 4):
                    continue
                avg, lo, hi = (y1 + y2) / 2, min(x1, x2), max(x1, x2)
            verts = frozenset([ch[0], ch[1]] + ch[6:])
            edges.append({"contour": ci, "verts": verts, "avg": avg,
                          "lo": lo, "hi": hi, "seg": (x1, y1, x2, y2)})
        base += n
    # deduplicate identical candidates (3.6.1(1) last sentences)
    uniq = []
    for e in edges:
        if not any(e["contour"] == u["contour"] and e["verts"] == u["verts"]
                   and e["avg"] == u["avg"] and e["lo"] == u["lo"]
                   and e["hi"] == u["hi"] for u in uniq):
            uniq.append(e)
    edges = uniq

    def material_ok(low, high, olo, ohi):
        """Sample the overlap: midpoint between the edges must be filled
        (nonzero winding) for a majority of the overlap.  For straight
        axis-aligned stems this is exact; slanted/curved boundary cases
        are the undetermined residue (U02)."""
        if ohi <= olo:
            return False
        good = 0
        samples = 16
        for s in range(samples):
            u = olo + (ohi - olo) * Fraction(2 * s + 1, 2 * samples)
            def edge_value(e):
                x1, y1, x2, y2 = e["seg"]
                if vertical:
                    if y2 == y1:
                        return (x1 + x2) / 2
                    return x1 + (x2 - x1) * (u - y1) / (y2 - y1)
                if x2 == x1:
                    return (y1 + y2) / 2
                return y1 + (y2 - y1) * (u - x1) / (x2 - x1)
            v_lo, v_hi = edge_value(low), edge_value(high)
            mid = (v_lo + v_hi) / 2
            x, y = (mid, u) if vertical else (u, mid)
            if _winding(contours, x, y) != 0:
                good += 1
        return Fraction(good, samples) >= Fraction(1, 2) - Fraction(1, 10 ** 9)

    # pair formation: per low edge, nearest high edges only (3.6.1(5))
    pairs = []
    for low in edges:
        cands = []
        for high in edges:
            if high is low or high["avg"] <= low["avg"]:
                continue
            olo, ohi = max(low["lo"], high["lo"]), min(low["hi"], high["hi"])
            overlap = ohi - olo
            shorter = min(low["hi"] - low["lo"], high["hi"] - high["lo"])
            if shorter <= 0 or overlap * 2 < shorter:
                continue
            if not material_ok(low, high, olo, ohi):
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
    # merge same-contour pairs with both boundary averages equal (3.6.1(6))
    merged_pairs = []
    for p in pairs:
        found = None
        for q in merged_pairs:
            if q["low"]["contour"] == p["low"]["contour"] == \
                    q["high"]["contour"] == p["high"]["contour"] and \
                    q["low"]["avg"] == p["low"]["avg"] and \
                    q["high"]["avg"] == p["high"]["avg"]:
                found = q
                break
        if found is not None:
            found["verts"] |= p["verts"]
            found["overlap"] += p["overlap"]
        else:
            merged_pairs.append(dict(p))
    pairs = merged_pairs
    # identical physical pair = one candidate (3.6.1(7))
    dedup = []
    for p in pairs:
        if not any(p["verts"] == q["verts"] and p["center"] == q["center"]
                   for q in dedup):
            dedup.append(p)
    pairs = dedup

    if selector in ("VerticalPair.Leftmost", "VerticalPair.Rightmost"):
        if not pairs:
            return "TH004", "no vertical stem pair candidate"
        key = min(p["center"] for p in pairs) \
            if selector.endswith("Leftmost") else \
            max(p["center"] for p in pairs)
        tied = [p for p in pairs if p["center"] == key]
    elif selector == "HorizontalBar.Middle":
        ys = [y for c in contours for _, y, _ in c]
        if not ys:
            return "TH004", "empty outline"
        ymin, ymax = min(ys), max(ys)
        band_lo = ymin + (ymax - ymin) * Fraction(15, 100)
        band_hi = ymin + (ymax - ymin) * Fraction(85, 100)
        in_band = [p for p in pairs if band_lo <= p["center"] <= band_hi]
        if not in_band:
            return "TH004", "no horizontal bar candidate in middle band"
        best_overlap = max(p["overlap"] for p in in_band)
        cands = [p for p in in_band if p["overlap"] == best_overlap]
        centre = (ymin + ymax) / 2
        best_dist = min(abs(p["center"] - centre) for p in cands)
        tied = [p for p in cands if abs(p["center"] - centre) == best_dist]
    else:
        return "UNDETERMINED", f"selector {selector} not decided here"
    if len({p["verts"] for p in tied}) > 1:
        return "TH067", f"ambiguous {selector}: {len(tied)} tied candidates"
    return None, "unique candidate"


# --------------------------------------------------------------------------
# Public API
# --------------------------------------------------------------------------
def check(source, outline=None, base_storage=0):
    """source: bytes|str. outline: dict|None. base_storage: Modify offset."""
    lexer = Lexer(source)
    toks, lex_diags = lexer.run()
    if lex_diags:
        d = min(lex_diags, key=lambda d: (d.pos, d.code))
        return Result(False, d.code, d.pos, d.message, ())
    parser = Parser(toks)
    try:
        items = parser.parse_program()
    except SyntaxFailure as e:
        return Result(False, e.diag.code, e.diag.pos, e.diag.message, ())
    return Checker(items, outline, base_storage).run()


# --------------------------------------------------------------------------
# Self tests
# --------------------------------------------------------------------------
def _chain(n, root_call=True):
    fns = []
    for i in range(n):
        body = f"return f{i + 1}();" if i + 1 < n else "return 1;"
        fns.append(f"fn f{i}() -> int {{ {body} }}")
    prep = "prep { var x = f0(); }" if root_call else ""
    return prep + " fpgm { " + " ".join(fns) + " }"


def self_test():
    cases = []   # (name, source, outline, base_storage, accepted, code)

    def C(name, src, accepted, code, outline=None, base=0):
        cases.append((name, src, outline, base, accepted, code))

    # lexical boundaries
    C("bom-ok", b"\xef\xbb\xbfprep {}", True, None)
    C("bom-double", b"\xef\xbb\xbf\xef\xbb\xbfprep {}", False, "TH001")
    C("bom-mid", b"prep {}\xef\xbb\xbf", False, "TH001")
    C("invalid-utf8", b"prep { var x = 1; } \xff", False, "TH001")
    C("invalid-utf8-in-comment", b"// \xff\nprep {}", False, "TH001")
    C("lone-cr", b"prep {}\rprep {}", False, "TH001")
    C("crlf-ok", b"prep {}\r\n", True, None)
    C("unterminated-comment", "prep {} /* abc", False, "TH034")
    C("unterminated-comment-beats-later",
      "/* abc \xff", False, "TH034")  # str: \xff is a valid char here
    C("nested-comment", "/* /* */ */", False, "TH001")
    C("broken-0X", "prep { var x = 0X10; }", False, "TH001")
    C("broken-0x", "prep { var x = 0x; }", False, "TH001")
    C("broken-exp", "prep { var x = 1e3; }", False, "TH001")
    C("broken-underscore", "prep { var x = 1_000; }", False, "TH001")
    C("broken-ident", "prep { var x = 123abc; }", False, "TH001")
    C("hex-float", "prep { var x = 0x10.5; }", False, "TH001")
    C("float-bare", "prep { var x = 10.5; }", False, "TH029")
    C("float-funits", "prep { var x = 10.5.funits; }", False, "TH029")
    C("float-px2", "prep { var x = 10.5.px2; }", False, "TH029")
    C("float-px-ok", "prep { var x = 10.5.px; }", True, None)
    C("unit-space", "prep { var x = 10 .funits; }", False, "TH001")
    C("member-px_foo", "prep { var x = 10.px_foo; }", False, "TH059")
    C("member-foo", "prep { var x = 16.foo; }", False, "TH059")
    C("range-dots", "prep { var x = 0; for (var i = 0; i < 3; i += 1) "
      "{ x += 1; } } glyph(\"A\") { compute { var y = 1; } }", True, None)
    C("unterminated-string", 'glyph("A) {}', False, "TH001")
    C("bad-escape", r'glyph("A\r") {}', False, "TH001")
    C("bad-unicode-escape", r'glyph("\u{D800}") {}', False, "TH001")
    C("good-unicode-escape", r'glyph("\u{1F600}") {}', True, None)

    # unary-minus exception / overflow
    C("min-int", "prep { var x = -2147483648; }", True, None)
    C("min-int-space", "prep { var x = - 2147483648; }", True, None)
    C("min-int-hex", "prep { var x = -0x80000000; }", True, None)
    C("min-funits", "prep { var x = -2147483648.funits; }", True, None)
    C("min-px", "prep { var x = -33554432.0.px; }", True, None)
    C("plus-overflow", "prep { var x = +2147483648; }", False, "TH049")
    C("paren-overflow", "prep { var x = -(2147483648); }", False, "TH049")
    C("double-minus-overflow", "prep { var x = --2147483648; }", False, "TH049")
    C("plain-overflow", "prep { var x = 2147483648; }", False, "TH049")
    C("px-overflow", "prep { var x = 33554432.0.px; }", False, "TH049")
    C("max-ok", "prep { var x = 2147483647; }", True, None)

    # zero polymorphism / unit comparison
    for form in ("0", "00", "0x0", "0x00", "+0", "-0", "-0x0", "(0)",
                 "-(0)", "+(0)", "((0))"):
        C(f"zero-poly-{form}",
          f"prep {{ var a = 10.funits; var b = a == {form}; }}", True, None)
        C(f"zero-poly-left-{form}",
          f"prep {{ var a = 10.px; var b = {form} < a; }}", True, None)
    for form in ("--0", "-(-0)", "(((0)))", "(1 - 1)", "1", "5"):
        C(f"zero-nonpoly-{form}",
          f"prep {{ var a = 10.funits; var b = a == {form}; }}",
          False, "TH038")
    # unit-typed zero is a normal unit literal, not zero-polymorphic
    C("zero-unit-same", "prep { var b = 10.funits == 0.funits; }",
      True, None)
    C("zero-unit-diff", "prep { var b = 10.funits == 0.px; }",
      False, "TH023")
    C("zero-unit-diff2", "prep { var b = 10.funits == 0.0.px; }",
      False, "TH023")
    C("unit-vs-unit-diff", "prep { var b = 10.funits == 10.px; }",
      False, "TH023")
    C("unit-vs-unit-same", "prep { var b = 10.funits == 10.funits; }",
      True, None)
    C("bool-order", "prep { var b = true < false; }", False, "TH023")
    C("bool-eq-int", "prep { var b = true == 0; }", False, "TH023")
    C("bool-eq-bool", "prep { var b = true == false; }", True, None)
    C("zero-assign-unit", "prep { var a: funits = 0; }", False, "TH104")
    C("zero-assign-unit-lit", "prep { var a: funits = 0.funits; }",
      True, None)

    # recursion TH019
    C("recursion-direct",
      "fpgm { fn f() -> int { return f(); } }", False, "TH019")
    C("recursion-indirect-dead",
      "fpgm { fn f() -> int { return g(); } fn g() -> int { return f(); } }",
      False, "TH019")
    C("recursion-reachable",
      "prep { var x = f(); } fpgm { fn f() -> int { return f(); } }",
      False, "TH019")
    C("no-recursion-diamond",
      "prep { var x = f(); } fpgm { fn f() -> int { return g() + g(); } "
      "fn g() -> int { return 1; } }", True, None)
    C("member-call-no-edge",
      "glyph(\"A\") { compute { var x = 1; } }", True, None)

    # call depth 32/33
    C("depth-32", _chain(32), True, None)
    C("depth-33", _chain(33), False, "TH112")
    C("depth-33-dead", _chain(33, root_call=False), True, None)
    C("depth-1", _chain(1), True, None)

    # tape length / storage
    C("tape-max", "tape<int, 65534> a;", True, None)   # +slot0 = 65535
    C("tape-too-long", "tape<int, 65535> a;", False, "TH031")
    C("tape-zero", "tape<int, 0> a;", False, "TH031")
    C("tape-negative", "tape<int, -1> a;", False, "TH031")
    C("tape-dynamic", "prep { var n = 3; tape<int, n> a; }", False, "TH044")
    C("tape-wrong-type", "tape<int, 3.funits> a;", False, "TH104")
    C("tape-const-expr", "tape<int, 2 + 3> a;", True, None)
    C("storage-two-global", "tape<int, 40000> a; tape<int, 40000> b;",
      False, "TH101")
    C("storage-global-plus-one", "tape<int, 65534> a; tape<int, 1> b;",
      False, "TH101")
    C("storage-glyph-shared",
      "glyph(\"A\") { tape<int, 60000> a; } "
      "glyph(\"B\") { tape<int, 60000> b; }", True, None)
    C("storage-same-glyph-sum",
      "glyph(\"A\") { tape<int, 40000> a; tape<int, 40000> b; }",
      False, "TH101")
    C("storage-global-plus-glyph",
      "tape<int, 40000> a; glyph(\"A\") { tape<int, 40000> b; }",
      False, "TH101")
    C("storage-exact-65535", "tape<int, 65533> a; prep { var x = 1; }",
      True, None)   # 1 + 1 local + 65533 = 65535
    C("storage-offset-th113", "tape<int, 65534> a;", False, "TH113", base=2)
    C("storage-offset-exact", "tape<int, 65533> a;", True, None, base=2)

    # composite TH032
    C("composite-pure-ok",
      "glyph(\"A\") { compose(\"B\"); compute { var x = 1; } "
      "tape<int, 4> t; }", True, None)
    C("composite-selector",
      "glyph(\"A\") { compose(\"B\"); val p = VerticalPair.Leftmost; }",
      False, "TH032")
    C("composite-selector-before-compose",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; compose(\"B\"); }",
      False, "TH032")
    C("composite-raw-pt",
      "glyph(\"A\") { compose(\"B\"); compute { var x = raw_pt(0); } }",
      False, "TH032")
    C("composite-when",
      "glyph(\"A\") { compose(\"B\"); when (ppem) { in 8..16 => "
      "Baseline.ShiftY(1.px); } }", False, "TH032")
    C("composite-stab",
      "glyph(\"A\") { compose(\"B\"); stab { interval = 1.frames; } }",
      False, "TH032")
    C("simple-selector-no-outline",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", None, None)

    # TH067 straight-line outlines
    rect = {"contours": [[[0, 0], [100, 0], [100, 700], [0, 700]]]}
    C("selector-unique-rect",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", True, None,
      outline=rect)
    # two identical separate stems: Leftmost is unique (left stem),
    # but a third identical stem at same centre x in another contour ties
    two_stems = {"contours": [
        [[0, 0], [100, 0], [100, 700], [0, 700]],
        [[300, 0], [400, 0], [400, 700], [300, 700]]]}
    C("selector-two-stems-leftmost",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", True, None,
      outline=two_stems)
    tied_stems = {"contours": [
        [[0, 0], [100, 0], [100, 700], [0, 700]],
        [[0, 800], [100, 800], [100, 1500], [0, 1500]]]}
    C("selector-tied-stems-th067",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", False, "TH067",
      outline=tied_stems)
    flat = {"contours": [[[0, 0], [500, 0], [250, 700]]]}
    C("selector-none-th004",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", False, "TH004",
      outline=flat)
    h_shape = {"contours": [[[0,0],[100,0],[100,300],[400,300],[400,0],
                             [500,0],[500,700],[400,700],[400,400],
                             [100,400],[100,700],[0,700]]]}
    C("selector-middle-h",
      "glyph(\"A\") { val p = HorizontalBar.Middle; }", True, None,
      outline=h_shape)
    C("selector-leftmost-h",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", True, None,
      outline=h_shape)
    curved = {"contours": [[[0, 0], [50, 700, False], [100, 700], [100, 0]]]}
    C("selector-curved-undetermined",
      "glyph(\"A\") { val p = VerticalPair.Leftmost; }", None, None,
      outline=curved)

    failures = []
    for name, src, outline, base, exp_acc, exp_code in cases:
        r = check(src, outline=outline, base_storage=base)
        if r.accepted != exp_acc or r.code != exp_code:
            failures.append(f"{name}: expected accepted={exp_acc} "
                            f"code={exp_code}, got {r!r}")
    if failures:
        print(f"SELF-TEST FAILED ({len(failures)}/{len(cases)})")
        for f in failures:
            print(" ", f)
        return 1
    print(f"SELF-TEST OK ({len(cases)} cases)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("source", nargs="?", help="source file (default: stdin)")
    ap.add_argument("--outline", help="outline JSON file")
    ap.add_argument("--base-storage", type=int, default=0,
                    help="Modify Profile BaseStorage offset")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--undetermined", action="store_true",
                    help="print spec-undetermined points and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.undetermined:
        for u in UNDETERMINED_SPEC_POINTS:
            print(u)
        return 0
    data = open(args.source, "rb").read() if args.source \
        else sys.stdin.buffer.read()
    outline = json.load(open(args.outline)) if args.outline else None
    r = check(data, outline=outline, base_storage=args.base_storage)
    print(json.dumps({"accepted": r.accepted, "code": r.code,
                      "position": r.position, "message": r.message,
                      "undetermined": list(r.undetermined)},
                     ensure_ascii=False))
    return 0 if r.accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
