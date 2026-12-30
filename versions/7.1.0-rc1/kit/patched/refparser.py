"""TrueSharp rc64 reference lexer/checker (subset).

Scope is deliberately limited to the rules exercised by
test_refparser.py: lexical boundaries (spec draft 2.1-2.6), the
zero-polymorphism / unary-minus token rules (2.6.1, 3.4), diagnostic
ordering (7.1, 5.3 TH002/TH068), and the ConstExpr context table
(3.4.3). This is NOT a full TrueSharp parser, type checker, or
compiler, and passing these tests does not imply GA/freeze readiness.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

PHASES = ["lexical", "syntax", "name", "type", "geometry", "resource", "profile", "warning"]

# Default phase per diagnostic code (spec draft 7.1 table; subset).
CODE_PHASE = {}
for _c in ["TH001", "TH029", "TH034"]:
    CODE_PHASE[_c] = "lexical"
for _c in ["TH005", "TH010", "TH011", "TH018", "TH028", "TH033", "TH042", "TH050", "TH051", "TH057"]:
    CODE_PHASE[_c] = "name"
for _c in ["TH002", "TH004", "TH055", "TH062", "TH064", "TH067", "TH068",
           "TH075"]:  # TH075 registered in compiler179 (spec 3.6.1 item 11)
    CODE_PHASE[_c] = "geometry"
for _c in ["TH063", "TH101", "TH102", "TH105", "TH108", "TH109", "TH110", "TH111", "TH112", "TH115", "TH116"]:
    CODE_PHASE[_c] = "resource"
for _c in ["TH070", "TH071", "TH072", "TH073", "TH113"]:
    CODE_PHASE[_c] = "profile"
for _c in ["TH201", "TH202", "TH203", "TH206", "TH235", "TH237",
           "TH238",  # TH238 registered in 7.1 (spec 5.6.2(3)/7.1)
           "TH239"]:  # TH239 aggregate cap risk (compiler179, F5)
    CODE_PHASE[_c] = "warning"
# Everything else registered defaults to type/static-semantics phase.
for _n in range(1, 240):
    CODE_PHASE.setdefault(f"TH{_n:03d}", "type")

KEYWORDS = set(
    "advance default funits pair tape asm displacement glyph ppem tokens "
    "bool else if prep true break exceptions in px unsafe cast false "
    "inject_bytecode_glitch return val compose fn int rsb var compute for "
    "interval select when const fpgm kerning stab while continue frames "
    "lsb stepping metrics".split()
)

UNITS = (".funits", ".frames", ".px")
OPERATORS = [
    "<<=", ">>=", "==", "!=", "<=", ">=", "&&", "||", "+=", "-=", "*=",
    "/=", "%=", "&=", "|=", "^=", "=>", "..", "->", "<<", ">>",
    "+", "-", "*", "/", "%", "^", "&", "|", "~", "!", "<", ">", "=",
    "@", "(", ")", "{", "}", "[", "]", ";", ",", ".", ":",
]


@dataclass
class Diagnostic:
    code: str
    pos: int = 0            # byte offset of the construct head
    phase: str | None = None
    glyph: int | None = None  # glyph declaration order, for geometry rules
    # compiler178 F2: structured core detail for diagnostics
    # whose counterpart the checker knows exactly (TH068:
    # vertex/axis/other-constraint position).  Presentation
    # only; ordering, code and exit code never read it.
    detail: object = None

    def __post_init__(self):
        if self.phase is None:
            self.phase = CODE_PHASE.get(self.code, "type")

    @property
    def is_warning(self):
        return self.phase == "warning"


@dataclass
class Token:
    kind: str   # ident, keyword, int, funits, frames, px, string, op
    text: str
    pos: int    # byte offset
    value: object = None


class LexResult:
    def __init__(self, tokens, errors):
        self.tokens = tokens
        self.errors = errors  # list[Diagnostic], lexical phase

    @property
    def first_error(self):
        if not self.errors:
            return None
        return min(self.errors, key=lambda d: d.pos)


def _invalid_utf8_pos(data: bytes):
    try:
        data.decode("utf-8")
        return None
    except UnicodeDecodeError as e:
        return e.start


def lex(data: bytes) -> LexResult:
    """Lex the whole input, collecting lexical errors (spec 7.1 requires
    the lexical phase to run before syntax, so later lexical errors are
    reported before earlier syntax errors)."""
    errors: list[Diagnostic] = []
    tokens: list[Token] = []

    bad = _invalid_utf8_pos(data)
    if bad is not None:
        errors.append(Diagnostic("TH001", bad, "lexical"))
        # Continue on a lossy decode so positions stay byte-accurate enough
        # for the first-error decision; the invalid byte itself is first.
        text = data.decode("utf-8", errors="replace")
    else:
        text = data.decode("utf-8")

    # Byte offset of each character index.
    byte_pos = []
    b = 0
    for ch in text:
        byte_pos.append(b)
        b += len(ch.encode("utf-8", errors="replace"))
    byte_pos.append(b)

    i, n = 0, len(text)
    # BOM: exactly one, only at file head.
    if text.startswith("\ufeff"):
        i = 1
        if text.startswith("\ufeff", 1):
            errors.append(Diagnostic("TH001", byte_pos[1], "lexical"))
            i = 2

    while i < n:
        ch = text[i]
        pos = byte_pos[i]
        if ch == "\ufeff":
            errors.append(Diagnostic("TH001", pos, "lexical")); i += 1; continue
        if ch in " \t\n":
            i += 1; continue
        if ch == "\r":
            if text.startswith("\r\n", i):
                i += 2; continue
            errors.append(Diagnostic("TH001", pos, "lexical")); i += 1; continue
        if ch.isspace() or unicodedata.category(ch) == "Cc":
            errors.append(Diagnostic("TH001", pos, "lexical")); i += 1; continue
        # Comments.  Contents are not free-form (spec 2.1/2.2):
        # a non-head BOM, a lone CR, and control characters other
        # than tab/LF/CRLF are TH001 even inside a comment.
        if text.startswith("//", i) or text.startswith("/*", i):
            if text.startswith("//", i):
                j = text.find("\n", i)
                end = n if j < 0 else j
                nxt = end
            else:
                j = text.find("*/", i + 2)
                if j < 0:
                    errors.append(Diagnostic("TH034", pos, "lexical"))
                    end = nxt = n
                else:
                    end, nxt = j, j + 2
            k = i + 2
            while k < end:
                c = text[k]
                if c == "\r" and k + 1 <= end and k + 1 < n \
                        and text[k + 1] == "\n":
                    k += 2
                    continue
                if c == "\ufeff" or c == "\r" or (
                        unicodedata.category(c) == "Cc"
                        and c not in "\t\n"):
                    errors.append(
                        Diagnostic("TH001", byte_pos[k], "lexical"))
                k += 1
            i = nxt
            continue
        # String literal
        if ch == '"':
            j = i + 1
            ok = True
            while j < n and text[j] != '"':
                c = text[j]
                if c == "\\":
                    esc = text[j + 1:j + 2]
                    if esc in "nt\"\\":
                        j += 2; continue
                    if esc == "u" and text[j + 2:j + 3] == "{":
                        k = text.find("}", j + 3)
                        if k < 0:
                            ok = False; break
                        digits = text[j + 3:k]
                        if not (1 <= len(digits) <= 6) or not re.fullmatch(r"[0-9a-fA-F]+", digits):
                            errors.append(Diagnostic("TH001", byte_pos[j], "lexical")); ok = False
                        else:
                            v = int(digits, 16)
                            if v > 0x10FFFF or 0xD800 <= v <= 0xDFFF:
                                errors.append(Diagnostic("TH001", byte_pos[j], "lexical")); ok = False
                        j = k + 1; continue
                    errors.append(Diagnostic("TH001", byte_pos[j], "lexical")); ok = False
                    j += 2; continue
                if c in "\n\r\ufeff" or (unicodedata.category(c) == "Cc" and c != "\t"):
                    errors.append(Diagnostic("TH001", byte_pos[j], "lexical")); ok = False
                    j += 1; continue
                j += 1
            if j >= n:
                errors.append(Diagnostic("TH001", pos, "lexical"))
                i = n
            else:
                tokens.append(Token("string", text[i:j + 1], pos))
                i = j + 1
            continue
        # Numbers
        if ch.isdigit():
            tok, i2, err = _lex_number(text, i, byte_pos)
            if err:
                errors.append(err)
            if tok:
                tokens.append(tok)
            i = max(i2, i + 1)
            continue
        # Identifiers / keywords
        if ch.isalpha() and ch.isascii() or ch == "_":
            j = i
            while j < n and (text[j].isascii() and (text[j].isalnum() or text[j] == "_")):
                j += 1
            word = text[i:j]
            tokens.append(Token("keyword" if word in KEYWORDS else "ident", word, pos))
            i = j
            continue
        # Operators
        for op in OPERATORS:
            if text.startswith(op, i):
                tokens.append(Token("op", op, pos))
                i += len(op)
                break
        else:
            errors.append(Diagnostic("TH001", pos, "lexical"))
            i += 1
    return LexResult(tokens, errors)


def _lex_number(text, i, byte_pos):
    """Return (token|None, next_index, Diagnostic|None)."""
    n = len(text)
    pos = byte_pos[i]
    err = lambda code="TH001": Diagnostic(code, pos, "lexical")

    if text.startswith("0x", i) or text.startswith("0X", i):
        if text[i + 1] == "X":
            j = i + 2
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            return None, j, err()
        j = i + 2
        while j < n and text[j] in "0123456789abcdefABCDEF":
            j += 1
        if j == i + 2:
            return None, j, err()  # 0x with no digits
        value = int(text[i + 2:j], 16)
        return _number_tail(text, i, j, value, byte_pos, hex_=True)

    j = i
    while j < n and text[j].isdigit():
        j += 1
    intpart = text[i:j]
    # Identifier glued to number: 123abc, 1e3, 1_000
    if j < n and (text[j].isalpha() and text[j].isascii() or text[j] == "_"):
        k = j
        while k < n and (text[k].isascii() and (text[k].isalnum() or text[k] == "_")):
            k += 1
        return None, k, err()
    # Range operator: 10..20
    if text.startswith("..", j):
        return Token("int", intpart, pos, int(intpart)), j, None
    # FloatPrefix DecDigits "." DecDigits
    if j < n and text[j] == "." and j + 1 < n and text[j + 1].isdigit():
        k = j + 1
        while k < n and text[k].isdigit():
            k += 1
        frac = text[j + 1:k]
        # .px with identifier boundary -> PixelLiteral
        if text.startswith(".px", k) and not _ident_cont(text, k + 3):
            raw = _px_raw(intpart, frac)
            return Token("px", text[i:k + 3], pos, raw), k + 3, None
        # Spec 2.6.1 classification table: FloatPrefix with another
        # .unit/.ident (10.5.funits, 10.5.px2, 10.5.foo) or bare
        # (10.5) is TH029, but an identifier glued directly to the
        # fraction (10.5abc) and a trailing lone '.' (10.5.) are
        # broken numbers, TH001.
        if k < n and _ident_cont(text, k):
            end = k
            while end < n and _ident_cont(text, end):
                end += 1
            return None, end, err("TH001")
        end = k
        if end < n and text[end] == ".":
            m = end + 1
            while m < n and (text[m].isascii() and (text[m].isalnum() or text[m] == "_")):
                m += 1
            if m > end + 1 and not text[end + 1].isdigit():
                return None, m, err("TH029")
            return None, m, err("TH001")
        return None, end, err("TH029")
    return _number_tail(text, i, j, int(intpart), byte_pos, hex_=False)


def _ident_cont(text, i):
    return i < len(text) and text[i].isascii() and (text[i].isalnum() or text[i] == "_")


def _px_raw(intpart, frac):
    # Round half away from zero on exact decimal: value*64.
    num = int(intpart + frac) * 64
    den = 10 ** len(frac)
    return (2 * num + den) // (2 * den)


def _number_tail(text, i, j, value, byte_pos, hex_):
    n = len(text)
    pos = byte_pos[i]
    # Range operator after hex too: 0x10..0x20
    if text.startswith("..", j):
        return Token("int", text[i:j], pos, value), j, None
    if j < n and text[j] == ".":
        # Unit suffix with boundary?
        for unit in UNITS:
            if text.startswith(unit, j) and not _ident_cont(text, j + len(unit)):
                kind = unit[1:]
                raw = value * 64 if kind == "px" else value
                return Token(kind, text[i:j + len(unit)], pos, raw), j + len(unit), None
        nxt = text[j + 1:j + 2]
        if nxt.isdigit():
            # 0x10.5 / 0x10.5.px : hex fraction -> TH001
            k = j + 1
            while k < n and (text[k].isdigit() or text[k] == "."):
                k += 1
            if text.startswith("px", k):
                k += 2
            return None, k, Diagnostic("TH001", pos, "lexical")
        if nxt and (nxt.isalpha() and nxt.isascii() or nxt == "_"):
            # Member access split: IntLiteral '.' Ident (TH059 is a type
            # phase diagnostic, not lexical). Emit only the int token;
            # '.' and Ident are lexed by the main loop.
            return Token("int", text[i:j], pos, value), j, None
        # Lone '.' with nothing valid after it.
        if hex_:
            return None, j + 1, Diagnostic("TH001", pos, "lexical")
        return Token("int", text[i:j], pos, value), j, None
    if j < n and (text[j].isalpha() and text[j].isascii() or text[j] == "_"):
        k = j
        while k < n and (text[k].isascii() and (text[k].isalnum() or text[k] == "_")):
            k += 1
        return None, k, Diagnostic("TH001", pos, "lexical")
    return Token("int", text[i:j], pos, value), j, None


# ---------------------------------------------------------------- zero forms

def _expr_tokens(expr: str):
    r = lex(expr.encode("utf-8"))
    if r.errors:
        return None
    return r.tokens


def _is_zero_core(tok: Token) -> bool:
    if tok.kind != "int":
        return False
    t = tok.text
    if t.startswith("0x"):
        return set(t[2:]) == {"0"}
    return set(t) == {"0"}


def is_zero_polymorphic(expr: str) -> bool:
    """Spec 2.6.1 token-sequence rule."""
    toks = _expr_tokens(expr)
    if toks is None:
        return False
    texts = [t.text for t in toks]

    def core(tok_list):
        return len(tok_list) == 1 and _is_zero_core(tok_list[0])

    if core(toks):
        return True
    # sign + core
    if len(toks) == 2 and texts[0] in "+-" and core(toks[1:]):
        return True
    # ( core )  /  (( core ))
    if texts[:1] == ["("] and texts[-1:] == [")"]:
        inner = toks[1:-1]
        if core(inner):
            return True
        if [t.text for t in inner[:1]] == ["("] and [t.text for t in inner[-1:]] == [")"] \
                and core(inner[1:-1]):
            return True
    # sign + ( core )
    if len(toks) == 4 and texts[0] in "+-" and texts[1] == "(" \
            and texts[3] == ")" and core(toks[2:3]):
        return True
    return False


def check_unit_comparison(unit_type: str, other_expr: str, other_type: str = "int"):
    """unit vs scalar-int comparison: zero-polymorphic form is allowed,
    otherwise TH038. Unit vs different unit: TH023."""
    if other_type in ("funits", "px", "frames"):
        return None if other_type == unit_type else "TH023"
    if other_type == "int":
        return None if is_zero_polymorphic(other_expr) else "TH038"
    return "TH023"


def check_unit_assignment(unit_type: str, expr: str, expr_type: str = "int"):
    """Zero polymorphism does not apply to assignment/initialisation."""
    if expr_type == unit_type:
        return None
    return "TH104"


def literal_range_errors(toks):
    """TH049 positions for numeric literals outside the spec 2.6.1
    range, over a whole token stream.  A literal's (converted)
    value may reach 2147483648 only when the immediately preceding
    token is a unary '-'; every other literal is capped at
    2147483647.  This is a property of the literal token itself,
    so it applies in every context (declaration, argument,
    condition, binary operand, ...), not only where constant
    folding happens to produce an out-of-range result."""
    errors = []
    for i, t in enumerate(toks):
        if t.kind not in ("int", "funits", "frames", "px"):
            continue
        if abs(t.value) <= 2147483647:
            continue
        # Unary-minus exception: previous token '-' whose own
        # predecessor cannot end an operand (otherwise binary).
        if abs(t.value) == 2147483648 and i >= 1 \
                and toks[i - 1].text == "-":
            prev = toks[i - 2] if i >= 2 else None
            operand_end = prev is not None and (
                prev.kind in ("int", "funits", "frames", "px",
                              "string", "ident")
                or prev.text in (")", "]", "true", "false", "ppem"))
            if not operand_end:
                continue
        errors.append(Diagnostic("TH049", t.pos, "type"))
    return errors


def check_literal_range(expr: str):
    """Unary-minus exception / TH049 for a literal expression.
    Returns None if in range, else 'TH049' (or 'TH001'/'TH029' lexical)."""
    r = lex(expr.encode("utf-8"))
    if r.errors:
        return r.first_error.code
    toks = r.tokens
    if literal_range_errors(toks):
        return "TH049"
    # Sign/paren/literal only: also fold, so -(-2147483648) and
    # --2147483648 overflow even though the literal itself is
    # covered by the unary-minus exception.  (-2147483648) and
    # +(-2147483648) are in range.
    pos = [0]

    def parse():
        t = toks[pos[0]] if pos[0] < len(toks) else None
        if t is None:
            raise ValueError
        pos[0] += 1
        if t.text in ("-", "+"):
            v = parse()
            return -v if t.text == "-" else v
        if t.text == "(":
            v = parse()
            if pos[0] >= len(toks) or toks[pos[0]].text != ")":
                raise ValueError
            pos[0] += 1
            return v
        if t.kind in ("int", "funits", "frames", "px"):
            return t.value
        raise ValueError

    try:
        v = parse()
        if pos[0] != len(toks):
            return None  # not a plain literal expression; out of scope
    except (ValueError, RecursionError):
        return None
    return None if -2147483648 <= v <= 2147483647 else "TH049"


# ------------------------------------------------------- diagnostic ordering

def order_diagnostics(diags: list[Diagnostic]) -> list[Diagnostic]:
    """First fatal diagnostic wins; warnings only if no fatal (7.1).
    Geometry local priority: within one glyph TH068 beats TH002;
    across glyphs, glyph declaration order wins (5.3).
    Resource local priority: TH116 beats every other resource
    diagnostic regardless of position; TH116 diagnostics among
    themselves order by source position."""
    fatals = [d for d in diags if not d.is_warning]
    if not fatals:
        return sorted(diags, key=lambda d: (d.code, d.pos))
    # Suppress TH002 in any glyph that also has TH068.
    glyphs_with_068 = {d.glyph for d in fatals if d.code == "TH068" and d.glyph is not None}
    fatals = [d for d in fatals
              if not (d.code == "TH002" and d.glyph in glyphs_with_068)]

    def key(d):
        # Geometry diagnostics order by glyph first, then source
        # position, then code (7.1).  The only geometry local
        # priority is TH068 over TH002 in the same glyph (5.3),
        # implemented by the TH002 suppression above; it does not
        # promote TH068 over an earlier TH004/TH062/TH067.
        if d.phase == "geometry" and d.glyph is not None:
            return (PHASES.index(d.phase), d.glyph, 0, d.pos, d.code)
        # Resource diagnostics: TH116 before all other resource
        # codes, then source position (TH116 among themselves too).
        if d.phase == "resource":
            local = 0 if d.code == "TH116" else 1
            return (PHASES.index(d.phase), 0, local, d.pos, d.code)
        return (PHASES.index(d.phase), 0, 0, d.pos, d.code)

    return [min(fatals, key=key)]


def first_diagnostic(source: bytes, extra: list[Diagnostic] | None = None):
    """Lexical phase runs over the whole file before later phases."""
    r = lex(source)
    diags = list(r.errors) + list(extra or [])
    ordered = order_diagnostics(diags)
    return ordered[0] if ordered else None


# ------------------------------------------------------------- ConstExpr table

# context -> (expected types, constancy code, range check fn or None)
# Range fn(value, ctx) -> diagnostic code or None. ctx may carry
# contour_count for Contour[expr].
def _rng(lo, hi, code):
    return lambda v, ctx: code if not (lo <= v <= hi) else None


CONSTEXPR_TABLE = {
    "tokens.val":      ({"funits"}, "TH044", _rng(-32768, 32767, "TH063")),
    "tokens.const":    ({"int", "bool", "funits", "px", "frames"}, "TH044", None),
    "metrics.advance": ({"funits"}, "TH044", _rng(0, 65535, "TH063")),
    "metrics.lsb":     ({"funits"}, "TH044", _rng(-32768, 32767, "TH063")),
    "metrics.rsb":     ({"funits"}, "TH044", _rng(-32768, 32767, "TH063")),
    "kerning.pair":    ({"funits"}, "TH044", _rng(-32768, 32767, "TH063")),
    "compose.offset":  ({"funits"}, "TH041", _rng(-32768, 32767, "TH063")),
    "tape.length":     ({"int"}, "TH044",
                        lambda v, ctx: "TH031" if v <= 0 or v > 65534 else None),
    "contour.index":   ({"int"}, "TH044",
                        lambda v, ctx: "TH108" if not (0 <= v < ctx.get("contour_count", 0)) else None),
    "raw_pt.index":    ({"int"}, "TH044", None),
    "when.shift":      ({"px"}, "TH044", None),
    "stab.interval":   ({"frames"}, "TH044",
                        lambda v, ctx: "TH052" if v <= 0 else None),
    "stab.inject":     ({"bool"}, "TH044", None),
    "stab.displacement": ({"px"}, "TH044", None),
}


def check_constexpr(context, *, is_const, expr_type, value=None,
                    internal_error=None, context_forbidden=None, **ctx):
    """Priority: context/permission > internal error > constancy >
    expected type > range (3.4.3). Returns diagnostic code or None."""
    if context not in CONSTEXPR_TABLE:
        raise KeyError(f"not a ConstExpr context: {context}")
    expected, const_code, range_fn = CONSTEXPR_TABLE[context]
    if context_forbidden:
        return context_forbidden
    if internal_error:
        return internal_error
    if not is_const:
        return const_code
    if expr_type not in expected:
        return "TH104"
    if range_fn is not None and value is not None:
        return range_fn(value, ctx)
    return None


def check_stray_comment_close(source: bytes):
    """`/* /* */ */`: comment ends at first */, residue `*/` is a
    syntax-phase TH001 (2.3). Returns Diagnostic or None."""
    r = lex(source)
    if r.errors:
        return r.first_error
    texts = [t.text for t in r.tokens]
    for a, b in zip(r.tokens, r.tokens[1:]):
        if a.text == "*" and b.text == "/" and b.pos == a.pos + 1:
            return Diagnostic("TH001", a.pos, "syntax")
    return None
