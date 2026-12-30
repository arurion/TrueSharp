#!/usr/bin/env python3
"""TrueSharp rc64 minimal full-path compiler (reference-model scope).

Single pipeline integrating the previously separate reference checkers:

  lexical (refparser.lex, whole file first)
  -> syntax (full EBNF recursive-descent validation, TH001;
     then top-level declaration structure)
  -> name resolution (duplicate TH018 / undefined TH057 / recursion
     TH019 incl. dead functions, shadowing, member-call exclusion)
  -> type checking (unit zero-polymorphism TH038/TH023,
     assignment TH104/TH008/TH009, definite return TH020,
     expr-statement TH027, void/member/index typing,
     literal range TH049, unknown type TH051,
     geometric handle in prep/fpgm TH022 (glyph/compute var/tape TH054), ConstExpr tape TH031,
     empty-glyph side effect TH069)
  -> geometry (stage4 Checker: selector extraction TH004/TH067,
     composite TH032, constraint conflict TH068, DoF TH002)
  -> resource (entry-rooted depth TH112, Storage TH101, expression
     peak TH102, bytecode length TH111, shadow fixed-point allocation
     with asm WS[]/RS[] classification TH116; dead fns excluded)
  -> diagnostic ordering (refparser.order_diagnostics: phase order,
     TH068 suppresses TH002 in same glyph, warnings code order,
     warnings suppressed by any fatal)
  -> Phase generation (P2 AlignToGrid/ConstrainTo/Touch, P3 compute/
     asm/Shift, P4 when first-match, P5 InterpolateBetween, P6 IUP,
     P7 stab Discrete/glitch; source order kept within a phase)
  plus tokens/metrics/kerning ConstExpr evaluation and fpgm/prep
  scalar bytecode generation via tsc AST translation.

compile_entry is the single dispatch entry: profile='standalone'
(default) runs this pipeline; profile='modify' lazily delegates to
the Modify table synthesis in modify/ for every synthesis input
(source text, direct generate.Program, direct modify_proto.Payload;
file route and in-memory font route), byte-identical to calling
those routes directly (compiler127).  The synthesis implementation
stays in modify/ modules -- that module split is internal structure,
not an unintegrated route.  compile_entry_unified wraps either
profile in one EntryResult shape.

This is NOT a full TrueSharp compiler.
Unintegrated areas are listed in UNINTEGRATED.  That list is a
scope record only: it is not a diagnostic, compile_source does
not fail a program merely because the list is non-empty, and
the test scripts that print it as FAIL lines still exit 0 when
their cases pass.  Read it as "not implemented / not claimed",
never as a per-program verdict.
"""
from __future__ import annotations
import io, os, re, struct, sys, tempfile
from dataclasses import dataclass, field

_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)

import refparser
from refparser import Diagnostic, order_diagnostics
from stage2_cases import RECT, when_code
from stage4_cases import Checker, sel_pair, sel_bar, edge_of, \
    baseline_cap_pts
from vtlib import op, P, OP, pushb, pushw, PC32
from tsc import Comp as _TscComp, PCS, tz_fpgm
from tsc import may_leak_fns as _may_leak_fns
from tsc import scratch_demand as _tsc_scratch_demand
import vthelpers as _H
import ws_guard
import ins_estimate as _ins

# Type checking completeness (formerly UNINTEGRATED item 1) is
# closed on the safe side as of compiler127 system B, not by a
# completeness proof: the representative silent-pass sweep
# (normal user input; reports/compiler127-residual-b.md) found
# one remaining family -- a valid parenthesized geometric
# member chain followed by an index, (vp).Outer[0] /
# ((vp).Outer)[0] (and a call on the latter), silently dropped
# in value contexts -- now TH066/TH065 like the
# unparenthesized and constant-context forms.  What cannot be
# proven is recorded as known limitations (spec 3.9 and
# 5.7.6.4), not as an unintegrated area:
TYPE_CHECKING_LIMITATIONS = [
    'type checking exhaustiveness is not proven (token-scan '
    'based, probe-evidenced over the type-bearing contexts); '
    'an unknown subexpression in _infer relies on the '
    'name/geometry stages to diagnose it',
    'Modify direct generate.Program API unit checking is '
    'limited to annotated/anchored nodes by default: an '
    'unannotated, unanchored unit mismatch passes by design '
    'for legacy Programs; Program(strict_types=True) makes '
    'annotations mandatory and rejects raw (TH104).  The '
    'source route emits a typed AST and is re-checked '
    'downstream; strict_types is not a substitute for '
    'source type checking',
    'asm WS[]/RS[] whose slot is not statically known are '
    'not silently passed: known forbidden slots are TH116, '
    'unknown slots are rewritten to the spec 5.5.1 '
    'generation-time guard (forbidden landing is a defined '
    'no-op, out-of-range RS[] reads 0); the unit type of a '
    'value stored through raw asm / an unprovable WS[] '
    'provenance in the direct API is not tracked '
    '(spec 5.7.6.4)',
]

UNINTEGRATED = [
    # CLOSED (compiler127 system B): type checking
    # completeness, see TYPE_CHECKING_LIMITATIONS above and
    # spec 3.9.  The history of the inference widening
    # (rounds 3-12 K05: annotated/anchored checking, aliasing,
    # relational/disjunctive signatures, prep_call boundary)
    # remains in reports/k05-*.md and the round reports.
    # CLOSED (compiler127 system C): stab select=All / K06
    # total-instruction cap.  Completion beyond the FreeType 1M
    # cap is not claimed and never was achievable by generation
    # (executed instructions are O(P) by semantics); it is now
    # closed as a documented limitation, not an unintegrated
    # item: spec 5.6.2(3) fixes the compiler's whole obligation
    # as the TH238 warning (both profiles, direct API and
    # source route; warning not fatal because the cap is a
    # FreeType implementation limit and the estimate is
    # approximate).  compiler178 (F5) added per-execution-unit
    # aggregate estimation (ins_estimate: align/when/compute/
    # IUP, Modify kept instructions, other glyphs); compiler179
    # (F5) registered TH239 for aggregate over-cap units and
    # restored TH238 to the stab fragment alone, so the existing
    # code's meaning does not change; spec 7.2(2)
    # still states completion is not guaranteed (error band,
    # unknown loop/call upper bounds), and runtime truncation
    # (silent partial displacement under FT_LOAD_DEFAULT,
    # err=139 under FT_LOAD_PEDANTIC) is out of guarantee and
    # not normal completion.  Measured completion boundaries
    # and estimate fit remain recorded in stab_all_estimate
    # below and reports/round2-k06.md / round7 / round8.
    # CLOSED (compiler127 system A): Modify table synthesis
    # (former 3rd item). compile_entry(profile='modify') reaches every
    # synthesis input -- source text (round8), direct
    # generate.Program and direct modify_proto.Payload, on both
    # the file route and the in-memory font route -- by lazy
    # delegation, byte-identical to the direct modify/ routes,
    # and compile_entry_unified (compiler8) gives both profiles
    # one EntryResult shape.  The synthesis code itself remains
    # in modify/ (source.py + generate.py + modify_proto.py);
    # that is module structure, not a missing route, so it is
    # no longer listed here.  Stage functions inside modify/
    # (program_from_source, generate_payload, make_plan,
    # apply_modify) remain internal stages of those routes.
    # The round4 glyph instructionLength splice for
    # 32768..65535B simple/composite stays fixed in
    # modify_proto; fontTools TTFont readback of that range
    # remains unreliable (tooling limit, not a synthesis gap).
]

# FreeType TT_RunIns total-instruction cap: execution stops with
# err=139 (pedantic) once ins_counter exceeds this (measured
# count=1000001 at the stop, kit/patched/ftruncnt INSCNT).
STAB_ALL_INS_CAP = 1_000_000

def stab_all_estimate(points, stepping, interval, default_amp,
                      exc_intervals=()):
    """Estimated executed instructions of the canonical
    select=All stab fragment alone (K06 round 2), worst case
    over host time t (Continuous k>=2: r_t near k/2, where both
    lerp32 weights are large; r_t=0 is cheaper and does not
    warn on its own).

    Executed instructions are O(P) by semantics -- every point
    consumes two RNG advances and two displacements per field --
    so generation cannot be O(1) in executed count the way code
    size and Storage are.  Instead the cap is made a normative
    compile-time diagnostic: TH238 (warning) when this estimate
    exceeds STAB_ALL_INS_CAP.  Warning, not fatal: the cap is a
    FreeType implementation limit (spec 7.2(2) runtime stop),
    other rasterizers may complete, and partial displacement
    under FT_LOAD_DEFAULT is existing accepted behaviour;
    rejecting would break programs the spec only recommends
    moving to RandomSinglePoint (5.6.2(3)).

    Coefficients are fitted to ftruncnt INSCNT measurements of
    this generation (2026-12-18, reports/round2-k06.md;
    re-verified round7, reports/round7-k06.md; axis cost
    re-fitted compiler8 after the parity generation change,
    reports/compiler8-unintegrated.md):
    per axis/field advance+displacement ~2700 instructions at
    |amp| = 32 (schrage + signed_mod(u-1,|amp|+1) long
    divisions, plus parity by bit-strip + tdiv_pos fast-path
    halving instead of the former signed_mod(u,2) long
    division, which cost ~1030/axis/field; measured
    completion Discrete 138 -> 184 points, Continuous
    k=10 r=5: 54 -> 68, r=0: 68 -> 91, at the price of
    ~9.7KB (Discrete) / ~19.4KB (Continuous) more glyph
    bytecode from the unrolled parity columns), falling
    ~8 per bit of |amp| and faster above 2^27 (the modulus
    approaches u, so the tdiv_pos long division cheapens),
    ~1520 when the amplitude is 0 (modulus 1 fast path) or
    huge (modulus skipped); lerp32 per axis ~700 + 300*bitlen(k), plus
    ~1600 per bit above 25 (mod_mul_div halvings of a >2^25
    weight leave the tdiv_pos DIV fast path) -- this term is
    anchored at k ~ 1e9 and overestimates by up to ~15% of
    the fragment for mid-range k just above 2^25 (false
    warnings, the safe side; round7 dense-k sweep), while
    r_t = 0.4k/0.6k measured ~1-2% above r_t = k/2;
    ~5600 base per field (seed bitops, s/r division,
    declarations); exception selection ~6 per singleton
    interval and ~11 per range interval, per point (the old
    flat 20 overestimated many-interval cases by ~10% of the
    fragment; round7).  The estimate covers the stab
    fragment only: align/when/compute/IUP code in the same
    glyph adds on top via the aggregate estimate
    (ins_estimate, compiler178), so no warning is not a
    completion guarantee (spec 7.2(2); documented limitation,
    not an UNINTEGRATED item), and the fit is within a few
    percent of
    measured slopes outside the lerp mid-k band, not an
    exact count.  exc_intervals is a sequence of
    (lo, hi, amp, mask) point runs as resolved in
    _stab_fragment (mask None/'X'/'Y')."""
    def axis_cost(amp):
        if amp == 0 or abs(amp) >= 2147483647:
            return 1520
        bl = abs(amp).bit_length()
        return (2700 - 8 * (bl - 6)
                - 52 * max(0, bl - 27) ** 2)
    continuous = stepping == 'Continuous' and interval >= 2
    fields = 2 if continuous else 1
    lerp = 0
    if continuous:
        import math
        bl = max(1, int(interval).bit_length())
        lg = math.log2(max(1, int(interval)))
        lerp = 700 + 300 * bl
        if lg > 25:
            lerp += round(2050 * max(0.0, lg - 25.5)
                          + 900 * (lg - int(lg)))
    def point_cost(ax, ay):
        return fields * (axis_cost(ax) + axis_cost(ay)) \
            + (2 * lerp if continuous else 0)
    base_pt = point_cost(default_amp, default_amp)
    exc_sel = sum(6 if lo == hi else 11
                  for lo, hi, _amp, _mask in exc_intervals)
    total = 5600 * fields + points * (base_pt + exc_sel)
    for lo, hi, amp, mask in exc_intervals:
        ax = amp if mask in (None, 'X') else 0
        ay = amp if mask in (None, 'Y') else 0
        total += (hi - lo + 1) * (point_cost(ax, ay) - base_pt)
    return total

def strip_comments_preserve(text):
    """Blank out /* */ and // comments and string-literal contents,
    preserving length/positions for text-based when/generation
    scanning, so selector-looking text inside a comment or string
    is never misread as code (C05)."""
    out, i, n = list(text), 0, len(text)
    while i < n:
        if text[i] == '"':
            i += 1
            while i < n and text[i] != '"':
                step = 2 if text[i] == '\\' else 1
                for k in range(i, min(i + step, n)):
                    if out[k] != '\n':
                        out[k] = ' '
                i += step
            i += 1
        elif text.startswith('/*', i):
            j = text.find('*/', i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if out[k] != '\n':
                    out[k] = ' '
            i = j
        elif text.startswith('//', i):
            j = text.find('\n', i)
            j = n if j < 0 else j
            for k in range(i, j):
                out[k] = ' '
            i = j
        else:
            i += 1
    return ''.join(out)


KNOWN_TYPES = {'int', 'bool', 'funits', 'px', 'frames'}
# Spec 3.5 cast table: (target, inner) pairs beyond identity.
CAST_ALLOWED = {('px', 'funits'), ('funits', 'px'), ('px', 'int'),
                ('int', 'funits'), ('int', 'frames'), ('int', 'px'),
                ('funits', 'int'), ('frames', 'int'), ('int', 'bool'),
                ('bool', 'int')}
GEO_TYPES = {'Selector', 'PointRef', 'EdgeRef', 'StemPair',
             'VerticalStemPair', 'HorizontalStemPair', 'TokenRef'}
BUILTINS = {'raw_pt', 'cast'}
UNITS = ('funits', 'px', 'frames')
# Geometric handle hierarchy (spec draft 3.2.1): concrete -> supers.
# TokenRef is deliberately NOT a Selector subtype.
GEO_SUPERS = {
    'PointRef': {'PointRef', 'Selector'},
    'EdgeRef': {'EdgeRef', 'Selector'},
    'VerticalStemPair': {'VerticalStemPair', 'StemPair', 'Selector'},
    'HorizontalStemPair': {'HorizontalStemPair', 'StemPair', 'Selector'},
    'StemPair': {'StemPair', 'Selector'},
    'Selector': {'Selector'},
    'TokenRef': {'TokenRef'},
}
GEO_METHODS = {'AlignToGrid', 'ConstrainTo', 'InterpolateBetween',
               'Touch', 'Shift', 'ShiftX', 'ShiftY'}
GEO_MEMBERS = {'Outer', 'Inner', 'Left', 'Right', 'Top', 'Bottom',
               'Width', 'Height'}
# Spec draft 2.5.2 protected identifiers: declaring any of these as
# var/val/tape/fn/param is TH011 (tokens-block names are exempt).
PROTECTED = {
    'Render', 'PreserveNativeOutlines',
    'Selector', 'PointRef', 'EdgeRef', 'StemPair', 'VerticalStemPair',
    'HorizontalStemPair', 'TokenRef',
    'VerticalPair', 'HorizontalBar', 'Contour', 'Baseline', 'CapHeight',
    'Width', 'Height', 'Extremes', 'Leftmost', 'Rightmost', 'Middle',
    'Outer', 'Inner', 'Top', 'Bottom', 'Left', 'Right', 'length',
    'AlignToGrid', 'ConstrainTo', 'InterpolateBetween', 'Touch',
    'Shift', 'ShiftX', 'ShiftY', 'RandomSinglePoint', 'All',
    'Discrete',
    'Continuous', 'IgnoreDof', 'RawPoints', 'AllowStackGlitch',
    'AllowCorruptor', 'raw_pt', 'Tokens', 'void',
}
# Built-in topology selector bases (spec 2.5.2): the only
# protected identifiers that head a geometric reference.  Every
# other protected identifier is a member/method/flag/enum/type
# name and is not a value (spec 3.7 name classification).
SELECTOR_BASES = {'VerticalPair', 'HorizontalBar', 'Contour',
                  'Baseline', 'CapHeight'}
# Identifiers that are never variable uses in a body scan.
_NON_USE = PROTECTED | BUILTINS | {
    'ppem', 'true', 'false', 'in', 'select', 'interval', 'exceptions',
    'stepping', 'inject_bytecode_glitch', 'displacement', 'compose',
    'advance', 'lsb', 'rsb', 'pair',
}


def _geo_subtype(concrete, static):
    return static in GEO_SUPERS.get(concrete, set())


UNSAFE_FLAGS = {'IgnoreDof', 'RawPoints', 'AllowStackGlitch',
                'AllowCorruptor'}


def _decode_glyph_name(raw):
    """String-literal content -> glyph name (spec 2.6.2 escapes).

    Glyph identity elsewhere in this compiler is the raw literal
    content; decoding is used only where the spec defines the name
    itself (Unicode mapping 5.2.5, post name/length 5.2.7)."""
    out, i = [], 0
    while i < len(raw):
        if raw[i] == '\\' and i + 1 < len(raw):
            c = raw[i + 1]
            if c == 'u' and i + 2 < len(raw) and raw[i + 2] == '{':
                j = raw.find('}', i + 3)
                if j > 0:
                    try:
                        out.append(chr(int(raw[i + 3:j], 16)))
                        i = j + 1
                        continue
                    except (ValueError, OverflowError):
                        pass
            out.append({'n': '\n', 't': '\t'}.get(c, c))
            i += 2
        else:
            out.append(raw[i])
            i += 1
    return ''.join(out)


def _post_name(name):
    """post Format 2.0 normalization (spec 5.2.7)."""
    allowed = set('abcdefghijklmnopqrstuvwxyz'
                  'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-')
    if name and all(c in allowed for c in name):
        return name
    if len(name) == 1:
        c = ord(name)
        return f'uni{c:04X}' if c <= 0xFFFF else f'u{c:05X}'
    parts, cur = [], ''
    for ch in name:
        if ch in allowed:
            cur += ch
        else:
            if cur:
                parts.append(cur)
                cur = ''
            c = ord(ch)
            parts.append(f'uni{c:04X}' if c <= 0xFFFF
                         else f'u{c:05X}')
    if cur:
        parts.append(cur)
    return '_'.join(parts)


def _generated_post_name(raw):
    """Stored post name fullfont.make derives from a raw declared
    name (compiler115).  This mirrors fullfont's _post_safe with
    the codepoint _synthesize_tables passes (ord(raw) for a
    single character, else None); it is not the spec 5.2.7
    normalization above.  A multi-character name containing a
    non-latin-1 character folds each non-ASCII character to
    _XXXX (e.g. the two-kana name folds to _3042_3044, where
    the spec form is uni3042_uni3044), and a latin-1 name is
    stored as written.  The stored form itself is unchanged
    (normal-input bytes stay put); _glyph_decl_stage only
    rejects declarations whose stored names would collide and
    be silently renamed with a .2 suffix by fullfont.make."""
    try:
        raw.encode('latin-1')
        if len(raw) <= 63:
            return raw
    except (UnicodeEncodeError, AttributeError):
        pass
    if len(raw) == 1:
        c = ord(raw)
        return f'uni{c:04X}' if c <= 0xFFFF else f'u{c:05X}'
    folded = ''.join(
        ch if ord(ch) < 128 else '_%04X' % ord(ch) for ch in raw)
    return folded[:63] or 'glyph'


_AGL_CACHE = None


def _unicode_of_glyph(name):
    """Codepoint a glyph name maps to (spec 5.2.5): a single
    character (except the U+FFFF cmap sentinel), else its AGL 2.0
    mapping, else None (development glyph, no cmap entry)."""
    global _AGL_CACHE
    if len(name) == 1:
        return ord(name) if ord(name) != 0xFFFF else None
    if _AGL_CACHE is None:
        try:
            from fontTools.agl import AGL2UV
            _AGL_CACHE = dict(AGL2UV)
        except Exception:
            _AGL_CACHE = {'acute': 0x00B4}
    return _AGL_CACHE.get(name)


@dataclass
class Result:
    ok: bool
    diagnostics: list = field(default_factory=list)      # ordered, reported
    all_diagnostics: list = field(default_factory=list)  # collected pre-order
    bytecode: dict = field(default_factory=dict)         # glyph name -> bytes
    phase_trace: dict = field(default_factory=dict)      # glyph name -> [phases]
    resource: dict = field(default_factory=dict)
    stages_run: list = field(default_factory=list)
    cvt: list = field(default_factory=list)          # tokens val values
    tokens: dict = field(default_factory=dict)       # name -> (kind,value,type)
    metrics: dict = field(default_factory=dict)      # glyph -> advance/lsb/rsb
    kerning: list = field(default_factory=list)      # (left,right,value)
    fpgm_bytecode: bytes = b''
    prep_bytecode: bytes = b''
    stab: dict = field(default_factory=dict)         # glyph -> property dict
    tables: dict = field(default_factory=dict)       # tag -> raw bytes
    font_bytes: bytes = b''                          # Standalone sfnt
    asm_effects: list = field(default_factory=list)  # (net,peak,known)
    # glyph -> alias name -> dict(static, concrete, axis, origin, kind);
    # axis/origin/concrete survive val alias, annotation and upcast
    # (spec draft 3.6.1 origin-metadata rule).
    geo_handles: dict = field(default_factory=dict)
    render: dict = field(default_factory=dict)   # Render params + gasp
    preserve_glyphs: list = field(default_factory=list)

    @property
    def codes(self):
        return [d.code for d in self.diagnostics]


@dataclass
class Fn:
    name: str; params: list; body: list; pos: int
    calls: list = field(default_factory=list)
    locals: list = field(default_factory=list)
    tapes: list = field(default_factory=list)


def _brace_span(toks, i):
    """toks[i].text=='{'; index just past matching '}' or None."""
    depth = 0
    while i < len(toks):
        if toks[i].text == '{':
            depth += 1
        elif toks[i].text == '}':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return None


# ---------- full EBNF syntax validation (spec draft ch.4) ----------
# Recursive-descent check of every EBNF production over the lexed
# token stream, run as the syntax stage before the structural
# parse().  Any mismatch is TH001 at the offending token.  Semantic
# restrictions that the EBNF deliberately admits (tape in fn ->
# TH045, when in prep -> TH022, unknown type -> TH051, ...) stay
# with the later stages; this layer only decides grammaticality.
# Top-level TapeDecl/VariableDecl are admitted per the prose
# top-level-declaration rules (3.7/5.5.1); the EBNF lists them.

class _SyntaxError(Exception):
    def __init__(self, pos):
        self.pos = pos


_ASSIGN_OPS = {'=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=',
               '<<=', '>>='}
_BIN_PREC = {'||': 1, '&&': 2, '|': 3, '^': 4, '&': 5,
             '==': 6, '!=': 6, '<': 7, '<=': 7, '>': 7, '>=': 7,
             '<<': 8, '>>': 8, '+': 9, '-': 9,
             '*': 10, '/': 10, '%': 10}
_LITERAL_KINDS = {'int', 'funits', 'frames', 'px'}


class _Grammar:
    def __init__(self, toks):
        self.toks = list(toks)
        self.i = 0
        self.expr_stmts = []   # (start, end) pure ExprStmt/ForUpdate
        self.assigns = []      # (lvalue_start, lvalue_end, op_pos)

    # -- token helpers --
    def peek(self, ahead=0):
        j = self.i + ahead
        return self.toks[j] if j < len(self.toks) else None

    def text(self, ahead=0):
        t = self.peek(ahead)
        return t.text if t else None

    def err(self):
        t = self.peek() or (self.toks[-1] if self.toks else None)
        raise _SyntaxError(t.pos if t else 0)

    def accept(self, text):
        if self.text() == text:
            self.i += 1
            return True
        return False

    def expect(self, text):
        if not self.accept(text):
            self.err()

    def expect_ident(self):
        t = self.peek()
        if t is None or t.kind != 'ident':
            self.err()
        self.i += 1
        return t

    def expect_string(self):
        t = self.peek()
        if t is None or t.kind != 'string':
            self.err()
        self.i += 1

    def expect_gt(self):
        # '>>' splitting rule (4.3): split the token into two
        # '>' tokens, consume the first for the inner construct,
        # and leave the second for the outer terminator.  The
        # resulting stream stays angle-balanced for later stages.
        if self.accept('>'):
            return
        t = self.peek()
        if t is not None and t.text == '>>':
            self.toks[self.i:self.i + 1] = [
                type(t)(t.kind, '>', t.pos, t.value),
                type(t)(t.kind, '>', t.pos + 1, t.value)]
            self.i += 1
            return
        self.err()

    # -- program / top level --
    def program(self):
        while self.peek() is not None:
            self.top_level()

    def top_level(self):
        t = self.text()
        if t == '[':
            self.attribute()
        elif t == 'tokens':
            self.i += 1; self.expect('{')
            while not self.accept('}'):
                if self.text() not in ('val', 'const'):
                    self.err()
                self.i += 1
                self.expect_ident(); self.expect('=')
                self.expr(); self.expect(';')
        elif t == 'metrics':
            self.i += 1; self.expect('('); self.expect_string()
            self.expect(')'); self.expect('{')
            while not self.accept('}'):
                if self.text() not in ('advance', 'lsb', 'rsb'):
                    self.err()
                self.i += 1; self.expect('=')
                self.expr(); self.expect(';')
        elif t == 'kerning':
            self.i += 1; self.expect('{')
            while not self.accept('}'):
                self.expect('pair'); self.expect('(')
                self.expect_string(); self.expect(',')
                self.expect_string(); self.expect(')')
                self.expect('=>'); self.expr(); self.expect(';')
        elif t == 'prep':
            self.i += 1; self.block()
        elif t == 'fpgm':
            self.i += 1; self.expect('{')
            while not self.accept('}'):
                self.function_decl()
        elif t == 'tape':
            self.tape_decl()
        elif t in ('var', 'val'):
            self.variable_decl()
        elif t in ('unsafe', 'glyph'):
            self.glyph_decl()
        else:
            self.err()

    def attribute(self):
        # [Render(...)] or [PreserveNativeOutlines] glyph...
        self.expect('[')
        name = self.expect_ident().text
        if name == 'PreserveNativeOutlines':
            self.expect(']')
            self.glyph_decl()
            return
        if name != 'Render':
            self.err()
        self.expect('(')
        if not self.accept(')'):
            while True:
                self.expect_ident(); self.expect('=')
                self.literal()
                if self.accept(','):
                    continue
                self.expect(')')
                break
        self.expect(']')

    def literal(self):
        t = self.peek()
        if t is not None and (t.kind in _LITERAL_KINDS
                              or t.text in ('true', 'false')):
            self.i += 1
            return
        self.err()

    def function_decl(self):
        self.expect('fn')
        self.expect_ident()
        self.expect('(')
        if not self.accept(')'):
            while True:
                self.expect_ident(); self.expect(':')
                self.type_name()
                if self.accept(','):
                    continue
                self.expect(')')
                break
        if self.accept('->'):
            self.type_name()
        self.block()

    def glyph_decl(self):
        if self.accept('unsafe'):
            self.unsafe_flags_opt()
        self.expect('glyph')
        self.expect('('); self.expect_string(); self.expect(')')
        self.expect('{')
        while not self.accept('}'):
            self.glyph_member()

    def unsafe_flags_opt(self):
        if not self.accept('('):
            return
        self.expect_ident()
        while self.text() in (',', '|'):
            self.i += 1
            self.expect_ident()
        self.expect(')')

    # -- members / statements --
    def block(self):
        self.expect('{')
        while not self.accept('}'):
            self.compute_member()

    def glyph_member(self):
        t = self.text()
        if t in ('var', 'val'):
            self.variable_decl()
        elif t == 'tape':
            self.tape_decl()
        elif t == 'compose':
            self.i += 1; self.expect('(')
            while True:
                self.expect_string()
                if self.accept('@'):
                    self.expect('('); self.expr(); self.expect(',')
                    self.expr(); self.expect(')')
                if self.accept(','):
                    continue
                break
            self.expect(')'); self.expect(';')
        elif t == 'compute':
            self.i += 1; self.block()
        elif t == 'when':
            self.when_block()
        elif t == 'unsafe':
            self.unsafe_block()
        elif t == 'stab':
            self.stab_block()
        elif t == 'asm':
            self.asm_block()
        elif t in ('if', 'while', 'for', 'break', 'continue',
                   'return'):
            self.compute_stmt()
        else:
            self.assign_or_expr_stmt()

    def compute_member(self):
        t = self.text()
        if t == 'tape':
            self.tape_decl()
        elif t in ('var', 'val'):
            self.variable_decl()
        elif t == 'stab':
            self.stab_block()
        elif t == 'when':
            self.when_block()
        elif t == 'asm':
            self.asm_block()
        else:
            self.compute_stmt()

    def unsafe_member(self):
        t = self.text()
        if t == 'stab':
            self.stab_block()
        elif t == 'when':
            self.when_block()
        elif t == 'asm':
            self.asm_block()
        elif t == 'tape':
            self.tape_decl()
        elif t in ('var', 'val'):
            self.variable_decl()
        else:
            self.compute_stmt()

    def compute_stmt(self):
        t = self.text()
        if t == 'if':
            self.i += 1; self.expect('('); self.expr(); self.expect(')')
            self.block()
            if self.accept('else'):
                if self.text() == 'if':
                    self.compute_stmt()
                else:
                    self.block()
        elif t == 'while':
            self.i += 1; self.expect('('); self.expr(); self.expect(')')
            self.block()
        elif t == 'for':
            self.i += 1; self.expect('(')
            if self.text() != ';':
                if self.text() in ('var', 'val'):
                    self.variable_decl_no_semi()
                else:
                    self.assign_expr()
            self.expect(';')
            if self.text() != ';':
                self.expr()
            self.expect(';')
            if self.text() != ')':
                self.assign_or_expr(stmt=True)
            self.expect(')')
            self.block()
        elif t in ('break', 'continue'):
            self.i += 1; self.expect(';')
        elif t == 'return':
            self.i += 1
            if self.text() != ';':
                self.expr()
            self.expect(';')
        elif t == 'unsafe':
            self.unsafe_block()
        elif t == '{':
            self.block()
        else:
            self.assign_or_expr_stmt()

    def unsafe_block(self):
        self.expect('unsafe')
        self.unsafe_flags_opt()
        self.expect('{')
        while not self.accept('}'):
            self.unsafe_member()

    def assign_expr(self):
        start = self.i
        self.postfix_expr()
        if self.text() not in _ASSIGN_OPS:
            self.err()
        self.assigns.append((start, self.i, self.peek().pos))
        self.i += 1
        self.expr()

    def assign_or_expr(self, stmt=False):
        save = self.i
        try:
            self.postfix_expr()
        except _SyntaxError:
            self.i = save
            self.expr()
            if stmt:
                self.expr_stmts.append((save, self.i))
            return
        if self.text() in _ASSIGN_OPS:
            self.assigns.append((save, self.i, self.peek().pos))
            self.i += 1
            self.expr()
            return
        self.i = save
        self.expr()
        if stmt:
            self.expr_stmts.append((save, self.i))

    def assign_or_expr_stmt(self):
        self.assign_or_expr(stmt=True)
        self.expect(';')

    def variable_decl(self):
        self.variable_decl_no_semi()
        self.expect(';')

    def variable_decl_no_semi(self):
        if self.text() not in ('var', 'val'):
            self.err()
        self.i += 1
        self.expect_ident()
        if self.accept(':'):
            self.type_name()
        self.expect('=')
        self.expr()

    def tape_decl(self):
        self.expect('tape')
        self.expect('<')
        self.type_name()
        self.expect(',')
        self.expr(no_gt=True)
        self.expect_gt()
        self.expect_ident()
        self.expect(';')

    def type_name(self):
        t = self.text()
        if t in ('int', 'bool', 'funits', 'px', 'frames'):
            self.i += 1
        elif t == 'tape':
            self.i += 1
            if self.accept('<'):
                self.type_name()
                self.expect(',')
                self.expr(no_gt=True)
                self.expect_gt()
        else:
            self.expect_ident()

    # -- when / stab / asm --
    def when_block(self):
        self.expect('when'); self.expect('('); self.expect('ppem')
        self.expect(')'); self.expect('{')
        while not self.accept('}'):
            self.match_range()
            self.expect('=>')
            if self.accept('{'):
                while not self.accept('}'):
                    self.postfix_expr(); self.expect(';')
            else:
                self.postfix_expr()
            if self.text() in (',', ';'):
                self.i += 1

    def match_range(self):
        if self.accept('in'):
            self.int_literal(); self.expect('..'); self.int_literal()
        elif self.text() in ('<', '<=', '>', '>=', '=='):
            self.i += 1
            self.int_literal()
        else:
            self.err()

    def int_literal(self):
        t = self.peek()
        if t is None or t.kind != 'int':
            self.err()
        self.i += 1

    def stab_block(self):
        self.expect('stab'); self.expect('{')
        while not self.accept('}'):
            t = self.text()
            if t in ('interval', 'inject_bytecode_glitch'):
                self.i += 1; self.expect('=')
                self.expr(); self.expect(';')
            elif t in ('select', 'stepping'):
                self.i += 1; self.expect('=')
                self.expect_ident(); self.expect(';')
            elif t == 'displacement':
                self.i += 1; self.expect('{')
                while not self.accept('}'):
                    d = self.text()
                    if d == 'default':
                        self.i += 1; self.expect('=')
                        self.expr(); self.expect(';')
                    elif d == 'exceptions':
                        self.i += 1; self.expect('=')
                        self.expect('{')
                        if not self.accept('}'):
                            while True:
                                self.postfix_expr(); self.expect('=>')
                                self.expr()
                                if self.accept(','):
                                    if self.accept('}'):
                                        break
                                    continue
                                self.expect('}')
                                break
                        self.expect(';')
                    else:
                        self.err()
            else:
                self.err()

    def asm_block(self):
        self.expect('asm'); self.expect('{')
        while not self.accept('}'):
            t = self.peek()
            # asm keywords are relaxed to identifiers (4.4)
            if t is None or t.kind not in ('ident', 'keyword'):
                self.err()
            self.i += 1
            if self.accept('['):
                if self.text() != ']':
                    self.int_literal()
                self.expect(']')
            if self.text() == '-' or (self.peek() is not None
                                      and self.peek().kind == 'int'):
                while True:
                    self.accept('-')
                    self.int_literal()
                    if self.accept(','):
                        continue
                    break
            self.expect(';')

    # -- expressions --
    def expr(self, min_prec=1, no_gt=False):
        self.unary_expr()
        while True:
            op = self.text()
            prec = _BIN_PREC.get(op)
            if prec is None or prec < min_prec:
                return
            if no_gt and op in ('>', '>>'):
                return
            self.i += 1
            self.expr(prec + 1, no_gt=no_gt)

    def unary_expr(self):
        t = self.text()
        if t in ('+', '-', '!', '~'):
            self.i += 1
            self.unary_expr()
        elif t == 'cast':
            self.i += 1; self.expect('<')
            self.type_name()
            self.expect_gt()
            self.expect('('); self.expr(); self.expect(')')
        else:
            self.postfix_expr()

    def postfix_expr(self):
        self.primary_expr()
        while True:
            if self.accept('.'):
                self.expect_ident()
            elif self.accept('['):
                self.expr(); self.expect(']')
            elif self.accept('('):
                if not self.accept(')'):
                    while True:
                        self.expr()
                        if self.accept(','):
                            continue
                        self.expect(')')
                        break
            else:
                return

    def primary_expr(self):
        t = self.peek()
        if t is None:
            self.err()
        if t.kind in _LITERAL_KINDS or t.text in ('true', 'false',
                                                  'ppem'):
            self.i += 1
        elif t.kind == 'ident':
            self.i += 1
        elif t.text == '(':
            self.i += 1
            self.expr()
            self.expect(')')
        else:
            self.err()


def validate_grammar(toks):
    """Return (error_pos|None, grammar) for the EBNF syntax stage."""
    g = _Grammar(toks)
    try:
        g.program()
    except _SyntaxError as e:
        return e.pos, g
    except RecursionError:
        return (toks[0].pos if toks else 0), g
    return None, g


class _FullComp(_TscComp):
    """tsc Comp + raw asm / expr-pop / void-return / ppem / rcvt / cast.

    Slot allocation is plan-driven (Compiler._allocation_plan): every
    variable/tape/scratch slot is preassigned in canonical region
    order, so generation cannot silently extend Storage beyond the
    accounted total.  An unplanned name allocates past the plan and
    is recorded in ``unplanned`` so accounting can FAIL loudly.
    """
    slot_map = None        # (scope, name) -> slot
    tape_map = None        # (scope, name) -> (base, N); 'global' scope
    scratch_pools = None   # scope -> (base, size)
    unplanned = None
    shift_handler = None   # (stmt, scope) -> bytes, set per glyph

    def slot(s, scope, name):
        if s.slot_map is not None:
            for key in ((scope, name), ('main', name)):
                if key in s.slot_map:
                    return s.slot_map[key]
            s.unplanned.append((scope, name))
        return super().slot(scope, name)

    def _scratch_pool(s, sc):
        # MayLeakAsm operand spills draw from the same planned
        # pool (and _scratch_depth discipline) as call-arg spills.
        if s.scratch_pools is None:
            return None
        return s.scratch_pools.get(sc, (0, 0))

    def _scratch_overflow(s, sc):
        s.unplanned.append((sc, 'scratch'))

    def _tape(s, scope, name):
        if s.tape_map is not None:
            for key in ((scope, name), ('global', name)):
                if key in s.tape_map:
                    return s.tape_map[key]
            s.unplanned.append((scope, 'tape:' + name))
        return s.tapes[name]

    def tape_init_at(s, name, N, base):
        """Zero-init code for a tape at a planned base (no allocation)."""
        from tsc import TZ0
        c = b''
        if N <= 16:
            for i in range(N):
                c += PCS(base + i) + pushb([0]) + op('WS')
        else:
            c += PCS(base); q = N // 16
            for j in range(12):
                if (q >> j) & 1:
                    c += PCS(TZ0 + j) + op('CALL')
            c += (op('DUP') + pushb([0]) + op('WS') + pushb([1])
                  + op('ADD')) * (N % 16) + op('POP')
        return c

    @staticmethod
    def _clamp(N, unsafe):
        # Safe canonical clamp column (spec 3.3); lexical unsafe
        # omits it entirely (clamped_idx = idx, 7.2(6) undefined
        # out of range).  The flag rides on the AST node from
        # _scalar_stmts, so a callee never inherits caller unsafe.
        if unsafe:
            return b''
        return pushb([0]) + op('MAX') + PCS(N - 1) + op('MIN')

    def E(s, e, sc):
        if e[0] == 'tread':
            base, N = s._tape(sc, e[1])
            return s.E(e[2], sc) + s._clamp(
                N, len(e) > 3 and e[3]) + PCS(base) + op('ADD') \
                + op('RS')
        if e[0] == 'call' and s.scratch_pools is not None:
            # Left-to-right arg evaluation with spill slots drawn from
            # the context's planned scratch pool (stack discipline:
            # nested calls use deeper pool slots, released on return).
            name, args = e[1], e[2]
            if len(args) <= 1:
                return b''.join(s.E(a, sc) for a in args) \
                    + PCS(s.fid[name]) + op('CALL')
            base, size = s.scratch_pools.get(sc, (0, 0))
            depth = getattr(s, '_scratch_depth', None)
            if depth is None:
                depth = s._scratch_depth = {}
            d0 = depth.get(sc, 0)
            if d0 + len(args) - 1 > size:
                s.unplanned.append((sc, 'scratch'))
            scratch, code = [], b''
            for a in args[:-1]:
                # arg i is evaluated while only the i previous spills
                # are live; its own spill slot is taken afterwards.
                depth[sc] = d0 + len(scratch)
                slot = base + d0 + len(scratch)
                scratch.append(slot)
                code += s.E(a, sc) + PCS(slot) + op('SWAP') + op('WS')
            depth[sc] = d0 + len(scratch)
            code += s.E(args[-1], sc)
            depth[sc] = d0
            for slot in reversed(scratch):
                code += PCS(slot) + op('RS')
            return code + PCS(s.fid[name]) + op('CALL')
        if e[0] == 'hcall':  # shared helper: args pushed in order
            # (MayLeakAsm arg after the first: spill/reload column,
            # tsc.Comp._hcall_code; internal hcalls unchanged)
            return s._hcall_code(_H.FID[e[1]], e[2], sc)
        if e[0] == 'ppem':
            return op('MPPEM')
        if e[0] == 'rcvt':
            return PCS(e[1]) + op('RCVT')
        if e[0] == 'cast2':
            # ('cast2', target, inner, inner_type); dispatch on the
            # spec 3.5 table, not on the target alone.
            target, inner = e[1], e[2]
            ity = e[3] if len(e) > 3 else None
            if (target, ity) == ('px', 'funits') or \
                    (ity is None and target == 'px'):
                return s.E(('cast', 'cpx', inner), sc)
            if (target, ity) == ('funits', 'px') or \
                    (ity is None and target == 'funits'):
                return s.E(('cast', 'cfu', inner), sc)
            if (target, ity) == ('px', 'int'):
                return s.E(('cast', 'cpxi', inner), sc)
            if (target, ity) == ('int', 'px'):
                return s.E(('cast', 'cinp', inner), sc)
            if (target, ity) == ('bool', 'int'):
                return s.E(inner, sc) + op('DUP') + op('IF') + op('POP') + \
                    pushb([1]) + op('ELSE') + pushb([0]) + op('EIF')
            return s.E(inner, sc)   # identity / reinterpretation
        return super().E(e, sc)
    def _binop_tail(s, o):
        """Operator code with A (old value) and B (rhs) stacked."""
        return s._bin_tail(o)
    def S(s, st, sc, loop):
        if st[0] == 'twrite':
            base, N = s._tape(sc, st[1])
            return [s._tape_write(
                st, sc, base,
                s._clamp(N, len(st) > 4 and st[4]))]
        if st[0] == 'tcompound':
            # E07 order (idx once -> old -> rhs -> combine ->
            # store) with the 5.5.1 MayLeakAsm s_addr/s_old
            # spill columns; see tsc.Comp._tape_compound.
            base, N = s._tape(sc, st[1])
            return [s._tape_compound(
                st, sc, base,
                s._clamp(N, len(st) > 5 and st[5]))]
        if st[0] == 'shift':
            # Phase 3 dynamic displacement, in source order within
            # the scalar statement stream (C07 interleave): the
            # handler resolves the receiver against the glyph's
            # contours/aliases and evaluates the argument once.
            if s.shift_handler is None:
                raise ValueError('shift outside glyph')
            return [s.shift_handler(st, sc)]
        if st[0] == 'raw':
            return [st[1]]
        if st[0] == 'exprpop':
            return [s.E(st[1], sc) + op('POP')]
        if st[0] == 'returnvoid':
            return [('jmp', '__ret__')]
        if st[0] == 'tape':
            return []
        return super().S(st, sc, loop)
    asm_fns = frozenset()
    def compile_fn(s, name):
        if name not in s.asm_fns:
            return super().compile_fn(name)
        # Direct-asm fn: RestoreDefaultGS at entry (after arg spill,
        # stack empty) and at the shared return label (return value
        # stays under the restore pushes, net stack effect 0).
        f = s.fns[name]; sc = name
        code = b''
        for p in f['params']:
            code += PCS(s.slot(sc, p)) + op('SWAP') + op('WS')
        items = [restore_default_gs()] + s.B(f['body'], sc, None) \
            + [('label', '__ret__'), restore_default_gs()]
        body = s.assemble(items)
        return PCS(s.fid[name]) + op('FDEF') + code + body + op('ENDF')


def restore_default_gs():
    """42-byte RestoreDefaultGS (spec draft 5.3(3)/5.5.3(8))."""
    seq = [op('SVTCA1'), bytes([0x18]), op('FLIPON')]  # RTG, FLIPON
    for val, name in ((1, 'SZPS'), (1, 'SLOOP'), (9, 'SDB'),
                      (3, 'SDS'), (64, 'SMD'), (68, 'SCVTCI'),
                      (0, 'SSWCI'), (0, 'SSW'), (0, 'SRP0'),
                      (0, 'SRP1'), (0, 'SRP2'), (0, 'SCANCTRL'),
                      (0, 'SCANTYPE')):
        seq.append(pushb([val]) + op(name))
    out = b''.join(seq)
    assert len(out) == 42, len(out)
    return out


def preserve_scan_seq():
    """7-byte SCANCTRL/SCANTYPE re-issue (spec draft 5.3.1(2))."""
    return pushw([0x07FF]) + op('SCANCTRL') + pushb([4]) + op('SCANTYPE')


class Compiler:
    def __init__(self, src: str, contours=None, asm_call_unknown=False,
                 known_glyph_names=None, selector_band=20,
                 cap_ref=None, entry_states=None):
        self.src = src
        # Modify Profile: existing FDEFs occupy the low function IDs
        # (BaseFDEF offset), so an absolute asm CALL/LOOPCALL target
        # cannot be identified with a standalone shared helper.  Its
        # stack effect is MayLeakAsm-unknown; the profile phase then
        # rejects the absolute reference itself (TH073).
        self.asm_call_unknown = asm_call_unknown
        # Proven asm entry state per context (compiler38):
        # entry_states maps 'glyph'/'prep'/'fn' to True when the
        # generation path proves the initial GS (loop=1,
        # ZP=[1,1,1], round=RTG) at that context's head, False
        # when it does not.  Standalone proves all three (VM
        # initial GS at prep, prep-exit RestoreDefaultGS or the
        # VM initial GS at glyph Phase 3, entry RestoreDefaultGS
        # in a direct-asm fn; spec 5.2 initial state).  Modify
        # depends on the component modes (keep-append GS_INIT,
        # replace from the VM initial GS, kept existing prep
        # proving nothing), so modify/source derives the map
        # from the config; a Modify caller that passes nothing
        # gets only the fn entry (entry RestoreDefaultGS in the
        # generated FDEF) and unknown glyph/prep entries.
        if entry_states is None:
            entry_states = {'glyph': not asm_call_unknown,
                            'prep': not asm_call_unknown,
                            'fn': True}
        # compiler41: a proven prep/fn entry also proves
        # RP0/RP1/RP2 = 0 (VM initial GS / GS_INIT before the
        # added prep, entry RestoreDefaultGS in a direct-asm
        # fn; spec 5.2 initial state), so those contexts start
        # from the reset state.  A proven glyph entry does
        # not: Phase 1/2 geometry runs before the Phase 3
        # scalar stream and sets RP through MDAP/MDRP/MIRP,
        # so the glyph RP entry stays unknown (INIT) -- but
        # a valid glyph point, or still the initial 0, so
        # compiler82 does not diagnose it under a glyph-zone
        # register.  compiler83: an unproven glyph entry
        # (Modify replace over a kept existing prep, or over
        # a keep-append prep whose generated part is empty,
        # so no GS_INIT / restore intervenes) proves no such
        # thing: the kept prep may leave RP0/RP1/RP2 at any
        # value (measured: SRP2=100 in the kept prep, an
        # IgnoreDof glyph with no geometry, and SHP[0] under
        # SZP1=1 emitted for a 16-point glyph).  That entry
        # therefore starts from ENTRY_UNKNOWN, whose RP
        # components carry the entry-unknown marker, and a
        # glyph-zone indirect reference through an RP the
        # program has not set since then stops as TH025
        # (zone0_rp_ref).  An unproven prep/fn entry keeps
        # the plain UNKNOWN state: a Modify prep-keep source
        # prep is not emitted (TH073 in the profile phase)
        # and the generated fn entry always restores, so
        # those entrances stay a residual rather than a new
        # rejection of non-emitted code.
        self.entry_states = {
            ctx: ((self._ASM_STATE_INIT if ctx == 'glyph'
                   else self._ASM_STATE_RESET)
                  if entry_states.get(ctx)
                  else self._ASM_STATE_ENTRY_UNKNOWN
                  if ctx == 'glyph'
                  else self._ASM_STATE_UNKNOWN)
            for ctx in ('glyph', 'prep', 'fn')}
        # Proven entry stack depth per context (compiler84):
        # DEPTH reads the physical stack, so its exact value
        # is the tracked depth only where the entry depth is
        # proven -- Standalone prep/glyph (VM initial empty
        # stack, balanced generated phases) and a Modify
        # replace prep/glyph (modify/source passes the
        # 'depth' map).  A fn entry never proves it (the
        # caller's expression operands sit below the frame:
        # measured, a fn DEPTH used as an SHC contour was
        # proven 0 while an expression call site left depth
        # 2, so contour 2 was emitted for a one-contour
        # glyph), and neither does a Modify keep-append
        # prep/glyph, whose kept prefix may leave any
        # residual under the GS_INIT (GS proof is not stack
        # proof).  There DEPTH is the interval
        # [tracked depth, unproven] instead of a constant
        # (the raw-column lower bound of compiler43), so
        # every downstream interval proof (contour TH108,
        # point TH025, zone TH109, CVT TH105, RP, loop /
        # delta count and CINDEX/MINDEX TH115, WS/RS slot
        # classification) sees the unproven upper end; a
        # CLEAR on every path through the block restores
        # the exact depth for the rest of that block, and
        # since compiler90 that proof also carries to a
        # following block every reaching path passes the
        # CLEAR block to reach (same structure path or
        # entering if/else only, and no plain call between
        # other than to a transitively asm-free fn since
        # compiler91, or an if/else merge whose both
        # branches end in such a block since compiler92;
        # see _asm_depth_carryover).
        depth_map = entry_states.get('depth') or {}
        self.depth_exact = {
            ctx: bool(depth_map.get(
                ctx, not asm_call_unknown
                if ctx in ('glyph', 'prep') else False))
            for ctx in ('glyph', 'prep', 'fn')}
        # Modify Profile: glyph names that exist in the input font
        # (post names and cmap characters) resolve kerning /
        # metrics / compose component references even without a
        # glyph declaration (spec 5.7.3); TH033/TH042/TH028 fire
        # only for names in neither the source nor the font.
        # Standalone passes nothing: declared glyphs + .notdef.
        self.known_glyph_names = set(known_glyph_names or ())
        # Selector extraction parameters (spec 3.6.1 item 9, K04):
        # Baseline/CapHeight band half-width in funits (Standalone
        # UPEM 2048 -> 20; Modify passes selector_band(upem)) and
        # the CapHeight reference y0 when the caller knows the font
        # ('H' expanded ymax, else head.yMax).  None keeps the
        # declared-glyph derivation in _cap_height_ref.
        self.selector_band = selector_band
        self.cap_ref_override = cap_ref
        # contours: dict glyph-name -> contours, list aligned with glyph
        # declarations, or None (RECT for every glyph).
        self.contours = contours
        self.diags: list[Diagnostic] = []
        self.fns: dict[str, Fn] = {}
        self.glyphs = []       # (name, body_toks, decl_text, pos)
        self.entries = []      # (label, body_toks) prep/glyph/compute
        self.top_tapes = []
        self.top_tape_decls = []  # (name, length, name_pos, elem)
        self.top_tape_spans = []  # (span, tape_pos), scope revalidation
        # No flat name->type table: resolution is _var_type_at
        # (scoped decl, else prep/top global) (K05-3/K05-4).
        self._global_var_types = {}  # prep/top root scalar -> type
        self.has_asm = False
        self.token_defs = {}      # name -> dict(kind,value,type,pos,index)
        self.token_order = []
        self.metrics_raw = {}     # glyph -> {prop:(expr_toks,pos)}
        self.kerning_raw = []     # (left,right,expr_toks,pos)
        self.seen_blocks = set()
        self.glyph_flags = []     # parallel to glyphs: unsafe flag set
        self.glyph_unsafe = []    # parallel: unsafe modifier present
        self._tape_occ = 0        # tape declaration occurrence counter
        self.fn_ret = {}
        self.stab_info = {}
        # F5: glyph name -> stab All fragment estimate (int),
        # glyph name -> aggregate instruction estimate dict.
        self._stab_ins = {}
        self._glyph_ins = {}
        self._scalar = None       # (Comp, prep_code, glyph_phase3 dict)
        self.fn_param_types = {}
        # No flat tape name->elem table: scoped resolution is
        # _tape_elem_type over _tape_type_decls (K05-4).
        self._tape_type_decls = {}  # name -> [(decl_pos, elem, until)]
        self.geo_bindings = []  # per glyph alias bindings w/ scope
        self.asm_effects = []
        self.asm_peak = 0
        # (ctx, glyph_index, fn_name) -> residual stack depth
        # after sequential composition of that context's asm
        # blocks (K06 round7).  A balanced program has 0
        # everywhere (a nonzero residual is TH115); the depth
        # is still tracked so later fragments in the same
        # glyph (Phase 4 when batches) are peak-accounted on
        # top of d_cur instead of at entry depth 0.
        self._asm_residual = {}
        # (ctx, gi, fn) -> asm loop/ZP state tracking record
        # (compiler30): proven (loop, zp) exit state of the
        # preceding asm block in the context, its structure
        # path/span/body, and structure-entry states for else
        # siblings.  See stab_asm_stage.
        self._asm_state = {}
        # (ctx, gi, fn) -> [(asm_pos, residual_after), ...] in
        # source order, so expression/tape floors in the same
        # context compose on the residual depth at their own
        # position, not entry depth 0 or the final residual
        # (K06 round8 peak uniformity).
        self._asm_timeline = {}
        # (ctx, gi, fn) -> max absolute asm peak in the context
        # (fn internal peak composition, K06 round9).
        self._asm_peak_by_key = {}
        # (context, fn_name, pos, glyph_index, slot|None, seq) per
        # asm WS[] write / RS[] read; slot None = statically unknown
        # (dynamic).  seq preserves analysis order within one asm
        # block (pos is the block head).  Classified against the
        # shadow fixed-point allocation in resource_stage (TH116).
        self.asm_ws_writes = []
        self.asm_rs_reads = []
        self._asm_access_seq = 0
        # (ctx, fn_name, required twilight points) per asm block,
        # for TH109 in resource_stage.
        self._asm_zone0 = []
        # (ctx, fn_name, required CVT entries) per asm block
        # (compiler46): a constant / bounded-dynamic CVT index
        # in asm (RCVT/WCVTP/WCVTF/MIAP/MIRP/DELTAC) needs
        # that many cvt entries, like a Zone 0 point needs
        # twilight points; formerly only token entries were
        # emitted, so e.g. RCVT[100] with no tokens was
        # accepted into a font with no cvt table at all.
        self._asm_cvt = []
        # (ctx, fn_name, pos, glyph_index) per asm block with a
        # CVT index whose interval cannot be proven inside
        # [0, allocatable entries) (compiler74): a negative
        # constant, a lower end below / not proven at 0, or an
        # unproven upper end.  Padding cannot cover such an
        # index, so resource_stage diagnoses TH105 for the
        # reachable ones (a dead function's asm is not emitted
        # and does not diagnose, as for the requirement above).
        self._asm_cvt_bad = []
        # (ctx, fn_name, pos, glyph_index) per asm block with a
        # Zone 0 point whose interval cannot be proven inside
        # [0, 65534] (compiler77 direct references, compiler78
        # indirect RP references): a negative constant, a lower
        # end below / not proven at 0, or an unproven upper end
        # (an unknown entry RP included).  No twilight
        # allocation can cover such a point, so resource_stage
        # diagnoses TH109 for the reachable ones (a dead
        # function's asm is not emitted and does not diagnose,
        # as for the requirement above).
        self._asm_zone0_bad = []
        # (ctx, fn_name, pos, glyph_index) per asm block with a
        # zone-number operand (SZP0/SZP1/SZP2/SZPS or the SHZ
        # zone to shift) whose interval cannot be proven
        # inside [0, 1] (compiler79): zones are only 0
        # (twilight) and 1 (glyph), and any other SZP value
        # is an error in the instruction set, so a constant
        # 2 / -1, an unbounded MPPEM, or a lower-unproven
        # MIN(MPS, 1) cannot be covered by counting the
        # unknown zone as twilight for later references --
        # the zone selection itself is invalid at runtime.
        # resource_stage diagnoses TH109 for the reachable
        # ones (the existing zone/twilight diagnostic, as
        # for _asm_zone0_bad above; a dead function's asm
        # is not emitted and does not diagnose).
        self._asm_zone_bad = []
        # (ctx, fn_name, pos, glyph_index, refs) per asm block
        # containing SHC, refs being (lower, bound, zp2) per
        # popped contour number (compiler80): the valid range
        # is context-dependent -- contour 0 only in the
        # twilight zone (its points form the single contour
        # 0), [0, contour_count) in the glyph zone, and no
        # glyph contour at all in prep, where zone 1 has no
        # outline -- so the interval and the proven ZP2 are
        # recorded here and resource_stage decides against
        # the contour count of every execution context that
        # can reach the block (the glyph itself, prep, or
        # every entry context calling the function).  Formerly
        # the contour number was not checked at all, so a
        # constant 100 / -1, an unbounded MPPEM, or a
        # lower-unproven MIN(MPS, 0) was accepted and emitted
        # in a one-contour glyph.  resource_stage diagnoses
        # the unproven ones as TH108, the existing contour
        # index diagnostic (a dead function's asm is not
        # emitted and does not diagnose).
        self._asm_contour_refs = []
        # (ctx, fn_name, pos, glyph_index, refs) per asm block
        # containing a point reference (direct, compiler81,
        # indirect through RP0/RP1/RP2, compiler82, or
        # through an unproven-entry RP under a register
        # proven 1, compiler83) whose
        # zone register is proven 1 (glyph zone) or unknown,
        # refs being (lower, bound, zp) per point:
        # the valid range is context-dependent --
        # [0, outline points + 4 phantom points) in the glyph
        # zone, no glyph-zone point at all in prep, and an
        # unknown zone must additionally fit the twilight
        # range -- so the interval and the proven zone are
        # recorded here and resource_stage decides against
        # the point count of every execution context that can
        # reach the block, as for _asm_contour_refs above.
        # Formerly only the Zone 0 side was checked
        # (compiler77/78), so a constant 100 / -1, an
        # unbounded MPPEM, or a lower-unproven
        # MIN(MPS, 7) was accepted and emitted as a glyph-zone
        # point of a four-point glyph, and an RP the
        # program set to 8 / 100 / -1 / MPPEM was likewise
        # accepted through SHP/IP/ALIGNRP/
        # MDRP/MIRP/MSIRP/SHC/SHZ, as was an entry RP over
        # kept Modify code that the kept prep could leave
        # out of range (compiler83; a proven-entry RP is
        # still not recorded).  resource_stage diagnoses
        # the unproven ones as TH025, the existing index-out-of-
        # bounds diagnostic (a dead function's asm is not
        # emitted and does not diagnose).
        self._asm_point_refs = []
        self._plan = None
        self._plan_base_cache = {}
        self._ctx_spans = []      # (lo,hi,code) context-priority spans
        self._globals = None
        self.geo_envs = []        # per glyph: name -> handle dict
        # No flat alias table: resolution is the scoped
        # _geo_env_at over geo_bindings (K05-2/K05-4).
        self.token_envs = []      # per glyph: name -> token name
        # [Render(...)] defaults (spec 4.1.1): omitted attribute ->
        # all gasp flags true; present -> unspecified params false.
        self.render = {'GridFit': True, 'Grayscale': True,
                       'SymmetricGridFit': True, 'ClearType': True,
                       'PreserveClearTypeV40': False}
        self.render_seen = False
        self.glyph_preserve = []  # parallel to glyphs

    def diag(self, code, pos=0, glyph=None):
        self.diags.append(Diagnostic(code, pos, glyph=glyph))

    # ---------- syntax: top-level structure ----------
    def parse(self, toks):
        i = 0
        pending_preserve = False
        while i < len(toks):
            t = toks[i]
            if t.text == '[':
                # Attribute: [Render(...)] top-level, or
                # [PreserveNativeOutlines] before a glyph decl.
                if i + 1 >= len(toks):
                    self.diag('TH001', t.pos); return False
                aname = toks[i + 1].text
                if aname == 'PreserveNativeOutlines':
                    if pending_preserve or i + 2 >= len(toks) \
                            or toks[i + 2].text != ']':
                        self.diag('TH001', t.pos); return False
                    pending_preserve = True
                    i += 3
                    continue
                if aname != 'Render':
                    self.diag('TH001', t.pos); return False
                if self.render_seen:
                    self.diag('TH039', t.pos)
                j = i + 2
                if j >= len(toks) or toks[j].text != '(':
                    self.diag('TH001', t.pos); return False
                params, seen_p = {}, set()
                j += 1
                while j < len(toks) and toks[j].text != ')':
                    pname = toks[j].text
                    if pname in seen_p or pname not in (
                            'GridFit', 'Grayscale', 'SymmetricGridFit',
                            'ClearType', 'PreserveClearTypeV40'):
                        self.diag('TH030', toks[j].pos)
                    seen_p.add(pname)
                    if j + 2 >= len(toks) or toks[j + 1].text != '=':
                        self.diag('TH001', toks[j].pos); return False
                    v = toks[j + 2].text
                    if v not in ('true', 'false'):
                        self.diag('TH030', toks[j + 2].pos)
                    else:
                        params[pname] = (v == 'true')
                    j += 3
                    if j < len(toks) and toks[j].text == ',':
                        j += 1
                    elif j < len(toks) and toks[j].text != ')':
                        self.diag('TH001', toks[j].pos); return False
                if j + 1 >= len(toks) or toks[j + 1].text != ']':
                    self.diag('TH001', t.pos); return False
                if not self.render_seen:
                    self.render = {k: params.get(k, False)
                                   for k in self.render}
                self.render_seen = True
                i = j + 2
                continue
            if pending_preserve and t.text not in ('unsafe', 'glyph'):
                self.diag('TH001', t.pos); return False
            if t.text in ('fpgm', 'prep', 'tokens', 'kerning'):
                if t.text in self.seen_blocks:
                    self.diag('TH050', t.pos)
                self.seen_blocks.add(t.text)
            if t.text == 'tokens':
                if i + 1 >= len(toks) or toks[i + 1].text != '{':
                    self.diag('TH001', t.pos); return False
                end = _brace_span(toks, i + 1)
                if end is None:
                    self.diag('TH001', t.pos); return False
                j = i + 2
                while j < end - 1:
                    if toks[j].text not in ('val', 'const') or j + 2 >= end \
                            or toks[j + 2].text != '=':
                        self.diag('TH001', toks[j].pos); return False
                    kind, name, pos = toks[j].text, toks[j + 1].text, toks[j + 1].pos
                    k, depth = j + 3, 0
                    while k < end and not (depth == 0 and toks[k].text == ';'):
                        depth += (toks[k].text in '([{') - (toks[k].text in ')]}')
                        k += 1
                    if name in self.token_defs:
                        self.diag('TH011', pos)
                    else:
                        self.token_defs[name] = dict(kind=kind, expr=toks[j + 3:k],
                                                     pos=pos, value=None,
                                                     type=None, index=None)
                        self.token_order.append(name)
                    j = k + 1
                i = end
            elif t.text == 'metrics':
                # metrics ( "Name" ) { advance = Expr; ... }
                if i + 3 >= len(toks) or toks[i + 1].text != '(' \
                        or toks[i + 2].kind != 'string' or toks[i + 3].text != ')':
                    self.diag('TH001', t.pos); return False
                gname = toks[i + 2].text.strip('"')
                if i + 4 >= len(toks) or toks[i + 4].text != '{':
                    self.diag('TH001', t.pos); return False
                end = _brace_span(toks, i + 4)
                if end is None:
                    self.diag('TH001', t.pos); return False
                if gname in self.metrics_raw:
                    self.diag('TH050', t.pos)
                    props = self.metrics_raw[gname]
                else:
                    props = self.metrics_raw[gname] = {}
                j = i + 5
                while j < end - 1:
                    prop = toks[j].text
                    if prop not in ('advance', 'lsb', 'rsb') \
                            or j + 1 >= end or toks[j + 1].text != '=':
                        self.diag('TH001', toks[j].pos); return False
                    k, depth = j + 2, 0
                    while k < end and not (depth == 0 and toks[k].text == ';'):
                        depth += (toks[k].text in '([{') - (toks[k].text in ')]}')
                        k += 1
                    if prop in props:
                        self.diag('TH050', toks[j].pos)
                    else:
                        props[prop] = (toks[j + 2:k], toks[j].pos)
                    j = k + 1
                i = end
            elif t.text == 'kerning':
                if i + 1 >= len(toks) or toks[i + 1].text != '{':
                    self.diag('TH001', t.pos); return False
                end = _brace_span(toks, i + 1)
                if end is None:
                    self.diag('TH001', t.pos); return False
                j = i + 2
                seen_pairs = {(a, b) for a, b, _e, _p in self.kerning_raw}
                while j < end - 1:
                    if toks[j].text != 'pair' or j + 5 >= end \
                            or toks[j + 1].text != '(' \
                            or toks[j + 2].kind != 'string' \
                            or toks[j + 3].text != ',' \
                            or toks[j + 4].kind != 'string' \
                            or toks[j + 5].text != ')' \
                            or j + 6 >= end or toks[j + 6].text != '=>':
                        self.diag('TH001', toks[j].pos); return False
                    a = toks[j + 2].text.strip('"')
                    b = toks[j + 4].text.strip('"')
                    k, depth = j + 7, 0
                    while k < end and not (depth == 0 and toks[k].text == ';'):
                        depth += (toks[k].text in '([{') - (toks[k].text in ')]}')
                        k += 1
                    if (a, b) in seen_pairs:
                        self.diag('TH050', toks[j].pos)
                    else:
                        seen_pairs.add((a, b))
                        self.kerning_raw.append((a, b, toks[j + 7:k], toks[j].pos))
                    j = k + 1
                i = end
            elif t.text == 'fpgm':
                if i + 1 >= len(toks) or toks[i + 1].text != '{':
                    self.diag('TH001', t.pos); return False
                end = _brace_span(toks, i + 1)
                if end is None:
                    self.diag('TH001', t.pos); return False
                j = i + 2
                while j < end - 1:
                    if toks[j].text != 'fn' or j + 1 >= end:
                        self.diag('TH001', toks[j].pos); return False
                    name, pos = toks[j + 1].text, toks[j + 1].pos
                    if name in self.fns:
                        self.diag('TH018', pos)
                    # params
                    k = j + 2
                    if k >= end or toks[k].text != '(':
                        self.diag('TH001', pos); return False
                    params, depth = [], 0
                    param_types = []
                    while k < end:
                        k += 1
                        if toks[k].text == '(':
                            depth += 1
                        elif toks[k].text == ')':
                            if depth == 0:
                                break
                            depth -= 1
                        elif depth == 0 and toks[k].kind == 'ident' \
                                and toks[k + 1].text == ':':
                            params.append(toks[k].text)
                            param_types.append(toks[k + 2].text
                                               if k + 2 < end else None)
                            self._check_type_name(toks, k + 2, in_fn=True)
                    k += 1
                    ret_type = None
                    if k < end and toks[k].text == '->':
                        self._check_type_name(toks, k + 1, in_fn=True)
                        ret_type = toks[k + 1].text if k + 1 < end else None
                        # tape<...> return type: skip the whole
                        # type span (TH104 from _check_type_name),
                        # not just the 'tape' token.
                        k = self._type_span_end(toks, k + 1)
                    if k >= end or toks[k].text != '{':
                        self.diag('TH001', pos); return False
                    fend = _brace_span(toks, k)
                    if fend is None:
                        self.diag('TH001', pos); return False
                    if name not in self.fns:
                        self.fns[name] = Fn(name, params, toks[k + 1:fend - 1], pos)
                        self.fn_ret[name] = ret_type
                        self.fn_param_types[name] = param_types
                    j = fend
                i = end
            elif t.text in ('prep', 'compute'):
                if i + 1 >= len(toks) or toks[i + 1].text != '{':
                    self.diag('TH001', t.pos); return False
                end = _brace_span(toks, i + 1)
                if end is None:
                    self.diag('TH001', t.pos); return False
                self.entries.append((t.text, toks[i + 2:end - 1]))
                i = end
            elif t.text == 'unsafe' or t.text == 'glyph':
                flags = set()
                unsafe_mod = t.text == 'unsafe'
                if t.text == 'unsafe':
                    j = i + 1
                    if j < len(toks) and toks[j].text == '(':
                        depth = 0
                        while j < len(toks):
                            if toks[j].text == '(':
                                depth += 1
                            elif toks[j].text == ')':
                                depth -= 1
                                if depth == 0:
                                    break
                            elif depth == 1 and toks[j].kind == 'ident':
                                flags.add(toks[j].text)
                            j += 1
                        j += 1
                    if j >= len(toks) or toks[j].text != 'glyph':
                        self.diag('TH001', t.pos); return False
                    i = j; t = toks[i]
                # glyph ( "name" ) { ... }
                j = i + 1
                name = None
                while j < len(toks) and toks[j].text != '{':
                    if toks[j].kind == 'string':
                        name = toks[j].text.strip('"')
                    j += 1
                if j >= len(toks):
                    self.diag('TH001', t.pos); return False
                end = _brace_span(toks, j)
                if end is None:
                    self.diag('TH001', t.pos); return False
                decl_text = self.src.encode()[t.pos:toks[end - 1].pos + 1].decode()
                # An explicit empty name must stay empty so the
                # TH043 length check (spec 5.2.7) sees it; only a
                # missing name (grammar rejects it earlier) gets a
                # synthetic placeholder.
                gname = name if name is not None \
                    else f'glyph{len(self.glyphs)}'
                if any(g[0] == gname for g in self.glyphs):
                    self.diag('TH050', t.pos)
                self.glyphs.append((gname, toks[j + 1:end - 1], decl_text, t.pos))
                self.glyph_flags.append(flags)
                self.glyph_unsafe.append(unsafe_mod)
                self.glyph_preserve.append(pending_preserve)
                pending_preserve = False
                self.entries.append((f'glyph:{name}', toks[j + 1:end - 1]))
                i = end
            elif t.text == 'tape':
                n = self._tape_decl(toks, i, top=True)
                if n is None:
                    return False
                i = n
            elif t.text in ('var', 'val'):
                # top-level decl: consume to ';'
                j = i
                while j < len(toks) and toks[j].text != ';':
                    j += 1
                self.entries.append(('top', toks[i:j + 1]))
                i = j + 1
            else:
                self.diag('TH001', t.pos)
                return False
        return True

    def _glyph_decl_stage(self, toks):
        """Declaration-level checks the structural parse used to
        skip: unknown unsafe flags (TH012, spec 5.6.1), compose
        existence/cycles (TH028/TH026, spec 5.5.6), duplicate
        Unicode mapping (TH040, spec 5.2.5), glyph-name length
        (TH043, spec 5.2.7), post-normalized name collisions
        (TH050, spec 5.2.7) and generated post-name collisions
        (TH050, compiler115).  Phase/position ordering is left
        to order_diagnostics."""
        # TH012: every unsafe(...) flag list, glyph-level or block.
        for i, t in enumerate(toks):
            if t.text != 'unsafe' or i + 1 >= len(toks) \
                    or toks[i + 1].text != '(':
                continue
            j = i + 2
            while j < len(toks) and toks[j].text != ')':
                if toks[j].kind == 'ident' \
                        and toks[j].text not in UNSAFE_FLAGS:
                    self.diag('TH012', toks[j].pos)
                j += 1
        # TH040 / TH043 / post-name TH050 per declared glyph, in
        # declaration order.  A post collision is two differently
        # written declarations (e.g. "あ" and "uni3042", or an
        # escape spelling of the same decoded name) whose
        # normalized post names coincide; an exactly repeated
        # raw name is already TH050 in the structural parse, so
        # it is not diagnosed twice here.  The auto-synthesized
        # .notdef is not seeded for the spec form: declaring
        # ".notdef" itself stays legal, only a second
        # declaration normalizing to the same post name
        # collides.
        #
        # Generated-name collisions (compiler115): the stored
        # post name fullfont.make derives (_generated_post_name)
        # can collide where the spec forms differ -- e.g. a
        # two-kana name folds to _3042_3044, so declaring it
        # beside a literal "_3042_3044" was accepted and the
        # later glyph was silently renamed _3042_3044.2 in the
        # output font; likewise ".notdef" (stored .notdef.2,
        # beside the auto-synthesized .notdef) beside a literal
        # ".notdef.2" renamed one of them again.  Simulate
        # fullfont's de-duplication (seeded with the auto
        # .notdef) and diagnose a declaration that would be
        # renamed, with the existing TH050 at the same position
        # and phase as a spec post collision.  The established
        # ".notdef" -> .notdef.2 storage itself stays legal;
        # it is diagnosed only when .notdef.2 is already taken
        # and it would be renamed further.  A declaration
        # already diagnosed for its length (TH043) neither
        # seeds nor triggers this check, so an empty name
        # beside "glyph" keeps TH043 rather than colliding
        # with fullfont's internal fallback name.  Modify
        # (known_glyph_names given) is excluded: there a
        # declaration aliases an existing glyph and the
        # standalone synthesis is not the output, so the
        # known-name comparison stays a separate residual.
        by_cp = {}
        by_post = {}
        gen_used = {'.notdef'}
        seen_raw = set()
        for name, _body, _text, pos in self.glyphs:
            decoded = _decode_glyph_name(name)
            post = _post_name(decoded)
            length_bad = not decoded \
                or len(decoded.encode()) > 63 \
                or len(post.encode()) > 63
            if length_bad:
                self.diag('TH043', pos)
            post_collision = post in by_post \
                and by_post[post] != name
            if post_collision:
                self.diag('TH050', pos)
            by_post.setdefault(post, name)
            if not self.known_glyph_names and not length_bad:
                base = _generated_post_name(name)
                final, suffix = base, 1
                while final in gen_used:
                    suffix += 1
                    final = f'{base}.{suffix}'
                if final != base and name not in seen_raw \
                        and not post_collision \
                        and not (name == '.notdef'
                                 and final == '.notdef.2'):
                    self.diag('TH050', pos)
                gen_used.add(final)
            seen_raw.add(name)
            if decoded == '.notdef':
                continue
            cp = _unicode_of_glyph(decoded)
            if cp is None:
                continue
            if cp in by_cp and by_cp[cp] != decoded:
                self.diag('TH040', pos)
            by_cp.setdefault(cp, decoded)
        # compose graph: TH028 for a component that is not a
        # declared glyph (auto-synthesized .notdef counts as
        # existing, spec 5.5.6(2)); TH026 for a dependency cycle.
        declared = {g[0] for g in self.glyphs} \
            | self.known_glyph_names
        edges = {}   # glyph name -> [(component, compose pos)]
        for name, body, _text, _pos in self.glyphs:
            # compiler178 F2: spec 4.2 / 5.5.6 allow one
            # compose statement per glyph; the second and
            # later direct (glyph-member) compose statements
            # are TH050 (name phase, so before the TH026
            # cycle and TH032 geometry verdicts).  Merging
            # the components into one statement, order and
            # offsets kept, generates identical bytes.
            _brace_depth = 0
            _compose_count = 0
            for _ci, _ct in enumerate(body):
                if _ct.text == '{':
                    _brace_depth += 1
                elif _ct.text == '}':
                    _brace_depth -= 1
                elif _brace_depth == 0 \
                        and _ct.text == 'compose' \
                        and _ci + 1 < len(body) \
                        and body[_ci + 1].text == '(':
                    _compose_count += 1
                    if _compose_count > 1:
                        self.diag('TH050', _ct.pos)
            comps = []
            i = 0
            while i < len(body):
                if body[i].text == 'compose' and i + 1 < len(body) \
                        and body[i + 1].text == '(':
                    depth, j = 0, i + 1
                    while j < len(body):
                        x = body[j]
                        depth += (x.text == '(') - (x.text == ')')
                        if depth == 0:
                            break
                        if depth == 1 and x.kind == 'string':
                            comps.append((x.text.strip('"'),
                                          body[i].pos))
                        j += 1
                    i = j
                i += 1
            edges.setdefault(name, []).extend(comps)
            for comp, cpos in comps:
                if comp not in declared and comp != '.notdef':
                    self.diag('TH028', cpos)
        state = {}

        def visit(n):
            state[n] = 1
            for comp, cpos in edges.get(n, []):
                if comp not in edges:
                    continue
                if state.get(comp) == 1:
                    self.diag('TH026', cpos)
                elif state.get(comp, 0) == 0:
                    visit(comp)
            state[n] = 2

        for n in edges:
            if state.get(n, 0) == 0:
                visit(n)

    @staticmethod
    def _type_span_end(toks, i):
        """Index just past the TypeName at toks[i] (tape<...> may
        nest; its length expression may contain cast<...> angles,
        brackets and parenthesised comparisons/shifts).  Only a
        '<' directly after cast/tape opens a type angle bracket;
        any other '<' is a comparison (spec 4.3 rule 1).  The
        grammar stage has already split a terminator '>>' into
        '>', so a remaining '>>' is a shift operator."""
        if i >= len(toks):
            return i
        if toks[i].text != 'tape' or i + 1 >= len(toks) \
                or toks[i + 1].text != '<':
            return i + 1
        depth, paren, bracket, j = 0, 0, 0, i + 1
        while j < len(toks):
            x = toks[j].text
            if x == '(':
                paren += 1
            elif x == ')':
                paren -= 1
            elif x == '[':
                bracket += 1
            elif x == ']':
                bracket -= 1
            elif paren == 0 and bracket == 0 and x == '<' \
                    and toks[j - 1].text in ('cast', 'tape'):
                depth += 1
            elif paren == 0 and bracket == 0 and x == '>':
                depth -= 1
                if depth == 0:
                    return j + 1
            j += 1
        return j

    def _check_type_name(self, toks, i, in_fn=False):
        if i >= len(toks):
            return
        name = toks[i].text
        if name == 'tape':
            # tape<T, N> as a VariableDecl/parameter/return type
            # (spec 3.3): unknown element TH051 > prep/fpgm geo
            # element TH022 > TH104, through nested tape<...>
            # element types as well.  _sdiag dedupes with the
            # scope-stage report at the same position.
            k = i
            elem = toks[k + 2] if k + 2 < len(toks) and \
                toks[k + 1].text == '<' else None
            while elem is not None and elem.text == 'tape':
                k += 2
                elem = toks[k + 2] if k + 2 < len(toks) \
                    and toks[k + 1].text == '<' else None
            if elem is not None and elem.text not in KNOWN_TYPES \
                    and elem.text not in GEO_TYPES:
                self._sdiag('TH051', elem.pos)
            elif elem is not None and elem.text in GEO_TYPES and in_fn:
                self._sdiag('TH022', elem.pos)
            else:
                self._sdiag('TH104', toks[i].pos)
        elif name in GEO_TYPES:
            if in_fn:
                # Spec 5.5.4(2): prep/fpgm context prohibition TH022
                # takes priority over non-storable TH054.
                self._sdiag('TH022', toks[i].pos)
        elif name not in KNOWN_TYPES:
            self._sdiag('TH051', toks[i].pos)

    @staticmethod
    def _tape_span(toks, i):
        """Parse tape < elem , length > name ; at toks[i]=='tape'.

        Token-based (no fixed layout): the element may itself be
        tape<...> and the length a multi-token ConstExpr.  Returns
        dict(elem, length, name_tok, end) or None on syntax error.
        """
        if i + 1 >= len(toks) or toks[i + 1].text != '<':
            return None
        depth, paren, bracket, comma, j = 0, 0, 0, None, i + 1
        while j < len(toks):
            x = toks[j].text
            if x == '(':
                paren += 1
            elif x == ')':
                paren -= 1
            elif x == '[':
                bracket += 1
            elif x == ']':
                bracket -= 1
            elif paren == 0 and bracket == 0 and x == '<' \
                    and toks[j - 1].text in ('cast', 'tape'):
                # type angle bracket; a comparison '<' in the
                # length expression (tape<int, 5 < 8>) is not one
                depth += 1
            elif paren == 0 and bracket == 0 and x == '>':
                depth -= 1
                if depth == 0:
                    break
            elif paren == 0 and bracket == 0 and depth == 1 \
                    and x == ',' and comma is None:
                comma = j
            j += 1
        if j >= len(toks) or comma is None or j + 2 >= len(toks) \
                or toks[j + 2].text != ';' \
                or toks[j + 1].kind not in ('ident', 'keyword'):
            return None
        return dict(elem=toks[i + 2:comma], length=toks[comma + 1:j],
                    name_tok=toks[j + 1], end=j + 3)

    def _tape_validate(self, span, ctx, kind, pos):
        """Single tape-declaration diagnosis, spec 3.3 priority:
        TH051 > TH022 > TH045 > TH054/TH103 > TH044 > TH104 >
        TH031.  Returns the constant length or 0."""
        elem = span['elem']
        head = elem[0] if elem else None
        # unknown element type (incl. inside a nested tape<...>)
        unknown = None
        if head is None:
            unknown = pos
        elif head.text == 'tape':
            k = 0
            inner = elem[k + 2] if len(elem) > k + 2 \
                and elem[k + 1].text == '<' else None
            while inner is not None and inner.text == 'tape':
                k += 2
                inner = elem[k + 2] if len(elem) > k + 2 \
                    and elem[k + 1].text == '<' else None
            if inner is not None and inner.text not in KNOWN_TYPES \
                    and inner.text not in GEO_TYPES:
                unknown = inner.pos
        elif head.text not in KNOWN_TYPES and head.text not in GEO_TYPES:
            unknown = head.pos
        if unknown is not None:
            self._sdiag('TH051', unknown)
            return 0
        if head.text in GEO_TYPES and ctx in ('prep', 'fpgm', 'top'):
            self._sdiag('TH022', head.pos)
            return 0
        if kind not in ('prep', 'glyph', 'compute', 'top'):
            self._sdiag('TH045', pos)
            return 0
        if head.text in GEO_TYPES:
            self._sdiag('TH054', head.pos)
            return 0
        if head.text not in KNOWN_TYPES:
            self._sdiag('TH103', head.pos)
            return 0
        v, ty, c, err = self._const_eval(span['length'])
        if err in ('TH049', 'TH106', 'TH061', 'TH051', 'TH005',
                   'TH104', 'TH023', 'TH038', 'TH024', 'TH059',
                   'TH016', 'TH057', 'TH058', 'TH065', 'TH066',
                   'TH022', 'TH014', 'TH010'):
            self._sdiag(err, pos)
            return 0
        code = refparser.check_constexpr(
            'tape.length', is_const=c, expr_type=ty or 'int', value=v)
        if code:
            self._sdiag(code, pos)
            return 0
        return v

    def _tape_length_reached(self, span, ctx, kind):
        """True when _tape_validate's element/scope diagnosis
        (spec 3.3: TH051 > TH022 > TH045 > TH054/TH103) does not
        stop before the length expression, so name resolution
        inside the length is the next diagnosis in line."""
        elem = span['elem']
        head = elem[0] if elem else None
        if head is None:
            return False
        if head.text == 'tape':
            k = 0
            inner = elem[k + 2] if len(elem) > k + 2 \
                and elem[k + 1].text == '<' else None
            while inner is not None and inner.text == 'tape':
                k += 2
                inner = elem[k + 2] if len(elem) > k + 2 \
                    and elem[k + 1].text == '<' else None
            if inner is not None and inner.text not in KNOWN_TYPES \
                    and inner.text not in GEO_TYPES:
                return False
        elif head.text not in KNOWN_TYPES and head.text not in GEO_TYPES:
            return False
        if head.text in GEO_TYPES and ctx in ('prep', 'fpgm', 'top'):
            return False
        if kind not in ('prep', 'glyph', 'compute', 'top'):
            return False
        if head.text in GEO_TYPES or head.text not in KNOWN_TYPES:
            return False
        return True

    def _tape_length_name_scan(self, span, ctx, kind, visible):
        """Name resolution inside a tape length expression
        (spec 3.7 E16 item 6, 3.4.3): an undefined identifier
        is an internal error and outranks the constancy
        violation, so an undeclared / forward / exited-sibling
        name in the length is TH010, as in every other
        ConstExpr context (tokens/metrics/compose/...), not
        TH044.  A visible name is left to the ConstExpr check
        (dynamic operand TH044, fn value TH058, tape value
        TH104, alias member TH014, operator error, ...); a
        call head is left to TH057/TH065, Tokens.<name> to
        TH005, and a geometric head (selector base / raw_pt)
        keeps the context prohibition TH022 priority, so the
        scan is skipped when one is present.  The caller gates
        the duplicate-name TH011 priority."""
        if not self._tape_length_reached(span, ctx, kind):
            return
        toks = span['length']
        for q, t in enumerate(toks):
            if t.text in SELECTOR_BASES or t.text == 'raw_pt':
                if q == 0 or toks[q - 1].text != '.':
                    return
        q = 0
        while q < len(toks):
            t = toks[q]
            if t.text == 'cast' and q + 1 < len(toks) \
                    and toks[q + 1].text == '<':
                # cast<T> type position (incl. cast<tape<...>>):
                # TH051/TH104 are owned by the ConstExpr check
                depth = 0
                q += 1
                while q < len(toks):
                    depth += (toks[q].text == '<') \
                        - (toks[q].text == '>') \
                        - 2 * (toks[q].text == '>>')
                    q += 1
                    if depth == 0:
                        break
                continue
            if t.kind != 'ident':
                q += 1; continue
            prev = toks[q - 1].text if q else ''
            nxt = toks[q + 1].text if q + 1 < len(toks) else ''
            if prev == '.':
                q += 1; continue   # member / Tokens.<name>
            if t.text == 'Tokens':
                if nxt != '.':
                    self._sdiag('TH010', t.pos)   # bare Tokens
                q += 1; continue
            if t.text in ('ppem', 'true', 'false'):
                q += 1; continue
            if visible(t.text):
                q += 1; continue
            if nxt == '(':
                q += 1; continue   # call: TH057/TH065 elsewhere
            self._sdiag('TH010', t.pos)
            q += 1

    def _tape_decl(self, toks, i, top=False):
        """tape < type , N > name ;  -> next index or None (syntax)."""
        span = self._tape_span(toks, i)
        if span is None:
            self.diag('TH001', toks[i].pos)
            return None
        n = self._tape_validate(span, 'top', 'top', toks[i].pos)
        if top:
            self.top_tapes.append((span['name_tok'].text, n))
            if not hasattr(self, 'top_tape_decls'):
                self.top_tape_decls = []
            self.top_tape_decls.append(
                (span['name_tok'].text, n, span['name_tok'].pos,
                 span['elem'][0].text if span['elem'] else None))
            self.top_tape_spans.append((span, toks[i].pos))
        return span['end']

    # ---------- strict block scope / shadowing (spec 3.7, 5.5.1) ----------
    def _sdiag(self, code, pos):
        if not any(d.code == code and d.pos == pos for d in self.diags):
            self.diag(code, pos)

    def _root_decls(self, body):
        """Names declared at brace depth 0 of a body (var/val/tape).

        A ForInit declaration sits at brace depth 0 but inside the
        for parentheses; it is a loop-local, not a root global."""
        names, depth, paren, i = [], 0, 0, 0
        while i < len(body):
            t = body[i]
            if t.text == '{':
                depth += 1
            elif t.text == '}':
                depth -= 1
            elif t.text == '(':
                paren += 1
            elif t.text == ')':
                paren -= 1
            elif depth == 0 and paren == 0 and t.text in ('var', 'val') \
                    and i + 1 < len(body) and body[i + 1].kind == 'ident':
                names.append(body[i + 1].text)
            elif depth == 0 and paren == 0 and t.text == 'tape':
                span = self._tape_span(body, i)
                if span:
                    names.append(span['name_tok'].text)
            i += 1
        return names

    def _compute_globals(self):
        if getattr(self, '_globals', None) is not None:
            return
        top_globals = [n for n, _ in self.top_tapes]
        globals_ = list(top_globals)
        for label, body in self.entries:
            if label == 'top':
                top_globals += self._root_decls(body)
            if label in ('prep', 'top'):
                globals_ += self._root_decls(body)
        self._top_globals = set(top_globals)
        self._globals = set(globals_)
        self._all_tape_names = {n for n, _ in self.top_tapes}
        for _label, _body in self.entries:
            for _i, _t in enumerate(_body):
                if _t.text == 'tape':
                    _span = self._tape_span(_body, _i)
                    if _span:
                        self._all_tape_names.add(_span['name_tok'].text)
        for _fn in self.fns.values():
            for _i, _t in enumerate(_fn.body):
                if _t.text == 'tape':
                    _span = self._tape_span(_fn.body, _i)
                    if _span:
                        self._all_tape_names.add(_span['name_tok'].text)
        # Annotated prep/top ROOT scalar declarations, so a dynamic
        # operand in a ConstExpr context carries its declared type
        # and an internal operator error outranks TH044/TH041
        # (3.4.3).  Only root declarations are globals (3.7): an
        # annotated local in a glyph/fn/compute block must not leak
        # its type into other bodies through a flat table (K05-3).
        self._global_var_types = {}
        for _label, _body in self.entries:
            if _label not in ('prep', 'top'):
                continue
            _depth = _paren = 0
            for _i, _t in enumerate(_body):
                if _t.text == '{':
                    _depth += 1
                elif _t.text == '}':
                    _depth -= 1
                elif _t.text == '(':
                    _paren += 1
                elif _t.text == ')':
                    _paren -= 1
                elif _depth == 0 and _paren == 0 \
                        and _t.text in ('var', 'val') \
                        and _i + 3 < len(_body) \
                        and _body[_i + 1].kind == 'ident' \
                        and _body[_i + 2].text == ':' \
                        and _body[_i + 3].text in KNOWN_TYPES:
                    self._global_var_types.setdefault(
                        _body[_i + 1].text, _body[_i + 3].text)
        # global tape names (top-level + prep/top root): the only
        # tapes a design-space ConstExpr may reference by name;
        # a glyph/fn-local tape is not visible there (3.4.3 item 3,
        # 3.7), however early it was declared textually
        self._global_tape_names = {n for n, _ in self.top_tapes}
        for _label, _body in self.entries:
            if _label in ('prep', 'top'):
                self._global_tape_names |= {
                    n for n in self._root_decls(_body)
                    if n in self._all_tape_names}
        self._refresh_tape_decls()
        # unannotated global var/val: pre-register the inferred
        # scalar type (source order, so a chain through an earlier
        # global resolves) for the same internal-error priority in
        # design-space contexts, which run before type_stage.
        # Only prep/top root declarations are design-visible, so
        # only those are inferred here; a Tokens.const initializer
        # takes the token expression's type (its value/type are
        # not yet evaluated at this point).
        _root_decls = []
        for _label, _body in self.entries:
            if _label not in ('prep', 'top'):
                continue
            _depth = _paren = 0
            for _i, _t in enumerate(_body):
                if _t.text == '{':
                    _depth += 1
                elif _t.text == '}':
                    _depth -= 1
                elif _t.text == '(':
                    _paren += 1
                elif _t.text == ')':
                    _paren -= 1
                elif _depth == 0 and _paren == 0 \
                        and _t.text in ('var', 'val') \
                        and _i + 2 < len(_body) \
                        and _body[_i + 1].kind == 'ident' \
                        and _body[_i + 2].text == '=':
                    _j, _d = _i + 3, 0
                    while _j < len(_body) and not (
                            _d == 0 and _body[_j].text == ';'):
                        _d += (_body[_j].text in '([{') \
                            - (_body[_j].text in ')]}')
                        _j += 1
                    _root_decls.append(
                        (_t.pos, _body[_i + 1].text,
                         _body[_i + 3:_j]))
        for _pos, _name, _expr in sorted(_root_decls):
            if _name in self._global_var_types:
                continue
            _ty, _z = self._infer(_expr, _pos, emit=False)
            if _ty is None and len(_expr) == 3 \
                    and _expr[0].text == 'Tokens' \
                    and _expr[1].text == '.':
                _d = self.token_defs.get(_expr[2].text)
                if _d is not None and _d['kind'] == 'const':
                    _ty, _z = self._infer(_d['expr'], _pos,
                                          emit=False)
            if _ty in KNOWN_TYPES:
                self._global_var_types[_name] = _ty

    def _refresh_tape_decls(self):
        """Tape declaration lengths/types for ConstExpr ident.length
        (3.4.3 item 3) and tape-element typing.  Declarations are
        evaluated in source order, so a length may use an earlier
        tape's .length or (once design_stage has run) Tokens.const;
        _const_eval only resolves a use after the declaration name
        and inside the declaration's lexical scope: each entry is
        (decl_pos, length, scope_end_pos), where scope_end_pos is
        the closing brace of the enclosing block (a sibling block's
        tape is not visible, 3.7) or infinity for a global
        (top-level / prep-or-top root) tape.  Same-name sibling
        declarations keep every occurrence."""
        spans = []  # (span, scope_end_pos)
        bodies = [(label, b) for label, b in self.entries] + \
            [('fn', fn.body) for fn in self.fns.values()]
        for label, body in bodies:
            # matching close-brace position for each '{' index
            close_pos, stack = {}, []
            for i, t in enumerate(body):
                if t.text == '{':
                    stack.append(i)
                elif t.text == '}' and stack:
                    close_pos[stack.pop()] = t.pos
            body_end = body[-1].pos + len(body[-1].text) \
                if body else 0
            # enclosing-brace stack of (open_index, close_pos)
            frames = []
            for i, t in enumerate(body):
                if t.text == '{':
                    frames.append(close_pos.get(i, body_end))
                elif t.text == '}':
                    if frames:
                        frames.pop()
                elif t.text == 'tape':
                    span = self._tape_span(body, i)
                    if span:
                        if not frames and label in ('prep', 'top'):
                            until = float('inf')  # global tape
                        elif frames:
                            until = frames[-1]
                        else:
                            until = body_end
                        spans.append((span, until))
        spans.sort(key=lambda su: su[0]['name_tok'].pos)
        # every tape declaration position (even a non-constant
        # length), for block-end TH010 classification
        self._tape_decl_positions = {}
        for name, _n, dpos, _elem in getattr(
                self, 'top_tape_decls', ()):
            self._tape_decl_positions.setdefault(name, []).append(dpos)
        for span, _until in spans:
            self._tape_decl_positions.setdefault(
                span['name_tok'].text, []).append(
                    span['name_tok'].pos)
        self._tape_length_decls = {}
        # K05-2: element types are scoped like lengths.  Every
        # declaration occurrence is kept with its lexical scope
        # end, so sibling compute blocks and distinct glyphs no
        # longer share the last-seen element type (spec 3.3/3.7).
        # The flat tape_types table was deleted in K05-4: its
        # only read was a membership test that a visible-tape
        # check (_tape_elem_type) already subsumes.
        self._tape_type_decls = {}
        for name, n, dpos, elem in getattr(self, 'top_tape_decls', ()):
            if elem:
                self._tape_type_decls.setdefault(name, []).append(
                    (dpos, elem, float('inf')))
            if n and n > 0:
                self._tape_length_decls.setdefault(name, []).append(
                    (dpos, n, float('inf')))
        for span, until in spans:
            name = span['name_tok'].text
            if span['elem']:
                decl = (span['name_tok'].pos,
                        span['elem'][0].text, until)
                lst = self._tape_type_decls.setdefault(name, [])
                if decl not in lst:
                    lst.append(decl)
            v, ty, c, err = self._const_eval(span['length'])
            if c and ty == 'int' and not err and v > 0:
                decl = (span['name_tok'].pos, v, until)
                lst = self._tape_length_decls.setdefault(name, [])
                if decl not in lst:
                    lst.append(decl)
        self.tape_lengths = {
            name: decls[-1][1]
            for name, decls in self._tape_length_decls.items()}

    def _revalidate_top_tapes(self):
        """Top-level tape declarations are parsed (and provisionally
        length-checked) before token values and the scoped tape
        registry exist, so a length naming Tokens.const or an
        earlier tape's .length was over-rejected TH044, an
        undeclared length name stayed TH044 instead of TH010,
        and a duplicate / protected top-level tape name was not
        diagnosed at all.  Re-run the length diagnosis here,
        after design_stage, with the sequential prep/top
        visibility of the declaration's textual position
        (top-level tapes themselves are visible throughout);
        the provisional parse-time length diagnosis at the tape
        position is replaced, and the resolved length feeds
        the tape registry refresh."""
        spans = getattr(self, 'top_tape_spans', [])
        if not spans:
            return
        # prep/top root declarations with positions, for the
        # sequential visibility and collision checks
        root_decls = []   # (name, name_pos)
        for label, body in self.entries:
            if label not in ('prep', 'top'):
                continue
            depth, paren = 0, 0
            for i, t in enumerate(body):
                if t.text == '{':
                    depth += 1
                elif t.text == '}':
                    depth -= 1
                elif t.text == '(':
                    paren += 1
                elif t.text == ')':
                    paren -= 1
                elif depth == 0 and paren == 0 \
                        and t.text in ('var', 'val') \
                        and i + 1 < len(body) \
                        and body[i + 1].kind == 'ident':
                    root_decls.append((body[i + 1].text,
                                       body[i + 1].pos))
                elif depth == 0 and paren == 0 and t.text == 'tape':
                    span = self._tape_span(body, i)
                    if span:
                        root_decls.append(
                            (span['name_tok'].text,
                             span['name_tok'].pos))
        root_names = {n for n, _ in root_decls}
        top_names = [span['name_tok'].text for span, _ in spans]
        length_codes = {
            'TH049', 'TH106', 'TH061', 'TH051', 'TH005', 'TH104',
            'TH023', 'TH038', 'TH024', 'TH059', 'TH016', 'TH057',
            'TH058', 'TH065', 'TH066', 'TH022', 'TH014', 'TH044',
            'TH031', 'TH010'}  # compiler179: provisional TH010
            # from .length on a tape whose registry did not exist
            # at parse time is replaced by revalidation
        earlier = set()
        for idx, (span, tpos) in enumerate(spans):
            name = span['name_tok'].text
            if name in PROTECTED or name in earlier:
                self._sdiag('TH011', span['name_tok'].pos)
            collision = name in PROTECTED or name in self.fns \
                or name in root_names \
                or top_names.count(name) > 1
            earlier.add(name)
            self.diags = [d for d in self.diags
                          if not (d.pos == tpos
                                  and d.code in length_codes)]
            if not collision:
                def visible(n, tpos=tpos):
                    return n in self.fns or n in top_names or any(
                        rn == n and rpos < tpos
                        for rn, rpos in root_decls)
                self._tape_length_name_scan(
                    span, 'top', 'top', visible)
            n = self._tape_validate(span, 'top', 'top', tpos)
            self.top_tapes[idx] = (name, n)
            self.top_tape_decls[idx] = (
                name, n, span['name_tok'].pos,
                span['elem'][0].text if span['elem'] else None)
        self._refresh_tape_decls()

    def scope_stage(self):
        # Top-level namespace: prep-direct + top-level decls share one
        # namespace with fpgm fn names (spec 5.5.1).  fn/glyph bodies
        # see all prep globals regardless of textual block order
        # (they execute after prep); prep itself is sequential.
        self._compute_globals()
        self._revalidate_top_tapes()
        for name, fn in self.fns.items():
            if name in PROTECTED or name in self._globals:
                self._sdiag('TH011', fn.pos)
        # prep/top root declarations form one sequential namespace
        # in source order (spec 3.7): a top-level initializer runs
        # at its textual position in the prep sequence, so neither
        # prep nor a top-level declaration sees a scalar global
        # declared later in the other form (TH010), and a later
        # same-name root declaration is TH011.  Top-level tapes
        # have no initializer and are zero-initialized at prep
        # start, so they are visible throughout.  fn/glyph bodies
        # still see every global (they execute after prep).
        seq_globals = {n for n, _ in self.top_tapes}
        for label, body in self.entries:
            ctx = ('prep' if label == 'prep' else
                   'top' if label == 'top' else 'glyph')
            if ctx in ('prep', 'top'):
                outer = set(self.fns) | seq_globals
            else:
                outer = set(self.fns) | self._globals
            self._scope_walk(body, ctx, outer, root_kind=label.split(':')[0])
            if ctx in ('prep', 'top'):
                seq_globals |= set(self._root_decls(body))
        for fn in self.fns.values():
            outer = set(self.fns) | self._globals
            seen = set()
            for prm in fn.params:
                if prm in PROTECTED or prm in outer or prm in seen:
                    self._sdiag('TH011', fn.pos)
                seen.add(prm)
            self._scope_walk(fn.body, 'fpgm', outer,
                             root_kind='fn', params=fn.params)

    def _geo_type_diag(self, type_tok, ctx, storable):
        """Type-annotation diagnostic.  Priority (spec 3.2/3.3/5.5.4):
        unknown/void TH051 > prep/fpgm/top geo TH022 >
        glyph/compute storable (var/tape) geo TH054.  val geo alias
        in glyph/compute is legal.  Returns True if diagnosed."""
        if type_tok is None:
            return False
        name = type_tok.text
        if name in GEO_TYPES:
            if ctx in ('prep', 'fpgm', 'top'):
                self._sdiag('TH022', type_tok.pos); return True
            if storable:
                self._sdiag('TH054', type_tok.pos); return True
            return False
        if name not in KNOWN_TYPES:
            self._sdiag('TH051', type_tok.pos); return True
        return False

    def _scope_walk(self, body, ctx, outer, root_kind, params=()):
        # All names declared anywhere in this body: a use that is not
        # currently visible but is declared later / in an exited
        # sibling block / in its own initializer is TH010.
        all_decl = set(params)
        for i, t in enumerate(body):
            if t.text in ('var', 'val') and i + 1 < len(body) \
                    and body[i + 1].kind == 'ident':
                all_decl.add(body[i + 1].text)
            elif t.text == 'tape':
                span = self._tape_span(body, i)
                if span:
                    all_decl.add(span['name_tok'].text)
        # for-statement spans: ForInit scope covers cond/update/body.
        for_end = {}
        for i, t in enumerate(body):
            if t.text != 'for' or i + 1 >= len(body) \
                    or body[i + 1].text != '(':
                continue
            depth, j = 0, i + 1
            while j < len(body):
                depth += (body[j].text == '(') - (body[j].text == ')')
                j += 1
                if depth == 0:
                    break
            if j < len(body) and body[j].text == '{':
                end = _brace_span(body, j)
                for_end[i] = end if end is not None else len(body)
            else:
                depth = 0
                while j < len(body):
                    if body[j].text in '([{':
                        depth += 1
                    elif body[j].text in ')]}':
                        if depth == 0:
                            break
                        depth -= 1
                    elif depth == 0 and body[j].text == ';':
                        j += 1; break
                    j += 1
                for_end[i] = j
        # frames: [names set, block kind]; outer names are visible and
        # shadow-forbidden but are not a frame (prep root decls must
        # not collide with fn names, yet prep globals are added to
        # the root frame sequentially).
        # unsafe(...) flag identifiers are not variable uses
        # (unknown flags are TH012 in the type stage).
        unsafe_flag_idx = set()
        for q, t in enumerate(body):
            if t.text == 'unsafe' and q + 1 < len(body) \
                    and body[q + 1].text == '(':
                depth = 0
                for r in range(q + 1, len(body)):
                    depth += (body[r].text == '(') \
                        - (body[r].text == ')')
                    if depth == 0:
                        break
                    if depth == 1 and body[r].kind == 'ident':
                        unsafe_flag_idx.add(r)
        frames = [[set(params), root_kind]]
        for_scopes = []          # (end_index, frame)
        pending = []             # (name, frame, paren_depth) awaiting ';'
        paren = 0
        skip_until = -1          # asm { ... } contents
        i = 0
        def visible(name):
            return name in outer or any(name in f[0] for f in frames)
        while i < len(body):
            while for_scopes and i >= for_scopes[-1][0]:
                frames.remove(for_scopes.pop()[1])
            t = body[i]
            if i < skip_until:
                i += 1; continue
            if t.text == 'asm' and i + 1 < len(body) \
                    and body[i + 1].text == '{':
                end = _brace_span(body, i + 1)
                skip_until = end if end is not None else len(body)
                i += 1; continue
            if t.text == '(':
                paren += 1
            elif t.text == ')':
                paren -= 1
            if t.text == 'for' and i in for_end:
                frame = [set(), 'for']
                frames.append(frame)
                for_scopes.append((for_end[i], frame))
                i += 1; continue
            if t.text == '{':
                kind = 'block'
                k = i - 1
                if k >= 0 and body[k].text == ')':
                    depth = 0
                    while k >= 0:
                        depth += (body[k].text == ')') - (body[k].text == '(')
                        k -= 1
                        if depth == 0:
                            break
                if k >= 0 and body[k].text in (
                        'compute', 'unsafe', 'if', 'else', 'while', 'for',
                        'stab', 'when', 'asm', 'glyph', 'prep', 'fpgm'):
                    kind = body[k].text
                elif k >= 0 and body[k].text == '=>':
                    kind = 'when'
                frames.append([set(), kind])
                i += 1; continue
            if t.text == '}':
                if len(frames) > 1:
                    frames.pop()
                i += 1; continue
            if t.text == ';' and pending and pending[-1][2] == paren:
                name, frame, _ = pending.pop()
                frame[0].add(name)
                i += 1; continue
            if t.text in ('var', 'val') and i + 1 < len(body) \
                    and body[i + 1].kind == 'ident':
                name_tok = body[i + 1]
                if name_tok.text in PROTECTED or visible(name_tok.text):
                    self._sdiag('TH011', name_tok.pos)
                j = i + 2
                if j + 1 < len(body) and body[j].text == ':':
                    # tape<...> annotation (spec 3.3): TH051 > TH022
                    # (prep/fpgm/top geo element) > TH104.
                    if body[j + 1].text == 'tape':
                        self._check_type_name(
                            body, j + 1,
                            in_fn=ctx in ('prep', 'fpgm', 'top'))
                        # skip the whole tape<...> annotation so
                        # a nested tape<...> element is not
                        # misread as a tape declaration
                        j = self._type_span_end(body, j + 1)
                    else:
                        self._geo_type_diag(body[j + 1], ctx,
                                            storable=(t.text == 'var'))
                        j += 2
                pending.append((name_tok.text, frames[-1], paren))
                i = j; continue
            if t.text == 'tape' and i + 1 < len(body) \
                    and body[i + 1].text == '<':
                if i >= 2 and body[i - 1].text == '<' \
                        and body[i - 2].text == 'cast':
                    # cast<tape<...>> type, not a declaration;
                    # TH104/TH051 are owned by the type stage
                    i = self._type_span_end(body, i)
                    continue
                span = self._tape_span(body, i)
                if span is None:
                    self._sdiag('TH001', t.pos)
                    i += 1; continue
                name_tok = span['name_tok']
                # Name resolution inside the length expression
                # is not omitted (3.7 E16 item 6): an undeclared,
                # forward, self, or exited-sibling-block name is
                # TH010, outranking the constancy violation
                # TH044 (3.4.3 internal-error priority), as in
                # the other ConstExpr contexts.  A duplicate /
                # protected declaration name keeps its TH011
                # priority over the length contents (3.7 item 2
                # analogue), so the scan is gated on it.
                if name_tok.text not in PROTECTED \
                        and not visible(name_tok.text):
                    self._tape_length_name_scan(
                        span, ctx, frames[-1][1], visible)
                self._tape_validate(span, ctx, frames[-1][1], t.pos)
                if name_tok.text in PROTECTED or visible(name_tok.text):
                    self._sdiag('TH011', name_tok.pos)
                frames[-1][0].add(name_tok.text)
                i = span['end'] - 1; continue
            if t.text in ('break', 'continue'):
                if not any(f[1] in ('while', 'for') for f in frames):
                    self._sdiag('TH013', t.pos)
                i += 1; continue
            if t.kind == 'ident':
                prev = body[i - 1].text if i else ''
                nxt = body[i + 1].text if i + 1 < len(body) else ''
                if prev == '.':
                    i += 1; continue   # member / Tokens.<name>
                if prev == '<' and i >= 2 and \
                        body[i - 2].text in ('cast', 'tape'):
                    i += 1; continue   # type name, not a variable use
                if i in unsafe_flag_idx:
                    i += 1; continue   # unsafe flag: TH012 elsewhere
                if prev == '=' and i >= 2 and body[i - 2].text in (
                        'select', 'stepping'):
                    i += 1; continue   # stab enum: TH001 elsewhere
                if nxt == '=' and prev in ('{', ';', ',') and any(
                        f[1] == 'stab' for f in frames):
                    i += 1; continue   # stab property name; an
                    # assignment target elsewhere is a variable use
                    # (undeclared -> TH010 below) (K05-3)
                if t.text in SELECTOR_BASES:
                    # known geometric head: context (TH022/TH032),
                    # applicability (TH014) and extraction (TH004)
                    # are owned by the geometry stages.
                    i += 1; continue
                if t.text == 'Tokens':
                    # namespace only: Tokens.<name> is TH005-checked
                    # elsewhere; a bare Tokens value is TH010.
                    if nxt != '.':
                        self._sdiag('TH010', t.pos)
                    i += 1; continue
                if t.text == 'raw_pt':
                    # call form: context/permission stages own it;
                    # bare raw_pt in a glyph is a function-as-value.
                    if nxt != '(' and ctx == 'glyph':
                        self._sdiag('TH058', t.pos)
                    i += 1; continue
                if t.text in _NON_USE:
                    # protected member/method/flag/enum/type name
                    # used as a value (spec 3.7): not in scope as a
                    # variable, whatever its capitalization.
                    self._sdiag('TH010', t.pos)
                    i += 1; continue
                if t.text in getattr(self, '_all_tape_names', ()) \
                        and nxt not in ('[', '.'):
                    # tape is not a first-class value (spec 3.3)
                    self._sdiag('TH104', t.pos)
                    i += 1; continue
                if visible(t.text):
                    i += 1; continue
                if nxt == '(':
                    i += 1; continue   # call: TH057 handled in name stage
                if nxt == '.' and ctx == 'glyph' \
                        and t.text[0].isupper():
                    # Unknown selector-chain head in a glyph: the
                    # chain is a selector path whose base does not
                    # exist, TH004 (geometry phase; the Checker
                    # report at the same position dedupes, and
                    # TH032/TH014/TH056 local priorities still
                    # outrank it).  Emitting it here also covers
                    # empty-contour glyphs, where extraction does
                    # not run.  Outside a glyph the same chain is
                    # an undeclared variable, TH010 below, with
                    # the TH022 context span dropping it for
                    # geometric-looking chains in prep/fpgm.
                    self._sdiag('TH004', t.pos)
                    i += 1; continue
                self._sdiag('TH010', t.pos)
            i += 1


    # ---------- name resolution ----------
    def _resolve(self, body, params=()):
        """Call-graph edges + undefined calls in one body.

        A declaration becomes visible only after its terminating
        ';' (spec 3.7), so a call in its own initializer resolves
        to the outer/function name, not to itself.  ForInit names
        are scoped to the for statement.  Calls inside a tape
        length expression are edges too (they are diagnosed
        TH044 as non-ConstExpr, but must not hide recursion)."""
        calls, locals_, tapes, undefined = [], [], [], []
        scopes = [set(params)]
        pending = []        # (name, paren_depth) awaiting ';'
        for_scopes = []     # (end_index, scope set)
        paren = 0
        i = 0
        # for-statement spans for ForInit scoping
        for_end = {}
        for q, t in enumerate(body):
            if t.text != 'for' or q + 1 >= len(body) \
                    or body[q + 1].text != '(':
                continue
            depth, j = 0, q + 1
            while j < len(body):
                depth += (body[j].text == '(') - (body[j].text == ')')
                j += 1
                if depth == 0:
                    break
            if j < len(body) and body[j].text == '{':
                end = _brace_span(body, j)
                for_end[q] = end if end is not None else len(body)
            else:
                for_end[q] = j
        self._compute_globals()
        def note_call(t):
            if any(t.text in sc for sc in scopes) \
                    or t.text in self._globals:
                # Calling a visible variable/parameter/tape/geo
                # alias is TH065 in every expression position, not
                # only as an expression statement (spec 3.7/5.5.3);
                # it creates no call-graph edge.  A same-name fn
                # declaration is TH011 and outranks this by phase.
                self._sdiag('TH065', t.pos)
            elif t.text in self.fns:
                calls.append((t.text, t.pos))
            elif t.text in BUILTINS or t.text in PROTECTED:
                # builtin call, or a protected name in call
                # position (selector base: TH022/TH004 context
                # stages; other protected names: scope TH010).
                pass
            else:
                undefined.append((t.text, t.pos))
        while i < len(body):
            while for_scopes and i >= for_scopes[-1][0]:
                scopes.remove(for_scopes.pop()[1])
            t = body[i]
            if t.text == '(':
                paren += 1
            elif t.text == ')':
                paren -= 1
            if t.text == 'for' and i in for_end:
                sc = set()
                scopes.append(sc)
                for_scopes.append((for_end[i], sc))
                i += 1; continue
            if t.text == '{':
                scopes.append(set()); i += 1; continue
            if t.text == '}':
                if len(scopes) > 1:
                    scopes.pop()
                i += 1; continue
            if t.text == ';' and pending and pending[-1][1] == paren:
                scopes[-1].add(pending.pop()[0])
                i += 1; continue
            if t.text in ('var', 'val') and i + 1 < len(body) \
                    and body[i + 1].kind == 'ident':
                locals_.append(body[i + 1].text)
                pending.append((body[i + 1].text, paren))
                i += 2; continue
            if t.text == 'tape' and i + 1 < len(body) \
                    and body[i + 1].text == '<':
                span = self._tape_span(body, i)
                if span is None:
                    i += 1; continue
                for q, lt in enumerate(span['length']):
                    if lt.kind == 'ident' and q + 1 < len(span['length']) \
                            and span['length'][q + 1].text == '(' \
                            and (q == 0
                                 or span['length'][q - 1].text != '.'):
                        note_call(lt)
                v, _ty, c, _err = self._const_eval(span['length'])
                name = span['name_tok'].text
                tapes.append((name, v if c else 0))
                scopes[-1].add(name); i = span['end']; continue
            if t.kind == 'ident' and i + 1 < len(body) \
                    and body[i + 1].text == '(' \
                    and (i == 0 or body[i - 1].text != '.'):
                note_call(t)
            elif t.kind == 'ident' and i + 1 < len(body) \
                    and body[i + 1].text == '[' \
                    and (i == 0 or body[i - 1].text != '.') \
                    and (any(t.text in sc for sc in scopes)
                         or t.text in self._globals):
                # tape-element call t[expr]() is TH065 (5.5.3) in
                # any expression position.
                depth, j = 0, i + 1
                while j < len(body):
                    depth += (body[j].text == '[') - (body[j].text == ']')
                    j += 1
                    if depth == 0:
                        break
                if j < len(body) and body[j].text == '(':
                    self._sdiag('TH065', t.pos)
            i += 1
        return calls, locals_, tapes, undefined

    def name_stage(self):
        undefined = []
        for fn in self.fns.values():
            fn.calls, fn.locals, fn.tapes, und = self._resolve(fn.body, fn.params)
            undefined += und
        self.entry_info = {}
        for label, body in self.entries:
            c, l, tp, und = self._resolve(body)
            self.entry_info[label] = (c, l, tp)
            undefined += und
        for _, pos in undefined:
            self.diag('TH057', pos)
        # recursion anywhere, dead included (TH019); record the
        # cyclic set so later abstract stages never unfold a
        # recursive callee (they would not terminate).
        state = {}
        self.cyclic_fns = set()
        def visit(n, stack):
            state[n] = 1
            for c, pos in self.fns[n].calls:
                if state.get(c) == 1:
                    self.diag('TH019', pos)
                    self.cyclic_fns.update(stack[stack.index(c):]
                                           if c in stack else [c, n])
                    self.cyclic_fns.add(n)
                elif state.get(c, 0) == 0:
                    visit(c, stack + [n])
            state[n] = 2
        for n in self.fns:
            if state.get(n, 0) == 0:
                visit(n, [])

    def _th060_stage(self, toks):
        """TH060 (spec 5.5.1): a call from prep (or a top-level
        initializer, which runs in the same sequence) whose call
        chain reads/writes a global before that global's
        declaration/initialization has completed.  Direct prep
        references before declaration are TH010 (scope stage);
        only the function-mediated form is TH060.  Completion is
        the terminating ';' of the global declaration, in source
        order across top-level declarations and prep-root
        declarations."""
        self._compute_globals()
        globals_ = set(self._globals)
        if not globals_ or not self.fns:
            return
        complete = {}

        def note(name, end_pos):
            if name in globals_:
                complete[name] = min(end_pos,
                                     complete.get(name, end_pos))

        # Top-level var/val/tape declarations (brace depth 0).
        depth, i = 0, 0
        while i < len(toks):
            t = toks[i]
            if t.text == '{':
                depth += 1
            elif t.text == '}':
                depth -= 1
            elif depth == 0 and t.text in ('var', 'val') \
                    and i + 1 < len(toks) \
                    and toks[i + 1].kind == 'ident':
                j, d = i + 1, 0
                while j < len(toks) and not (d == 0
                                             and toks[j].text == ';'):
                    d += (toks[j].text in '([{') \
                        - (toks[j].text in ')]}')
                    j += 1
                note(toks[i + 1].text,
                     toks[j].pos if j < len(toks) else t.pos)
                i = j
            elif depth == 0 and t.text == 'tape':
                span = self._tape_span(toks, i)
                if span:
                    note(span['name_tok'].text,
                         toks[span['end'] - 1].pos)
                    i = span['end'] - 1
            i += 1
        # Prep-root declarations complete at their ';' inside prep.
        for label, body in self.entries:
            if label != 'prep':
                continue
            depth, i = 0, 0
            while i < len(body):
                t = body[i]
                if t.text == '{':
                    depth += 1
                elif t.text == '}':
                    depth -= 1
                elif depth == 0 and t.text in ('var', 'val') \
                        and i + 1 < len(body) \
                        and body[i + 1].kind == 'ident':
                    j, d = i + 1, 0
                    while j < len(body) and not (
                            d == 0 and body[j].text == ';'):
                        d += (body[j].text in '([{') \
                            - (body[j].text in ')]}')
                        j += 1
                    note(body[i + 1].text,
                         body[j].pos if j < len(body) else t.pos)
                    i = j
                elif depth == 0 and t.text == 'tape':
                    span = self._tape_span(body, i)
                    if span:
                        note(span['name_tok'].text,
                             body[span['end'] - 1].pos)
                        i = span['end'] - 1
                i += 1
        # Transitive global references per function (cached; the
        # call graph may be huge but each body is scanned once).
        direct = {}
        for name, fn in self.fns.items():
            local = set(fn.params) | set(fn.locals) \
                | {n for n, _l in fn.tapes}
            refs = set()
            for q, t in enumerate(fn.body):
                if t.kind != 'ident' or t.text not in globals_ \
                        or t.text in local:
                    continue
                if q and fn.body[q - 1].text == '.':
                    continue
                if q + 1 < len(fn.body) \
                        and fn.body[q + 1].text == '(':
                    continue  # call position, not a global access
                refs.add(t.text)
            direct[name] = refs
        closure = {}

        def refs_of(name, stack=()):
            if name in closure:
                return closure[name]
            if name in stack or name not in self.fns:
                return set()
            refs = set(direct.get(name, ()))
            for callee, _p in self.fns[name].calls:
                refs |= refs_of(callee, stack + (name,))
            closure[name] = refs
            return refs

        for label, body in self.entries:
            if label not in ('prep', 'top'):
                continue
            for q, t in enumerate(body):
                if t.kind != 'ident' or t.text not in self.fns:
                    continue
                if q + 1 >= len(body) or body[q + 1].text != '(':
                    continue
                if q and body[q - 1].text in ('.', 'fn'):
                    continue
                if any(complete.get(g, 0) > t.pos
                       for g in refs_of(t.text)):
                    self._sdiag('TH060', t.pos)

    # ---------- type checking subset ----------
    def _expr_type(self, expr):
        return self._infer(expr, expr[0].pos if expr else 0, emit=False)

    def _tape_index_const(self, idx_toks):
        """Constant tape index value (spec 3.3 / 3.4.3 ConstExpr:
        literals, Tokens.const, ident.length, constant operations
        and non-ppem casts; val variables stay dynamic), or
        (None, folding_error).  Dynamic index -> (None, None)."""
        toks = []
        i = 0
        while i < len(idx_toks):
            # ident.length is constant only for a tape declaration
            # visible at the use (3.4.3 item 3); a sibling block's
            # same-name tape does not resolve (K05-2)
            _len = self._tape_length_at(
                idx_toks[i].text, idx_toks[i].pos,
                global_fallback=False) \
                if i + 2 < len(idx_toks) else None
            if i + 2 < len(idx_toks) and idx_toks[i + 1].text == '.' \
                    and idx_toks[i + 2].text == 'length' \
                    and _len:
                n = _len
                toks.append(refparser.Token('int', str(n),
                                            idx_toks[i].pos, n))
                i += 3
            else:
                toks.append(idx_toks[i])
                i += 1
        v, ty, is_const, err = self._const_eval(toks)
        if err in ('TH049', 'TH061', 'TH106'):
            return None, err
        if is_const and ty == 'int' and not err:
            return v, None
        return None, None

    def _scoped_type(self, name, pos):
        """K05 (C): type of the innermost visible declaration of
        name at source position pos, or None.  Entries are
        (name, type, decl_pos, scope_end_pos) built by type_stage
        in source order (fn params + var/val decls); the latest
        declaration whose scope still contains pos wins, so
        sibling blocks, distinct fn params and distinct glyph
        locals no longer share one flat name slot.  Prep/top
        globals resolve through _var_type_at, not this table."""
        best = None
        for n, ty, dpos, end in getattr(self, '_scoped_types', ()):
            if n == name and dpos < pos < end:
                if best is None or dpos >= best[0]:
                    best = (dpos, ty)
        return best[1] if best else None

    def _var_type_at(self, name, pos):
        """K05-3: scalar type visible at pos: innermost scoped
        declaration, else a prep/top root global (visible in
        fn/glyph bodies regardless of textual order, 3.7), else
        None.  Replaces the old flat-table fallback, through which
        a local/param type leaked into other bodies (e.g. an
        assignment to an undeclared name matching another glyph's
        local type passed silently)."""
        ty = self._scoped_type(name, pos)
        if ty is not None:
            return ty
        return getattr(self, '_global_var_types', {}).get(name)

    def _tape_decl_at(self, decls, name, pos, global_fallback=True):
        """K05-2: value of the innermost visible tape declaration
        of name at pos from a name -> [(decl_pos, value, until)]
        registry, or None.  A global tape (top-level / prep root)
        is visible to fn/glyph bodies regardless of textual order
        (3.7), so with global_fallback its declaration resolves
        even before its textual position; a local tape never
        resolves outside its lexical scope (sibling compute
        blocks / other glyphs included)."""
        best = None
        for dpos, val, until in decls.get(name, ()):
            if dpos < pos < until:
                if best is None or dpos >= best[0]:
                    best = (dpos, val)
        if best is not None:
            return best[1]
        if global_fallback and name in getattr(
                self, '_global_tape_names', ()):
            for dpos, val, until in decls.get(name, ()):
                if until == float('inf'):
                    return val
        return None

    def _tape_elem_type(self, name, pos):
        """Scoped tape element type at pos, or None if no visible
        tape declaration of that name (not a tape here)."""
        return self._tape_decl_at(
            getattr(self, '_tape_type_decls', {}), name, pos)

    def _tape_length_at(self, name, pos, global_fallback=True):
        return self._tape_decl_at(
            getattr(self, '_tape_length_decls', {}), name, pos,
            global_fallback=global_fallback)

    def _geo_env_at(self, pos):
        """K05-2: (env, token_env) of geometric / TokenRef aliases
        visible at source position pos, from the per-glyph
        bindings geometry_type_stage recorded (decl_pos,
        decl_end, scope_end).  Same-name aliases in other glyphs
        or ended sibling blocks do not leak in; the latest
        visible declaration wins.  Before geometry_type_stage
        runs there are no bindings, matching the old flat env."""
        env, token_env = {}, {}
        for bindings in getattr(self, 'geo_bindings', ()) or ():
            for b in bindings:
                if b.get('decl_end', b['decl_pos']) < pos \
                        < b['scope_end']:
                    h = b['handle']
                    if h['kind'] == 'token':
                        token_env[b['name']] = h['token']
                        env.pop(b['name'], None)
                    else:
                        env[b['name']] = h
                        token_env.pop(b['name'], None)
        return env, token_env

    def _geo_handle_at(self, name, pos):
        env, _tenv = self._geo_env_at(pos)
        return env.get(name)

    def _geo_alias_chain_head(self, span):
        """Head token when span is exactly a geometric/TokenRef
        alias chain -- ident ('.' ident)*, optionally wrapped in
        parentheses -- whose head is a visible alias, else None.
        Direct selector chains (VerticalPair.Leftmost.Outer,
        Baseline), Contour/raw_pt forms and unknown heads are not
        alias chains: their trailing-index diagnosis stays with
        the extraction stage (TH004), as before (compiler109
        residual B).  Before geometry_type_stage records the
        bindings, the scoped type table still fixes the alias's
        static type (compiler101 prebuild).

        Grouping parentheses anywhere in the chain are
        transparent ((vp).Outer, ((vp).Outer), (vp.Outer)):
        stripping only whole-span wrapping left ((vp).Outer)
        unrecognized, so a trailing [0]/() on it was silently
        dropped in a value context (compiler127 residual B).
        A span containing anything but parentheses, idents and
        dots (Contour[0]..., raw_pt(0), a call) is still not
        an alias chain, and a direct selector head still
        fails the alias lookup below."""
        toks = [t for t in span if t.text not in ('(', ')')]
        if not toks or len(toks) % 2 == 0:
            return None
        for i, t in enumerate(toks):
            if i % 2 == 0:
                if t.kind not in ('ident', 'keyword'):
                    return None
            elif t.text != '.':
                return None
        head = toks[0]
        env, token_env = self._geo_env_at(head.pos)
        if head.text in env or head.text in token_env or \
                self._var_type_at(head.text, head.pos) in GEO_TYPES:
            return head
        return None

    def _infer(self, expr, pos=0, emit=True, env=None):
        """Scalar type inference: (type|None, zero_polymorphic).
        Emits TH104 binary/assign, TH023 comparison, TH038 unit vs
        non-zero int, TH024 unary. Unknown subexprs stay unknown
        (geometric chains, selector heads) without diagnostics."""
        toks = list(expr); idx = [0]; errs = []
        def peek(): return toks[idx[0]] if idx[0] < len(toks) else None
        def nxt():
            t = peek(); idx[0] += 1; return t
        def consume_call():
            # peek() is '('; consume through the matching ')'
            depth = 0
            while peek():
                x = nxt()
                depth += (x.text == '(') - (x.text == ')')
                if depth == 0:
                    break
        def consume_members():
            members = []
            while peek() and peek().text == '.' \
                    and idx[0] + 1 < len(toks):
                nxt(); mm = nxt()
                if mm:
                    members.append(mm.text)
            return members
        def primary():
            _start = idx[0]
            ty, z = primary_inner()
            if ty == 'void' and peek() \
                    and peek().text in ('.', '['):
                # A member/call/index continuation on a void
                # result (Baseline.AlignToGrid().ShiftX(1.px),
                # (fv()).Foo(), raw_pt(0).Touch().AlignToGrid()):
                # the whole form stays a void subexpression, so a
                # value context reports the void use itself
                # (TH104 argument/assignment/cast, TH107
                # condition), as for the unchained call.  Leaving
                # the continuation unconsumed made the enclosing
                # call/cast result look like a scalar with an
                # undefined member (TH059) at the same position,
                # which outranked the TH104 by code order
                # (compiler116 residual B).  The statement form
                # is diagnosed in geometry_type_stage (TH014);
                # consuming here emits nothing.
                while peek() and peek().text in ('.', '['):
                    if peek().text == '.':
                        nxt(); nxt()
                    else:
                        _open = nxt().text
                        _close = ']'
                        depth = 1
                        while peek() and depth:
                            x = nxt()
                            depth += (x.text == _open) \
                                - (x.text == _close)
                    if peek() and peek().text == '(':
                        consume_call()
                return 'void', False
            if ty in KNOWN_TYPES and peek() \
                    and peek().text in ('(', '['):
                # A call/index continuation on a scalar result
                # (my_fn()(), my_fn()[0], 1(), (1)[0], val x =
                # ppem()): the primary is complete and is neither
                # callable (TH065, 5.5.3) nor indexable (TH066,
                # 3.3).  Leaving the continuation unconsumed
                # silently dropped it wherever the geometry
                # Checker does not run -- an unused fn body
                # accepted val x = my_fn()(); and generated the
                # bare call -- and turned it into the extraction
                # TH004 in a glyph (compiler123 residual B).
                # A declared Tokens.<name> is the same scalar
                # primary: bare Tokens.W()/W[0] used to be
                # excluded here, so an unused fn body accepted
                # them and a glyph reported the extraction
                # TH004, while the parenthesized (Tokens.W)()
                # already reported TH065/TH066 (compiler124
                # residual B).
                # Consume the whole trailing postfix chain so a
                # further .member/[index]/(call) does not leak.
                errs.append('TH065' if peek().text == '('
                            else 'TH066')
                while peek() and peek().text in ('.', '[', '('):
                    if peek().text == '.':
                        nxt(); nxt()
                    else:
                        _open = nxt().text
                        _close = ']' if _open == '[' else ')'
                        depth = 1
                        while peek() and depth:
                            x = nxt()
                            depth += (x.text == _open) \
                                - (x.text == _close)
                return None, False
            if ty in KNOWN_TYPES and peek() \
                    and peek().text == '.':
                # Member access on a scalar value (10.foo,
                # 10.px.foo, ppem.foo, cast<px>(x).foo): the
                # literal/expression is complete, so this is an
                # undefined member, TH059 (spec 2.6.1 table, 3.3).
                # Geometric chains return handle types above and
                # are not affected.
                errs.append('TH059')
                while peek() and peek().text == '.':
                    nxt(); nxt()
                if peek() and peek().text == '(':
                    depth = 0
                    while peek():
                        x = nxt()
                        depth += (x.text == '(') - (x.text == ')')
                        if depth == 0:
                            break
                return None, False
            if ty in GEO_TYPES and peek() \
                    and peek().text in ('[', '(', '.'):
                # A postfix continuation on a geometric/TokenRef
                # alias value reached through parentheses
                # ((e)[0], (e)(), (e).AlignToGrid(),
                # (vp).Outer): the parenthesized primary returned
                # the handle type and left the continuation
                # unconsumed, so a value context silently
                # accepted it and generated the bare alias --
                # val x = (e)(); / (e).ShiftX(1.px); /
                # (vp).Width.ConstrainTo(Tokens.W); and the
                # comparison (vp).Outer == (vp).Outer all
                # generated the declaration-only bytes, while
                # the unparenthesized forms are TH065 / TH104
                # (void value) / TH023 (compiler125 residual B;
                # the index form is compiler109 residual B).
                # Direct selector chains keep their extraction
                # TH004 via the alias-head check; an inapplicable
                # member already returned unknown with TH014
                # above.  Consume the whole trailing chain so a
                # further .member/[index]/(call) does not leak;
                # name resolution inside a call/index argument
                # (zz -> TH010) keeps its earlier phase, as for
                # e[zz].
                head = self._geo_alias_chain_head(
                    toks[_start:idx[0]])
                if head is not None:
                    def consume_trailing():
                        while peek() and peek().text in (
                                '[', '.', '('):
                            if peek().text == '.':
                                nxt(); nxt()
                            else:
                                _open = nxt().text
                                _close = (']' if _open == '['
                                          else ')')
                                depth = 1
                                while peek() and depth:
                                    x = nxt()
                                    depth += (x.text == _open) \
                                        - (x.text == _close)
                    if peek().text == '[':
                        # only tape/Contour are indexable (3.3)
                        errs.append(('TH066', head.pos))
                        consume_trailing()
                        return None, False
                    if peek().text == '(':
                        # a handle is not callable (5.5.3)
                        errs.append(('TH065', head.pos))
                        consume_trailing()
                        return None, False
                    _base_end = idx[0]
                    members = consume_members()
                    if peek() and peek().text == '(':
                        consume_call()
                        if members and members[-1] in GEO_METHODS:
                            # a geometric method call is a void
                            # subexpression, like the
                            # unparenthesized e.AlignToGrid():
                            # a value context reports TH104, a
                            # comparison TH023, and receiver /
                            # context applicability stays with
                            # the geometry stage (TH014/TH056).
                            consume_trailing()
                            return 'void', False
                        errs.append(('TH014', head.pos))
                        consume_trailing()
                        return None, False
                    _genv, _tenv = self._geo_env_at(head.pos)
                    h, _err = self._chain_handle(
                        ''.join(x.text
                                for x in toks[_start:_base_end])
                        + ''.join('.' + x for x in members),
                        _genv, _tenv)
                    if h is None and _err is None:
                        h, _err = self._apply_geo_members(
                            self._handle(ty, ty, None, head.text,
                                         'edge'), members)
                    if _err or h is None or h['kind'] in (
                            'intermediate', 'token_candidate',
                            'width'):
                        errs.append(('TH014', head.pos))
                        return None, False
                    if peek() and peek().text == '[':
                        # A valid member chain followed by an
                        # index ((vp).Outer[0], (hb).Top[0]):
                        # only tape/Contour are indexable
                        # (3.3), as for the unparenthesized
                        # vp.Outer[0] and the constant contexts
                        # (compiler126).  Returning the handle
                        # type with the index unconsumed let a
                        # value context silently accept it and
                        # generate the bare alias -- val x =
                        # (vp).Outer[0]; and even var x: int =
                        # (vp).Outer[0]; generated the
                        # declaration-only bytes (compiler127
                        # residual B, the last representative
                        # silent pass found by the type-checking
                        # completeness sweep).  An inapplicable
                        # member keeps TH014 above.
                        errs.append(('TH066', head.pos))
                        consume_trailing()
                        return None, False
                    return h['static'], False
            if ty == 'int' and z:
                # zero polymorphism is a token-form property (2.6.1):
                # --0, -(-0), (((0))) are not zero-polymorphic
                z = refparser.is_zero_polymorphic(
                    ''.join(x.text for x in toks[_start:idx[0]]))
            return ty, z
        def primary_inner():
            t = nxt()
            if t is None:
                return None, False
            if t.text == '(':
                v = or_expr()
                if peek() and peek().text == ')':
                    nxt()
                return v
            if t.kind == 'int':
                return 'int', refparser.is_zero_polymorphic(t.text)
            if t.kind in UNITS:
                return t.kind, False
            if t.text in ('true', 'false'):
                return 'bool', False
            if t.text == 'ppem':
                return 'int', False
            if t.text == 'Tokens' and peek() and peek().text == '.':
                nxt(); name = nxt()
                d = self.token_defs.get(name.text if name else '')
                if d is None:
                    # An undeclared Tokens.<name> is TH005
                    # (3.2.2/5.6.2(5)).  Returning unknown with
                    # no diagnostic left it to stages that do
                    # not run on an unused fn body, which
                    # accepted val x = Tokens.zz; (and every
                    # postfix form) and generated the bare
                    # glyph, while glyph/prep/compute/top-level
                    # and a called fn reported TH005
                    # (compiler124 residual B).
                    errs.append(('TH005', t.pos))
                    return None, False
                return ('px' if d['kind'] == 'val' else d['type']), False
            if t.text == 'cast' and peek() and peek().text == '<':
                nxt()
                _tstart = idx[0]
                target = nxt()
                tname = target.text if target else ''
                # cast<tape<...>>: consume the whole type span;
                # an unknown nested element type is TH051, the
                # tape cast itself is TH104 (spec 3.3/3.5)
                _tend = self._type_span_end(toks, _tstart)
                _elem_unknown = False
                if tname == 'tape':
                    _k = _tstart
                    _elem = toks[_k + 2] if _k + 2 < len(toks) \
                        and toks[_k + 1].text == '<' else None
                    while _elem is not None and _elem.text == 'tape':
                        _k += 2
                        _elem = toks[_k + 2] if _k + 2 < len(toks) \
                            and toks[_k + 1].text == '<' else None
                    _elem_unknown = _elem is not None and \
                        _elem.text not in KNOWN_TYPES and \
                        _elem.text not in GEO_TYPES
                idx[0] = _tend
                if peek() and peek().text == '>':
                    nxt()
                ity, _iz = (None, False)
                if peek() and peek().text == '(':
                    nxt(); ity, _iz = or_expr()
                    if peek() and peek().text == ')':
                        nxt()
                if _elem_unknown:
                    errs.append('TH051')
                elif tname in GEO_TYPES or tname == 'tape':
                    errs.append('TH104')
                elif tname not in KNOWN_TYPES:
                    errs.append('TH051')
                elif ity is not None and ity != tname and \
                        (tname, ity) not in CAST_ALLOWED:
                    errs.append('TH104')
                return (tname if tname in KNOWN_TYPES else None), False
            if t.kind in ('ident', 'keyword'):
                name = t.text
                if name == 'raw_pt' and peek() and peek().text == '(':
                    # index ConstExpr validation owns arity/constancy/
                    # type (TH016 > TH044 > TH104); do not also infer
                    # the index expression here
                    depth = 0
                    while peek():
                        x = nxt()
                        depth += (x.text == '(') - (x.text == ')')
                        if depth == 0:
                            break
                    # A geometric method call on the point is a
                    # void subexpression like any other receiver
                    # form, so raw_pt(0).AlignToGrid() ==
                    # raw_pt(1).AlignToGrid() is the comparison
                    # TH023, not a PointRef/bool mismatch TH104
                    # (compiler101 residual B).  Any other member
                    # (raw_pt(0).Width, .Foo, a method name without
                    # a call, .Width.ConstrainTo(...)) is an
                    # inapplicable member on a PointRef, TH014
                    # (3.6); leaving it unconsumed silently dropped
                    # it in a declaration and turned it into the
                    # extraction TH004 elsewhere (compiler102
                    # residual B).
                    if peek() and peek().text == '.' \
                            and idx[0] + 2 < len(toks) \
                            and toks[idx[0] + 1].text in GEO_METHODS \
                            and toks[idx[0] + 2].text == '(':
                        nxt(); nxt()
                        consume_call()
                        return 'void', False
                    if peek() and peek().text == '.':
                        consume_members()
                        if peek() and peek().text == '(':
                            consume_call()
                        errs.append(('TH014', t.pos))
                        return None, False
                    return 'PointRef', False
                if peek() and peek().text == '[':
                    nxt(); _istart = idx[0]
                    ity, _iz = or_expr()
                    idx_toks = toks[_istart:idx[0]]
                    _closed = bool(peek()
                                   and peek().text == ']')
                    if _closed:
                        nxt()
                    if name == 'Contour':
                        if not _closed:
                            # compiler179 F3: the index
                            # expression itself carries the
                            # error (Contour[arr()[0]] TH065,
                            # Contour[fv()()] TH104,
                            # Contour[e.AlignToGrid()()]
                            # TH104): its trailing continuation
                            # stopped the index parse before
                            # ']', and reading that continuation
                            # as a call/member on the Contour
                            # chain masked the index error with
                            # TH014 in the Contour[] context
                            # alone.  Skip to the matching ']'
                            # and let index validation own it.
                            _depth = 0
                            while peek():
                                _x = nxt()
                                if _x.text in '([{':
                                    _depth += 1
                                elif _x.text in ')]}':
                                    if _depth == 0 and \
                                            _x.text == ']':
                                        break
                                    _depth -= 1
                            _members = consume_members()
                            if _members and _members[-1] in \
                                    GEO_METHODS and peek() \
                                    and peek().text == '(':
                                consume_call()
                                return 'void', False
                            if peek() and peek().text == '(':
                                consume_call()
                            return 'PointRef', False
                        # Contour[i].Extremes.<dir> is a PointRef
                        # subexpression and a geometric method
                        # call on it is void, mirroring the
                        # whole-expression chain typing below;
                        # returning unknown here left the member
                        # chain unconsumed, so a comparison of two
                        # such calls surfaced as TH104/TH056
                        # instead of TH023 (compiler101 residual
                        # B).  Every other Contour form as a value
                        # (bare Contour[i], .Extremes alone, an
                        # unknown direction, a trailing member on
                        # the point such as .Extremes.Top.Width) is
                        # an intermediate/inapplicable member,
                        # TH014 (3.2.1/3.6); leaving it unconsumed
                        # silently dropped it in a declaration
                        # (compiler102 residual B).  A method call
                        # keeps the void typing above; receiver
                        # applicability for the call form is owned
                        # by the geometry-type stage.
                        members = consume_members()
                        if members and members[-1] in GEO_METHODS \
                                and peek() and peek().text == '(':
                            consume_call()
                            return 'void', False
                        called = bool(peek()
                                      and peek().text == '(')
                        if called:
                            consume_call()
                        if not called and len(members) == 2 \
                                and members[0] == 'Extremes' \
                                and members[1] in (
                                    'Top', 'Bottom', 'Left',
                                    'Right'):
                            return 'PointRef', False
                        errs.append(('TH014', t.pos))
                        return None, False
                    elem = self._tape_elem_type(name, t.pos)
                    if elem is None:
                        if self._scoped_type(name, t.pos) or \
                                self._geo_handle_at(name, t.pos) or \
                                (env is not None and name in env) or \
                                self._var_type_at(name, t.pos):
                            # indexing a scalar / geometric handle
                            # (incl. alias) / TokenRef: TH066 (3.3)
                            errs.append('TH066')
                        elif name in self.fns:
                            # indexing a function identifier is a
                            # value/reference use without a call,
                            # TH058 (5.5.3), not the extraction
                            # TH004 it fell through to as an
                            # unknown chain head (compiler104
                            # residual B)
                            errs.append(('TH058', t.pos))
                        return None, False
                    if ity not in (None, 'int'):
                        errs.append('TH104')
                    length = self._tape_length_at(name, t.pos)
                    if length:
                        # constant index (any ConstExpr form, not
                        # only a literal) out of [0, N-1] is TH025;
                        # folding errors inside the index are
                        # TH049/TH061/TH106 (spec 3.3 / 3.4)
                        v, ferr = self._tape_index_const(idx_toks)
                        if ferr:
                            errs.append(ferr)
                        elif v is not None and not 0 <= v < length:
                            errs.append('TH025')
                    return elem, False
                if peek() and peek().text == '.':
                    nxt(); member = nxt()
                    if member and member.text == 'length' and \
                            self._tape_elem_type(name, t.pos) \
                            is not None:
                        return 'int', False
                    if self._tape_elem_type(name, t.pos) \
                            is not None or \
                            self._var_type_at(name, t.pos) \
                                in KNOWN_TYPES or \
                            (env is not None
                             and env.get(name) in KNOWN_TYPES):
                        # scalar/tape member other than tape.length
                        errs.append('TH059')
                        while peek() and peek().text == '.':
                            nxt(); nxt()
                        if peek() and peek().text == '(':
                            depth = 0
                            while peek():
                                x = nxt()
                                depth += (x.text == '(') - \
                                    (x.text == ')')
                                if depth == 0:
                                    break
                        return None, False
                    if name in self.fns:
                        # A member access on a function identifier
                        # (my_fn.length / .foo / .AlignToGrid())
                        # is a value/reference use without a call,
                        # TH058 (5.5.3), like the bare name and
                        # (my_fn).length.  Falling through to the
                        # geometric chain left the head unknown:
                        # .length was silently accepted and
                        # generated as the int constant 0, other
                        # members became the extraction TH004
                        # (compiler104 residual B).  A same-name
                        # tape/variable declaration is TH011 and
                        # outranks this by phase; its .length /
                        # TH059 handling above is unchanged.
                        consume_members()
                        if peek() and peek().text == '(':
                            consume_call()
                        errs.append(('TH058', t.pos))
                        return None, False
                    # geometric chain: consume members/call args
                    members = [member.text] if member else []
                    members += consume_members()
                    called = False
                    if peek() and peek().text == '(':
                        called = True
                        consume_call()
                    if called and members and \
                            members[-1] in GEO_METHODS:
                        return 'void', False
                    _genv, token_env = self._geo_env_at(t.pos)
                    h, _err = self._chain_handle(
                        name + ''.join('.' + x for x in members),
                        _genv, token_env)
                    if h is None and _err is None:
                        # Before geometry_type_stage records the
                        # alias bindings (tape-length validation,
                        # Shift arguments inside that stage), the
                        # static type is still fixed by the
                        # declaration in the scoped type table
                        # (compiler101 prebuild); member
                        # applicability follows the static type.
                        _sty = self._var_type_at(name, t.pos)
                        if _sty in GEO_TYPES:
                            h, _err = self._apply_geo_members(
                                self._handle(_sty, _sty, None, name,
                                             'edge'), members)
                    if not called and h is not None \
                            and h['kind'] not in (
                                'intermediate', 'token_candidate',
                                'width'):
                        return h['static'], False
                    # An inapplicable member (Baseline.Width,
                    # VerticalPair.Leftmost.Foo, an alias's
                    # e.Width), a width/intermediate chain used as
                    # a value (p.Width, VerticalPair.Width), or a
                    # method name without a call is TH014
                    # (3.2.1/3.6).  Returning unknown here let an
                    # alias form pass entirely (p.Width == 1 was
                    # accepted) and turned a direct head into the
                    # extraction TH004 (compiler102 residual B).
                    # An unknown head (h and _err both None) stays
                    # unknown: name resolution owns it (TH010, or
                    # TH004 for an unknown selector-like chain).
                    if _err or (h is not None and (
                            called or h['kind'] in (
                                'intermediate', 'width'))):
                        errs.append(('TH014', t.pos))
                    return None, False
                if peek() and peek().text == '(':
                    nxt(); args = []
                    if peek() and peek().text != ')':
                        while True:
                            args.append(or_expr())
                            if peek() and peek().text == ',':
                                nxt(); continue
                            break
                    if peek() and peek().text == ')':
                        nxt()
                    ptypes = self.fn_param_types.get(name, [])
                    for (at, az), pt in zip(args, ptypes):
                        if at and pt in KNOWN_TYPES and at != pt:
                            errs.append('TH104')
                        if at == 'void':
                            errs.append('TH104')
                    if name in self.fns:
                        return self.fn_ret.get(name) or 'void', False
                    return self.fn_ret.get(name), False
                if name in self.fns:
                    # Function identifiers are not first-class
                    # values (spec 5.5.3): value/reference use
                    # without a call is TH058, not a generic
                    # type mismatch.
                    errs.append('TH058')
                    return None, False
                if env is not None and name in env:
                    return env[name], False
                scoped = self._var_type_at(name, t.pos)
                if scoped is not None:
                    return scoped, False
                _gh = self._geo_handle_at(name, t.pos)
                if _gh is not None:
                    return _gh['static'], False
                _genv, _tenv = self._geo_env_at(t.pos)
                if name in _tenv:
                    return 'TokenRef', False
                # Bare geometric heads: Baseline/CapHeight are
                # EdgeRef values (3.2.1), so a comparison/arithmetic
                # operand is typed like any other edge instead of
                # unknown (Baseline == CapHeight was the extraction
                # TH004, not TH023); VerticalPair/HorizontalBar/
                # Contour alone are intermediate entities, TH014
                # as a value (compiler102 residual B).
                if name in ('Baseline', 'CapHeight'):
                    return 'EdgeRef', False
                if name in ('VerticalPair', 'HorizontalBar',
                            'Contour'):
                    errs.append(('TH014', t.pos))
                return None, False
            return None, False
        def unary():
            _start = idx[0]
            ty, z = unary_inner()
            if ty == 'int' and z:
                # zero polymorphism is a token-form property (2.6.1):
                # --0, -(-0), (((0))) are not zero-polymorphic
                z = refparser.is_zero_polymorphic(
                    ''.join(x.text for x in toks[_start:idx[0]]))
            return ty, z
        def unary_inner():
            t = peek()
            if t and t.text in ('-', '+', '!', '~'):
                nxt(); ty, z = unary()
                if t.text == '!':
                    if ty not in (None, 'bool'):
                        errs.append('TH024')
                    return 'bool', False
                if t.text == '~':
                    if ty not in (None, 'int'):
                        errs.append('TH024')
                    return 'int', False
                if ty in ('bool', 'void') or ty in GEO_TYPES:
                    # unary +/- on bool/void/geometric handle
                    errs.append('TH024')
                    return None, False
                return ty, z
            return primary()
        def combine(o, a, b):
            (ta, za), (tb, zb) = a, b
            if ta in GEO_TYPES or tb in GEO_TYPES or \
                    ta == 'void' or tb == 'void':
                errs.append('TH023' if o in
                            ('==', '!=', '<', '>', '<=', '>=')
                            else 'TH104')
                return None, False
            if o in ('&&', '||'):
                if (ta not in (None, 'bool')) or (tb not in (None, 'bool')):
                    errs.append('TH104')
                return 'bool', False
            if o in ('==', '!=', '<', '>', '<=', '>='):
                if ta == tb == 'bool' and o not in ('==', '!='):
                    errs.append('TH023')  # bool order comparison
                elif ta and tb and ta != tb:
                    if za or zb:
                        other = tb if za else ta
                        if other in UNITS:
                            pass  # zero-polymorphic comparison allowed
                        elif other == 'bool':
                            errs.append('TH023')
                    elif ta in UNITS and tb == 'int' or \
                            tb in UNITS and ta == 'int':
                        errs.append('TH038')
                    else:
                        errs.append('TH023')
                return 'bool', False
            if o in ('<<', '>>', '&', '|', '^'):
                if (ta not in (None, 'int') and not za) or \
                        (tb not in (None, 'int') and not zb):
                    errs.append('TH104')
                return 'int', False
            # arithmetic + - * / %: zero polymorphism does NOT
            # apply here (3.4.2); a zero literal is plain int, so
            # unit + 0 / bool + 0 fall through to TH104 while
            # unit * 0 / unit / 0 use the int-operand table rows
            # (the latter then folds to TH106 in _const_eval).
            if ta is None or tb is None:
                return ta or tb, False
            if ta == 'bool' or tb == 'bool':
                errs.append('TH104'); return None, False
            if ta == tb:
                if o == '/' and ta in UNITS:
                    return 'int', False
                if o == '*' and ta in UNITS:
                    errs.append('TH104'); return None, False
                return ta, False
            if o == '*' and 'int' in (ta, tb):
                return tb if ta == 'int' else ta, False
            if o in ('/', '%') and tb == 'int' and ta in UNITS:
                return ta, False
            errs.append('TH104')
            return None, False
        def level(sub, ops):
            def parse():
                v = sub()
                while peek() and peek().text in ops:
                    o = nxt().text
                    v = combine(o, v, sub())
                return v
            return parse
        mul = level(unary, ('*', '/', '%'))
        add = level(mul, ('+', '-'))
        shift = level(add, ('<<', '>>'))
        rel = level(shift, ('<', '>', '<=', '>='))
        eq = level(rel, ('==', '!='))
        band = level(eq, ('&',)); bxor = level(band, ('^',))
        bor = level(bxor, ('|',)); land = level(bor, ('&&',))
        or_expr = level(land, ('||',))
        # zero-polymorphic whole-expression forms: -(0), ((0)), +0 ...
        joined = ''.join(t.text for t in toks)
        if refparser.is_zero_polymorphic(joined):
            return 'int', True
        # whole-expression geometric chain / geo method call: static
        # handle type (void for methods), so scalar contexts reject
        # it with TH104 instead of treating it as unknown.  The
        # method-argument pattern below is greedy (.*), so it must
        # only apply when the expression really is one chain: a
        # top-level operator means the right-hand side is a
        # separate operand, and swallowing it into the argument
        # list typed e.g. AlignToGrid() == AlignToGrid() as a
        # single void call, which the declaration check then
        # reported as TH104 instead of the comparison's TH023
        # (3.4; compiler101 residual B).  Operators inside call
        # arguments / indices are nested and do not block this.
        _depth = 0
        _top_op = False
        for _t in toks:
            if _t.text in '([{':
                _depth += 1
            elif _t.text in ')]}':
                _depth -= 1
            elif _depth == 0 and _t.text in (
                    '==', '!=', '<', '>', '<=', '>=', '+', '-', '*',
                    '/', '%', '&', '|', '^', '<<', '>>', '&&', '||',
                    '=', '+=', '-=', '*=', '/=', '%=', '&=', '|=',
                    '^=', '<<=', '>>=', ',', '?', ':'):
                _top_op = True
                break
        gm = None if _top_op else re.fullmatch(
            r'(VerticalPair\.\w+|HorizontalBar\.\w+'
            r'|Contour\[\d+\]\.Extremes\.\w+|Baseline|CapHeight'
            r'|raw_pt\(\d+\)|[A-Za-z_]\w*)((?:\.\w+)*)'
            r'(?:\.(AlignToGrid|ConstrainTo|InterpolateBetween|Touch'
            r'|ShiftX|ShiftY|Shift)\(.*\))?', joined)
        _gpos = toks[0].pos if toks else pos
        _genv, token_env = self._geo_env_at(_gpos)
        if gm and (gm.group(1).split('.')[0] in
                   ('VerticalPair', 'HorizontalBar', 'Contour',
                    'Baseline', 'CapHeight', 'raw_pt')
                   or gm.group(1) in _genv
                   or gm.group(1) in token_env):
            h, _err = self._chain_handle(
                gm.group(1) + gm.group(2), _genv, token_env)
            # A width/intermediate chain as a whole value is not a
            # handle type (3.2.1: TH014); fall through to the
            # operand parser, which diagnoses it, instead of
            # returning the pseudo-type 'Width'/'Height' that
            # scalar contexts then treated as unknown (if (p.Width)
            # was TH107, cast<int>(p.Width) TH104; compiler102
            # residual B).  A method call on it still parses as a
            # void call there, as before.
            if h is not None and h['kind'] not in (
                    'intermediate', 'token_candidate', 'width'):
                return ('void' if gm.group(3) else h['static']), False
        result = or_expr() if toks else (None, False)
        if emit:
            # Constant-folding internal errors apply to every
            # constant subexpression, not only ConstExpr contexts
            # (spec 3.4: TH049 overflow, TH061 shift amount,
            # TH106 division by zero; short-circuit operands are
            # checked symmetrically).  _const_eval already
            # implements the folding rules; other error codes it
            # reports (TH022 geometric, TH001 form) belong to
            # their own stages and are not re-emitted here.
            _v, _ty, _c, err = self._const_eval(toks)
            if err in ('TH049', 'TH061', 'TH106') and err not in [
                    e[0] if isinstance(e, tuple) else e
                    for e in errs]:
                errs.append(err)
            for e in dict.fromkeys(errs):
                # an entry may carry its own position (the chain
                # head for an inapplicable geometric member), so
                # same-construct priorities that order by position
                # (TH007 at the raw_pt head, context spans) keep
                # their existing outcome
                if isinstance(e, tuple):
                    self._sdiag(e[0], e[1])
                else:
                    self._sdiag(e, pos)
        return result

    @staticmethod
    def _compound_ok(op, lt, ty, z):
        """Compound assignment typing (spec 3.4 / 7.1): the base
        binary operation must be in the operator table and its
        result type must equal the left-hand type, else TH104.
        '=' is the plain assignment check.  Unknown types pass."""
        if lt not in KNOWN_TYPES or ty is None:
            return True
        if op == '=':
            return ty == lt
        base = op[:-1]
        if base in ('<<', '>>', '&', '|', '^'):
            return lt == 'int' and ty == 'int'
        # zero polymorphism does not apply to compound assignment
        # either (3.4.2): RHS 0 is plain int, so unit += 0 is
        # TH104 while unit *= 0 / unit /= 0 use the int rows
        # (x /= 0 is then TH106, checked by the caller).
        if lt == 'bool' or ty == 'bool':
            return False
        if lt == ty:
            if base == '*' and lt in UNITS:
                return False
            if base == '/' and lt in UNITS:
                return False  # result int != unit LHS
            return True
        if base == '*' and 'int' in (lt, ty):
            return (ty if lt == 'int' else lt) == lt
        if base in ('/', '%') and ty == 'int' and lt in UNITS:
            return True
        return False

    def _check_body_types(self, body):
        """Assignment / return / condition type checks in one body.
        Fn params resolve through _scoped_types (built up front in
        type_stage), so no per-body type table is passed in."""
        i = 0
        def stmt_end(j):
            depth = 0
            while j < len(body):
                if body[j].text in '([{':
                    depth += 1
                elif body[j].text in ')]}':
                    depth -= 1
                elif depth == 0 and body[j].text in (';', ')'):
                    return j
                j += 1
            return j
        def compound_check(op, lt, rhs, pos):
            ty, z = self._infer(rhs, pos)
            if not self._compound_ok(op, lt, ty, z):
                self.diag('TH104', pos)
            elif op in ('/=', '%='):
                # x /= 0: constant zero divisor is TH106 even
                # though the LHS is dynamic (K05); a dynamic
                # divisor stays with the runtime guard
                v, _ty, is_const, err = self._const_eval(rhs)
                if is_const and not err and v == 0:
                    self._sdiag('TH106', pos)
        def header_part(part, pos):
            # for-init / for-update segment: assignment, compound
            # assignment, or a call/expression statement.  A
            # var/val declaration init is owned by the decl scan.
            if not part or part[0].text in ('var', 'val'):
                return
            pos = part[0].pos
            if len(part) > 1 and part[0].kind in ('ident', 'keyword') \
                    and part[1].text in ('=', '+=', '-=', '*=', '/=',
                                         '%=', '&=', '|=', '^=',
                                         '<<=', '>>='):
                lt = self._var_type_at(part[0].text, part[0].pos)
                compound_check(part[1].text, lt, part[2:], pos)
            elif len(part) > 2 and part[1].text == '[':
                depth, k = 0, 1
                while k < len(part):
                    depth += (part[k].text == '[') - (part[k].text == ']')
                    k += 1
                    if depth == 0:
                        break
                if k < len(part) and part[k].text in (
                        '=', '+=', '-=', '*=', '/=', '%=', '&=', '|=',
                        '^=', '<<=', '>>='):
                    self._infer(part[2:k - 1], pos)
                    compound_check(
                        part[k].text,
                        self._tape_elem_type(part[0].text,
                                             part[0].pos),
                        part[k + 1:], pos)
                else:
                    self._infer(part, pos)
            else:
                self._infer(part, pos)
        while i < len(body):
            t = body[i]
            if t.text == 'return' and i + 1 < len(body) \
                    and body[i + 1].text != ';':
                end = stmt_end(i + 1)
                self._infer(body[i + 1:end], t.pos)
                i = end; continue
            if t.text in ('if', 'while') and i + 1 < len(body) \
                    and body[i + 1].text == '(':
                depth, k = 0, i + 1
                while k < len(body):
                    depth += (body[k].text == '(') - (body[k].text == ')')
                    k += 1
                    if depth == 0:
                        break
                ty, _z = self._infer(body[i + 2:k - 1], t.pos)
                if ty not in (None, 'bool'):
                    self.diag('TH107', t.pos)
                i = k; continue
            if t.text == 'for' and i + 1 < len(body) \
                    and body[i + 1].text == '(':
                # for (init; cond; update): cond is bool-or-omitted
                # (TH107, incl. void), and init/cond/update inner
                # expressions are type-checked like any other
                depth, k = 0, i + 1
                while k < len(body):
                    depth += (body[k].text == '(') - (body[k].text == ')')
                    k += 1
                    if depth == 0:
                        break
                inner = body[i + 2:k - 1]
                parts, start, depth = [], 0, 0
                for q, x in enumerate(inner):
                    depth += (x.text in '([{') - (x.text in ')]}')
                    if depth == 0 and x.text == ';':
                        parts.append(inner[start:q]); start = q + 1
                parts.append(inner[start:])
                if len(parts) == 3:
                    header_part(parts[0], t.pos)
                    if parts[1]:
                        ty, _z = self._infer(parts[1], parts[1][0].pos)
                        if ty not in (None, 'bool'):
                            self.diag('TH107', parts[1][0].pos)
                    header_part(parts[2], t.pos)
                i = k; continue
            if t.kind in ('ident', 'keyword') and i + 1 < len(body) \
                    and body[i + 1].text in ('=', '+=', '-=', '*=', '/=',
                                             '%=', '&=', '|=', '^=',
                                             '<<=', '>>=') \
                    and not (i and body[i - 1].text in ('var', 'val', '.')):
                end = stmt_end(i + 2)
                lt = self._var_type_at(t.text, t.pos)
                compound_check(body[i + 1].text, lt,
                               body[i + 2:end], t.pos)
                i = end; continue
            if t.kind in ('ident', 'keyword') and i + 1 < len(body) \
                    and body[i + 1].text == '[':
                # tape[idx] op= expr
                depth, k = 0, i + 1
                while k < len(body):
                    depth += (body[k].text == '[') - (body[k].text == ']')
                    k += 1
                    if depth == 0:
                        break
                if k < len(body) and body[k].text in (
                        '=', '+=', '-=', '*=', '/=', '%=', '&=', '|=',
                        '^=', '<<=', '>>='):
                    end = stmt_end(k + 1)
                    ity, _iz = self._infer(body[i + 2:k - 1], t.pos)
                    if self._tape_elem_type(t.text, t.pos) \
                            is not None:
                        # write-side index: int type (TH104) and
                        # constant range (TH025), same as reads
                        if ity not in (None, 'int'):
                            self._sdiag('TH104', t.pos)
                        length = self._tape_length_at(t.text, t.pos)
                        if length:
                            v, _ferr = self._tape_index_const(
                                body[i + 2:k - 1])
                            if v is not None and \
                                    not 0 <= v < length:
                                self._sdiag('TH025', t.pos)
                    compound_check(
                        body[k].text,
                        self._tape_elem_type(t.text, t.pos),
                        body[k + 1:end], t.pos)
                    i = end; continue
            i += 1

    def _empty_glyph_side_effects(self, gi, body):
        """TH069 for a contour-count-0 simple glyph (spec 5.3/7.1).

        Triggers: compute/asm/when/stab blocks and a geometric
        operation on raw_pt (directly or via an alias) at glyph
        level or in a non-control unsafe chain.  A composite
        glyph is exempt (pure compute is legal there, geometric
        ops are TH032).  Context prohibitions inside the trigger
        construct outrank TH069 (TH032/TH056/TH014 > TH069);
        TH069 outranks the RawPoints permission TH007 for the
        same operation, recorded in _th069_suppress_th007 for
        raw_pt_stage.  A bare raw_pt reference is not a side
        effect and keeps its existing TH007/TH027 verdict."""
        if any(t.text == 'compose' for t in body):
            return
        if not hasattr(self, '_th069_suppress_th007'):
            self._th069_suppress_th007 = set()
        triggers = []   # (pos, span_lo, span_hi)
        aliases = {}    # name -> raw_pt token pos of its binding

        def stmt_end(toks, i):
            depth = 0
            while i < len(toks):
                x = toks[i]
                depth += (x.text in '([{') - (x.text in ')]}')
                if depth == 0 and x.text == ';':
                    return x.pos
                i += 1
            return toks[-1].pos if toks else 0

        def walk(toks, ctx):
            i = 0
            while i < len(toks):
                t = toks[i]
                if t.text in ('unsafe', 'compute', 'if', 'while',
                              'for', 'else', 'when', 'stab', 'asm'):
                    j = i + 1
                    if j < len(toks) and toks[j].text == '(':
                        depth = 0
                        while j < len(toks):
                            depth += (toks[j].text == '(') \
                                - (toks[j].text == ')')
                            j += 1
                            if depth == 0:
                                break
                    if j < len(toks) and toks[j].text == '{':
                        end = _brace_span(toks, j)
                        if end is not None:
                            if ctx == 'glyph' and t.text in (
                                    'compute', 'asm', 'when', 'stab'):
                                triggers.append(
                                    (t.pos, t.pos, toks[end - 1].pos))
                            nctx = ctx
                            if t.text == 'compute':
                                nctx = 'compute'
                            elif t.text in ('if', 'while', 'for',
                                            'else'):
                                nctx = 'control' if ctx == 'glyph' \
                                    else ctx
                            elif t.text in ('when', 'stab', 'asm'):
                                nctx = t.text if ctx == 'glyph' else ctx
                            walk(toks[j + 1:end - 1], nctx)
                            i = end; continue
                # raw_pt alias binding (val/var name [: T] = raw_pt(..)
                # or name = raw_pt(..) / name = alias)
                name = rhs = None
                if t.text in ('val', 'var') and i + 1 < len(toks) \
                        and toks[i + 1].kind == 'ident':
                    name = toks[i + 1].text
                    k = i + 2
                    while k < len(toks) and toks[k].text not in ('=', ';'):
                        k += 1
                    if k < len(toks) and toks[k].text == '=':
                        rhs = k + 1
                elif t.kind == 'ident' and i + 2 < len(toks) \
                        and toks[i + 1].text == '=':
                    name, rhs = t.text, i + 2
                if name is not None and rhs is not None:
                    k = rhs
                    while k < len(toks) and toks[k].text == '(':
                        k += 1
                    if k < len(toks) and toks[k].text == 'raw_pt':
                        aliases[name] = toks[k].pos
                    elif k < len(toks) and toks[k].text in aliases:
                        aliases[name] = aliases[toks[k].text]
                if ctx == 'glyph':
                    if t.text == 'raw_pt':
                        j = i + 1
                        if j < len(toks) and toks[j].text == '(':
                            depth = 0
                            while j < len(toks):
                                depth += (toks[j].text == '(') \
                                    - (toks[j].text == ')')
                                j += 1
                                if depth == 0:
                                    break
                        if j + 1 < len(toks) and toks[j].text == '.' \
                                and toks[j + 1].text in GEO_METHODS:
                            triggers.append(
                                (t.pos, t.pos, stmt_end(toks, i)))
                            self._th069_suppress_th007.add(t.pos)
                    elif t.text in aliases and i + 2 < len(toks) \
                            and toks[i + 1].text == '.' \
                            and toks[i + 2].text in GEO_METHODS:
                        triggers.append(
                            (t.pos, t.pos, stmt_end(toks, i)))
                        self._th069_suppress_th007.add(aliases[t.text])
                i += 1

        walk(body, 'glyph')
        for pos, lo, hi in triggers:
            if any(d.code in ('TH032', 'TH056', 'TH014')
                   and d.glyph == gi and lo <= d.pos <= hi
                   for d in self.diags):
                continue
            self.diag('TH069', pos, glyph=gi)

    def _prebuild_scoped_types(self, toks):
        """K05-4: build _scoped_types before geometry_type_stage.

        geometry_type_stage runs before type_stage (its alias
        bindings feed _infer), but it also type-checks Shift
        arguments, and a glyph/compute-local scalar variable was
        unknown there because _scoped_types was only built in
        type_stage: ShiftX(x) passed for x of ANY type.  This
        silent pre-pass records the same (name, type, decl_pos,
        scope_end) entries type_stage rebuilds with diagnostics;
        it emits nothing itself (unannotated types via
        _infer(emit=False), in source order so chains resolve)."""
        self._refresh_tape_decls()
        self._scoped_types = []
        for fn in self.fns.values():
            if not fn.body:
                continue
            for pname, pty in zip(
                    fn.params, self.fn_param_types.get(fn.name, [])):
                if pty in KNOWN_TYPES or pty in GEO_TYPES:
                    self._scoped_types.append(
                        (pname, pty, fn.pos, fn.body[-1].pos + 1))
        _match, _stack = {}, []
        for _q, _t in enumerate(toks):
            if _t.text == '{':
                _stack.append(_q)
            elif _t.text == '}' and _stack:
                _o = _stack.pop(); _match[_o] = _q; _match[_q] = _o
        _enclosing, _stack = {}, []
        for _q, _t in enumerate(toks):
            if _t.text == '}' and _stack:
                _stack.pop()
            _enclosing[_q] = _stack[-1] if _stack else None
            if _t.text == '{':
                _stack.append(_q)
        def _scope_end(idx):
            o = _enclosing.get(idx)
            if o is None or o not in _match:
                return 1 << 62
            return toks[_match[o]].pos
        i = 0
        while i < len(toks):
            t = toks[i]
            if t.text in ('tokens', 'metrics', 'kerning'):
                j = i + 1
                while j < len(toks) and toks[j].text != '{':
                    j += 1
                end = _brace_span(toks, j) if j < len(toks) else None
                i = end if end is not None else i + 1
                continue
            if t.text == 'tape' and i + 1 < len(toks) \
                    and toks[i + 1].text == '<':
                span = self._tape_span(toks, i)
                i = span['end'] if span else i + 1
                continue
            if t.text in ('var', 'val') and i + 1 < len(toks) \
                    and toks[i + 1].kind == 'ident':
                name = toks[i + 1].text
                j = i + 2
                decl_type = None
                if j < len(toks) and toks[j].text == ':':
                    decl_type = toks[j + 1].text \
                        if j + 1 < len(toks) else None
                    j = self._type_span_end(toks, j + 1)
                if j < len(toks) and toks[j].text == '=':
                    k, depth = j + 1, 0
                    while k < len(toks) and not (
                            depth == 0 and toks[k].text == ';'):
                        if toks[k].text in '([{':
                            depth += 1
                        elif toks[k].text in ')]}':
                            depth -= 1
                        k += 1
                    etype, _z = self._infer(toks[j + 1:k], t.pos,
                                            emit=False)
                    sty = decl_type if decl_type in KNOWN_TYPES \
                        or decl_type in GEO_TYPES else etype
                    if sty in KNOWN_TYPES or sty in GEO_TYPES:
                        self._scoped_types.append(
                            (name, sty, t.pos, _scope_end(i)))
                    i = k + 1; continue
                if decl_type in KNOWN_TYPES:
                    self._scoped_types.append(
                        (name, decl_type, t.pos, _scope_end(i)))
                i = j; continue
            i += 1

    def type_stage(self, toks):
        # tape lengths for constant-index range checks (TH025)
        self._refresh_tape_decls()
        # K05 (C) scoped type environment: brace spans + fn params
        # up front, var/val entries appended in source order below
        self._scoped_types = []
        for fn in self.fns.values():
            if not fn.body:
                continue
            for pname, pty in zip(
                    fn.params, self.fn_param_types.get(fn.name, [])):
                if pty in KNOWN_TYPES or pty in GEO_TYPES:
                    self._scoped_types.append(
                        (pname, pty, fn.pos, fn.body[-1].pos + 1))
        _match, _stack = {}, []
        for _q, _t in enumerate(toks):
            if _t.text == '{':
                _stack.append(_q)
            elif _t.text == '}' and _stack:
                _o = _stack.pop(); _match[_o] = _q; _match[_q] = _o
        _enclosing, _stack = {}, []
        for _q, _t in enumerate(toks):
            if _t.text == '}' and _stack:
                _stack.pop()
            _enclosing[_q] = _stack[-1] if _stack else None
            if _t.text == '{':
                _stack.append(_q)
        def _scope_end(idx):
            o = _enclosing.get(idx)
            if o is None or o not in _match:
                return 1 << 62
            return toks[_match[o]].pos
        # declarations anywhere: var/val name [: type] = expr ;
        i = 0
        while i < len(toks):
            t = toks[i]
            if t.text in ('tokens', 'metrics', 'kerning'):
                # design-space declarations are ConstExpr-checked in
                # design_stage, not as scalar var decls (3.4.3)
                j = i + 1
                while j < len(toks) and toks[j].text != '{':
                    j += 1
                end = _brace_span(toks, j) if j < len(toks) else None
                i = end if end is not None else i + 1
                continue
            if t.text == 'tape' and i + 1 < len(toks) and toks[i + 1].text == '<':
                span = self._tape_span(toks, i)
                if span is None:
                    i += 1; continue
                # element/scope/length diagnosis is owned by the
                # scope stage (top-level by _tape_decl), spec 3.3
                i = span['end']; continue
            if t.text in ('var', 'val') and i + 1 < len(toks) \
                    and toks[i + 1].kind == 'ident':
                name = toks[i + 1].text
                j = i + 2
                decl_type = None
                if j < len(toks) and toks[j].text == ':':
                    if not (j + 1 < len(toks)
                            and toks[j + 1].text == 'tape'):
                        # tape annotation is scope-stage owned (3.3)
                        self._check_type_name(toks, j + 1)
                    decl_type = toks[j + 1].text if j + 1 < len(toks) else None
                    j = self._type_span_end(toks, j + 1)
                if j < len(toks) and toks[j].text == '=':
                    k, depth = j + 1, 0
                    while k < len(toks) and not (depth == 0 and toks[k].text == ';'):
                        if toks[k].text in '([{':
                            depth += 1
                        elif toks[k].text in ')]}':
                            depth -= 1
                        k += 1
                    expr = toks[j + 1:k]
                    etype = self._check_decl(name, decl_type, expr, t.pos)
                    sty = decl_type if decl_type in KNOWN_TYPES \
                        or decl_type in GEO_TYPES else etype
                    if sty in KNOWN_TYPES or sty in GEO_TYPES:
                        self._scoped_types.append(
                            (name, sty, t.pos, _scope_end(i)))
                    i = k + 1; continue
                if decl_type in KNOWN_TYPES:
                    self._scoped_types.append(
                        (name, decl_type, t.pos, _scope_end(i)))
                i = j; continue
            i += 1
        for label, body in self.entries:
            self._check_body_types(body)
        for fn in self.fns.values():
            self._check_body_types(fn.body)
            # return type vs declared (TH017 mismatch, TH021
            # value/void form mismatch)
            ret = self.fn_ret.get(fn.name)
            j = 0
            while j < len(fn.body):
                if fn.body[j].text == 'return':
                    has_expr = j + 1 < len(fn.body) \
                        and fn.body[j + 1].text != ';'
                    if ret in KNOWN_TYPES and not has_expr:
                        self.diag('TH021', fn.body[j].pos)
                    elif ret not in KNOWN_TYPES and has_expr:
                        self.diag('TH021', fn.body[j].pos)
                    elif has_expr:
                        k, depth = j + 1, 0
                        while k < len(fn.body) and not (
                                depth == 0 and fn.body[k].text == ';'):
                            depth += (fn.body[k].text in '([{') - \
                                (fn.body[k].text in ')]}')
                            k += 1
                        ty, _z = self._infer(fn.body[j + 1:k],
                                             fn.body[j].pos, emit=False)
                        if ty and ty != ret:
                            self.diag('TH017', fn.body[j].pos)
                        j = k
                j += 1
        # return outside a function (TH015); argument count (TH016)
        for _label, body in self.entries:
            for t in body:
                if t.text == 'return':
                    self._sdiag('TH015', t.pos)
        bodies = [b for _l, b in self.entries] \
            + [fn.body for fn in self.fns.values()]
        for body in bodies:
            for q, t in enumerate(body):
                if t.text in self.fns and q + 1 < len(body) \
                        and body[q + 1].text == '(' \
                        and (q == 0 or body[q - 1].text not in
                             ('.', 'fn')):
                    depth, angle, k, commas, has = \
                        0, 0, q + 1, 0, False
                    while k < len(body):
                        x = body[k]
                        depth += (x.text == '(') - (x.text == ')')
                        if depth == 0:
                            break
                        if x.text == '<' and k > q + 1 \
                                and body[k - 1].text in ('cast', 'tape'):
                            angle += 1
                        elif x.text == '>' and angle:
                            angle -= 1
                        if depth == 1 and angle == 0 and x.text == ',':
                            commas += 1
                        if k > q + 1:
                            has = True
                        k += 1
                    argc = commas + 1 if has else 0
                    if argc != len(self.fns[t.text].params):
                        self._sdiag('TH016', t.pos)
                    # Constant-folding errors inside an argument
                    # (TH049/TH106/TH061) are internal errors of
                    # the argument expression, as in a declaration
                    # RHS; the call itself being dynamic does not
                    # suppress them.
                    inner = body[q + 2:k]
                    parts, start = [], 0
                    depth = angle = 0
                    for r, x in enumerate(inner):
                        depth += (x.text in '([{') \
                            - (x.text in ')]}')
                        if x.text == '<' and r \
                                and inner[r - 1].text in (
                                    'cast', 'tape'):
                            angle += 1
                        elif x.text == '>' and angle:
                            angle -= 1
                        if depth == 0 and angle == 0 \
                                and x.text == ',':
                            parts.append(inner[start:r])
                            start = r + 1
                    if inner:
                        parts.append(inner[start:])
                    for part in parts:
                        if not part:
                            continue
                        _v, _ty, _c, err = self._const_eval(part)
                        if err in ('TH049', 'TH106', 'TH061'):
                            self._sdiag(err, part[0].pos)
        # definite return (TH020): syntactic rule of spec 3.7 --
        # a non-void fn must return on every path; if/else both
        # returning counts, loops never do.
        def definite(body):
            stmts = self._split_stmts(body)
            for stmt in stmts:
                if not stmt:
                    continue
                if stmt[0].text == 'return':
                    return True
                if stmt[0].text == 'if':
                    depth, k = 0, 1
                    while k < len(stmt):
                        depth += (stmt[k].text == '(') - \
                            (stmt[k].text == ')')
                        k += 1
                        if depth == 0:
                            break
                    rest = stmt[k:]
                    then = self._split_stmts(rest)
                    if not then:
                        continue
                    tail = rest[len(then[0]):]
                    if tail and tail[0].text == 'else':
                        else_body = tail[1:]
                        if else_body and else_body[0].text == '{':
                            else_body = else_body[1:-1]
                        then_body = then[0][1:-1] \
                            if then[0] and then[0][0].text == '{' \
                            else then[0]
                        if definite(then_body) and \
                                definite(else_body):
                            return True
                if stmt[0].text == '{' and stmt[-1].text == '}':
                    if definite(stmt[1:-1]):
                        return True
                if stmt[0].text in ('compute', 'unsafe'):
                    brace = next((q for q, x in enumerate(stmt)
                                  if x.text == '{'), None)
                    if brace is not None and \
                            definite(stmt[brace + 1:-1]):
                        return True
            return False
        for fn in self.fns.values():
            if self.fn_ret.get(fn.name) in KNOWN_TYPES and \
                    not definite(fn.body):
                self._sdiag('TH020', fn.pos)
        # expression statements (TH027) and assignment targets
        # (TH008/TH009), from the grammar stage's recorded spans
        grammar = getattr(self, '_grammar', None)
        if grammar is not None:
            val_names, var_names = set(), set()
            for q, t in enumerate(toks):
                if t.text in ('var', 'val') and q + 1 < len(toks) \
                        and toks[q + 1].kind == 'ident':
                    (val_names if t.text == 'val'
                     else var_names).add(toks[q + 1].text)
            param_names = {p for fn in self.fns.values()
                           for p in fn.params}
            known_values = var_names | val_names | param_names \
                | set(getattr(self, '_globals', ()) or ())

            def is_known_value(tok):
                # tape / geo-alias identity is scoped (K05-2): a
                # same-name declaration in another glyph/block
                # does not make this use a known value
                return tok.text in known_values or \
                    self._tape_elem_type(tok.text, tok.pos) \
                    is not None or \
                    self._geo_handle_at(tok.text, tok.pos) \
                    is not None or \
                    tok.text in self._geo_env_at(tok.pos)[1]
            def geo_call_stmt(stmt):
                """True iff stmt is exactly a geometric side-effect
                call: a receiver chain (head / parenthesized
                receiver / call result, then .member, .member(args)
                and [index] segments) whose last segment is a
                geometric method call, with nothing after it."""
                def balanced(q, open_t, close_t):
                    depth = 0
                    while q < len(stmt):
                        depth += (stmt[q].text == open_t) \
                            - (stmt[q].text == close_t)
                        q += 1
                        if depth == 0:
                            return q
                    return None
                if stmt[0].text == '(':
                    q = balanced(0, '(', ')')
                    if q is None:
                        return False
                elif stmt[0].kind in ('ident', 'keyword') \
                        or stmt[0].kind in _LITERAL_KINDS:
                    q = 1
                    if q < len(stmt) and stmt[q].text == '(':
                        q = balanced(q, '(', ')')
                        if q is None:
                            return False
                else:
                    return False
                while q < len(stmt):
                    if stmt[q].text == '.' and q + 1 < len(stmt) \
                            and stmt[q + 1].kind in (
                                'ident', 'keyword'):
                        method = stmt[q + 1].text
                        if q + 2 < len(stmt) \
                                and stmt[q + 2].text == '(':
                            q = balanced(q + 2, '(', ')')
                            if q is None:
                                return False
                            if method in GEO_METHODS:
                                return q == len(stmt)
                        else:
                            q += 2
                    elif stmt[q].text == '[':
                        q = balanced(q, '[', ']')
                        if q is None:
                            return False
                    else:
                        return False
                return False

            for a, b in grammar.expr_stmts:
                stmt = toks[a:b]
                if not stmt:
                    continue
                # legal: user fn call, geometric side-effect call.
                # A call statement still type-checks its arguments
                # (param mismatch / void arg / inner error TH104)
                if stmt[0].text in self.fns and len(stmt) > 1 \
                        and stmt[1].text == '(':
                    self._infer(stmt, stmt[0].pos)
                    if self.fn_ret.get(stmt[0].text) is None:
                        # A postfix continuation on a void fn
                        # call statement (fv().Foo;, fv()[0];,
                        # fv()();) is not the legal top-level
                        # user call ExprStmt (5.1) allows, so it
                        # is TH027, as for the parenthesized
                        # (fv()).Foo; and Baseline.AlignToGrid()
                        # .Foo;.  The exemption above used to
                        # cover the whole statement however it
                        # continued: _infer consumes a void
                        # member/index continuation without a
                        # diagnostic (the statement form was
                        # left to geometry_type_stage), but that
                        # stage only walks glyph bodies, so an
                        # unused fn body accepted fv().Foo; and
                        # generated the bare call, and a glyph
                        # fell through to the extraction TH004
                        # (compiler123 residual B, the member-
                        # reference routing residual).  A scalar
                        # result keeps its TH059/TH065/TH066
                        # from _infer above.  A continuation
                        # already diagnosed inside the span
                        # (geometric-method TH022/TH014, arity
                        # TH016, name TH010) keeps that code.
                        _depth, _q = 0, 1
                        while _q < len(stmt):
                            _depth += (stmt[_q].text == '(') \
                                - (stmt[_q].text == ')')
                            _q += 1
                            if _depth == 0:
                                break
                        if _q < len(stmt) and stmt[_q].text in (
                                '.', '[', '(') and not any(
                                not d.is_warning
                                and stmt[0].pos <= d.pos
                                <= stmt[-1].pos
                                for d in self.diags):
                            self._sdiag('TH027', stmt[0].pos)
                    continue
                if any(x.text in GEO_METHODS for x in stmt):
                    # Only the exact geometric call statement is
                    # exempt from TH027.  The exemption used to be
                    # any statement containing a geometric method
                    # name and ending in ')', so a void geometric
                    # result used as an operator operand whose
                    # other side ended in a call was silently
                    # accepted and generated (compiler117
                    # residual B: Baseline.AlignToGrid() == fv();
                    # / == f(1); / + fv();, alias and unsafe-block
                    # forms alike), void-against-void and Shift
                    # comparison statements fell through to the
                    # geometry Checker's TH004, and a ConstrainTo
                    # comparison reached generation (TH005 with
                    # font_bytes).  ExprStmt (5.1) allows only a
                    # top-level geometric call, so the operand
                    # form is TH027, as it already was when the
                    # other side was a literal / name
                    # (vp.AlignToGrid() == true;).  A statement
                    # that already carries a fatal diagnosis
                    # inside its span (context priority TH022 /
                    # TH032 / TH056, chained call TH014, arity /
                    # argument TH016 / TH104, name TH010 / TH057,
                    # syntax TH001, ForUpdate comparison TH023)
                    # keeps that code; geometry-phase codes
                    # (TH004 / TH068) are not recorded yet and
                    # TH027 outranks them by phase.
                    if geo_call_stmt(stmt) or any(
                            not d.is_warning
                            and stmt[0].pos <= d.pos
                            <= stmt[-1].pos
                            for d in self.diags):
                        continue
                elif stmt[0].text == 'raw_pt':
                    continue  # context priority owns raw_pt (5.1)
                if len(stmt) == 1 and self._tape_elem_type(
                        stmt[0].text, stmt[0].pos) is not None:
                    continue  # tape value use is TH104, not TH027
                if len(stmt) == 1 and stmt[0].text in self.fns:
                    # Bare function name as a statement is a value
                    # use, TH058 (spec 5.5.3), not TH027.
                    self._sdiag('TH058', stmt[0].pos)
                    continue
                # Call form on a non-callable (spec 5.5.3): a call
                # statement is not a side-effect-free expression
                # statement, so TH027 does not apply; the callee
                # being a variable/tape/literal/element is TH065.
                # An unknown callee name is TH057 (name stage).
                if len(stmt) > 2 and stmt[1].text == '(' \
                        and stmt[-1].text == ')':
                    head = stmt[0]
                    if is_known_value(head) or \
                            head.kind in ('int',) + UNITS or \
                            head.text in ('true', 'false', 'ppem'):
                        self._sdiag('TH065', head.pos)
                        continue
                    if head.kind == 'ident' \
                            and head.text not in self.fns \
                            and not head.text[0].isupper():
                        continue  # undefined function: TH057 owns it
                if len(stmt) > 3 and stmt[-1].text == ')' \
                        and is_known_value(stmt[0]) \
                        and any(x.text == '[' for x in stmt):
                    # tape element call t[0]() (member calls are
                    # TH059 / geometric methods, handled elsewhere)
                    depth = 0
                    for q, x in enumerate(stmt):
                        depth += (x.text in '([{') - (x.text in ')]}')
                        if x.text == '(' and depth == 1 and q > 0 \
                                and stmt[q - 1].text == ']':
                            self._sdiag('TH065', stmt[0].pos)
                            break
                    else:
                        self._sdiag('TH027', stmt[0].pos)
                    continue
                self._sdiag('TH027', stmt[0].pos)
            for a, b, _op in grammar.assigns:
                lhs = toks[a:b]
                if not lhs:
                    continue
                if len(lhs) == 1 and lhs[0].kind == 'ident':
                    if lhs[0].text in val_names - var_names:
                        self._sdiag('TH009', lhs[0].pos)
                    elif lhs[0].text in self.fns or \
                            lhs[0].text in SELECTOR_BASES or \
                            self._tape_elem_type(
                                lhs[0].text, lhs[0].pos) is not None:
                        # A bare selector base (Baseline = 1;)
                        # is not a var / tape element lvalue
                        # (spec 5.1 TH008); it previously fell
                        # through name resolution (a protected
                        # known name) and generated as a store.
                        self._sdiag('TH008', lhs[0].pos)
                elif lhs[0].text == 'raw_pt':
                    continue  # TH022/TH032/TH007 priority (5.1)
                elif len(lhs) >= 3 and lhs[1].text == '[' and \
                        self._tape_elem_type(
                            lhs[0].text, lhs[0].pos) is not None:
                    pass  # tape element assignment
                elif any(x.text == '.' for x in lhs):
                    self._sdiag('TH008', lhs[0].pos)
                else:
                    self._sdiag('TH008', lhs[0].pos)
        # empty-glyph side effects (TH069); a missing outline item
        # is TH071, and TH069 must not be guessed for it (1.1.2(5))
        for gi, (name, body, _text, pos) in enumerate(self.glyphs):
            if not self._contours_for(gi, name) \
                    and not self._outline_missing(gi, name):
                self._empty_glyph_side_effects(gi, body)

    def _check_decl(self, name, decl_type, expr, pos):
        # literal range (unary-minus exception) on plain literals
        joined = ''.join(t.text for t in expr)
        if re.fullmatch(r'[+-]?\(?-?\d+(?:\.(?:px|funits|frames))?\)?', joined) \
                or re.fullmatch(r'--\d+', joined):
            code = refparser.check_literal_range(joined)
            if code:
                self.diag(code, pos)
        etype, zero_poly = self._infer(expr, pos)
        if decl_type in GEO_TYPES:
            pass  # geometry_type_stage owns handle decl validation
        elif decl_type in KNOWN_TYPES:
            if etype is not None and etype != decl_type and \
                    etype not in GEO_TYPES:
                # zero polymorphism does NOT apply to assignment (TH104);
                # geo RHS into scalar decl is TH104 from geometry stage
                self.diag('TH104', pos)
        elif decl_type is None and etype == 'void':
            # void value in an initializer is TH104 even without
            # an annotation to mismatch against (3.2 void rule)
            self.diag('TH104', expr[0].pos if expr else pos)
        return etype

    # ---------- geometric handle typing (3.2 / 3.6) ----------
    @staticmethod
    def _handle(static, concrete, axis, origin, kind, head=None,
                members=(), token=None):
        return dict(static=static, concrete=concrete, axis=axis,
                    origin=origin, kind=kind, head=head,
                    members=tuple(members), token=token)

    def _apply_geo_members(self, h, members):
        """Member access on a handle by its STATIC type.
        Returns (handle|None, error_code|None). Metadata (axis,
        origin, concrete) is preserved through derivation."""
        for mem in members:
            st = h['static']
            if h['kind'] == 'width' or st in ('Selector', 'EdgeRef',
                                              'PointRef', 'TokenRef'):
                return None, 'TH014'
            if st == 'StemPair':
                if mem not in ('Outer', 'Inner'):
                    return None, 'TH014'
                h = self._handle('EdgeRef', 'EdgeRef', h['axis'],
                                 h['origin'], 'edge', h['head'],
                                 h['members'] + (mem,))
            elif st == 'VerticalStemPair':
                if mem in ('Outer', 'Inner', 'Left', 'Right'):
                    h = self._handle('EdgeRef', 'EdgeRef', 'X',
                                     h['origin'], 'edge', h['head'],
                                     h['members'] + (mem,))
                elif mem == 'Width':
                    h = self._handle('Width', h['concrete'], 'X',
                                     h['origin'], 'width', h['head'],
                                     h['members'] + (mem,))
                else:
                    return None, 'TH014'
            elif st == 'HorizontalStemPair':
                if mem in ('Outer', 'Inner', 'Top', 'Bottom'):
                    h = self._handle('EdgeRef', 'EdgeRef', 'Y',
                                     h['origin'], 'edge', h['head'],
                                     h['members'] + (mem,))
                elif mem == 'Height':
                    h = self._handle('Height', h['concrete'], 'Y',
                                     h['origin'], 'width', h['head'],
                                     h['members'] + (mem,))
                else:
                    return None, 'TH014'
            else:
                return None, 'TH014'
        return h, None

    def _const_index_value(self, text):
        lexed = refparser.lex(text.encode())
        if lexed.errors:
            return None
        v, ty, c, err = self._const_eval(lexed.tokens)
        return v if c and ty == 'int' and not err else None

    def _chain_handle(self, expr, env, token_env):
        """Static handle for a chain expression string.
        Returns (handle|None, error|None); handle kind may be
        'intermediate' or 'token_candidate'."""
        # whitespace/comments/newlines between chain tokens are not
        # significant; token-joined input already has none, but
        # stab-exception LHS strings may
        expr = re.sub(r'\s+', '', expr)
        while expr.startswith('('):
            # strip a grouping pair enclosing the whole chain or a
            # chain prefix: (chain), ((chain)), (chain).Member
            # (K06 parenthesized receiver).  raw_pt(0) inside the
            # parens keeps its own pair: only the matching close
            # of the leading '(' is removed.
            depth, close = 0, None
            for i, ch in enumerate(expr):
                depth += (ch == '(') - (ch == ')')
                if depth == 0:
                    close = i
                    break
            if close is None:
                break
            rest = expr[close + 1:]
            if rest and not rest.startswith('.'):
                break
            expr = expr[1:close] + rest
        m = re.fullmatch(r'Tokens\.(\w+)', expr)
        if m:
            return self._handle('TokenRef', 'TokenRef', None,
                                f'Tokens.{m.group(1)}', 'token_candidate',
                                token=m.group(1)), None
        if expr in ('Tokens', 'VerticalPair', 'HorizontalBar', 'Contour'):
            return self._handle(None, None, None, expr,
                                'intermediate'), None
        m = re.fullmatch(
            r'(VerticalPair|HorizontalBar)\.(\w+)'
            r'((?:\.\w+)*)', expr)
        if m:
            head, which = m.group(1), m.group(2)
            members = [x for x in m.group(3).split('.') if x]
            if head == 'VerticalPair':
                if which not in ('Leftmost', 'Rightmost'):
                    return None, 'TH014'
                h = self._handle('VerticalStemPair', 'VerticalStemPair',
                                 'X', f'VerticalPair.{which}', 'pair',
                                 head=f'VerticalPair.{which}')
            else:
                if which != 'Middle':
                    return None, 'TH014'
                h = self._handle('HorizontalStemPair',
                                 'HorizontalStemPair', 'Y',
                                 'HorizontalBar.Middle', 'pair',
                                 head='HorizontalBar.Middle')
            return self._apply_geo_members(h, members)
        # PointRef / EdgeRef heads with trailing members: a member
        # access on a point/edge is inapplicable (3.6 table lists
        # only methods for PointRef/EdgeRef), so the trailing
        # members go through _apply_geo_members, which reports
        # TH014 for any of them.  Without this the chain matched
        # nothing here, so e.g. raw_pt(0).Width / Baseline.Width /
        # Contour[i].Extremes.Top.Width were silently dropped in a
        # declaration (a scalar decl was even accepted), surfaced
        # as the extraction TH004 in other value contexts, and a
        # call form such as Baseline.Width.ConstrainTo(...) reached
        # generation as a width constraint (compiler102 residual B).
        m = re.fullmatch(
            r'Contour\[((?:[^\[\]]|\[[^\]]*\])*)\]'
            r'((?:\.\w+)*)', expr)
        if m:
            members = [x for x in m.group(2).split('.') if x]
            if not members or members == ['Extremes']:
                return self._handle(None, None, None, expr,
                                    'intermediate'), None
            if len(members) < 2 or members[0] != 'Extremes' \
                    or members[1] not in ('Top', 'Bottom', 'Left',
                                          'Right'):
                return None, 'TH014'
            which = members[1]
            idx = self._const_index_value(m.group(1))
            head = f'Contour[{idx}].Extremes.{which}' \
                if idx is not None else \
                f'Contour[{m.group(1)}].Extremes.{which}'
            h = self._handle(
                'PointRef', 'PointRef',
                'Y' if which in ('Top', 'Bottom') else 'X',
                head, 'point', head=head)
            return self._apply_geo_members(h, members[2:])
        m = re.fullmatch(r'(Baseline|CapHeight)((?:\.\w+)*)', expr)
        if m:
            members = [x for x in m.group(2).split('.') if x]
            h = self._handle('EdgeRef', 'EdgeRef', 'Y', m.group(1),
                             'edge', head=m.group(1))
            return self._apply_geo_members(h, members)
        m = re.fullmatch(r'raw_pt\((.+)\)((?:\.\w+)*)', expr)
        if m:
            # raw_pt origin: no intrinsic axis (3.6.1 metadata rule);
            # the index is a ConstExpr int (may be negative / an
            # expression / Tokens.const), normalized for generation
            idx = self._const_index_value(m.group(1))
            head = f'raw_pt({idx})' if idx is not None else \
                f'raw_pt({m.group(1)})'
            members = [x for x in m.group(2).split('.') if x]
            h = self._handle('PointRef', 'PointRef', None, head,
                             'point', head=head)
            return self._apply_geo_members(h, members)
        m = re.fullmatch(r'([A-Za-z_]\w*)((?:\.\w+)*)', expr)
        if m:
            name = m.group(1)
            members = [x for x in m.group(2).split('.') if x]
            if name in token_env and not members:
                return self._handle('TokenRef', 'TokenRef', None,
                                    f'Tokens.{token_env[name]}', 'token',
                                    token=token_env[name]), None
            if name in env:
                return self._apply_geo_members(dict(env[name]), members)
            return None, None
        return None, None

    @staticmethod
    def _geo_method_ok(h, method):
        st = h['static']
        if h['kind'] == 'width':
            return method == 'ConstrainTo'
        if st == 'Selector' or st == 'TokenRef':
            return False
        if st == 'StemPair':
            return method in ('AlignToGrid', 'Touch')
        if st in ('VerticalStemPair', 'HorizontalStemPair'):
            return method in ('AlignToGrid', 'Touch')
        if st == 'EdgeRef':
            return method in ('AlignToGrid', 'Touch', 'Shift',
                              'ShiftX', 'ShiftY')
        if st == 'PointRef':
            # .Shift needs an intrinsic axis; PointRef has none in
            # the method table (ShiftX/ShiftY only, 3.6)
            return method in ('AlignToGrid', 'Touch', 'ShiftX',
                              'ShiftY', 'InterpolateBetween')
        return False

    def _validate_index_toks(self, toks, gi):
        """Contour[expr] / raw_pt(expr) index validation (3.2.2):
        TH016 arity > TH044 constancy > TH104 type > TH108 range.
        Returns True if a diagnostic was emitted for any index in
        toks.  Each construct position is checked once."""
        bad = False
        checked = getattr(self, '_index_checked', None)
        if checked is None:
            checked = self._index_checked = {}
        i = 0
        while i < len(toks):
            t = toks[i]
            if t.text == 'Contour' and i + 1 < len(toks) \
                    and toks[i + 1].text == '[':
                if t.pos in checked:
                    bad = bad or checked[t.pos]
                    i += 1; continue
                depth, j = 0, i + 1
                while j < len(toks):
                    depth += (toks[j].text == '[') - (toks[j].text == ']')
                    j += 1
                    if depth == 0:
                        break
                expr = toks[i + 2:j - 1]
                contours = self._contours_for(
                    gi, self.glyphs[gi][0]) if gi is not None else []
                # Missing outline item: TH071 owns the glyph and
                # the index range must not be guessed (1.1.2(5));
                # constancy/type checks still apply.
                count = 10 ** 9 if gi is not None and \
                    self._outline_missing(gi, self.glyphs[gi][0]) \
                    else len(contours)
                got = self._constexpr_check(
                    'contour.index', expr, t.pos, glyph=gi,
                    contour_count=count)
                checked[t.pos] = got is None
                bad = bad or got is None
                if got is None and self.diags:
                    self._ctx_spans.append(
                        (t.pos, toks[j - 1].pos, self.diags[-1].code,
                         ('geometry', 'lexical')))
                i = j; continue
            if t.text == 'raw_pt' and i + 1 < len(toks) \
                    and toks[i + 1].text == '(':
                if t.pos in checked:
                    bad = bad or checked[t.pos]
                    i += 1; continue
                depth, j = 0, i + 1
                while j < len(toks):
                    depth += (toks[j].text == '(') - (toks[j].text == ')')
                    j += 1
                    if depth == 0:
                        break
                inner = toks[i + 2:j - 1]
                parts, depth, start = [], 0, 0
                for q, x in enumerate(inner):
                    depth += (x.text in '([{') - (x.text in ')]}')
                    if depth == 0 and x.text == ',':
                        parts.append(inner[start:q]); start = q + 1
                if inner:
                    parts.append(inner[start:])
                if len(parts) != 1:
                    self.diag('TH016', t.pos, glyph=gi)
                    checked[t.pos] = True; bad = True
                else:
                    got = self._constexpr_check(
                        'raw_pt.index', parts[0], t.pos, glyph=gi)
                    checked[t.pos] = got is None
                    bad = bad or got is None
                if bad and self.diags:
                    self._ctx_spans.append(
                        (t.pos, toks[j - 1].pos, self.diags[-1].code,
                         ('geometry', 'lexical')))
                i = j; continue
            i += 1
        return bad

    def geometry_type_stage(self, result):
        """PointRef/EdgeRef/StemPair typing: alias binding, type
        annotation, upcast (metadata preserved, method set narrowed
        to the static type), downcast/mismatch TH104, var storage
        TH054, inapplicable member/method TH014 (3.2, 3.6).

        Token-based single pass in source order (C05): comments and
        string contents never reach this stage, declarations and
        method calls are interleaved so a sibling-block rebinding
        does not retroactively change an earlier call's receiver
        type, and each binding records its declaration position and
        enclosing-block end so generation resolves the binding that
        was in scope at the call site."""
        self.geo_bindings = []
        for gi, (name, body, _text, _gpos) in enumerate(self.glyphs):
            env, token_env = {}, {}
            bindings = []
            scalar_names = set(getattr(self, '_globals', ()) or ()) \
                - set(getattr(self, '_all_tape_names', ()) or ())
            composite = any(t.text == 'compose' for t in body)
            # brace matching for block kinds / scope ends
            match, stack = {}, []
            for q, t in enumerate(body):
                if t.text == '{':
                    stack.append(q)
                elif t.text == '}' and stack:
                    o = stack.pop()
                    match[o] = q; match[q] = o
            glyph_end = body[-1].pos + 1 if body else 0
            frames = [('glyph', glyph_end)]  # (kind, end_pos)

            def context():
                # outermost special context wins: a when block
                # inside compute is a placement violation (TH056),
                # not a when action
                for kind, _e in frames[1:]:
                    if kind in ('when', 'compute', 'control', 'stab',
                                'asm'):
                        return kind
                return 'glyph'

            def emit(code, pos, span_end=None):
                if composite:
                    return
                self.diag(code, pos, glyph=gi)
                if span_end is not None:
                    # local priority: this diagnosis owns the
                    # construct; competing fatals inside are dropped
                    self._ctx_spans.append((pos, span_end, code))

            def process_call(recv_toks, method, arg_toks, pos,
                             span_end, statement=False,
                             operand=False, chained=None,
                             ends_stmt=False):
                diag_mark = len(self.diags)
                ctx = context()
                recv = ''.join(t.text for t in recv_toks)
                # context prohibition outranks applicability/index
                if ctx == 'when' and method not in (
                        'Shift', 'ShiftX', 'ShiftY'):
                    emit('TH014', pos, span_end)
                    return
                kinds = [k for k, _e in frames[1:]]
                if 'when' in kinds and any(
                        k in ('compute', 'control')
                        for k in kinds[:kinds.index('when')]):
                    # when placement inside compute/control is
                    # TH056 and outranks the arm's own diagnostics
                    # (TH044/TH014), unlike a direct Phase 3 Shift.
                    emit('TH056', pos, span_end)
                    return
                if ctx in ('compute', 'control') and method in (
                        'AlignToGrid', 'ConstrainTo',
                        'InterpolateBetween', 'Touch'):
                    # Static ops only: Shift/ShiftX/ShiftY are
                    # Phase 3 dynamic displacements and are legal
                    # inside compute/control (spec 5.3(3), DoF rule
                    # for conditional displacement).
                    emit('TH056', pos, span_end)
                    return
                if not composite:
                    self._validate_index_toks(recv_toks, gi)
                if (operand or (statement and ends_stmt)) and \
                        len(self.diags) == diag_mark and any(
                            recv_toks[q].text == '.' and
                            q + 2 < len(recv_toks) and
                            recv_toks[q + 1].text in GEO_METHODS and
                            recv_toks[q + 2].text == '('
                            for q in range(len(recv_toks))):
                    # Parenthesized void receiver
                    # ((Baseline.AlignToGrid()).ShiftX(1.px);,
                    # (raw_pt(0).Touch()).AlignToGrid(); --
                    # compiler116 residual B): the receiver
                    # itself contains a geometric call, so it is
                    # void, not a selector.  _chain_handle strips
                    # the parens and either finds no handle
                    # (selector head, left to the geometry
                    # Checker's TH004) or, for raw_pt, a greedy
                    # index pattern even returns a PointRef.
                    # The legitimate (Baseline).AlignToGrid() /
                    # (vp).Outer.ShiftX(...) receivers contain no
                    # geometric call segment and are unaffected;
                    # an unknown head keeps TH004, a raw_pt head
                    # without unsafe(RawPoints) keeps TH007
                    # (emitted at the head position, earlier
                    # code), and value/comparison contexts keep
                    # TH104/TH027 (ends_stmt gate).  No ctx span:
                    # a name error inside the continuation
                    # (ShiftX(zz)) keeps its earlier phase.
                    head_tok = next(
                        (x for x in recv_toks
                         if x.kind in ('ident', 'keyword')), None)
                    if head_tok is not None and (
                            head_tok.text in SELECTOR_BASES
                            or head_tok.text == 'raw_pt'
                            or head_tok.text in env
                            or head_tok.text in token_env):
                        emit('TH014', head_tok.pos)
                        return
                h, err = self._chain_handle(recv, env, token_env)
                if err:
                    emit(err, pos)
                    return
                if h is None:
                    core = list(recv_toks)
                    while len(core) >= 2 and \
                            core[0].text == '(' and \
                            core[-1].text == ')':
                        depth = 0
                        for q, x in enumerate(core):
                            depth += (x.text == '(') - \
                                (x.text == ')')
                            if depth == 0 and q < len(core) - 1:
                                break
                        else:
                            core = core[1:-1]
                            continue
                        break
                    hi = 0
                    while hi < len(core) and \
                            core[hi].text in ('(', '-', '!', '~',
                                              '+'):
                        hi += 1
                    head = core[hi].text if hi < len(core) and \
                        core[hi].kind in ('ident', 'keyword') \
                        else ''
                    # Subscript receiver (arr[0].AlignToGrid()):
                    # parse_call used to not recognize the
                    # receiver at all, so a statement-form
                    # geometric method call on a tape element /
                    # scalar / literal subscript was silently
                    # dropped and generated as a no-op
                    # (compiler105 residual B).  A subscript
                    # result is never a selector type, so the
                    # statement form is the inapplicable-method
                    # TH014 of 3.6 (as for x.AlignToGrid() and
                    # the when-arm form); value contexts keep
                    # their existing TH059/TH066/TH004 from the
                    # type stage, hence the statement gate.
                    # Selector bases / raw_pt / bare Tokens keep
                    # their existing TH004/TH007/TH010, and an
                    # unknown head keeps TH010.
                    # The same silent drop applied to the
                    # non-subscript non-selector receivers
                    # (compiler106 residual B): a void call
                    # result (fv().AlignToGrid(); -- a non-void
                    # call result already kept TH059, an unknown
                    # callee TH057, a variable call TH065), a
                    # parenthesized non-selector expression
                    # ((1).AlignToGrid();, (true)..., (ppem)...,
                    # (-x)..., (arr.length)...; a parenthesized
                    # selector (Baseline)/(vp) resolves above
                    # and generates as before), and a member
                    # call result (vp.Outer().AlignToGrid();,
                    # Tokens.W()...).  Statement form is TH014;
                    # value contexts keep TH059/TH104/TH107.
                    # The same receivers as an operator operand
                    # of an expression statement
                    # (!fv().AlignToGrid();, x + 1.AlignToGrid();,
                    # !arr[0]...;, !(1)...;, compiler107
                    # residual B) also slipped through: the
                    # statement gate above did not fire and the
                    # type stage does not see a void geometric
                    # call used as an operand.  ExprStmt (5.1)
                    # allows only a top-level user call or
                    # geometric call, so an operand geometric
                    # call on a non-selector receiver is the
                    # same inapplicable-method TH014 (a non-void
                    # call result keeps TH059, a bare tape name
                    # keeps TH104); value contexts (assignment,
                    # declaration RHS, condition, argument,
                    # return, for-header) are not operand form
                    # and keep their existing codes.
                    subscript = any(x.text == '['
                                    for x in recv_toks)
                    call_result = hi + 1 < len(core) and \
                        core[hi + 1].text == '('
                    paren = bool(recv_toks) and \
                        recv_toks[0].text == '('
                    member_call = any(
                        core[q].text == '.' and
                        q + 2 < len(core) and
                        core[q + 1].kind in ('ident', 'keyword') and
                        core[q + 2].text == '('
                        for q in range(len(core)))
                    if call_result and head in self.fns \
                            and not paren:
                        # fv().AlignToGrid(); -- only the void
                        # call result slipped through; a non-void
                        # result keeps TH059 and an arity
                        # mismatch keeps TH016.  In a when arm
                        # the type stage does not see the arm
                        # statement, so a non-void call result
                        # as a Shift/ShiftX/ShiftY receiver
                        # (f(1).ShiftX(1.px);, compiler119
                        # residual B) was accepted and generated
                        # with the receiver, method and
                        # displacement all ignored; a when action
                        # is a single displacement on an
                        # EdgeRef/PointRef (5.4), so it is the
                        # non-displacement TH014 there (as for
                        # fv().ShiftX / x.ShiftX in a when arm),
                        # comma-terminated arms included.
                        argc, depth = 0, 0
                        for x in core[hi + 2:]:
                            if x.text in '([{':
                                depth += 1
                            elif x.text in ')]}':
                                if depth == 0:
                                    break
                                depth -= 1
                            elif depth == 0 and x.text == ',':
                                argc += 1
                        if core[hi + 2:hi + 3] and \
                                core[hi + 2].text != ')':
                            argc += 1
                        if (statement or operand) and (
                                subscript or
                                (argc == len(
                                     self.fns[head].params) and
                                 (self.fn_ret.get(head) is None or
                                  ctx == 'when'))):
                            # subscript of a call result is the
                            # compiler105 TH014 regardless of the
                            # return type; in a when arm any
                            # call-result receiver is TH014 (see
                            # above), while an arity mismatch
                            # keeps TH016
                            # no ctx span: an earlier-phase
                            # error inside the arm (TH010 in
                            # f(zz).ShiftX / ShiftX(zz)) stands
                            emit('TH014', pos)
                        elif operand and \
                                self.fn_ret.get(head) is not None \
                                and argc == len(
                                    self.fns[head].params):
                            # !my_fn().AlignToGrid(); -- the
                            # non-void call result keeps the
                            # statement form's TH059; the type
                            # stage only sees it in value
                            # contexts, not as a statement operand
                            emit('TH059', pos)
                    elif head in self.fns and \
                            not (call_result and subscript):
                        # A geometric method call on a function
                        # identifier is a value/reference use
                        # without a call, TH058 (5.5.3), not the
                        # extraction TH004 of an unknown chain
                        # head (compiler104 residual B).  The
                        # compute/when/composite context
                        # priorities above are unchanged.
                        emit('TH058', pos)
                    elif call_result:
                        # x().AlignToGrid(); / zz()... / arr()...
                        # keep TH065/TH057 from the type stage;
                        # the scalar-head TH014 below is for a
                        # bare scalar receiver, not a call of it.
                        pass
                    elif head in scalar_names or \
                            self._var_type_at(head, pos):
                        emit('TH014', pos)
                    elif ctx == 'when':
                        emit('TH014', pos, span_end)
                    elif subscript and (statement or operand) and \
                            head not in SELECTOR_BASES and \
                            head != 'raw_pt' and \
                            not (head == 'Tokens' and
                                 (hi + 1 >= len(core) or
                                  core[hi + 1].text != '.')) and \
                            (not head or head in env or
                             head in token_env or
                             head in getattr(
                                 self, '_all_tape_names', ()) or
                             head in ('Tokens', 'ppem', 'true',
                                      'false') or
                             (call_result and head in self.fns)):
                        emit('TH014', pos)
                    elif (statement or operand) and \
                            (paren or member_call) and \
                            head not in SELECTOR_BASES and \
                            head != 'raw_pt' and \
                            not (len(core) == 1 and head in
                                 getattr(self, '_all_tape_names',
                                         ())) and \
                            (not head or head in env or
                             head in token_env or
                             head in getattr(
                                 self, '_all_tape_names', ()) or
                             head in ('Tokens', 'ppem', 'true',
                                      'false', 'cast')):
                        # (1).AlignToGrid(); / (-x)... /
                        # (arr.length)... / vp.Outer()... /
                        # Tokens.W()... -- a parenthesized or
                        # member-call result is not a selector
                        # type.  A lone parenthesized tape name
                        # keeps its existing TH104, selector
                        # bases / raw_pt keep TH004/TH007, and
                        # an unknown head keeps TH010/TH004.
                        emit('TH014', pos)
                    elif operand and \
                            head not in SELECTOR_BASES and \
                            head != 'raw_pt' and \
                            (not head or head in env or
                             head in token_env or
                             head in getattr(
                                 self, '_all_tape_names', ()) or
                             head in ('Tokens', 'ppem', 'true',
                                      'false', 'cast')):
                        # Bare non-selector receiver as a
                        # statement operand: !true...; /
                        # x + 1...; / -1...; / !ppem...; /
                        # !arr.length...; / !Tokens.W...;
                        # (the bare statement form keeps the
                        # Checker's TH004 / TH014).  A bare
                        # tape name is a tape value use, TH104
                        # as for (arr).AlignToGrid();.
                        if len(core) == 1 and head in getattr(
                                self, '_all_tape_names', ()):
                            emit('TH104', pos)
                        else:
                            emit('TH014', pos)
                    # unknown geometry-like chain: Checker TH004
                    return
                if h['kind'] in ('intermediate', 'token_candidate'):
                    emit('TH014', pos)
                    return
                if not self._geo_method_ok(h, method):
                    emit('TH014', pos)
                    return
                def split_args():
                    parts, depth, start = [], 0, 0
                    for q, x in enumerate(arg_toks):
                        depth += (x.text in '([{') - (x.text in ')]}')
                        if depth == 0 and x.text == ',':
                            parts.append(arg_toks[start:q])
                            start = q + 1
                    if arg_toks:
                        parts.append(arg_toks[start:])
                    return parts
                if method in ('AlignToGrid', 'Touch') and arg_toks:
                    # zero-argument methods: any argument is an
                    # argument-count mismatch (TH016); the inner
                    # expressions are still type-checked so their
                    # own errors are recorded, not dropped
                    emit('TH016', pos)
                    for part in split_args():
                        if part:
                            self._infer(part, pos,
                                        emit=not composite)
                    return
                if method == 'ConstrainTo':
                    # CVT context (spec 5.2.1): the argument must be
                    # a val token (directly or via a TokenRef alias);
                    # a const token is TH036 in the type phase, so
                    # it outranks geometry-phase TH002/TH004 for the
                    # same glyph.  Generation used to be the only
                    # place this was diagnosed, which a geometry
                    # fatal masked entirely.
                    arg = [t.text for t in arg_toks]
                    while len(arg) >= 2 and arg[0] == '(' \
                            and arg[-1] == ')':
                        arg = arg[1:-1]
                    tok_name = None
                    if len(arg) == 3 and arg[0] == 'Tokens' \
                            and arg[1] == '.':
                        tok_name = arg[2]
                    elif len(arg) == 1 and arg[0] in token_env:
                        tok_name = token_env[arg[0]]
                    if tok_name is not None:
                        d = self.token_defs.get(tok_name)
                        if d is None:
                            emit('TH005', pos)
                        elif d['kind'] == 'const':
                            emit('TH036', pos)
                    elif len(split_args()) != 1:
                        # ConstrainTo(TokenRef) takes exactly one
                        # argument (3.6 table); count mismatch is
                        # TH016, not the Checker's TH005 (K05-4)
                        emit('TH016', pos)
                        for part in split_args():
                            if part:
                                self._infer(part, pos,
                                            emit=not composite)
                    else:
                        # a single non-TokenRef argument (literal,
                        # scalar variable, arithmetic, void call)
                        # is a type mismatch TH104; only an
                        # undeclared Tokens.X is TH005 (above) and
                        # a const token is TH036 (5.2.1).  An
                        # internal error in the argument (1/0,
                        # 1.px + 1) is recorded first and stands.
                        before = len(self.diags)
                        self._infer(arg_toks, pos,
                                    emit=not composite)
                        if len(self.diags) == before:
                            emit('TH104', pos)
                if method == 'InterpolateBetween':
                    if not composite:
                        self._validate_index_toks(arg_toks, gi)
                    parts = split_args()
                    if len(parts) != 2:
                        # InterpolateBetween(PointRef, PointRef):
                        # count mismatch is TH016 (K05-4), as for
                        # fn calls and raw_pt; TH014 is for an
                        # inapplicable method, not arity
                        emit('TH016', pos)
                        parts = []
                    for part in parts:
                        ah, aerr = self._chain_handle(
                            ''.join(t.text for t in part), env, token_env)
                        if aerr or ah is None or \
                                ah['static'] != 'PointRef':
                            emit('TH104', pos)
                            break
                if method in ('Shift', 'ShiftX', 'ShiftY') \
                        and ctx != 'when' and len(split_args()) != 1:
                    # Shift(px) takes exactly one argument;
                    # count mismatch is TH016 (K05-4), not the
                    # geometry Checker's TH004
                    emit('TH016', pos)
                    for part in split_args():
                        if part:
                            self._infer(part, pos,
                                        emit=not composite)
                elif method in ('Shift', 'ShiftX', 'ShiftY') \
                        and ctx != 'when' and arg_toks:
                    # when-arm displacement constancy/type is owned
                    # by _when_disp (TH044 > TH104); elsewhere a
                    # type error inside the argument (1.px + 1) is
                    # TH104 here, not silently dropped
                    before = len(self.diags)
                    ty, _z = self._infer(arg_toks, pos,
                                         emit=not composite)
                    # a TokenRef / geometric alias is not a px
                    # value; _infer cannot see this glyph's local
                    # env yet, so resolve the argument chain here
                    _arg = arg_toks
                    while len(_arg) >= 2 and _arg[0].text == '(' \
                            and _arg[-1].text == ')':
                        _arg = _arg[1:-1]
                    _ah, _aerr = self._chain_handle(
                        ''.join(x.text for x in _arg), env, token_env)
                    # Tokens.W directly is a px value (RCVT), only
                    # a TokenRef-typed alias is not
                    if _ah is not None and _ah['kind'] not in (
                            'intermediate', 'token_candidate'):
                        ty = _ah['static'] or 'TokenRef'
                    if len(self.diags) == before and ty is not None \
                            and ty != 'px':
                        emit('TH104', pos)

                if chained is not None and \
                        (chained or ctx == 'when') and \
                        (operand or (statement and
                                     (ends_stmt or ctx == 'when'))) and \
                        len(self.diags) == diag_mark:
                    # Chained call on a void geometric result
                    # (Baseline.AlignToGrid().ShiftX(1);,
                    # compiler116 residual B): parse_call used to
                    # return at the first geometric method, so the
                    # continuation was skipped token by token and
                    # silently dropped -- the statement generated
                    # byte-identically to the unchained call.  A
                    # geometric method result is void (3.1), so a
                    # further call on it is the inapplicable
                    # method TH014 (3.6), as for fv().AlignToGrid();
                    # in compute/control a static continuation
                    # keeps the context priority TH056, as for
                    # fv().AlignToGrid() there.  Only a clean
                    # first call reaches here: an inapplicable
                    # receiver/method, arity, argument type or
                    # token error above stands instead, and value
                    # contexts (assignment, declaration, argument,
                    # comparison) keep TH104/TH027 -- the
                    # ends_stmt gate is what tells a statement
                    # from a comparison operand.
                    # A member/index-only continuation (chained
                    # == '') reaches here only in a when arm
                    # (compiler118 residual B): a when action is
                    # a single Shift/ShiftX/ShiftY displacement
                    # (5.4), so ShiftX(...).Foo / .Foo.Bar /
                    # [0] is a non-displacement action, TH014
                    # as for AlignToGrid().Foo there.  It used
                    # to be accepted and generated with the arm
                    # silently dropped (byte-identical to no
                    # when block), bypassing even the
                    # displacement type/constancy/arity checks,
                    # because the type stage's TH027 does not
                    # see when-arm statements and the when
                    # displacement scan does not match a call
                    # followed by a member.  Outside a when arm
                    # the member/index form keeps TH027, and a
                    # comma-terminated arm is still a statement
                    # here (ends_stmt alone would miss it; the
                    # geometry Checker's TH004 there is outranked
                    # by phase).  Earlier-phase diagnoses inside
                    # the arm (name TH010, arm-syntax TH001)
                    # still win by phase ordering.
                    emit('TH056' if ctx in ('compute', 'control')
                         and chained in ('AlignToGrid', 'Touch',
                                         'ConstrainTo',
                                         'InterpolateBetween')
                         else 'TH014', pos)
                if operand and method in (
                        'AlignToGrid', 'Touch', 'ConstrainTo') \
                        and len(self.diags) == diag_mark:
                    # !vp.AlignToGrid(); / x + vp.Touch(); --
                    # a geometric call on a valid selector used
                    # as an operator operand of an expression
                    # statement: ExprStmt (5.1) allows only a
                    # top-level geometric call, so this is
                    # TH027 as for vp.AlignToGrid() == true;
                    # and !true;.  Shift/ShiftX/ShiftY and
                    # InterpolateBetween operand forms already
                    # keep TH014, and an argument diagnostic
                    # above (TH016/TH104) stands instead.
                    emit('TH027', pos)

            def scan_calls(toks):
                """Process geo method calls inside a token segment
                (declaration RHS, arguments)."""
                q = 0
                while q < len(toks):
                    parsed = parse_call(toks, q)
                    if parsed:
                        recv, method, args, end, chained = parsed
                        process_call(recv, method, args,
                                     toks[q].pos, toks[end - 1].pos,
                                     chained=chained)
                        q = end
                    else:
                        q += 1

            def parse_call(toks, q):
                """Chain .Method(args) starting at q, or None.
                Receiver: head (ident / Contour[..] / raw_pt(..))
                plus .member segments, optionally parenthesized --
                (chain).Method(...) / (chain).Member.Method(...)
                is the same receiver in a when arm as in Phase 3
                (K06), not a TH014 non-displacement action.
                Subscript segments are also consumed
                (arr[0].Method(...), my_fn()[0].Method(...),
                1[0].Method(...)) so process_call can diagnose
                the non-selector receiver instead of the call
                being silently dropped (compiler105 residual
                B).  Call-result and parenthesized receivers
                are consumed likewise (fv().Method(...),
                vp.Outer().Method(...), (1).Method(...),
                (-x).Method(...); compiler106 residual B): a
                plain call statement fv(); has no following
                member segment and is not consumed."""
                t = toks[q]
                if q > 0 and toks[q - 1].text == '.':
                    return None
                if t.text == '(':
                    inner = q + 1
                    while inner < len(toks) and \
                            toks[inner].text in ('(', '-', '!',
                                                 '~', '+'):
                        inner += 1
                    if inner >= len(toks) or toks[inner].kind \
                            not in ('ident', 'keyword') + \
                            tuple(_LITERAL_KINDS):
                        return None
                    depth, j = 0, q
                    while j < len(toks):
                        depth += (toks[j].text == '(') \
                            - (toks[j].text == ')')
                        j += 1
                        if depth == 0:
                            break
                    else:
                        return None
                elif t.kind in ('ident', 'keyword') or \
                        (t.kind in _LITERAL_KINDS and
                         q + 1 < len(toks) and
                         (toks[q + 1].text == '[' or
                          (toks[q + 1].text == '.' and
                           q + 3 < len(toks) and
                           toks[q + 2].text in GEO_METHODS and
                           toks[q + 3].text == '('))):
                    # literal receiver 1.AlignToGrid() /
                    # 1.px.AlignToGrid() (compiler107): the
                    # bare statement form keeps TH004, the
                    # operand form is diagnosed in
                    # process_call; a unit literal 1.px alone
                    # has no following geometric method
                    j = q + 1
                else:
                    return None
                if t.text == 'raw_pt' and j < len(toks) \
                        and toks[j].text == '(':
                    depth = 0
                    while j < len(toks):
                        depth += (toks[j].text == '(') \
                            - (toks[j].text == ')')
                        j += 1
                        if depth == 0:
                            break
                while j < len(toks):
                    if toks[j].text == '[':
                        depth = 0
                        while j < len(toks):
                            depth += (toks[j].text == '[') \
                                - (toks[j].text == ']')
                            j += 1
                            if depth == 0:
                                break
                        continue
                    if toks[j].text == '(':
                        # call segment only when a subscript or
                        # a member segment follows it
                        # (my_fn()[0].Method(...),
                        # fv().Method(...), vp.Outer().Method(...))
                        depth, k = 0, j
                        while k < len(toks):
                            depth += (toks[k].text == '(') \
                                - (toks[k].text == ')')
                            k += 1
                            if depth == 0:
                                break
                        if k < len(toks) and \
                                toks[k].text in ('[', '.'):
                            j = k
                            continue
                        return None
                    if j + 2 < len(toks) and toks[j].text == '.' \
                            and toks[j + 1].kind in \
                            ('ident', 'keyword'):
                        if toks[j + 1].text in GEO_METHODS and \
                                toks[j + 2].text == '(':
                            depth, k = 0, j + 2
                            while k < len(toks):
                                depth += (toks[k].text == '(') \
                                    - (toks[k].text == ')')
                                k += 1
                                if depth == 0:
                                    break
                            args_end = k
                            # Consume a continuation on the void
                            # result (.ShiftX(1.px), .Outer.
                            # AlignToGrid(), [0].Touch(), a bare
                            # .Foo member) so process_call can
                            # diagnose the chained call instead of
                            # the main loop skipping it silently
                            # (compiler116 residual B).  chained is
                            # the first continuation call's member
                            # name, '' when the continuation is
                            # member/index only, or None when there
                            # is no continuation.  The member/index
                            # form keeps its existing TH027
                            # statement code outside a when arm;
                            # inside one it was silently dropped
                            # (compiler118 residual B, below).
                            chained = None
                            while k < len(toks):
                                if toks[k].text == '.' and \
                                        k + 1 < len(toks) and \
                                        toks[k + 1].kind in \
                                        ('ident', 'keyword'):
                                    member = toks[k + 1].text
                                    k += 2
                                    if chained is None:
                                        chained = ''
                                    if k < len(toks) and \
                                            toks[k].text == '(':
                                        if not chained:
                                            chained = member
                                        depth = 0
                                        while k < len(toks):
                                            depth += \
                                                (toks[k].text
                                                 == '(') - \
                                                (toks[k].text
                                                 == ')')
                                            k += 1
                                            if depth == 0:
                                                break
                                    continue
                                if toks[k].text == '[':
                                    if chained is None:
                                        chained = ''
                                    depth = 0
                                    while k < len(toks):
                                        depth += \
                                            (toks[k].text == '[') - \
                                            (toks[k].text == ']')
                                        k += 1
                                        if depth == 0:
                                            break
                                    continue
                                break
                            return (toks[q:j], toks[j + 1].text,
                                    toks[j + 3:args_end - 1],
                                    k, chained)
                        j += 2
                        continue
                    return None
                return None

            i = 0
            while i < len(body):
                t = body[i]
                if t.text == '{':
                    kind = 'block'
                    k = i - 1
                    if k >= 0 and body[k].text == ')':
                        depth = 0
                        while k >= 0:
                            depth += (body[k].text == ')') \
                                - (body[k].text == '(')
                            k -= 1
                            if depth == 0:
                                break
                    prev = body[k].text if k >= 0 else ''
                    if prev == 'compute':
                        kind = 'compute'
                    elif prev in ('if', 'else', 'while', 'for'):
                        kind = 'control'
                    elif prev in ('when', 'stab', 'asm', 'unsafe'):
                        kind = prev
                    elif prev == '=>':
                        kind = 'when'
                    end = match.get(i)
                    frames.append((kind, body[end].pos
                                   if end is not None else glyph_end))
                    i += 1
                    continue
                if t.text == '}':
                    if len(frames) > 1:
                        frames.pop()
                    i += 1
                    continue
                if t.text == 'asm' and i + 1 < len(body) \
                        and body[i + 1].text == '{':
                    end = match.get(i + 1)
                    i = end + 1 if end is not None else len(body)
                    continue
                if t.text == 'stab' and i + 1 < len(body) \
                        and body[i + 1].text == '{':
                    # exceptions LHS validated in stab stage
                    end = match.get(i + 1)
                    i = end + 1 if end is not None else len(body)
                    continue
                if t.text == 'tape' and i + 1 < len(body) \
                        and body[i + 1].text == '<':
                    span = self._tape_span(body, i)
                    i = span['end'] if span else i + 1
                    continue
                if t.text in ('val', 'var') and i + 1 < len(body) \
                        and body[i + 1].kind in ('ident', 'keyword'):
                    vname = body[i + 1].text
                    j = i + 2
                    decl_type = None
                    if j < len(body) and body[j].text == ':':
                        if j + 1 < len(body) \
                                and body[j + 1].text == 'tape':
                            decl_type = 'tape'
                            span = self._tape_span(body, j + 1)
                            j = span['end'] - 1 if span else j + 2
                        elif j + 1 < len(body):
                            decl_type = body[j + 1].text
                            j += 2
                    rhs = []
                    if j < len(body) and body[j].text == '=':
                        k, depth = j + 1, 0
                        while k < len(body) and not (
                                depth == 0 and body[k].text in (';', '}')):
                            depth += (body[k].text in '([{') \
                                - (body[k].text in ')]}')
                            k += 1
                        rhs = body[j + 1:k]
                        end_i = k
                    else:
                        end_i = j
                    if rhs:
                        scan_calls(rhs)
                    pos = t.pos
                    bound = None
                    if rhs and decl_type != 'tape':
                        index_bad = False
                        if not composite:
                            index_bad = self._validate_index_toks(
                                rhs, gi)
                        h, err = self._chain_handle(
                            ''.join(x.text for x in rhs), env, token_env)
                        if err:
                            # at the chain head, not the decl: a
                            # raw_pt head without unsafe(RawPoints)
                            # keeps its existing TH007 priority at
                            # the same position (6.3)
                            emit(err, next(
                                (x.pos for x in rhs
                                 if x.kind in ('ident', 'keyword')),
                                pos))
                        elif h is None:
                            if decl_type in GEO_TYPES and not index_bad:
                                emit('TH104', pos)
                        elif h['kind'] in ('intermediate', 'width'):
                            # compiler179 F3: when the RHS index
                            # itself already diagnosed
                            # (Contour[arr()[0]] / Contour[fv()()]
                            # / Contour[e.AlignToGrid()()]), that
                            # index error (TH065/TH104/TH022)
                            # owns the construct; the chain
                            # handle is only intermediate because
                            # the index text is not a plain chain,
                            # and its TH014 at the declaration
                            # position masked the index error in
                            # the Contour[] context alone.
                            if not index_bad:
                                emit('TH014', pos)
                        elif t.text == 'var':
                            emit('TH104' if decl_type in KNOWN_TYPES
                                 else 'TH054', pos)
                            if h['kind'] != 'token_candidate':
                                bound = h
                        elif h['kind'] == 'token_candidate':
                            if decl_type == 'TokenRef':
                                # TokenRef binding is a CVT context:
                                # a const token here is TH036 (5.2.1)
                                d = self.token_defs.get(h['token'])
                                if d is None:
                                    emit('TH005', pos)
                                elif d['kind'] == 'const':
                                    emit('TH036', pos)
                                token_env[vname] = h['token']
                                bound = self._handle(
                                    'TokenRef', 'TokenRef', None,
                                    h['origin'], 'token',
                                    token=h['token'])
                            elif decl_type in GEO_TYPES:
                                emit('TH104', pos)
                        elif decl_type is None:
                            bound = h
                            if h['kind'] == 'token' \
                                    and h.get('token'):
                                # TokenRef propagation (3.2.1(2)):
                                # val u = t keeps TokenRef type
                                token_env[vname] = h['token']
                        elif decl_type in GEO_TYPES:
                            if _geo_subtype(h['static'], decl_type):
                                bound = dict(h)
                                bound['static'] = decl_type
                                if decl_type == 'TokenRef' \
                                        and h.get('token'):
                                    token_env[vname] = h['token']
                            else:
                                emit('TH104', pos)
                        elif decl_type in KNOWN_TYPES:
                            emit('TH104', pos)
                    if bound is not None:
                        env[vname] = bound
                        scalar_names.discard(vname)
                        bindings.append(dict(
                            name=vname, handle=bound, decl_pos=pos,
                            decl_end=body[end_i].pos
                            if end_i < len(body) else pos,
                            scope_end=frames[-1][1]))
                    else:
                        env.pop(vname, None)
                        token_env.pop(vname, None)
                        if decl_type not in GEO_TYPES:
                            scalar_names.add(vname)
                    i = end_i + 1 if end_i < len(body) \
                        and body[end_i].text == ';' else end_i
                    continue
                # geo method call statement / expression
                parsed = parse_call(body, i)
                if parsed:
                    recv, method, args, end, chained = parsed
                    span_end = body[end - 1].pos
                    if end < len(body) and body[end].text == ';':
                        span_end = body[end].pos
                    # Operand form (compiler107): the geometric
                    # call is an operator operand of an
                    # expression statement (!fv().Align...();,
                    # x + 1.Align...();, (!vp.Align...());).
                    # The segment since the last ; { } => must
                    # be a plain expression prefix (no
                    # assignment, declaration, control/return
                    # head, or enclosing call parenthesis --
                    # those are value contexts with their own
                    # codes), the segment must not start inside
                    # parentheses (for-header), and the call
                    # must end the statement (a following
                    # operator already keeps TH027/TH014).
                    seg_start = i
                    while seg_start > 0 and body[seg_start - 1].text \
                            not in (';', '{', '}', '=>'):
                        seg_start -= 1
                    prefix = body[seg_start:i]
                    suffix = end
                    while suffix < len(body) and \
                            body[suffix].text == ')':
                        suffix += 1
                    depth_at_seg = sum(
                        (x.text in '([') - (x.text in ')]')
                        for x in body[:seg_start])
                    operand = bool(prefix) and \
                        depth_at_seg == 0 and \
                        suffix < len(body) and \
                        body[suffix].text == ';' and \
                        prefix[0].text not in (
                            'if', 'else', 'while', 'for',
                            'return', 'val', 'var', 'when',
                            'stab', 'unsafe', 'compute',
                            'compose', 'asm', 'tape', 'fn') and \
                        not any(x.text in (
                            '=', '+=', '-=', '*=', '/=', '%=',
                            '<<=', '>>=', '&=', '|=', '^=')
                            for x in prefix) and \
                        not any(
                            prefix[q].text == '(' and q > 0 and
                            (prefix[q - 1].kind in
                             ('ident', 'keyword') or
                             prefix[q - 1].text in (')', ']'))
                            for q in range(len(prefix)))
                    process_call(
                        recv, method, args, t.pos, span_end,
                        statement=(i == 0 or body[i - 1].text in
                                   (';', '{', '}', '=>')),
                        operand=operand, chained=chained,
                        ends_stmt=(end < len(body) and
                                   body[end].text in (';', '}')))
                    i = end
                    continue
                # bare raw_pt statement / assignment
                if t.text == 'raw_pt' and i + 1 < len(body) \
                        and body[i + 1].text == '(' and (
                        i == 0 or body[i - 1].text in
                        (';', '{', '}', '=>')):
                    depth, j = 0, i + 1
                    while j < len(body):
                        depth += (body[j].text == '(') \
                            - (body[j].text == ')')
                        j += 1
                        if depth == 0:
                            break
                    nxt = body[j].text if j < len(body) else ''
                    if nxt in (';', '='):
                        ctx = context()
                        span_end = body[j].pos
                        if ctx == 'when':
                            emit('TH014', t.pos, span_end)
                        elif ctx in ('compute', 'control'):
                            emit('TH056', t.pos, span_end)
                        elif not composite:
                            flags = self.glyph_flags[gi] \
                                if gi < len(self.glyph_flags) else set()
                            # unsafe(RawPoints) block flags are not
                            # tracked here; raw_pt_stage owns TH007
                            # and only fires without the flag, so
                            # emit 008/027 only when the glyph-level
                            # flag is present or an enclosing unsafe
                            # block grants it (checked by span drop
                            # of the competing Checker diagnosis)
                            if 'RawPoints' in flags or any(
                                    x.text == 'RawPoints'
                                    for x in body[:i]):
                                emit('TH008' if nxt == '=' else 'TH027',
                                     t.pos, span_end)
                            else:
                                self._validate_index_toks(
                                    body[i:j], gi)
                        i = j
                        continue
                # when-arm non-displacement action: only a
                # Shift/ShiftX/ShiftY call (handled by parse_call
                # above) may appear; a bare literal, Tokens.W,
                # true, a chain without a call, foo(); / x; are
                # all TH014.  MatchRange starters and arm
                # terminators are not actions.
                if context() == 'when' \
                        and (i == 0 or body[i - 1].text in
                             (';', '{', '=>')) \
                        and t.text not in (
                            'in', 'when', '<', '<=', '>', '>=', '==',
                            '{', '}', ';', ','):
                    j, depth = i, 0
                    while j < len(body):
                        x = body[j]
                        if depth == 0 and x.text in (';', ',', '}'):
                            break
                        depth += (x.text in '([{') - (x.text in ')]}')
                        j += 1
                    emit('TH014', t.pos,
                         body[j].pos if j < len(body) else t.pos)
                    i = j
                    continue
                # val alias reassignment TH009
                if t.text in env and i + 1 < len(body) and \
                        body[i + 1].text in ('=', '+=', '-=', '*=',
                                             '/=', '%=', '<<=', '>>=') \
                        and (i == 0 or body[i - 1].text not in
                             ('.', 'val', 'var')):
                    emit('TH009', t.pos)
                    i += 2
                    continue
                i += 1
            self.geo_envs.append(env)
            self.token_envs.append(token_env)
            self.geo_bindings.append(bindings)
            result.geo_handles[name] = {
                k: {f: v[f] for f in
                    ('static', 'concrete', 'axis', 'origin', 'kind')}
                for k, v in env.items()}


    def _check_comparisons(self, toks):
        for i, t in enumerate(toks):
            if t.text not in ('==', '!='):
                continue
            left, right = toks[i - 1] if i else None, \
                toks[i + 1] if i + 1 < len(toks) else None
            if left is None or right is None:
                continue
            for a, b in ((left, right), (right, left)):
                a_type = self._var_type_at(a.text, a.pos) \
                    if a.kind == 'ident' else \
                    (a.kind if a.kind in UNITS else None)
                if a_type in UNITS:
                    if b.kind in ('int',) + UNITS:
                        code = refparser.check_unit_comparison(
                            a_type, b.text, b.kind)
                        if code:
                            self.diag(code, t.pos)
                    elif b.kind == 'ident' and \
                            self._var_type_at(b.text, b.pos):
                        code = refparser.check_unit_comparison(
                            a_type, b.text,
                            self._var_type_at(b.text, b.pos))
                        if code:
                            self.diag(code, t.pos)
                    break


    # ---------- ConstExpr evaluation (tokens/metrics/kerning/stab) ----------
    def _const_eval(self, expr, design=False, upto=None,
                    const_env=None):
        """-> (value, type, is_const, error_code).  ConstExpr subset
        (spec 3.4.3): literals, Tokens.const (Tokens.val only in a
        design-space context), visible tape ident.length, val
        constants from const_env (TH074 analysis only; var never
        propagates), unary/binary ops and non-ppem casts.  Dynamic
        references (variables, ppem, tape elements, fn calls) yield
        is_const False with their declared type when known, so an
        operator type error inside a dynamic expression is still an
        internal error (TH104/TH023/TH038/TH024) outranking the
        constancy violation.  Call arguments, tape indices and
        member-call arguments are evaluated recursively for the
        same reason (K05-2): an internal error inside f(1/0) /
        f(1.px) / t[1/0] outranks TH044/TH041 (3.4.3), it is not
        swallowed by the dynamic call/index itself.  Operator
        typing mirrors _infer /
        spec 3.4; zero-polymorphic forms (2.6.1) are tracked as
        internal 'z*' pseudo-types and normalized to int on return.
        """
        toks = list(expr); pos = [0]
        GEO = {'VerticalPair', 'HorizontalBar', 'Contour', 'Baseline',
               'CapHeight', 'raw_pt'}
        class Bad(Exception):
            def __init__(s, code): s.code = code
        def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
        def nxt():
            t = peek(); pos[0] += 1; return t
        def is_zero(ty):
            return ty is not None and ty.startswith('z')
        def base(ty):
            return 'int' if is_zero(ty) else ty
        def consume_balanced(open_t, close_t):
            depth = 0
            while peek():
                x = nxt()
                depth += (x.text == open_t) - (x.text == close_t)
                if depth == 0:
                    break
        def arg_slices(open_t, close_t):
            # peek() is open_t; consume through the matching
            # close_t and return top-level comma-separated slices
            nxt(); depth = 0; start = pos[0]; out = []
            while pos[0] < len(toks):
                x = toks[pos[0]]
                if x.text in ('(', '[', '{'):
                    depth += 1
                elif x.text in (')', ']', '}'):
                    if depth == 0 and x.text == close_t:
                        if start < pos[0] or out:
                            out.append(toks[start:pos[0]])
                        pos[0] += 1
                        return out
                    depth -= 1
                elif x.text == ',' and depth == 0:
                    out.append(toks[start:pos[0]])
                    start = pos[0] + 1
                pos[0] += 1
            raise Bad('TH001')
        def eval_inner(slices):
            # internal errors of nested expressions, in source
            # order; returns [(value, type, is_const), ...]
            out = []
            for sl in slices:
                v, ty, c, err = self._const_eval(
                    sl, design=design, upto=upto,
                    const_env=const_env)
                if err:
                    raise Bad(err)
                out.append((v, ty, c))
            return out
        def validate_geo_args(method, slices, arg_vals, tenv):
            # compiler179 F3: argument count/type of a geometric
            # method call in a ConstExpr context.  Typing the
            # call void without checking its arguments turned
            # e.AlignToGrid(1) / e.ShiftX() / e.ShiftX(1) /
            # vp.Width.ConstrainTo() into the constancy
            # violation TH044 (tape/Contour/raw_pt) or the
            # void-use TH104 of the wrapping cast (when/stab),
            # masking the value-context TH016/TH104.  Argument
            # internal errors already raised in eval_inner, in
            # source order, and keep priority (e.AlignToGrid(zz)
            # is TH010, as in a value context).
            if method in ('AlignToGrid', 'Touch'):
                if slices:
                    raise Bad('TH016')
            elif method in ('Shift', 'ShiftX', 'ShiftY'):
                if len(slices) != 1:
                    raise Bad('TH016')
                aty = arg_vals[0][1]
                if aty is not None and aty != 'px':
                    raise Bad('TH104')
            elif method == 'ConstrainTo':
                if len(slices) != 1:
                    raise Bad('TH016')
                arg = [x.text for x in slices[0]]
                while len(arg) >= 2 and arg[0] == '(' \
                        and arg[-1] == ')':
                    arg = arg[1:-1]
                if len(arg) == 3 and arg[0] == 'Tokens' \
                        and arg[1] == '.':
                    d = self.token_defs.get(arg[2])
                    if d is None:
                        raise Bad('TH005')
                    if d['kind'] == 'const':
                        raise Bad('TH036')
                elif len(arg) == 1 and (arg[0] in tenv or
                        self._var_type_at(
                            arg[0], slices[0][0].pos)
                        == 'TokenRef'):
                    pass
                else:
                    raise Bad('TH104')
            elif method == 'InterpolateBetween':
                if len(slices) != 2:
                    raise Bad('TH016')
                for _v, aty, _c in arg_vals:
                    if aty is not None and aty != 'PointRef':
                        raise Bad('TH104')
        def primary():
            # Postfix continuation on a completed primary in a
            # ConstExpr context (compiler126 residual B): a
            # scalar result (literal, ppem, Tokens.<name>,
            # arr.length, a tape element, a scalar fn result, a
            # parenthesized scalar) called / indexed / given a
            # member is the internal error TH065 (5.5.3) /
            # TH066 (3.3) / TH059 (3.3), outranking the
            # constancy violation (3.4.3), as in a value
            # context.  Leaving the continuation unconsumed
            # turned Tokens.W() / 1.Foo / arr.length.Foo into
            # the leftover TH001 (tokens/metrics/kerning/
            # compose/stab/when/Contour/raw_pt) or, in a tape
            # length, TH044.  A parenthesized geometric /
            # TokenRef alias is the same shape ((e)() was
            # TH044 in a tape length, e() TH065): a call is
            # TH065, an index TH066, a legitimate member chain
            # stays a dynamic handle ((vp).Outer), a geometric
            # method call stays a dynamic void-form like the
            # unparenthesized e.AlignToGrid(), and an
            # inapplicable member is TH014.  A void fn result
            # given a continuation is the void value use
            # TH104.  A bare cast primary keeps its syntax
            # TH001 (cast<int>(1).Foo), an unknown-typed
            # primary keeps its existing diagnosis, and direct
            # selector heads keep TH022 above.
            # compiler178 F3: a geometric method call is typed
            # void (not unknown), so cast/operator/continuation
            # uses of it are the internal void-use TH104 /
            # TH023 / TH024 as in a value context and for a
            # void fn result, outranking TH044 (3.4.3); an
            # inapplicable receiver/method pair is TH014.  A
            # parenthesized unknown name given a continuation
            # ((zz)() / (zz).Foo) is the undefined-name TH010
            # of the value context, not the leftover TH001
            # the when/stab/Contour/raw_pt contexts reported.
            _start = pos[0]
            v, ty, c = primary_inner()
            while peek() and peek().text in ('(', '.', '[') \
                    and toks[_start].text != 'cast':
                if base(ty) in KNOWN_TYPES:
                    raise Bad({'(': 'TH065', '[': 'TH066',
                               '.': 'TH059'}[peek().text])
                if ty == 'void':
                    raise Bad('TH104')
                if ty not in GEO_TYPES:
                    if ty is None and toks[_start].text == '(':
                        _inner = [x for x in
                                  toks[_start:pos[0]]
                                  if x.text not in ('(', ')')]
                        if _inner and _inner[0].kind in (
                                'ident', 'keyword') and \
                                _inner[0].text not in (
                                    'Tokens', 'cast', 'true',
                                    'false', 'ppem') and \
                                _inner[0].text not in self.fns and \
                                self._var_type_at(
                                    _inner[0].text,
                                    _inner[0].pos) is None and \
                                self._tape_elem_type(
                                    _inner[0].text,
                                    _inner[0].pos) is None and \
                                not self._geo_handle_at(
                                    _inner[0].text,
                                    _inner[0].pos):
                            raise Bad('TH010')
                    break
                if peek().text == '(':
                    raise Bad('TH065')
                if peek().text == '[':
                    raise Bad('TH066')
                _base_end = pos[0]
                members = []
                while peek() and peek().text == '.':
                    nxt(); mm = nxt()
                    if mm:
                        members.append(mm.text)
                if peek() and peek().text == '(':
                    _slices = arg_slices('(', ')')
                    _avals = eval_inner(_slices)
                    if members and members[-1] in GEO_METHODS:
                        _rh, _rerr = self._apply_geo_members(
                            self._handle(ty, ty, None,
                                         toks[_start].text,
                                         'edge'),
                            members[:-1])
                        if _rerr or _rh is None or not \
                                self._geo_method_ok(
                                    _rh, members[-1]):
                            raise Bad('TH014')
                        _head = self._geo_alias_chain_head(
                            toks[_start:_base_end])
                        _genv, _tenv = self._geo_env_at(
                            _head.pos if _head
                            else toks[_start].pos)
                        validate_geo_args(members[-1], _slices,
                                          _avals, _tenv)
                        v, ty, c = 0, 'void', False
                        continue
                    raise Bad('TH014')
                _head = self._geo_alias_chain_head(
                    toks[_start:_base_end])
                _genv, _tenv = self._geo_env_at(
                    _head.pos if _head else toks[_start].pos)
                h, _err = self._chain_handle(
                    ''.join(x.text
                            for x in toks[_start:_base_end])
                    + ''.join('.' + x for x in members),
                    _genv, _tenv)
                if h is None and _err is None:
                    h, _err = self._apply_geo_members(
                        self._handle(ty, ty, None,
                                     _head.text if _head
                                     else toks[_start].text,
                                     'edge'),
                        members)
                if _err or h is None or h['kind'] in (
                        'intermediate', 'token_candidate',
                        'width'):
                    raise Bad('TH014')
                v, ty, c = 0, h['static'], False
            return v, ty, c
        def primary_inner():
            _start = pos[0]
            t = nxt()
            if t is None:
                raise Bad('TH001')
            if t.text == '(':
                v, ty, c = or_expr()
                if not peek() or nxt().text != ')':
                    raise Bad('TH001')
                if peek() and peek().text == '[' \
                        and base(ty) in GEO_TYPES \
                        and self._geo_alias_chain_head(
                            toks[_start:pos[0]]) is not None:
                    # (vp.Outer)[0] / (e)[0] in a ConstExpr
                    # context: the internal error TH066 (3.3)
                    # outranks the constancy violation (3.4.3),
                    # like e[0]; leaving the index unconsumed
                    # turned it into TH044/TH104 (compiler109
                    # residual B)
                    raise Bad('TH066')
                if ty == 'z0':
                    ty = 'zp1'
                elif ty == 'zp1':
                    ty = 'zp2'
                elif is_zero(ty):
                    ty = 'int'
                return v, ty, c
            if t.kind == 'int':
                return t.value, ('z0' if t.value == 0 and
                                 refparser.is_zero_polymorphic(t.text)
                                 else 'int'), True
            if t.kind in UNITS:
                return t.value, t.kind, True
            if t.text in ('true', 'false'):
                return (1 if t.text == 'true' else 0), 'bool', True
            if t.text in GEO:
                raise Bad('TH022')
            if t.text == 'ppem':
                return 0, 'int', False
            if t.text == 'Tokens':
                if not peek() or peek().text != '.':
                    # compiler179 F3: bare Tokens (Tokens() /
                    # Tokens[0] / Tokens alone) is the
                    # undefined-name TH010 of the value context,
                    # not the syntax TH001 the when/stab/
                    # Contour/raw_pt contexts reported.
                    raise Bad('TH010')
                nxt()
                name_tok = nxt()
                name = name_tok.text if name_tok else ''
                d = self.token_defs.get(name)
                if d is None or (upto is not None and name not in upto):
                    raise Bad('TH005')
                if d['value'] is None:
                    return 0, d['type'] or 'funits', False
                if d['kind'] == 'val' and not design:
                    return d['value'], 'px', False  # RCVT dynamic
                return d['value'], d['type'], True
            if t.text == 'cast':
                # cast < T > ( expr )
                if not peek() or nxt().text != '<':
                    raise Bad('TH001')
                _tstart = pos[0]
                tt = nxt(); target = tt.text if tt else ''
                if target == 'tape':
                    _k = _tstart
                    _elem = toks[_k + 2] if _k + 2 < len(toks) \
                        and toks[_k + 1].text == '<' else None
                    while _elem is not None and _elem.text == 'tape':
                        _k += 2
                        _elem = toks[_k + 2] if _k + 2 < len(toks) \
                            and toks[_k + 1].text == '<' else None
                    if _elem is not None \
                            and _elem.text not in KNOWN_TYPES \
                            and _elem.text not in GEO_TYPES:
                        raise Bad('TH051')
                    raise Bad('TH104')
                if target in GEO_TYPES:
                    raise Bad('TH104')
                if target not in KNOWN_TYPES:
                    raise Bad('TH051')
                if not peek() or nxt().text != '>':
                    raise Bad('TH001')
                if not peek() or nxt().text != '(':
                    raise Bad('TH001')
                v, ty, c = or_expr()
                if not peek() or nxt().text != ')':
                    raise Bad('TH001')
                ty = base(ty)
                if ty is not None and ty != target and \
                        (target, ty) not in CAST_ALLOWED:
                    raise Bad('TH104')
                if {target, ty} == {'px', 'funits'}:
                    return v, target, False  # ppem-dependent
                if target == 'px' and ty == 'int':
                    v = v * 64
                elif target == 'int' and ty == 'px':
                    v = int(v / 64)
                elif target == 'bool' and ty == 'int':
                    v = 1 if v else 0
                if c and target in ('int', 'funits', 'frames', 'px') \
                        and not (-2**31 <= v <= 2**31 - 1):
                    raise Bad('TH049')
                return v, target, c
            if t.kind in ('ident', 'keyword'):
                if const_env and t.text in const_env and not (
                        peek() and peek().text in ('(', '.', '[')):
                    v, ty = const_env[t.text]
                    return v, ty, True
                if peek() and peek().text == '(':
                    slices = arg_slices('(', ')')
                    if t.text not in self.fns:
                        # name resolution outranks arg internals;
                        # a known value called is TH065, an
                        # unknown callee TH057 (5.5.3)
                        if self._var_type_at(t.text, t.pos) or \
                                self._tape_elem_type(
                                    t.text, t.pos) is not None or \
                                self._geo_handle_at(t.text, t.pos):
                            raise Bad('TH065')
                        raise Bad('TH057')
                    ptypes = self.fn_param_types.get(t.text, [])
                    if len(slices) != len(ptypes):
                        raise Bad('TH016')
                    # per-arg, in source order: internal error
                    # first, then that arg's type (zero
                    # polymorphism does not apply to arguments)
                    for sl, pt in zip(slices, ptypes):
                        _v, aty, _c = eval_inner([sl])[0]
                        if aty == 'void':
                            raise Bad('TH104')
                        if pt in KNOWN_TYPES and aty is not None \
                                and aty != pt:
                            raise Bad('TH104')
                    ret = self.fn_ret.get(t.text)
                    return 0, ret if ret else 'void', False
                if peek() and peek().text == '[':
                    slices = arg_slices('[', ']')
                    elem = self._tape_elem_type(t.text, t.pos)
                    if elem is None and self._var_type_at(
                            t.text, t.pos):
                        raise Bad('TH066')
                    if elem is None and t.text in self.fns:
                        # indexing a function identifier: TH058
                        # internal error, outranking the
                        # constancy violation (3.4.3), like the
                        # bare name below (compiler104 residual B)
                        raise Bad('TH058')
                    if len(slices) != 1:
                        raise Bad('TH001')
                    _v, ity, _c = eval_inner(slices)[0]
                    if ity not in (None, 'int'):
                        raise Bad('TH104')
                    # tape element access is dynamic (3.4.3); the
                    # element type is known from the declaration
                    return 0, elem, False
                if peek() and peek().text == '.':
                    nxt(); member = nxt()
                    mname = member.text if member else ''
                    if t.text in self.fns and \
                            self._tape_elem_type(t.text, t.pos) \
                            is None:
                        # A member access on a function
                        # identifier is TH058 (5.5.3), an
                        # internal error outranking TH044/TH041
                        # (3.4.3).  Returning a dynamic int for
                        # .length (the forward-global-tape
                        # boundary below) turned tokens/tape-len
                        # my_fn.length into TH044 (compiler104
                        # residual B).
                        raise Bad('TH058')
                    if mname == 'length':
                        # visible tape length is a ConstExpr
                        # (3.4.3 item 3): latest declaration whose
                        # name precedes this use and whose lexical
                        # scope still contains it (a sibling block's
                        # same-name tape does not resolve)
                        decls = getattr(self, '_tape_length_decls',
                                        {}).get(t.text, ())
                        cand = [n for dpos, n, until in decls
                                if dpos < t.pos < until]
                        if cand:
                            return cand[-1], 'int', True
                        if self._tape_elem_type(
                                t.text, t.pos) is not None:
                            # forward global tape .length keeps
                            # the dynamic TH044 boundary
                            return 0, 'int', False
                        # compiler179 F3: .length on a known
                        # non-tape head is the internal member
                        # error of the value context (geometric /
                        # TokenRef alias TH014, scalar TH059,
                        # unknown name TH010), not a dynamic int
                        # that surfaced as TH044 in every
                        # ConstExpr context (e.length / vp.length
                        # / t.length / xi.length).
                        _sty = self._var_type_at(t.text, t.pos)
                        _genv, _tenv = self._geo_env_at(t.pos)
                        if _sty in GEO_TYPES or t.text in _genv \
                                or t.text in _tenv:
                            raise Bad('TH014')
                        if _sty in KNOWN_TYPES:
                            raise Bad('TH059')
                        raise Bad('TH010')
                    if self._tape_elem_type(t.text, t.pos) \
                            is not None or \
                            self._var_type_at(t.text, t.pos) \
                                in KNOWN_TYPES:
                        raise Bad('TH059')
                    members = [mname]
                    while peek() and peek().text == '.':
                        nxt(); mm = nxt()
                        if mm:
                            members.append(mm.text)
                    if peek() and peek().text == '(':
                        _slices = arg_slices('(', ')')
                        _avals = eval_inner(_slices)
                        # compiler178 F3: an unparenthesized
                        # geometric member call in a ConstExpr
                        # context.  Returning an unknown dynamic
                        # value turned e.Foo() / vp.Outer()
                        # (value context TH014) into TH044, and
                        # cast<int>(e.AlignToGrid()) /
                        # e.AlignToGrid().Foo (value TH104)
                        # into TH044/TH001.  When the head
                        # resolves to a geometric/TokenRef
                        # alias, an inapplicable member or
                        # receiver/method pair is TH014 and a
                        # legitimate geometric method call is
                        # typed void, as for a void fn result;
                        # the bare call stays a dynamic operand
                        # (tape length TH044).  Alias bindings not
                        # yet recorded at tape-length validation
                        # still resolve through the scoped type
                        # table (_sty); a head that resolves to
                        # nothing is TH010 (compiler179, below).
                        _genv, _tenv = self._geo_env_at(t.pos)
                        _sty = self._var_type_at(t.text, t.pos)
                        if t.text in _genv or t.text in _tenv \
                                or _sty in GEO_TYPES:
                            _rh, _rerr = self._chain_handle(
                                t.text + ''.join(
                                    '.' + x
                                    for x in members[:-1]),
                                _genv, _tenv)
                            if _rh is None and _rerr is None \
                                    and _sty in GEO_TYPES:
                                _rh, _rerr = \
                                    self._apply_geo_members(
                                        self._handle(
                                            _sty, _sty, None,
                                            t.text, 'edge'),
                                        members[:-1])
                            if members[-1] not in GEO_METHODS \
                                    or _rerr or _rh is None \
                                    or _rh['kind'] in (
                                        'intermediate',
                                        'token_candidate') \
                                    or not self._geo_method_ok(
                                        _rh, members[-1]):
                                raise Bad('TH014')
                            validate_geo_args(
                                members[-1], _slices, _avals,
                                _tenv)
                            return 0, 'void', False
                        # compiler179 F3: a member call on a head
                        # that resolves to nothing (not a fn, tape,
                        # scalar, or geometric/TokenRef alias in
                        # the scoped tables) is the undefined-name
                        # TH010 of the value context.  Returning
                        # an unknown dynamic value left a trailing
                        # continuation unconsumed, so
                        # zz.AlignToGrid().Foo surfaced as the
                        # leftover TH001 in when/stab/Contour/
                        # raw_pt contexts (178-b residual).
                        raise Bad('TH010')
                    # A geometric alias member chain as a value:
                    # a valid handle is a dynamic operand of its
                    # static type (p.Outer == p.Outer in a tape
                    # length is the comparison TH023, like the
                    # bare alias p == p), and an inapplicable /
                    # width / intermediate member (p.Width,
                    # e.Width, a method name without a call) is
                    # the internal error TH014, outranking the
                    # constancy violation (3.4.3).  Returning an
                    # unknown dynamic value turned both into
                    # TH044 (compiler102 residual B).  A called
                    # form is classified above (compiler178).
                    _genv, _tenv = self._geo_env_at(t.pos)
                    h, _err = self._chain_handle(
                        t.text + ''.join('.' + x for x in members),
                        _genv, _tenv)
                    if h is None and _err is None:
                        # tape-length validation runs before the
                        # alias bindings exist; the scoped type
                        # table (prebuilt, compiler101) still
                        # fixes the alias's static type, and its
                        # scope range keeps a forward/sibling
                        # reference unresolved (TH044 boundary)
                        _sty = self._var_type_at(t.text, t.pos)
                        if _sty in GEO_TYPES:
                            h, _err = self._apply_geo_members(
                                self._handle(_sty, _sty, None,
                                             t.text, 'edge'),
                                members)
                    if _err or (h is not None and h['kind'] in (
                            'intermediate', 'width')):
                        raise Bad('TH014')
                    if h is not None and h['kind'] not in (
                            'token_candidate',):
                        if peek() and peek().text == '[' \
                                and self._geo_alias_chain_head(
                                    toks[_start:pos[0]]) \
                                is not None:
                            # vp.Outer[0] in a ConstExpr
                            # context: TH066 (3.3) outranks the
                            # constancy violation (3.4.3), like
                            # e[0]; leaving the index unconsumed
                            # turned it into TH044/TH104
                            # (compiler109 residual B).  Direct
                            # selector chains keep TH022 above.
                            raise Bad('TH066')
                        return 0, h['static'], False
                    return 0, None, False
                # Non-first-class identifiers used as a value are
                # an internal error, not a dynamic reference: a
                # function name without a call is TH058 (5.5.3)
                # and a tape identifier without [expr]/.length is
                # TH104 (3.3), in a ConstExpr context as elsewhere
                # (3.4.3 internal-error priority).  Returning them
                # as unknown-typed dynamic values turned
                # arr == arr into TH044/TH041 and g == g into
                # TH044/TH010 in constant contexts, while the
                # non-constant contexts already gave TH104/TH058
                # (compiler101 residual B).  Visibility is the
                # scoped/global tape registry, so a glyph/fn-local
                # tape named in a design-space context does not
                # resolve here and stays TH010 there.
                if t.text in self.fns:
                    raise Bad('TH058')
                if self._tape_elem_type(t.text, t.pos) is not None \
                        or t.text in {n for n, _ln in
                                      getattr(self, 'top_tapes', ())}:
                    # top_tapes covers a top-level tape length
                    # validated during parse, before the scoped
                    # tape registry is built; a top-level tape is
                    # a global, so its name cannot be shadowed by
                    # a local declaration (TH011) either.
                    raise Bad('TH104')
                # dynamic reference (variable); declared type if known
                ty = self._var_type_at(t.text, t.pos)
                if ty is None:
                    _gh = self._geo_handle_at(t.text, t.pos)
                    if _gh is not None:
                        ty = _gh['static']
                return 0, ty, False
            raise Bad('TH001')
        def unary():
            t = peek()
            if t and t.text in ('-', '+', '!', '~'):
                nxt(); v, ty, c = unary()
                if t.text == '!':
                    if ty is not None and base(ty) != 'bool':
                        raise Bad('TH024')
                    return (0 if v else 1), 'bool', c
                if t.text == '~':
                    if ty is not None and base(ty) != 'int':
                        raise Bad('TH024')
                    return ~v, 'int', c
                if base(ty) in ('bool', 'void') or \
                        base(ty) in GEO_TYPES:
                    raise Bad('TH024')
                if t.text == '-':
                    v = -v
                    if c and base(ty) in ('int', 'funits', 'frames',
                                          'px') and not (
                            -2**31 <= v <= 2**31 - 1):
                        raise Bad('TH049')
                if ty == 'z0':
                    ty = 'zs'
                elif ty == 'zp1':
                    ty = 'zsp'
                elif is_zero(ty):
                    ty = 'int'
                return v, ty, c
            return primary()
        def combine_type(o, ty, ty2):
            """Result type per spec 3.4, or raise the internal
            operator diagnostic.  Unknown (None) operand types do
            not diagnose; the known side propagates."""
            za, zb = is_zero(ty), is_zero(ty2)
            ta, tb = base(ty), base(ty2)
            if ta in GEO_TYPES or tb in GEO_TYPES or \
                    ta == 'void' or tb == 'void':
                # Non-scalar operand (spec 3.4): comparison type
                # mismatch is TH023, every other binary operation
                # is TH104, mirroring _infer's combine.  Without
                # this guard a same-type pair (void == void,
                # PointRef + PointRef, void * int) fell through
                # the same-type rows below and surfaced in a
                # ConstExpr context as the constancy violation
                # TH044/TH041 instead of the internal error that
                # 3.4.3 gives priority (compiler99 residual B).
                raise Bad('TH023' if o in
                          ('==', '!=', '<', '>', '<=', '>=')
                          else 'TH104')
            if o in ('&&', '||'):
                if ta not in (None, 'bool') or tb not in (None, 'bool'):
                    raise Bad('TH104')
                return 'bool'
            if o in ('==', '!=', '<', '>', '<=', '>='):
                if ta == tb == 'bool':
                    if o not in ('==', '!='):
                        raise Bad('TH023')
                elif ta and tb and ta != tb:
                    if (za and tb in UNITS) or (zb and ta in UNITS):
                        pass  # zero-polymorphic comparison
                    elif ta in UNITS and tb == 'int' or \
                            tb in UNITS and ta == 'int':
                        raise Bad('TH038')
                    else:
                        raise Bad('TH023')
                return 'bool'
            if o in ('<<', '>>', '&', '|', '^'):
                if ta not in (None, 'int') or tb not in (None, 'int'):
                    raise Bad('TH104')
                return 'int'
            # arithmetic: no zero polymorphism (3.4.2); zero is
            # plain int (unit * 0 ok, unit + 0 TH104, unit / 0
            # reaches the TH106 fold below)
            if ta is None or tb is None:
                return ta or tb
            if ta == 'bool' or tb == 'bool':
                raise Bad('TH104')
            if ta == tb:
                if o == '*' and ta in UNITS:
                    raise Bad('TH104')
                if o == '/' and ta in UNITS:
                    return 'int'
                return ta
            if o == '*' and 'int' in (ta, tb):
                return tb if ta == 'int' else ta
            if o in ('/', '%') and tb == 'int' and ta in UNITS:
                return ta
            raise Bad('TH104')
        def level(sub, ops):
            def parse():
                v, ty, c = sub()
                while peek() and peek().text in ops:
                    o = nxt().text
                    v2, ty2, c2 = sub()
                    rty = combine_type(o, ty, ty2)
                    c = c and c2
                    if o == '+': v = v + v2
                    elif o == '-': v = v - v2
                    elif o == '*': v = v * v2
                    elif o == '/':
                        if c and v2 == 0: raise Bad('TH106')
                        if c and v == -2**31 and v2 == -1:
                            # Division overflow is TH106, not the
                            # generic folding overflow TH049 (7.1.2)
                            raise Bad('TH106')
                        v = int(v / v2) if v2 else 0
                    elif o == '%':
                        if c and v2 == 0: raise Bad('TH106')
                        v = (abs(v) % abs(v2)) * (1 if v >= 0 else -1) if v2 else 0
                    elif o == '<<':
                        if c and not 0 <= v2 <= 31: raise Bad('TH061')
                        v = v << v2 if 0 <= v2 <= 31 else 0
                    elif o == '>>':
                        if c and not 0 <= v2 <= 31: raise Bad('TH061')
                        v = v >> v2 if 0 <= v2 <= 31 else 0
                    elif o == '&': v = v & v2
                    elif o == '|': v = v | v2
                    elif o == '^': v = v ^ v2
                    elif o in ('==', '!=', '<', '>', '<=', '>='):
                        v = int({'==': v == v2, '!=': v != v2, '<': v < v2,
                                 '>': v > v2, '<=': v <= v2, '>=': v >= v2}[o])
                    elif o == '&&':
                        v = int(bool(v) and bool(v2))
                    elif o == '||':
                        v = int(bool(v) or bool(v2))
                    ty = rty
                    if c and ty in ('int', 'funits', 'frames', 'px') \
                            and not (-2**31 <= v <= 2**31 - 1):
                        # constant-folding overflow is an internal
                        # error even if a later operand is dynamic
                        raise Bad('TH049')
                return v, ty, c
            return parse
        mul = level(unary, ('*', '/', '%'))
        add = level(mul, ('+', '-'))
        shift = level(add, ('<<', '>>'))
        rel = level(shift, ('<', '>', '<=', '>='))
        eq = level(rel, ('==', '!='))
        band = level(eq, ('&',))
        bxor = level(band, ('^',))
        bor = level(bxor, ('|',))
        land = level(bor, ('&&',))
        or_expr = level(land, ('||',))
        try:
            v, ty, c = or_expr()
            if pos[0] != len(toks):
                return 0, None, False, 'TH001'
            ty = base(ty)
            if c and ty in ('int', 'funits', 'frames', 'px') and \
                    not (-2**31 <= v <= 2**31 - 1):
                return v, ty, c, 'TH049'
            return v, ty, c, None
        except Bad as e:
            return 0, None, False, e.code

    def _constexpr_check(self, context, expr, pos, design=False, upto=None, glyph=None, **ctx):
        if design:
            # internal errors outrank constancy (3.4.3): an
            # undefined bare name / function in a design-space
            # expression is TH010/TH057, not TH044.  Declared
            # variables and ppem stay dynamic (TH044/TH041).
            for q, t in enumerate(expr):
                if t.kind not in ('ident', 'keyword'):
                    continue
                prev = expr[q - 1].text if q else ''
                nxt = expr[q + 1].text if q + 1 < len(expr) else ''
                if prev in ('.', '<') or t.text in (
                        'Tokens', 'cast', 'true', 'false', 'ppem',
                        'VerticalPair', 'HorizontalBar', 'Contour',
                        'Baseline', 'CapHeight', 'raw_pt'):
                    continue
                if nxt == '(':
                    if t.text not in self.fns:
                        self.diag('TH057', t.pos, glyph=glyph)
                        return None
                elif t.text not in getattr(self, '_globals', ()) \
                        and t.text not in getattr(
                            self, '_global_tape_names', ()) \
                        and t.text not in self.fns:
                    # A bare function name is not undefined here:
                    # it is a function-as-value, TH058 from
                    # _const_eval below (compiler101 residual B).
                    # A global tape name likewise passes through
                    # to _const_eval, which gives TH104 for a
                    # bare tape value and resolves .length /
                    # element access.  Glyph/fn locals and
                    # undeclared names stay TH010 (not visible in
                    # a design-space context, 3.4.3/3.7).
                    self.diag('TH010', t.pos, glyph=glyph)
                    return None
        v, ty, c, err = self._const_eval(expr, design=design, upto=upto)
        if err in ('TH022', 'TH005', 'TH051', 'TH049', 'TH106', 'TH061',
                   'TH001', 'TH104', 'TH023', 'TH038', 'TH024',
                   'TH059', 'TH016', 'TH057', 'TH058', 'TH065',
                   'TH066', 'TH014', 'TH010', 'TH036'):
            self.diag(err, pos, glyph=glyph)
            return None
        if c and ty == 'int' and v == 0 and refparser.is_zero_polymorphic(
                ''.join(t.text for t in expr)):
            # A zero-polymorphic FORM (2.6.1) satisfies a unit
            # expectation in a ConstExpr context (compose @(0, 0));
            # a computed zero (1 - 1, Tokens.const 0) is plain int
            # and stays TH104 (3.4.3, E14).
            expected = refparser.CONSTEXPR_TABLE[context][0]
            if len(expected) == 1:
                ty = next(iter(expected))
        code = refparser.check_constexpr(context, is_const=c,
                                         expr_type=ty or 'int', value=v,
                                         **ctx)
        if code:
            self.diag(code, pos, glyph=glyph)
            return None
        return v, ty

    # ---------- static cast diagnostics (TH049 / TH051 / TH074) ----------
    @staticmethod
    def _iv_intersect(a_list, b_list):
        out = []
        for a_lo, a_hi in a_list:
            for b_lo, b_hi in b_list:
                lo = b_lo if a_lo is None else a_lo if b_lo is None \
                    else max(a_lo, b_lo)
                hi = b_hi if a_hi is None else a_hi if b_hi is None \
                    else min(a_hi, b_hi)
                if lo is None or hi is None or lo <= hi:
                    out.append((lo, hi))
        return out

    @classmethod
    def _iv_complement(cls, ivs):
        out = [(None, None)]
        for lo, hi in ivs:
            cut = []
            if lo is not None:
                cut.append((None, lo - 1))
            if hi is not None:
                cut.append((hi + 1, None))
            out = cls._iv_intersect(out, cut) if cut else []
        return out

    # ----- TH074/TH049 static-analysis state (spec draft 3.5.1) -----
    # state: alias name->(a,b) meaning a*ppem+b; const name->(v,ty)
    # (val only); pred name->ppem interval list where the bool is true;
    # var = mutable names (killed by any user-fn call); g* = prep/top
    # val bindings visible in glyphs and fns.
    @staticmethod
    def _st_new():
        return {'alias': {}, 'const': {}, 'pred': {}, 'var': set(),
                'galias': {}, 'gconst': {}, 'gpred': {}}

    @staticmethod
    def _st_copy(st):
        return {k: (set(v) if k == 'var' else dict(v))
                for k, v in st.items()}

    @staticmethod
    def _st_get(st, kind, name):
        if name in st[kind]:
            return st[kind][name]
        return st['g' + kind].get(name)

    def _st_const_env(self, st):
        env = dict(st['gconst'])
        env.update(st['const'])
        return env

    def _has_user_call(self, toks):
        return any(t.text in self.fns and i + 1 < len(toks) and
                   toks[i + 1].text == '(' and
                   (i == 0 or toks[i - 1].text != '.')
                   for i, t in enumerate(toks))

    @staticmethod
    def _kill_var_facts(st, keep=None):
        for n in list(st['var']):
            if n != keep:
                st['alias'].pop(n, None)
                st['pred'].pop(n, None)

    @staticmethod
    def _st_kill(st, name):
        for k in ('alias', 'const', 'pred'):
            st[k].pop(name, None)

    @staticmethod
    def _split_top(toks, sep):
        parts, depth, start = [], 0, 0
        for i, t in enumerate(toks):
            depth += (t.text in '([{') - (t.text in ')]}')
            if depth == 0 and t.text == sep:
                parts.append(toks[start:i]); start = i + 1
        parts.append(toks[start:])
        return parts

    @staticmethod
    def _strip_parens(toks):
        toks = list(toks)
        while len(toks) >= 2 and toks[0].text == '(' and \
                toks[-1].text == ')':
            depth, enclosing = 0, True
            for i, t in enumerate(toks):
                depth += (t.text == '(') - (t.text == ')')
                if depth == 0 and i < len(toks) - 1:
                    enclosing = False; break
            if not enclosing:
                break
            toks = toks[1:-1]
        return toks

    def _parse_call(self, toks):
        toks = self._strip_parens(toks)
        if len(toks) >= 3 and toks[0].text in self.fns and \
                toks[1].text == '(' and toks[-1].text == ')':
            depth = 0
            for i, t in enumerate(toks[1:], 1):
                depth += (t.text == '(') - (t.text == ')')
                if depth == 0 and i < len(toks) - 1:
                    return None
            inner = toks[2:-1]
            args = [] if not inner else self._split_top(inner, ',')
            return toks[0].text, args
        return None

    def _affine(self, toks, st, depth=0):
        """(a,b) for a*ppem+b, or None.  Required scope only:
        ppem, alias/val-const names, literals, +,-,*(const), unary,
        cast<int/funits/frames>(affine), analyzable fn call."""
        toks = self._strip_parens(toks)
        if not toks or depth > 16:
            return None
        # binary + / - at top level (rightmost, not unary)
        d = 0
        for i in range(len(toks) - 1, 0, -1):
            t = toks[i]
            d += (t.text in ')]}') - (t.text in '([{')
            if d == 0 and t.text in ('+', '-') and \
                    toks[i - 1].text not in ('+', '-', '*', '/', '%',
                                             '(', ',', '<', '>', '=',
                                             '!', '&', '|', '^'):
                left = self._affine(toks[:i], st, depth + 1)
                right = self._affine(toks[i + 1:], st, depth + 1)
                if left is None or right is None:
                    return None
                s = 1 if t.text == '+' else -1
                return (left[0] + s * right[0], left[1] + s * right[1])
        d = 0
        for i in range(len(toks) - 1, 0, -1):
            t = toks[i]
            d += (t.text in ')]}') - (t.text in '([{')
            if d == 0 and t.text == '*':
                left = self._affine(toks[:i], st, depth + 1)
                right = self._affine(toks[i + 1:], st, depth + 1)
                if left is None or right is None:
                    return None
                if left[0] == 0:
                    return (left[1] * right[0], left[1] * right[1])
                if right[0] == 0:
                    return (right[1] * left[0], right[1] * left[1])
                return None
            if d == 0 and t.text == '/':
                left = self._affine(toks[:i], st, depth + 1)
                right = self._affine(toks[i + 1:], st, depth + 1)
                if left is None or right is None or right[0] != 0 \
                        or right[1] == 0 or left[0] % right[1] \
                        or left[1] % right[1]:
                    return None
                return (left[0] // right[1], left[1] // right[1])
        if toks[0].text in ('-', '+') and len(toks) > 1:
            inner = self._affine(toks[1:], st, depth + 1)
            if inner is None:
                return None
            return (-inner[0], -inner[1]) if toks[0].text == '-' else inner
        if len(toks) == 1:
            t = toks[0]
            if t.text == 'ppem':
                return (1, 0)
            if t.kind == 'int':
                return (0, t.value)
            if t.text in ('true', 'false'):
                return (0, 1 if t.text == 'true' else 0)
            got = self._st_get(st, 'alias', t.text)
            if got is not None:
                return got
            got = self._st_get(st, 'const', t.text)
            if got is not None:
                return (0, got[0])
            return None
        if toks[0].text == 'cast' and len(toks) > 5 and \
                toks[1].text == '<' and toks[3].text == '>' and \
                toks[2].text in ('int', 'funits', 'frames') and \
                toks[4].text == '(' and toks[-1].text == ')':
            return self._affine(toks[5:-1], st, depth + 1)
        call = self._parse_call(toks)
        if call:
            return self._fn_summary(call[0], call[1], st, 'affine',
                                    depth + 1)
        v, _ty, is_const, err = self._const_eval(
            toks, const_env=self._st_const_env(st))
        if is_const and not err:
            return (0, v)
        return None

    def _ppem_truth(self, toks, st=None, depth=0):
        """Interval list where cond is true, or None if unknown.
        && with an unknown conjunct still bounds ppem by the known
        conjuncts (sound for the then-branch).  Alias variables,
        bool predicates and analyzable fn calls are resolved."""
        if st is None:
            st = self._st_new()
        if depth > 16:
            return None
        toks = self._strip_parens(toks)
        if not toks:
            return None
        d = 0
        for i, t in enumerate(toks):
            d += (t.text in '([{') - (t.text in ')]}')
            if d == 0 and t.text == '=':
                return self._ppem_truth(toks[i + 1:], st, depth + 1)
        for op in ('||', '&&'):
            parts = self._split_top(toks, op)
            if len(parts) > 1:
                truths = [self._ppem_truth(p, st, depth + 1)
                          for p in parts]
                if op == '||':
                    if any(t is None for t in truths):
                        return None
                    return [iv for t in truths for iv in t]
                known = [t for t in truths if t is not None]
                if not known:
                    return None
                out = [(None, None)]
                for t in known:
                    out = self._iv_intersect(out, t)
                return out
        if toks[0].text == '!':
            inner = self._ppem_truth(toks[1:], st, depth + 1)
            return None if inner is None else self._iv_complement(inner)
        if len(toks) == 1:
            got = self._st_get(st, 'pred', toks[0].text)
            if got is not None:
                return list(got)
            got = self._st_get(st, 'const', toks[0].text)
            if got is not None and got[1] == 'bool':
                return [(None, None)] if got[0] else []
        call = self._parse_call(toks)
        if call:
            return self._fn_summary(call[0], call[1], st, 'truth',
                                    depth + 1)
        # comparison of affine forms: a*ppem + b <op> 0
        d = 0
        for i, t in enumerate(toks):
            d += (t.text in '([{') - (t.text in ')]}')
            if d == 0 and t.text in ('<', '<=', '>', '>=', '==', '!='):
                left, right = toks[:i], toks[i + 1:]
                # fn-bool compared with a bool literal
                for side, other in ((left, right), (right, left)):
                    c = self._parse_call(side)
                    if c and len(other) == 1 and \
                            other[0].text in ('true', 'false'):
                        truth = self._fn_summary(c[0], c[1], st,
                                                 'truth', depth + 1)
                        if truth is None:
                            return None
                        want = (other[0].text == 'true') == \
                            (t.text == '==')
                        return truth if want else \
                            self._iv_complement(truth)
                la = self._affine(left, st, depth + 1)
                ra = self._affine(right, st, depth + 1)
                if la is None or ra is None:
                    # fn returning int compared with affine: ask the
                    # callee's return expressions directly.
                    for side, other, flip in (
                            (left, right, False), (right, left, True)):
                        c = self._parse_call(side)
                        oa = self._affine(other, st, depth + 1)
                        if c and oa is not None:
                            return self._fn_summary(
                                c[0], c[1], st,
                                ('compare', t.text, oa, flip), depth + 1)
                    return None
                a, b = la[0] - ra[0], la[1] - ra[1]
                op = t.text
                if a == 0:
                    ok = {'<': b < 0, '<=': b <= 0, '>': b > 0,
                          '>=': b >= 0, '==': b == 0, '!=': b != 0}[op]
                    return [(None, None)] if ok else []
                if a < 0:
                    a, b = -a, -b
                    op = {'<': '>', '<=': '>=', '>': '<', '>=': '<=',
                          '==': '==', '!=': '!='}[op]
                # a*ppem + b <op> 0 with a > 0
                if op == '==':
                    return [(-b // a, -b // a)] if b % a == 0 else []
                if op == '!=':
                    return self._iv_complement(
                        [(-b // a, -b // a)] if b % a == 0
                        else [(None, None)])
                if op == '<':    # ppem < -b/a
                    return [(None, (-b - 1) // a)]
                if op == '<=':   # ppem <= -b/a
                    return [(None, (-b) // a)]
                if op == '>':    # ppem > -b/a
                    return [((-b) // a + 1, None)]
                return [((-b - 1) // a + 1, None)]  # >=
        v, ty, is_const, err = self._const_eval(
            toks, const_env=self._st_const_env(st))
        if is_const and not err and ty == 'bool':
            return [(None, None)] if v else []
        return None

    # ----- fn summaries / callsite cast analysis -----
    def _split_stmts(self, toks):
        """Split a body into statements (if/while/for keep their
        controlled statement; blocks stay whole)."""
        out, i = [], 0
        def matching(j, o, c):
            depth = 0
            while j < len(toks):
                depth += (toks[j].text == o) - (toks[j].text == c)
                j += 1
                if depth == 0:
                    return j
            return j
        def one(j):
            if j >= len(toks):
                return j
            t = toks[j]
            if t.text in ('if', 'while', 'for') and j + 1 < len(toks) \
                    and toks[j + 1].text == '(':
                k = matching(j + 1, '(', ')')
                k = one(k)
                if t.text == 'if' and k < len(toks) and \
                        toks[k].text == 'else':
                    k = one(k + 1)
                return k
            if t.text == '{':
                return matching(j, '{', '}')
            depth, k = 0, j
            while k < len(toks):
                x = toks[k]
                if depth == 0 and x.text == ';':
                    return k + 1
                if depth == 0 and x.text == '{':
                    return matching(k, '{', '}')
                depth += (x.text in '([{') - (x.text in ')]}')
                k += 1
            return k
        while i < len(toks):
            j = one(i)
            if j <= i:
                j = i + 1
            out.append(toks[i:j]); i = j
        return out

    def _bind_params(self, fn, args, caller_st, depth=0):
        st = self._st_new()
        st['galias'] = dict(caller_st['galias'])
        st['gconst'] = dict(caller_st['gconst'])
        st['gpred'] = dict(caller_st['gpred'])
        for name, arg in zip(fn.params, args):
            aff = self._affine(arg, caller_st, depth + 1)
            if aff is not None:
                st['alias'][name] = aff
            v, ty, is_const, err = self._const_eval(
                arg, const_env=self._st_const_env(caller_st))
            if is_const and not err and ty is not None:
                st['const'][name] = (v, ty)
            truth = self._ppem_truth(arg, caller_st, depth + 1)
            if truth is not None:
                st['pred'][name] = truth
            st['var'].add(name)
        return st

    def _fn_summary(self, name, args, caller_st, mode, depth=0):
        """Truth intervals / affine form / comparison truth of a
        callee's return value, or None when the body is outside the
        analyzable scope (loops with return, asm, recursion)."""
        if depth > 16 or name not in self.fns \
                or name in getattr(self, 'cyclic_fns', ()):
            return None
        fn = self.fns[name]
        if any(t.text == 'asm' for t in fn.body):
            return None
        st = self._bind_params(fn, args, caller_st, depth)
        returns = []   # (expr_toks, state, ivs)
        ok = self._fn_exec(fn.body, st, [(None, None)], depth,
                           frozenset({name}), emit=False,
                           returns=returns)
        if not ok or not returns:
            return None
        if mode == 'affine':
            vals = [self._affine(e, s, depth + 1)
                    for e, s, _ivs in returns]
            if any(v is None for v in vals) or len(set(vals)) != 1:
                return None
            return vals[0]
        out = []
        for expr, s, ivs in returns:
            if mode == 'truth':
                truth = self._ppem_truth(expr, s, depth + 1)
            else:
                _tag, op, oa, flip = mode
                aff = self._affine(expr, s, depth + 1)
                if aff is None:
                    return None
                # build a synthetic comparison via interval algebra:
                # (aff <op> oa) as truth of a*ppem+b <op> 0
                la, ra = (oa, aff) if flip else (aff, oa)
                a, b = la[0] - ra[0], la[1] - ra[1]
                if a == 0:
                    okv = {'<': b < 0, '<=': b <= 0, '>': b > 0,
                           '>=': b >= 0, '==': b == 0,
                           '!=': b != 0}[op]
                    truth = [(None, None)] if okv else []
                else:
                    # reuse _ppem_truth on a fabricated comparison is
                    # not possible; solve directly like there.
                    if a < 0:
                        a, b = -a, -b
                        op = {'<': '>', '<=': '>=', '>': '<',
                              '>=': '<=', '==': '==', '!=': '!='}[op]
                    if op == '==':
                        truth = [(-b // a, -b // a)] if b % a == 0 \
                            else []
                    elif op == '!=':
                        truth = self._iv_complement(
                            [(-b // a, -b // a)] if b % a == 0
                            else [(None, None)])
                    elif op == '<':
                        truth = [(None, (-b - 1) // a)]
                    elif op == '<=':
                        truth = [(None, (-b) // a)]
                    elif op == '>':
                        truth = [((-b) // a + 1, None)]
                    else:
                        truth = [((-b - 1) // a + 1, None)]
            if truth is None:
                return None
            out.extend(self._iv_intersect(ivs, truth))
        return out

    def _assigned_names(self, toks):
        names = set()
        for i, t in enumerate(toks):
            if t.kind == 'ident' and i + 1 < len(toks) and \
                    toks[i + 1].text in ('=', '+=', '-=', '*=', '/=',
                                         '%=') and \
                    (i == 0 or toks[i - 1].text != '.'):
                names.add(t.text)
        return names

    def _fn_exec(self, toks, st, ivs, depth, visited, emit, returns):
        """Execute a fn body abstractly.  Returns False when outside
        analyzable scope (summary mode).  In emit mode, casts and
        nested callsites are diagnosed under the current ivs and
        return values are irrelevant."""
        stmts = self._split_stmts(toks)
        for idx, stmt in enumerate(stmts):
            if not stmt:
                continue
            t = stmt[0]
            if t.text == 'return':
                expr = stmt[1:-1] if stmt[-1].text == ';' else stmt[1:]
                if emit:
                    self._cast_scan_expr(expr, ivs, None, st, depth,
                                         visited, emit=True)
                returns.append((expr, self._st_copy(st), list(ivs)))
                return True
            if t.text == 'if' and len(stmt) > 1 and stmt[1].text == '(':
                # locate cond / then / else spans
                depth_p, k = 0, 1
                while k < len(stmt):
                    depth_p += (stmt[k].text == '(') - \
                        (stmt[k].text == ')')
                    k += 1
                    if depth_p == 0:
                        break
                cond = stmt[2:k - 1]
                rest = stmt[k:]
                then_stmts = self._split_stmts(rest)
                then_toks = then_stmts[0] if then_stmts else []
                else_toks = []
                tail = rest[len(then_toks):]
                if tail and tail[0].text == 'else':
                    else_toks = tail[1:]
                if emit:
                    self._cast_scan_expr(cond, ivs, None, st, depth,
                                         visited, emit=True)
                truth = self._ppem_truth(cond, st, depth + 1)
                if self._has_user_call(cond):
                    self._kill_var_facts(st)
                then_ivs = self._iv_intersect(ivs, truth) \
                    if truth is not None else ivs
                else_ivs = self._iv_intersect(
                    ivs, self._iv_complement(truth)) \
                    if truth is not None else ivs
                st_then = self._st_copy(st)
                ret_then = self._fn_exec(then_toks, st_then, then_ivs,
                                         depth, visited, emit, returns)
                if ret_then is False:
                    return False
                st_else = self._st_copy(st)
                ret_else = False
                if else_toks:
                    ret_else = self._fn_exec(else_toks, st_else,
                                             else_ivs, depth, visited,
                                             emit, returns)
                    if ret_else is False:
                        return False
                if ret_then and (ret_else or not else_toks and False):
                    return True
                if ret_then and else_toks and ret_else:
                    return True
                # merge surviving paths; refine ivs when one path
                # returned (the rest runs under the other condition)
                if ret_then and not else_toks:
                    ivs = else_ivs
                    # st unchanged (else path)
                elif ret_then:
                    st.clear(); st.update(st_else); ivs = else_ivs
                elif ret_else:
                    st.clear(); st.update(st_then); ivs = then_ivs
                else:
                    merged = self._st_merge(st_then, st_else)
                    st.clear(); st.update(merged)
                continue
            if t.text in ('while', 'for'):
                if any(x.text == 'return' for x in stmt):
                    if not emit:
                        return False
                    # emit mode: diagnose casts in the loop body
                    # under the loop condition, then continue.
                    self._cast_scan_seq(stmt, ivs, None, st, depth,
                                        visited, emit=True)
                    for n in self._assigned_names(stmt):
                        self._st_kill(st, n)
                    continue
                self._cast_scan_seq(stmt, ivs, None, st, depth,
                                    visited, emit=emit)
                continue
            if t.text == '{' and stmt[-1].text == '}':
                inner = stmt[1:-1]
                declared = {s[1].text for s in self._split_stmts(inner)
                            if len(s) > 1 and s[0].text in ('var', 'val')}
                saved = {n: (self._st_get(st, 'alias', n),
                             self._st_get(st, 'const', n),
                             self._st_get(st, 'pred', n),
                             n in st['var']) for n in declared}
                ret = self._fn_exec(inner, st, ivs, depth, visited,
                                    emit, returns)
                for n, (a, c, p, is_var) in saved.items():
                    self._st_kill(st, n)
                    if a is not None:
                        st['alias'][n] = a
                    if c is not None:
                        st['const'][n] = c
                    if p is not None:
                        st['pred'][n] = p
                    if is_var:
                        st['var'].add(n)
                    else:
                        st['var'].discard(n)
                if ret is False:
                    return False
                if ret:
                    return True
                continue
            # simple statement (decl / assign / expr / compute block)
            if any(x.text == '{' for x in stmt) and \
                    t.text in ('compute', 'unsafe'):
                inner = stmt[stmt.index(next(
                    x for x in stmt if x.text == '{')) + 1:-1]
                ret = self._fn_exec(inner, st, ivs, depth, visited,
                                    emit, returns)
                if ret is False:
                    return False
                if ret:
                    return True
                continue
            self._cast_scan_seq(stmt, ivs, None, st, depth, visited,
                                emit=emit)
        return False

    @staticmethod
    def _st_merge(a, b):
        out = Compiler._st_copy(a)
        for k in ('alias', 'const', 'pred'):
            out[k] = {n: v for n, v in a[k].items()
                      if b[k].get(n) == v}
        out['var'] = a['var'] | b['var']
        return out

    def _scan_callsite(self, name, args, ivs, st, depth, visited):
        """Diagnose casts inside the callee under the callsite ppem
        interval and parameter bindings (TH074/TH049)."""
        if name in visited or depth > 16 or name not in self.fns \
                or name in getattr(self, 'cyclic_fns', ()):
            return
        fn = self.fns[name]
        if any(t.text == 'asm' for t in fn.body):
            return
        callee_st = self._bind_params(fn, args, st, depth)
        self._fn_exec(fn.body, callee_st, list(ivs), depth + 1,
                      visited | {name}, emit=True, returns=[])

    def _cast_one(self, target, inner, pos, ivs, env, st=None):
        if st is None:
            st = self._st_new()
        ity = self._infer(inner, pos, emit=False, env=env)[0] if inner \
            else None
        if target in GEO_TYPES or target == 'tape':
            self.diag('TH104', pos)
            return
        if target not in KNOWN_TYPES:
            self.diag('TH051', pos)
            return
        if ity is not None and ity != target and \
                (target, ity) not in CAST_ALLOWED:
            self.diag('TH104', pos)
            return
        if not ivs:
            return  # unreachable under the ppem interval: no TH074/49
        # TH074: ppem premise statically outside the valid range.
        # cast<funits> at ppem == 0 is the defined 0 result, so its
        # valid premise range includes 0.
        if (target, ity) in (('px', 'funits'), ('funits', 'px')):
            valid = (1, 65535) if target == 'px' else (0, 65535)
            if not self._iv_intersect(ivs, [valid]):
                self.diag('TH074', pos)
                return
        v, ty, is_const, err = self._const_eval(
            inner, const_env=self._st_const_env(st))
        if err in ('TH049', 'TH106', 'TH061'):
            self.diag(err, pos)
            return
        if not is_const or ty is None:
            return
        HI, LO = 2**31 - 1, -2**31
        def rha(num, den):
            q, r = divmod(abs(num), den)
            if 2 * r >= den:
                q += 1
            return q if num >= 0 else -q
        if (target, ty) == ('px', 'int'):
            if not LO <= v * 64 <= HI:
                self.diag('TH049', pos)
        elif (target, ty) == ('px', 'funits'):
            valid = self._iv_intersect(ivs, [(1, 65535)])
            if valid:
                lo = min(a for a, _b in valid)
                if not LO <= rha(v * lo, 32) <= HI:
                    self.diag('TH049', pos)
        elif (target, ty) == ('funits', 'px'):
            valid = self._iv_intersect(ivs, [(1, 65535)])
            if valid and all(b is not None for _a, b in valid):
                hi = max(b for _a, b in valid)
                if not LO <= rha(v * 32, hi) <= HI:
                    self.diag('TH049', pos)

    def _cast_scan_expr(self, toks, ivs, env, st=None, depth=0,
                        visited=frozenset(), emit=True):
        if st is None:
            st = self._st_new()
        toks = list(toks)
        # short-circuit refinement for later segments
        for op in ('&&', '||'):
            parts = self._split_top(toks, op)
            if len(parts) > 1:
                cur = ivs
                for p in parts:
                    self._cast_scan_expr(p, cur, env, st, depth,
                                         visited, emit)
                    truth = self._ppem_truth(p, st, depth + 1)
                    if truth is not None:
                        cur = self._iv_intersect(
                            cur, truth if op == '&&'
                            else self._iv_complement(truth))
                    if self._has_user_call(p):
                        self._kill_var_facts(st)
                return
        i = 0
        while i < len(toks):
            t = toks[i]
            if t.text == 'cast' and i + 2 < len(toks) and \
                    toks[i + 1].text == '<':
                target = toks[i + 2].text
                j = self._type_span_end(toks, i + 2)
                if j < len(toks) and toks[j].text == '>':
                    j += 1
                if j < len(toks) and toks[j].text == '(':
                    d, k = 1, j + 1
                    while k < len(toks) and d:
                        d += (toks[k].text == '(') - (toks[k].text == ')')
                        k += 1
                    inner = toks[j + 1:k - 1]
                    self._cast_scan_expr(inner, ivs, env, st, depth,
                                         visited, emit)
                    if emit:
                        self._cast_one(target, inner, t.pos, ivs, env,
                                       st)
                    i = k
                    continue
                i = j
                continue
            if t.text in self.fns and i + 1 < len(toks) and \
                    toks[i + 1].text == '(' and \
                    (i == 0 or toks[i - 1].text != '.'):
                d, k = 1, i + 2
                while k < len(toks) and d:
                    d += (toks[k].text == '(') - (toks[k].text == ')')
                    k += 1
                inner = toks[i + 2:k - 1]
                args = [] if not inner else self._split_top(inner, ',')
                for arg in args:
                    self._cast_scan_expr(arg, ivs, env, st, depth,
                                         visited, emit)
                if emit:
                    self._scan_callsite(t.text, args, ivs, st, depth,
                                        visited)
                i = k
                continue
            if t.text == '(':
                d, k = 1, i + 1
                while k < len(toks) and d:
                    d += (toks[k].text == '(') - (toks[k].text == ')')
                    k += 1
                self._cast_scan_expr(toks[i + 1:k - 1], ivs, env, st,
                                     depth, visited, emit)
                i = k
                continue
            i += 1

    def _st_update_stmt(self, toks, st, global_decl=False):
        """Apply decl/assign effects of a simple statement to st.
        Returns True if it was a decl/assign (state handled)."""
        toks = [t for t in toks if t.text != ';']
        if not toks:
            return True
        if toks[0].text in ('var', 'val') and len(toks) > 1:
            kind, name = toks[0].text, toks[1].text
            eq = next((i for i, t in enumerate(toks)
                       if t.text == '='), None)
            self._st_kill(st, name)
            if global_decl:
                for k in ('galias', 'gconst', 'gpred'):
                    st[k].pop(name, None)
            if kind == 'var':
                st['var'].add(name)
            else:
                st['var'].discard(name)
            if eq is None:
                return True
            rhs = toks[eq + 1:]
            aff = self._affine(rhs, st)
            truth = self._ppem_truth(rhs, st)
            if kind == 'val':
                v, ty, is_const, err = self._const_eval(
                    rhs, const_env=self._st_const_env(st))
                if is_const and not err and ty is not None:
                    st['gconst' if global_decl else 'const'][name] = \
                        (v, ty)
                if aff is not None:
                    st['galias' if global_decl else 'alias'][name] = aff
                if truth is not None:
                    st['gpred' if global_decl else 'pred'][name] = truth
            else:
                if aff is not None:
                    st['alias'][name] = aff
                if truth is not None:
                    st['pred'][name] = truth
            return True
        if toks[0].kind == 'ident' and len(toks) > 1 and \
                toks[1].text in ('=', '+=', '-=', '*=', '/=', '%='):
            name, op, rhs = toks[0].text, toks[1].text, toks[2:]
            aff = self._affine(rhs, st)
            truth = self._ppem_truth(rhs, st)
            old_aff = self._st_get(st, 'alias', name)
            self._st_kill(st, name)
            st['var'].add(name)
            if op == '=':
                if aff is not None:
                    st['alias'][name] = aff
                if truth is not None:
                    st['pred'][name] = truth
            elif old_aff is not None and aff is not None:
                if op == '+=':
                    st['alias'][name] = (old_aff[0] + aff[0],
                                         old_aff[1] + aff[1])
                elif op == '-=':
                    st['alias'][name] = (old_aff[0] - aff[0],
                                         old_aff[1] - aff[1])
                elif op == '*=' and aff[0] == 0:
                    st['alias'][name] = (old_aff[0] * aff[1],
                                         old_aff[1] * aff[1])
                elif op == '/=' and aff[0] == 0 and aff[1] != 0 and \
                        old_aff[0] % aff[1] == 0 and \
                        old_aff[1] % aff[1] == 0:
                    st['alias'][name] = (old_aff[0] // aff[1],
                                         old_aff[1] // aff[1])
            return True
        return False

    def _cast_scan_seq(self, toks, ivs, env, st=None, depth=0,
                       visited=frozenset(), emit=True,
                       global_decl=False):
        if st is None:
            st = self._st_new()
        for stmt in self._split_stmts(toks):
            if not stmt:
                continue
            t = stmt[0]
            if t.text == 'if' and len(stmt) > 1 and stmt[1].text == '(':
                d, k = 0, 1
                while k < len(stmt):
                    d += (stmt[k].text == '(') - (stmt[k].text == ')')
                    k += 1
                    if d == 0:
                        break
                cond, rest = stmt[2:k - 1], stmt[k:]
                then_stmts = self._split_stmts(rest)
                then_toks = then_stmts[0] if then_stmts else []
                tail = rest[len(then_toks):]
                else_toks = tail[1:] if tail and \
                    tail[0].text == 'else' else []
                self._cast_scan_expr(cond, ivs, env, st, depth,
                                     visited, emit)
                truth = self._ppem_truth(cond, st, depth + 1)
                if self._has_user_call(cond):
                    self._kill_var_facts(st)
                then_ivs = self._iv_intersect(ivs, truth) \
                    if truth is not None else ivs
                else_ivs = self._iv_intersect(
                    ivs, self._iv_complement(truth)) \
                    if truth is not None else ivs
                st_then = self._st_copy(st)
                self._cast_scan_seq(then_toks, then_ivs, env, st_then,
                                    depth, visited, emit)
                st_else = self._st_copy(st)
                if else_toks:
                    self._cast_scan_seq(else_toks, else_ivs, env,
                                        st_else, depth, visited, emit)
                merged = self._st_merge(st_then, st_else)
                # global val bindings are immutable; keep them
                for k in ('galias', 'gconst', 'gpred'):
                    merged[k] = st[k]
                st.clear(); st.update(merged)
                continue
            if t.text in ('while', 'for') and len(stmt) > 1 and \
                    stmt[1].text == '(':
                d, k = 0, 1
                while k < len(stmt):
                    d += (stmt[k].text == '(') - (stmt[k].text == ')')
                    k += 1
                    if d == 0:
                        break
                header, body = stmt[2:k - 1], stmt[k:]
                assigned = self._assigned_names(stmt)
                declared = {s[1].text for s in self._split_stmts(body)
                            if len(s) > 1 and s[0].text in ('var', 'val')}
                if t.text == 'for':
                    parts = self._split_top(header, ';')
                    for p in parts:
                        self._cast_scan_expr(p, ivs, env, st, depth,
                                             visited, emit)
                        self._st_update_stmt(p, st)
                    cond = parts[1] if len(parts) > 1 else []
                else:
                    self._cast_scan_expr(header, ivs, env, st, depth,
                                         visited, emit)
                    cond = header
                truth = self._ppem_truth(cond, st, depth + 1)
                if self._has_user_call(header):
                    self._kill_var_facts(st)
                body_ivs = self._iv_intersect(ivs, truth) \
                    if truth is not None else ivs
                st_body = self._st_copy(st)
                for n in assigned - declared:
                    self._st_kill(st_body, n)
                self._cast_scan_seq(body, body_ivs, env, st_body,
                                    depth, visited, emit)
                for n in assigned | declared:
                    self._st_kill(st, n)
                continue
            if t.text == '{' and stmt[-1].text == '}':
                inner = stmt[1:-1]
                declared = {s[1].text for s in self._split_stmts(inner)
                            if len(s) > 1 and s[0].text in ('var', 'val')}
                saved = {n: (self._st_get(st, 'alias', n),
                             self._st_get(st, 'const', n),
                             self._st_get(st, 'pred', n),
                             n in st['var']) for n in declared}
                self._cast_scan_seq(inner, ivs, env, st, depth,
                                    visited, emit)
                for n, (a, c, p, is_var) in saved.items():
                    self._st_kill(st, n)
                    if a is not None:
                        st['alias'][n] = a
                    if c is not None:
                        st['const'][n] = c
                    if p is not None:
                        st['pred'][n] = p
                    if is_var:
                        st['var'].add(n)
                    else:
                        st['var'].discard(n)
                continue
            # simple statement; compute/unsafe block header + body
            brace = next((i for i, x in enumerate(stmt)
                          if x.text == '{'), None)
            if brace is not None and t.text in ('compute', 'unsafe',
                                                'when', 'stab', 'asm'):
                self._cast_scan_expr(stmt[:brace], ivs, env, st, depth,
                                     visited, emit)
                if t.text in ('compute', 'unsafe'):
                    inner = stmt[brace + 1:-1] \
                        if stmt[-1].text == '}' else stmt[brace + 1:]
                    declared = {s[1].text
                                for s in self._split_stmts(inner)
                                if len(s) > 1
                                and s[0].text in ('var', 'val')}
                    saved = {n: (self._st_get(st, 'alias', n),
                                 self._st_get(st, 'const', n),
                                 self._st_get(st, 'pred', n),
                                 n in st['var']) for n in declared}
                    self._cast_scan_seq(inner, ivs, env, st, depth,
                                        visited, emit)
                    for n, (a, c, p, is_var) in saved.items():
                        self._st_kill(st, n)
                        if a is not None:
                            st['alias'][n] = a
                        if c is not None:
                            st['const'][n] = c
                        if p is not None:
                            st['pred'][n] = p
                        if is_var:
                            st['var'].add(n)
                        else:
                            st['var'].discard(n)
                continue
            self._cast_scan_expr(stmt, ivs, env, st, depth, visited,
                                 emit)
            handled = self._st_update_stmt(stmt, st,
                                           global_decl=global_decl)
            if self._has_user_call(stmt):
                # a user-fn call may mutate mutable globals: var
                # alias/predicate facts do not survive it (val do);
                # the decl/assign target fact is set from the call
                # result itself, so it is kept.
                keep = stmt[1].text if handled and len(stmt) > 1 and \
                    stmt[0].text in ('var', 'val') else \
                    stmt[0].text if handled else None
                self._kill_var_facts(st, keep=keep)
        return st

    def cast_stage(self):
        """Static cast checks over every body, with ppem interval
        analysis through branch conditions (TH074), alias variables,
        bool predicates, analyzable fn calls (condition, return and
        callsite cast), and val constant propagation (TH049).
        Dynamic overflow saturates at runtime."""
        full = [(None, None)]
        start = len(self.diags)
        global_st = self._st_new()
        # prep/top first: val bindings are visible in glyphs and fns
        # regardless of declaration order (scope rule).
        for label, body in self.entries:
            if label in ('prep', 'top'):
                self._cast_scan_seq(body, full, None, global_st,
                                    global_decl=True)
        for label, body in self.entries:
            if label in ('prep', 'top'):
                continue
            self._cast_scan_seq(body, full, None,
                                self._st_copy(global_st))
        for name, fn in self.fns.items():
            env = dict(zip(fn.params,
                           self.fn_param_types.get(name, [])))
            st = self._st_new()
            st['galias'] = dict(global_st['galias'])
            st['gconst'] = dict(global_st['gconst'])
            st['gpred'] = dict(global_st['gpred'])
            for p in fn.params:
                st['var'].add(p)
            self._cast_scan_seq(fn.body, full, env, st,
                                visited=frozenset({name}))
        # dedupe cast diagnostics at the same position (a callee cast
        # can be reached both standalone and via a callsite)
        seen, kept = set(), []
        for d in self.diags[start:]:
            key = (d.code, d.pos)
            if key in seen:
                continue
            seen.add(key); kept.append(d)
        self.diags[start:] = kept
        # when arm syntax (MatchRange is IntLiteral-only: negative or
        # non-literal bounds are TH001) and displacement constancy,
        # checked here so syntax/constancy diagnostics are not masked
        # by later geometry diagnostics or skipped generation.
        # compiler179 F3: the arm action may contain commas inside
        # parentheses (ShiftX(cast<px>(e.AlignToGrid(1, 2)))); the
        # plain [^;,}]+ action truncated at the first such comma
        # and the leftover reported TH001, masking the argument
        # count TH016.  Allow parenthesized groups (five levels:
        # ShiftX(cast<px>(cast<int>(e.AlignToGrid())))) inside
        # the action; a bare comma still terminates it.
        _int = r'(0[xX][0-9a-fA-F]+|\d+)'
        _paren = r'\([^()]*\)'
        for _ in range(4):
            _paren = r'\((?:[^()]|' + _paren + r')*\)'
        arm_re = re.compile(
            r'(?:in\s+' + _int + r'\s*\.\.\s*' + _int +
            r'|(<|<=|>|>=|==)\s*' + _int + r')'
            r'\s*=>\s*(\{[^}]*\}|(?:[^;,()]|' + _paren + r')+)[;,]?')
        for gi, (_name, _body, text, gpos) in enumerate(self.glyphs):
            text = strip_comments_preserve(text)
            for m in re.finditer(r'when\s*\(\s*ppem\s*\)\s*\{', text):
                depth, k = 1, m.end()
                while k < len(text) and depth:
                    depth += {'{': 1, '}': -1}.get(text[k], 0)
                    k += 1
                inner = text[m.end():k - 1]
                arms = list(arm_re.finditer(inner))
                rest = inner
                for arm in reversed(arms):
                    rest = rest[:arm.start()] + ' ' + rest[arm.end():]
                rest = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', rest,
                              flags=re.S)
                if re.sub(r'[\s;,]', '', rest):
                    self.diag('TH001', gpos + m.start(), glyph=gi)
                for arm in arms:
                    # MatchRange literal beyond int32 is TH049 (3.5.1)
                    for g in (1, 2, 4):
                        if arm.group(g) is not None and \
                                self._matchrange_value(arm.group(g)) \
                                > 2147483647:
                            self.diag('TH049', gpos + m.start()
                                      + arm.start(), glyph=gi)
                    if any(d.code in ('TH022', 'TH032', 'TH056')
                           and gpos + m.start() <= d.pos <= gpos + k
                           for d in self.diags):
                        continue  # placement diagnosis owns the block
                    for gm in self._GEO_RE.finditer(arm.group(5) + ';'):
                        if gm.group('method') in ('Shift', 'ShiftX',
                                                  'ShiftY'):
                            # _GEO_RE anchors its arg capture at
                            # the statement-final ');', so a
                            # chained call in the arm
                            # (ShiftX(0.5.px).ShiftX(0.5.px);)
                            # pollutes the arg with the
                            # continuation and the displacement
                            # check reported TH001, masking the
                            # geometry-type stage's TH014 for a
                            # call on the void Shift result
                            # (compiler122 residual B; compute/
                            # glyph chains were already TH014).
                            # Check only the first call's
                            # balanced argument when a postfix
                            # continuation (.Method(...) / [..])
                            # follows it, so a first-argument
                            # TH044/TH104 still stands; a bare
                            # () continuation keeps its TH001.
                            arg = gm.group('arg')
                            depth, q, in_str = 1, 0, False
                            while q < len(arg) and depth:
                                ch = arg[q]
                                if in_str:
                                    if ch == '\\':
                                        q += 1
                                    elif ch == '"':
                                        in_str = False
                                elif ch == '"':
                                    in_str = True
                                elif ch == '(':
                                    depth += 1
                                elif ch == ')':
                                    depth -= 1
                                q += 1
                            if depth == 0 and \
                                    arg[q:].lstrip().lstrip(
                                        ')').lstrip()[:1] in (
                                        '.', '['):
                                arg = arg[:q - 1]
                            self._when_disp(arg,
                                            gpos + m.start()
                                            + arm.start(), gi)

    def _compose_components(self, body):
        """[(component_name, x, y)] for a glyph body's compose
        statement (spec 5.5.6), None when the body has no compose,
        or False when it has one whose offsets cannot be evaluated
        here (the offset diagnostics themselves are owned by
        design_stage's _constexpr_check loop; this only reads the
        values back silently).  Component names keep the raw
        string-literal identity used everywhere else in this
        compiler.  A missing @(x, y) is (0, 0) (5.5.6(1)).
        Components are collected across every compose statement
        in the body, matching the existing compose-graph and
        maxp flattening helpers."""
        comps = []
        for i, t in enumerate(body):
            if t.text != 'compose' or i + 1 >= len(body) \
                    or body[i + 1].text != '(':
                continue
            depth, j, inner = 0, i + 1, []
            while j < len(body):
                x = body[j]
                depth += (x.text == '(') - (x.text == ')')
                if depth == 0:
                    break
                inner.append(x); j += 1
            inner = inner[1:]  # drop '('
            for part in self._split_top(inner, ','):
                if not part or part[0].kind != 'string':
                    return False
                name = part[0].text.strip('"')
                rest = part[1:]
                if not rest:
                    comps.append((name, 0, 0))
                    continue
                if len(rest) < 4 or rest[0].text != '@' \
                        or rest[1].text != '(' \
                        or rest[-1].text != ')':
                    return False
                axes = self._split_top(rest[2:-1], ',')
                if len(axes) != 2:
                    return False
                vals = []
                for expr in axes:
                    v, ty, c, err = self._const_eval(
                        expr, design=True)
                    if err or not c or not (
                            ty == 'funits' or (ty == 'int' and v == 0
                            and refparser.is_zero_polymorphic(
                                ''.join(x.text for x in expr)))) \
                            or not -32768 <= v <= 32767:
                        return False
                    vals.append(v)
                comps.append((name, vals[0], vals[1]))
        return comps or None

    def _expanded_bbox(self, name, _seen=None):
        """Expanded (xMin, yMin, xMax, yMax) of a declared glyph
        (spec 5.2.2 / 5.5.6: compose components expanded and
        offset), () when the glyph is blank (no points at all,
        including an all-blank composite), or None when the
        outline cannot be proven here (missing outline item,
        undeclared component, cycle, unevaluable offset); the
        caller then keeps its existing fallback and the owning
        diagnostic (TH071/TH028/TH026/TH041/...) stands.
        Standalone only: under Modify a component may exist only
        in the input font, where contours map a composite to []
        and the expanded box is not provable from here."""
        cache = getattr(self, '_bbox_cache', None)
        if cache is None:
            cache = self._bbox_cache = {}
        if _seen is None and name in cache:
            return cache[name]
        declared = {}
        for gi, (gname, body, _text, _pos) in enumerate(self.glyphs):
            declared.setdefault(gname, (gi, body))
        seen = set() if _seen is None else _seen
        if name in seen:
            return None
        if name == '.notdef' and name not in declared:
            return (100, 0, 924, 1400)
        if name not in declared:
            if isinstance(self.contours, dict) \
                    and name in self.contours:
                pts = [q for c in self.contours[name] for q in c]
                if not pts:
                    return ()
                return (min(q[0] for q in pts),
                        min(q[1] for q in pts),
                        max(q[0] for q in pts),
                        max(q[1] for q in pts))
            return None
        gi, body = declared[name]
        comps = self._compose_components(body)
        if comps is None:
            if self._outline_missing(gi, name):
                return None
            pts = [q for c in self._contours_for(gi, name)
                   for q in c]
            result = () if not pts else (
                min(q[0] for q in pts), min(q[1] for q in pts),
                max(q[0] for q in pts), max(q[1] for q in pts))
        elif not comps:
            return None
        else:
            seen.add(name)
            boxes = []
            for comp, dx, dy in comps:
                sub = self._expanded_bbox(comp, seen)
                if sub is None:
                    seen.discard(name)
                    return None
                if sub:
                    boxes.append((sub[0] + dx, sub[1] + dy,
                                  sub[2] + dx, sub[3] + dy))
            seen.discard(name)
            result = () if not boxes else (
                min(b[0] for b in boxes), min(b[1] for b in boxes),
                max(b[2] for b in boxes), max(b[3] for b in boxes))
        if _seen is None:
            cache[name] = result
        return result

    def design_stage(self, result):
        """tokens -> CVT, metrics complement, kerning values."""
        seen = set()
        for name in self.token_order:
            d = self.token_defs[name]
            ctx = 'tokens.val' if d['kind'] == 'val' else 'tokens.const'
            got = self._constexpr_check(ctx, d['expr'], d['pos'],
                                        design=True, upto=seen)
            seen.add(name)
            if got is None:
                continue
            d['value'], d['type'] = got
            if d['kind'] == 'val':
                d['index'] = len(result.cvt)
                result.cvt.append(got[0])
            result.tokens[name] = (d['kind'], got[0], got[1])
        # token values are known now: a tape length written via
        # Tokens.const resolves before the metrics/kerning/compose
        # design-space checks below, so its .length is a ConstExpr
        # there too (3.4.3 item 3), not only in later stages
        self._refresh_tape_decls()
        if len(result.cvt) > 65535:
            self.diag('TH105', 0)
        glyph_names = {g[0] for g in self.glyphs} | {'.notdef'} \
            | self.known_glyph_names
        for gname in self.metrics_raw:
            if gname not in glyph_names:
                self.diag('TH042', 0)
        # Metrics completion (spec 5.2.2) applies to every glyph,
        # not only those with an explicit metrics block: whole
        # omission derives lsb = xmin and advance =
        # max(0, xmax + min(|xmin|, 32767)) for contoured glyphs
        # (RECT: 500 + 100 = 600), the Unicode-dependent defaults
        # for blank glyphs, and 1024/100/100 for the auto .notdef.
        # result.metrics therefore always carries the completed
        # values that hmtx synthesis writes; there is no separate
        # synthesis-side default.
        complete_names = []
        for g in self.glyphs:
            if g[0] not in complete_names:
                complete_names.append(g[0])
        if '.notdef' not in complete_names:
            complete_names.append('.notdef')
        # Explicit metrics for a glyph that exists only in the
        # Modify input font still needs its completed values
        # (advance/lsb derivation) for the hmtx overwrite.
        for gname in self.metrics_raw:
            if gname not in complete_names:
                complete_names.append(gname)
        for gname in complete_names:
            props = self.metrics_raw.get(gname, {})
            explicit = gname in self.metrics_raw
            vals = {}
            for prop, (expr, pos) in props.items():
                got = self._constexpr_check(f'metrics.{prop}', expr, pos,
                                            design=True)
                if got is not None:
                    vals[prop] = got[0]
            gi = next((i for i, g in enumerate(self.glyphs)
                       if g[0] == gname), None)
            if gi is not None:
                contours = self._contours_for(gi, gname)
            elif isinstance(self.contours, dict) \
                    and gname in self.contours:
                contours = self.contours[gname]
            elif gname == '.notdef':
                # Auto-synthesized .notdef geometry (5.2.5):
                # x 100..924, so completion yields 1024/100/100.
                contours = [[(100, 0, True), (924, 0, True),
                             (924, 1400, True), (100, 1400, True)]]
            else:
                contours = []
            xs = [q[0] for c in contours for q in c]
            xmin, xmax = (min(xs), max(xs)) if xs else (0, 0)
            width = xmax - xmin if xs else 0
            # Composite glyph (spec 5.2.2): width/lsb come from
            # the expanded, offset-synthesized bbox, not from the
            # direct contours (the placeholder RECT without
            # outline input, or the empty item with it, which
            # formerly gave advance 1000 / blank-default 2048).
            # Standalone only; under Modify the expanded box of a
            # component that exists only in the input font is not
            # provable here and the existing fallback stands.
            expanded = None
            if gi is not None and not self.known_glyph_names \
                    and self._compose_components(
                        self.glyphs[gi][1]):
                expanded = self._expanded_bbox(gname)
            if expanded is not None:
                if expanded:
                    xmin, xmax = expanded[0], expanded[2]
                    xs = [xmin, xmax]
                    width = xmax - xmin
                    if any(not -32768 <= v <= 32767
                           for v in expanded):
                        # Synthesized composite bbox outside
                        # int16 (5.5.6(1) / 5.2.6): TH063, even
                        # when each offset alone is in range.
                        self.diag('TH063', self.glyphs[gi][3],
                                  glyph=gi)
                else:
                    xs, xmin, xmax, width = [], 0, 0, 0
            lsb = vals.get('lsb', xmin if xs else 0)
            if 'advance' in vals:
                adv = vals['advance']
            elif 'rsb' in vals:
                adv = lsb + width + vals['rsb']
            elif xs:
                adv = min(65535, max(0, lsb + width + min(abs(lsb), 32767)))
            else:
                # Blank glyph default by mapped codepoint (5.2.2).
                cp = _unicode_of_glyph(_decode_glyph_name(gname))
                adv = 0 if cp in (0x200B, 0x200C, 0x200D, 0x2060,
                                  0xFEFF) else \
                    512 if cp in (0x20, 0xA0) else 2048
            rsb = vals.get('rsb', adv - lsb - width)
            if not 0 <= adv <= 65535 or not -32768 <= lsb <= 32767 or \
                    (xs and not -32768 <= rsb <= 32767):
                self.diag('TH063', 0)
            width_known = expanded is not None or gi is None or \
                not self._outline_missing(gi, gname)
            if explicit and width_known and 'rsb' in vals \
                    and vals['rsb'] != adv - lsb - width:
                self.diag('TH202', 0)
            # TH201 (spec 5.2.2): explicit metrics that overlap the
            # neighbouring glyph; a declared zero-width combining
            # mark (advance == 0 with rsb omitted or geometrically
            # consistent) is intentional overlap, not a warning.
            zero_width_ok = vals.get('advance') == 0 and (
                'rsb' not in vals or rsb == adv - lsb - width)
            if explicit and width_known and not zero_width_ok and (
                    lsb < 0 or rsb < 0 or adv < lsb + width + rsb):
                self.diag('TH201', 0)
            result.metrics[gname] = dict(advance=adv, lsb=lsb, rsb=rsb)
        for a, b, expr, pos in self.kerning_raw:
            # TH033 (spec 5.2.4): either pair glyph must exist in
            # the font definition (auto .notdef included).
            if a not in glyph_names or b not in glyph_names:
                self.diag('TH033', pos)
            got = self._constexpr_check('kerning.pair', expr, pos, design=True)
            if got is not None:
                result.kerning.append((a, b, got[0]))
        result.kerning.sort()
        # compose @(x, y): each offset is a design-space ConstExpr
        # funits in int16 range (TH041 > TH104 > TH063); a geometric
        # offset is TH032 from context_geo_stage and is skipped here
        # so the context diagnosis keeps priority (3.4.3).
        heads = {'VerticalPair', 'HorizontalBar', 'Contour',
                 'Baseline', 'CapHeight', 'raw_pt'}
        for gi, (_name, body, _text, _pos) in enumerate(self.glyphs):
            for i, t in enumerate(body):
                if t.text != '@' or i + 1 >= len(body) \
                        or body[i + 1].text != '(':
                    continue
                depth, j, inner = 0, i + 1, []
                while j < len(body):
                    x = body[j]
                    depth += (x.text == '(') - (x.text == ')')
                    if depth == 0:
                        break
                    inner.append(x); j += 1
                inner = inner[1:]  # drop '('
                if any(x.text in heads for x in inner):
                    continue
                parts, depth, start = [], 0, 0
                for q, x in enumerate(inner):
                    depth += (x.text in '([{') - (x.text in ')]}')
                    if depth == 0 and x.text == ',':
                        parts.append(inner[start:q]); start = q + 1
                parts.append(inner[start:])
                for part in parts:
                    if part:
                        self._constexpr_check(
                            'compose.offset', part, part[0].pos,
                            design=True, glyph=gi)
        # token values are known now: lengths written via
        # Tokens.const resolve for the later stages
        self._refresh_tape_decls()

    # ---------- stab / asm validation ----------
    def _scan_blocks(self, body, want):
        """Yield (inner_toks, flags, pos, context, path, span) for
        want blocks at any nesting; context in
        glyph/compute/control/prep/fn/unsafe.  path is the tuple
        of enclosing structure elements (kind, body_index) with
        kind in if/while/for/else/when/stab/compose (compiler30:
        asm loop/ZP state tracking across blocks needs to know
        branch entry, sibling else, merge and loop-body
        placement); span is the block's (start, end) token index
        range in body, so the caller can inspect the tokens
        between consecutive blocks.  compute/unsafe do not add
        path elements (scalar stream / permission wrapper)."""
        out = []
        def walk(toks, flags, context, path=(), base=0):
            i = 0
            while i < len(toks):
                t = toks[i]
                if t.text in ('unsafe', 'compute', 'if', 'while', 'for',
                              'else', 'when', 'stab', 'compose') \
                        or t.text == want:
                    j = i + 1
                    fl = set(flags)
                    if t.text == 'unsafe' and j < len(toks) \
                            and toks[j].text == '(':
                        depth = 0
                        while j < len(toks):
                            if toks[j].text == '(':
                                depth += 1
                            elif toks[j].text == ')':
                                depth -= 1
                                if depth == 0:
                                    break
                            elif depth == 1 and toks[j].kind == 'ident':
                                fl.add(toks[j].text)
                            j += 1
                        j += 1
                    if t.text in ('if', 'while', 'for', 'when') \
                            and j < len(toks) \
                            and toks[j].text == '(':
                        depth = 0
                        while j < len(toks):
                            depth += (toks[j].text == '(') - (toks[j].text == ')')
                            j += 1
                            if depth == 0:
                                break
                    if j < len(toks) and toks[j].text == '{':
                        end = _brace_span(toks, j)
                        if end is None:
                            return
                        inner = toks[j + 1:end - 1]
                        if t.text == want:
                            out.append((inner, fl, t.pos, context,
                                        path,
                                        (base + i, base + end)))
                        else:
                            ctx = context
                            if t.text == 'compute':
                                ctx = 'compute'
                            elif t.text in ('if', 'while', 'for',
                                            'else'):
                                ctx = 'control'
                            sub = path
                            if t.text in ('if', 'while', 'for',
                                          'else', 'when', 'stab',
                                          'compose'):
                                sub = path + ((t.text, base + i),)
                            walk(inner, fl, ctx, sub,
                                 base + j + 1)
                        i = end
                        continue
                i += 1
        return walk, out

    # Proven asm entry state at a context head (compiler38,
    # split by generation path): loop=1, ZP=[1,1,1],
    # round=RTG, but only where the path proves it
    # (self.entry_states, derived in __init__ / modify
    # source from the component modes).  Standalone proves
    # every context: prep/top starts from the VM initial GS
    # (fpgm only defines functions), a glyph Phase 3 scalar
    # stream starts after the prep-exit GS restore (or the
    # VM initial GS) and Phase 1/2 geometry, whose SLOOP
    # batches are always consumed (loop back to 1) and
    # which issues no SZP or round setter, and a direct-asm
    # fn starts with RestoreDefaultGS at entry (spec 5.2
    # initial state, round_state=RTG).  Modify proves the
    # fn entry the same way (the generated FDEF carries the
    # entry/exit restore), the prep entry under replace
    # (VM initial GS) and keep-append (GS_INIT before the
    # added prep), and the glyph entry under keep-append
    # (GS_INIT) or replace over a proven prep exit; a kept
    # existing prep proves nothing, so the glyph entry
    # over it is unknown, loop/ZP included (the former
    # unconditional loop/ZP INIT accepted a sole SHP
    # 1-point block there although the kept prep may leave
    # loop=2).  The tsc raw-column derivation stays
    # entry-unknown: it is shared with generation paths
    # that have no entry restore, so a sole raw column is
    # still MayLeakAsm (safe side).  Unknown state is
    # (None, (None, None, None), None).  The reset state
    # after a direct-asm fn call is the same INIT state,
    # because RestoreDefaultGS (entry and the shared
    # return label) re-issues RTG; a Shift reset column
    # re-issues only SZPS 1 / SLOOP 1 and does NOT restore
    # the round mode (compiler32).  The fourth component
    # (compiler40) is RP0/RP1/RP2 for the Zone 0 indirect
    # references of spec 5.2 item 3: the glyph context entry
    # does not prove it (Phase 1/2 geometry runs before the
    # glyph Phase 3 scalar stream and sets RP through
    # MDAP/MDRP/MIRP, so an entry RP=0 assumption would
    # under-count a later SHP[1] under ZP0=0), while a
    # proven prep entry (VM initial GS, or GS_INIT before
    # the added prep under Modify keep-append) and a proven
    # fn entry (entry RestoreDefaultGS) do prove RP=(0,0,0)
    # (compiler41; the former uniform INIT left a prep/fn
    # entry SHP[1] under ZP0=0 uncounted although RP1=0 is
    # spec 5.2's initial state there).  RestoreDefaultGS
    # re-issues SRP0/SRP1/SRP2 = 0, so the reset state
    # proves RP=(0,0,0) everywhere.  A Shift statement
    # leaves RP unchanged (spec 5.2).  An RP component is
    # an int constant, ('iv', lower, bound) when a proven
    # interval end (either end may be None: compiler41
    # counted a bounded dynamic point number, e.g.
    # MIN-clamped or an IF join of two constants, at its
    # upper bound, and compiler78 keeps the lower end too
    # so a [0, bound] RP stays proven while a lower end
    # below / not proven at 0 or an unproven upper end is
    # not), ('iv', None, None) when the program set it to
    # a value with neither end proven (compiler82),
    # ('iv', lower, bound, True) when a set value joined
    # with the entry value on another path (a one-branch
    # SRP, a may-restore join), or None for the entry
    # value, which the program has not set: a glyph entry
    # RP is normally a valid point of that glyph (the
    # generated phases set it through MDAP/MDRP/MIRP, or
    # it is still the initial 0), so compiler82 does not
    # diagnose the entry branch under a glyph-zone
    # register.  The set branch of a joined component is
    # still checked against the glyph points, and under a
    # twilight register the entry branch is still
    # unproven (compiler78: a glyph point index is not a
    # twilight allocation), so its lower end does not
    # count there.  compiler83 splits the entry value by
    # provenance: None is the proven-entry value above
    # (and the generic unknown fallback, whose transitions
    # are already diagnosed or unmodelled), while
    # _RP_ENTRY_UNKNOWN is the entry value of a glyph
    # context whose entry state the generation path does
    # not prove (kept Modify prep above it, no GS_INIT /
    # restore intervening), so it may be any value the
    # kept code left; a set value joined with it carries
    # ('iv', lower, bound, 'unknown') instead of True.
    # A glyph-zone indirect reference through either form
    # stops as TH025 unless the program sets the RP to a
    # proven value first (zone0_rp_ref); under a twilight
    # or unknown register the compiler78 TH109 stands.
    # Phase 1/2 geometry overwriting RP before Phase 3 is
    # not modelled, so a form whose geometry happens to
    # reset every RP is still stopped until the asm sets
    # the RP itself (the interval-proof boundary of
    # compiler74-82; measured over-rejection residual).
    _RP_ENTRY_UNKNOWN = ('entry-unknown',)
    _ASM_STATE_INIT = (1, (1, 1, 1), 'RTG', (None, None, None))
    _ASM_STATE_RESET = (1, (1, 1, 1), 'RTG', (0, 0, 0))
    _ASM_STATE_UNKNOWN = (None, (None, None, None), None,
                          (None, None, None))
    _ASM_STATE_ENTRY_UNKNOWN = (
        None, (None, None, None), None,
        (_RP_ENTRY_UNKNOWN, _RP_ENTRY_UNKNOWN,
         _RP_ENTRY_UNKNOWN))

    @staticmethod
    def _rp_interval(v):
        """Proven (lower, upper) ends of an RP component;
        either end is None when unproven (compiler78)."""
        if isinstance(v, int):
            return (v, v)
        if isinstance(v, tuple) and len(v) in (3, 4) \
                and v[0] == 'iv':
            return (v[1] if isinstance(v[1], int) else None,
                    v[2] if isinstance(v[2], int) else None)
        return (None, None)

    @classmethod
    def _rp_entry_unknown(cls, v):
        """Whether an RP component still carries the
        unproven glyph-entry value on some path
        (compiler83): the entry-unknown marker itself, or
        a set interval joined with it."""
        return v == cls._RP_ENTRY_UNKNOWN or (
            isinstance(v, tuple) and len(v) == 4
            and v[3] == 'unknown')

    @classmethod
    def _rp_bound(cls, v):
        """Proven upper bound of an RP component, or None."""
        return cls._rp_interval(v)[1]

    @classmethod
    def _rp_lower(cls, v):
        """Proven lower bound of an RP component, or None."""
        return cls._rp_interval(v)[0]

    @classmethod
    def _rp_join(cls, a, b):
        """Join of two RP components (compiler78): the
        interval hull -- the smaller proven lower end and
        the larger proven upper end, each end proven only
        when both sides prove it; a hull collapsed to one
        point is that constant, and a hull with neither end
        proven is the set-but-unproven marker ('iv', None,
        None).  compiler82: joining the entry value (None)
        with a set value keeps the set value's interval
        with an entry-branch marker ('iv', lower, bound,
        True) instead of losing both ends, so the set
        branch is still checked against the glyph points
        while the entry branch is not diagnosed there;
        joining the entry value with itself stays the
        entry value, and a hull either side of which
        carries the marker keeps it.  compiler83: joining
        the unproven-entry marker with a set value keeps
        the set interval with an 'unknown' entry branch
        (diagnosed under a glyph-zone register, unlike
        the proven-entry True), joining it with the
        proven entry value or with itself stays the
        marker, and a hull either side of which carries
        'unknown' keeps 'unknown' over True."""
        if a == b:
            return a
        if cls._rp_entry_unknown(a) \
                or cls._rp_entry_unknown(b):
            # Hull of the set intervals either side proved
            # (the marker / proven entry value contributes
            # no end); no set side at all stays the marker.
            sides = [v for v in (a, b)
                     if v is not None
                     and v != cls._RP_ENTRY_UNKNOWN]
            if not sides:
                return cls._RP_ENTRY_UNKNOWN
            ends = [cls._rp_interval(v) for v in sides]
            lo = min(e[0] for e in ends) \
                if all(e[0] is not None for e in ends) \
                else None
            hi = max(e[1] for e in ends) \
                if all(e[1] is not None for e in ends) \
                else None
            return ('iv', lo, hi, 'unknown')
        if a is None or b is None:
            x = b if a is None else a
            lo, hi = cls._rp_interval(x)
            return ('iv', lo, hi, True)
        la, ba = cls._rp_interval(a)
        lb, bb = cls._rp_interval(b)
        lower = min(la, lb) if la is not None \
            and lb is not None else None
        bound = max(ba, bb) if ba is not None \
            and bb is not None else None
        if (isinstance(a, tuple) and len(a) == 4) \
                or (isinstance(b, tuple) and len(b) == 4):
            return ('iv', lower, bound, True)
        return cls._rp_repr(None, bound, lower)

    @staticmethod
    def _rp_repr(const, bound, lower=None):
        """RP component for a popped point operand: its
        constant, else its proven interval (either end may
        be unproven); a value with neither end proven is
        the set-but-unproven marker ('iv', None, None),
        distinct from the entry value None (compiler82)."""
        if isinstance(const, int):
            return const
        lo = lower if isinstance(lower, int) else None
        hi = bound if isinstance(bound, int) else None
        if lo is not None and lo == hi:
            return lo
        return ('iv', lo, hi)

    @classmethod
    def _asm_join_state(cls, a, b):
        """Componentwise join of two proven branch-exit states
        (compiler31, round component compiler32): a component
        carries only when both branches prove the same value;
        otherwise it is unknown (the RP components keep
        their interval hull, compiler41/78).  Sound for a
        two-path merge (if/else, or if/skip); asm-block loop
        bodies use full equality instead (see
        _asm_block_entry)."""
        loop = a[0] if a[0] == b[0] else None
        zp = tuple(x if x == y else None
                   for x, y in zip(a[1], b[1]))
        rnd = a[2] if a[2] == b[2] else None
        rp = tuple(cls._rp_join(x, y)
                   for x, y in zip(a[3], b[3]))
        return (loop, zp, rnd, rp)

    @classmethod
    def _asm_apply_summary_comp(cls, comp, cur, reset,
                                rp=False):
        """One component of a proven fn summary applied to a
        caller component (compiler34): ('const', v) is the
        value on every returning path, 'id' preserves the
        caller value on every returning path, 'may' is the
        compiler32 join of the caller value with the reset
        value (the restore may or may not have run), and
        'unknown' proves nothing.  An RP 'may' keeps the
        interval hull with the reset value (compiler41/78,
        so joining a proven [0, bound] RP with the reset 0
        stays proven and joining an unknown or negative RP
        does not).  compiler83: an RP 'unknown' summary
        applied to an unproven-entry component keeps that
        component (the callee may leave the entry value in
        place), instead of dropping to the proven-entry
        None."""
        if comp == 'id':
            return cur
        if comp == 'may':
            if rp:
                return cls._rp_join(cur, reset)
            return cur if cur == reset else None
        if comp == 'unknown':
            if rp and cls._rp_entry_unknown(cur):
                return cur
            return None
        return comp[1]

    def _asm_gap_token(self, gap, idx, state, asm_fns):
        """State after one non-structure gap token.  asm_fns
        maps fn name -> 'always' (direct-asm fn: entry/exit
        RestoreDefaultGS runs on every call), 'may' (a fn
        that may transitively call a direct-asm fn, so the
        restore may or may not have run; compiler32 -- the
        former direct-only set preserved loop=2 across a
        transitive call and accepted the leaking SHP 2-point
        form while rejecting the balanced 1-point form), or
        a proven summary tuple (compiler34, see
        _asm_refine_fn_summaries) whose components are
        applied individually, so a callee that resets on
        every returning path pins loop/ZP/round exactly
        like a direct-asm call while an unproven component
        keeps the 'may' join and never widens the caller
        state beyond it.
        Scalar statements, geometry statements (Phase 2/4/5,
        never interleaved into the Phase 3 scalar stream;
        their SLOOP batches are consumed and they issue no
        SZP and no round setter) and calls to other
        functions / helpers (no SLOOP/SZP/round setter in
        generated scalar code) leave the state unchanged.
        A Shift statement re-issues SZPS 1 / SLOOP 1 only,
        so loop/ZP reset and the round mode carries."""
        tok = gap[idx]
        text = tok.text
        prev = gap[idx - 1].text if idx else None
        nxt = gap[idx + 1].text if idx + 1 < len(gap) else None
        if text in ('Shift', 'ShiftX', 'ShiftY') \
                and prev == '.' and nxt == '(':
            return (1, (1, 1, 1), state[2], state[3])
        if tok.kind == 'ident' and prev != '.' and nxt == '(':
            kind = asm_fns.get(text) \
                if isinstance(asm_fns, dict) else \
                ('always' if text in asm_fns else None)
            if kind == 'always':
                return self._ASM_STATE_RESET
            if kind == 'may':
                return self._asm_join_state(
                    state, self._ASM_STATE_RESET)
            if isinstance(kind, tuple):
                apply = self._asm_apply_summary_comp
                reset = self._ASM_STATE_RESET
                return (
                    apply(kind[0], state[0], reset[0]),
                    tuple(apply(c, cur, rst) for c, cur, rst
                          in zip(kind[1], state[1], reset[1])),
                    apply(kind[2], state[2], reset[2]),
                    tuple(apply(c, cur, rst, rp=True)
                          for c, cur, rst
                          in zip(kind[3], state[3], reset[3])))
        return state

    def _asm_refine_fn_summaries(self, asm_fns):
        """Refine 'may' entries of asm_fns in place to proven
        per-component summaries (compiler34).

        A 'may' fn (transitively calls a direct-asm fn, no
        asm block of its own) was joined with the reset
        state at every call site, so `g() { return f(); }`
        under a proven loop=2 rejected both the leaking
        SHP 2-point form and the balanced 1-point form even
        though f's RestoreDefaultGS runs on every path
        through g.  Here the fn body is evaluated with the
        same exit-kind gap model (_asm_seq_exits) under
        three entry states -- unknown, an alternate state
        differing from reset in every component, and reset
        itself.  Every modelled transition maps a component
        to itself, to a constant, to the may-join of the two,
        or to unknown (unmodelled structure), and components
        never interact (a may body holds no asm block), so
        the three outputs identify the component summary:
        a known output from the unknown entry is a constant
        on every returning path; alternate->alternate with
        reset->reset is identity; alternate->unknown with
        reset->reset is the may-join; anything else (in
        particular an unparseable structure, which unknowns
        every output; a when/stab/compose statement in the
        body is the identity transition of compiler36 and
        keeps its TH022 placement diagnostic)
        proves nothing and keeps the previous component, so
        no caller state is ever widened or narrowed beyond
        the compiler32 'may' join on an unproven component.
        Summaries only refine ('may' -> constant/identity,
        at most once per component), so the caller worklist
        terminates even for recursive/mutual call graphs
        (recursion itself is TH019 elsewhere); a refinement
        is accepted only against the current, already sound
        over-approximation of every callee."""
        may = [n for n, k in asm_fns.items() if k == 'may']
        if not may:
            return
        callers = {n: set() for n in may}
        for name in may:
            body = self.fns[name].body
            for i, t in enumerate(body):
                if t.kind == 'ident' and t.text in callers \
                        and (i == 0 or body[i - 1].text != '.') \
                        and i + 1 < len(body) \
                        and body[i + 1].text == '(':
                    callers[t.text].add(name)
        alt = (2, (0, 0, 0), 'ROFF', (7, 8, 9))
        flat_alt = (2, 0, 0, 0, 'ROFF', 7, 8, 9)
        flat_reset = (1, 1, 1, 1, 'RTG', 0, 0, 0)
        queue = list(may)
        queued = set(queue)
        while queue:
            name = queue.pop()
            queued.discard(name)
            old = asm_fns[name]
            old_comps = ['may'] * 8 if old == 'may' else \
                [old[0], *old[1], old[2], *old[3]]
            outs = []
            for entry in (self._ASM_STATE_UNKNOWN, alt,
                          self._ASM_STATE_RESET):
                exits = self._asm_seq_exits(
                    self.fns[name].body, entry, asm_fns)
                out = self._asm_join_maybe(
                    exits['fall'], exits['return'])
                if out is None or exits['break'] is not None \
                        or exits['continue'] is not None:
                    outs = None
                    break
                outs.append((out[0], *out[1], out[2], *out[3]))
            if outs is None:
                continue
            new_comps = []
            for i in range(8):
                unk, alt_out, reset_out = (outs[0][i],
                                           outs[1][i],
                                           outs[2][i])
                if unk is not None:
                    comp = ('const', unk) \
                        if alt_out == unk \
                        and reset_out == unk else 'unknown'
                elif alt_out == flat_alt[i] \
                        and reset_out == flat_reset[i]:
                    comp = 'id'
                elif alt_out is None \
                        and reset_out == flat_reset[i]:
                    comp = 'may'
                elif i >= 5 and reset_out == flat_reset[i] \
                        and self._rp_bound(alt_out) is not None \
                        and self._rp_bound(alt_out) \
                        >= flat_alt[i]:
                    # compiler41: an RP may-join keeps an
                    # upper bound instead of unknown (the
                    # compiler78 interval hull of the caller
                    # value with the reset 0), so the
                    # alternate entry exits
                    # with a bound at least the alternate
                    # value rather than None.
                    comp = 'may'
                else:
                    comp = 'unknown'
                if comp == 'unknown' or (
                        old_comps[i] != 'may'
                        and comp != old_comps[i]):
                    comp = old_comps[i]
                new_comps.append(comp)
            if new_comps == old_comps:
                continue
            asm_fns[name] = (new_comps[0],
                             tuple(new_comps[1:4]),
                             new_comps[4],
                             tuple(new_comps[5:8]))
            for caller in callers[name]:
                if caller not in queued:
                    queue.append(caller)
                    queued.add(caller)

    @classmethod
    def _asm_join_maybe(cls, a, b):
        """Join of two exit states where None means the path
        does not exist (compiler33): the existing path carries
        unchanged; both absent stays absent."""
        if a is None:
            return b
        if b is None:
            return a
        return cls._asm_join_state(a, b)

    def _asm_expr_transition(self, toks, state, asm_fns,
                             skip=frozenset()):
        """State after a straight-line token run / header
        expression (compiler33).  A Shift or asm-fn call on
        the right of a short-circuit && / || (spec 3.4: the
        right operand is not evaluated once the left decides)
        may or may not have run, so its reset is joined with
        the pre-state instead of assumed; the former linear
        scan assumed it always ran and accepted the leaking
        SHP 1-point form after `cnt == 1 && f() == 1` under a
        proven loop=2 (measured).  Segment-may flags are kept
        per parenthesis frame: ';' ends a statement segment,
        ',' ends one call argument, and a may flag in an
        outer frame is inherited by nested frames (the whole
        nested expression is skipped with the outer right
        operand) but not by tokens after the frame closes.
        Control keywords in the run make the state unknown."""
        frames = [False]
        for idx, tok in enumerate(toks):
            text = tok.text
            prev = toks[idx - 1].text if idx else None
            if tok.kind in ('ident', 'keyword') and prev != '.' \
                    and text in ('return', 'break', 'continue',
                                 'if', 'while', 'for', 'else',
                                 'when', 'stab', 'compose', 'asm') \
                    and idx not in skip:
                return self._ASM_STATE_UNKNOWN
            if text in ('(', '['):
                frames.append(False)
                continue
            if text in (')', ']'):
                if len(frames) > 1:
                    frames.pop()
                continue
            if text in ('&&', '||', '?'):
                frames[-1] = True
                continue
            if text == ';':
                frames = [False] * len(frames)
                continue
            if text == ',':
                frames[-1] = False
                continue
            nxt_state = self._asm_gap_token(
                toks, idx, state, asm_fns)
            if nxt_state != state and any(frames):
                nxt_state = self._asm_join_state(
                    state, nxt_state)
            state = nxt_state
        return state

    @staticmethod
    def _asm_paren_span(toks, i):
        """toks[i].text=='('; index just past matching ')'
        or None."""
        depth = 0
        while i < len(toks):
            if toks[i].text == '(':
                depth += 1
            elif toks[i].text == ')':
                depth -= 1
                if depth == 0:
                    return i + 1
            i += 1
        return None

    def _asm_if_span(self, toks, i):
        """Index just past the if / else-if / else statement
        starting at toks[i], or None if it does not parse."""
        j = i + 1
        if j < len(toks) and toks[j].text == '(':
            j = self._asm_paren_span(toks, j)
            if j is None:
                return None
        if j >= len(toks) or toks[j].text != '{':
            return None
        end = _brace_span(toks, j)
        if end is None:
            return None
        if end < len(toks) and toks[end].text == 'else':
            if end + 1 < len(toks) and toks[end + 1].text == '{':
                return _brace_span(toks, end + 1)
            if end + 1 < len(toks) \
                    and toks[end + 1].text == 'if':
                return self._asm_if_span(toks, end + 1)
            return None
        return end

    @staticmethod
    def _asm_loop_header(kind, header):
        """(init, cond, update) token lists for a while/for
        header including its parentheses (compiler33), or
        None if a for header does not split into three
        top-level ';' segments.  while has cond only; an
        empty for cond is [] (always true, exit only via
        break)."""
        if not header or header[0].text != '(' \
                or header[-1].text != ')':
            return None
        inner = header[1:-1]
        if kind == 'while':
            return ([], inner, [])
        parts = [[]]
        depth = 0
        for tok in inner:
            if tok.text in ('(', '[', '{'):
                depth += 1
            elif tok.text in (')', ']', '}'):
                depth -= 1
            if tok.text == ';' and depth == 0:
                parts.append([])
            else:
                parts[-1].append(tok)
        if len(parts) != 3:
            return None
        return (parts[0], parts[1], parts[2])

    def _asm_loop_exits(self, kind, header, inner, head,
                        asm_fns, capture=None,
                        depth_exact=False):
        """Exits of a while/for loop whose head state (after
        any for-init, before cond) is `head` (compiler33).
        cond re-evaluates at every head arrival and once
        more at exit, so a resetting cond pins the exit
        state even when the body changed it; a for update
        runs only after a body fallthrough/continue, never
        before the first body or on the zero-iteration exit,
        so an update-only reset joins with the entry state
        instead of replacing it.  break exits bypass update
        and the final cond; continue goes through update.
        The head state is iterated to a fixed point: joins
        only turn known components unknown (every transition
        maps a component to itself, a constant, or unknown),
        so this converges in a few passes.  Returns an exits
        dict with break/continue consumed."""
        parts = self._asm_loop_header(kind, header)
        if parts is None:
            if capture is not None:
                capture['unmodelled'] = True
            return {'fall': self._ASM_STATE_UNKNOWN,
                    'break': None, 'continue': None,
                    'return': self._ASM_STATE_UNKNOWN}
        _init, cond, update = parts
        body_exits = None
        for _pass in range(16):
            cstate = self._asm_expr_transition(
                cond, head, asm_fns) if cond else head
            body_exits = self._asm_seq_exits(
                inner, cstate, asm_fns, capture,
                depth_exact=depth_exact)
            arrivals = self._asm_join_maybe(
                body_exits['fall'], body_exits['continue'])
            if arrivals is not None and update:
                arrivals = self._asm_expr_transition(
                    update, arrivals, asm_fns)
            new_head = self._asm_join_maybe(head, arrivals)
            if new_head == head:
                break
            head = new_head
        else:
            if capture is not None:
                capture['unmodelled'] = True
            return {'fall': self._ASM_STATE_UNKNOWN,
                    'break': None, 'continue': None,
                    'return': self._ASM_STATE_UNKNOWN}
        if cond:
            exit_state = self._asm_join_maybe(
                self._asm_expr_transition(cond, head, asm_fns),
                body_exits['break'])
        else:
            exit_state = body_exits['break']
        return {'fall': exit_state, 'break': None,
                'continue': None,
                'return': body_exits['return']}

    def _asm_seq_exits(self, toks, state, asm_fns,
                       capture=None, depth_exact=False):
        """Exits of a complete token sequence (compiler32
        branchwise gap evaluation; compiler33 exit kinds,
        header modelling, short-circuit may-resets and
        asm-block transitions; compiler35 optional capture
        of one target asm block's entry states, see
        _asm_nested_loop_entry).  Returns a dict mapping
        'fall' / 'break' / 'continue' / 'return' to the
        proven state on that path, or None when no such path
        exists.  if/else and else-if chains join branch
        exits per kind (the skip path for a missing else);
        while/for go through _asm_loop_exits (init once,
        cond at head and exit, update after fallthrough /
        continue only); break/continue/return end the
        sequence (later tokens are unreachable on that
        path); an asm block steps through its proven exit
        state (unknown when its stack effect is not proven).
        A when/stab/compose statement is the identity
        transition (compiler36): none of them executes in
        the Phase 3 scalar stream whose loop/ZP/round state
        this model tracks -- a legal when is scheduled in
        Phase 4 (or Phase 5 post-IP), a legal stab in
        Phase 7, after every Phase 3 asm block and the
        Phase 3-exit RestoreDefaultGS (spec 5.3), and
        compose only declares glyph structure and emits no
        instruction in this glyph's stream.  The scalar
        generation path likewise skips all three wherever
        they textually appear, so the raw blocks around one
        are already adjacent in the generated stream; the
        former unknown transition only made the diagnostic
        reject both the balanced and the leaking form.
        An illegal placement (when/stab in compute/control,
        prep or a fn, when in a composite glyph, stab
        without AllowCorruptor, compose outside a glyph)
        keeps its own placement diagnostic
        (TH056/TH022/TH032/TH046/TH047/TH001) and is not
        accepted by this identity: it generates nothing in
        the Phase 3 stream either.  A stray else and any
        unparseable structure still make every exit
        unknown."""
        exits = {'fall': state, 'break': None,
                 'continue': None, 'return': None}

        def unknown_all():
            if capture is not None:
                capture['unmodelled'] = True
            return {k: self._ASM_STATE_UNKNOWN
                    for k in exits}

        def merge_into(other):
            for k in ('break', 'continue', 'return'):
                exits[k] = self._asm_join_maybe(
                    exits[k], other[k])

        i = 0
        while i < len(toks):
            if exits['fall'] is None:
                break
            tok = toks[i]
            text = tok.text
            prev = toks[i - 1].text if i else None
            special = tok.kind in ('ident', 'keyword') \
                and prev != '.' and text in (
                    'return', 'break', 'continue', 'when',
                    'stab', 'compose', 'else', 'asm', 'if',
                    'while', 'for')
            if not special:
                # Straight-line run up to the next special.
                j = i
                while j < len(toks):
                    t2 = toks[j]
                    p2 = toks[j - 1].text if j else None
                    if t2.kind in ('ident', 'keyword') \
                            and p2 != '.' and t2.text in (
                                'return', 'break', 'continue',
                                'when', 'stab', 'compose',
                                'else', 'asm', 'if', 'while',
                                'for'):
                        break
                    j += 1
                exits['fall'] = self._asm_expr_transition(
                    toks[i:j], exits['fall'], asm_fns)
                i = j
                continue
            if text in ('when', 'stab', 'compose'):
                # Phase statement (compiler36): skip its whole
                # span, state unchanged (see docstring).  A
                # span that does not parse is unmodelled and
                # unknowns every exit, as before.
                j = i + 1
                if text == 'when' and j < len(toks) \
                        and toks[j].text == '(':
                    j = self._asm_paren_span(toks, j)
                    if j is None:
                        return unknown_all()
                if text == 'compose':
                    if j >= len(toks) or toks[j].text != '(':
                        return unknown_all()
                    j = self._asm_paren_span(toks, j)
                    if j is None:
                        return unknown_all()
                    if j < len(toks) and toks[j].text == ';':
                        j += 1
                    i = j
                    continue
                if j >= len(toks) or toks[j].text != '{':
                    return unknown_all()
                end = _brace_span(toks, j)
                if end is None:
                    return unknown_all()
                i = end
                continue
            if text == 'else':
                return unknown_all()
            if text in ('break', 'continue'):
                exits[text] = self._asm_join_maybe(
                    exits[text], exits['fall'])
                exits['fall'] = None
                break
            if text == 'return':
                j = i + 1
                while j < len(toks) and toks[j].text != ';':
                    j += 1
                exits['return'] = self._asm_join_maybe(
                    exits['return'],
                    self._asm_expr_transition(
                        toks[i + 1:j], exits['fall'],
                        asm_fns))
                exits['fall'] = None
                break
            if text == 'asm':
                if i + 1 >= len(toks) \
                        or toks[i + 1].text != '{':
                    return unknown_all()
                end = _brace_span(toks, i + 1)
                if end is None:
                    return unknown_all()
                entry = exits['fall']
                if capture is not None \
                        and tok is capture['token']:
                    # Target block (compiler35): record the
                    # joined entry over every abstract pass
                    # that reaches it and continue with the
                    # exit state the caller proved for its
                    # current joined entry.  The caller joins
                    # this capture into that entry and
                    # re-analyses until stable, so a capture
                    # that disagrees widens the entry (and
                    # hence this exit) before any verdict.
                    capture['entry'] = self._asm_join_maybe(
                        capture['entry'], entry)
                    exits['fall'] = capture['exit']
                    i = end
                    continue
                zstate = {'zp': list(entry[1]), 'zone0': [],
                          'rp': list(entry[3])}
                (_net, _peak, known, _under, _fd, exit_loop,
                 exit_round, _exit_depth) = \
                    self._asm_stack_effect(
                        toks[i + 2:end - 1],
                        entry_loop=entry[0],
                        entry_round=entry[2], zstate=zstate,
                        depth_exact=depth_exact)
                exits['fall'] = (exit_loop,
                                 tuple(zstate['zp']),
                                 exit_round,
                                 tuple(zstate['rp'])) if known \
                    else self._ASM_STATE_UNKNOWN
                i = end
                continue
            # if / while / for with a parenthesised header
            # and a braced body.
            j = i + 1
            header = []
            if j < len(toks) and toks[j].text == '(':
                hend = self._asm_paren_span(toks, j)
                if hend is None:
                    return unknown_all()
                header = toks[j:hend]
                j = hend
            if j >= len(toks) or toks[j].text != '{':
                return unknown_all()
            end = _brace_span(toks, j)
            if end is None:
                return unknown_all()
            inner = toks[j + 1:end - 1]
            if text == 'if':
                head = self._asm_expr_transition(
                    header, exits['fall'], asm_fns)
                then_exits = self._asm_seq_exits(
                    inner, head, asm_fns, capture,
                    depth_exact=depth_exact)
                if end < len(toks) \
                        and toks[end].text == 'else':
                    if end + 1 < len(toks) and \
                            toks[end + 1].text == '{':
                        eend = _brace_span(toks, end + 1)
                        if eend is None:
                            return unknown_all()
                        else_exits = self._asm_seq_exits(
                            toks[end + 2:eend - 1], head,
                            asm_fns, capture,
                            depth_exact=depth_exact)
                        i = eend
                    elif end + 1 < len(toks) and \
                            toks[end + 1].text == 'if':
                        stmt_end = self._asm_if_span(
                            toks, end + 1)
                        if stmt_end is None:
                            return unknown_all()
                        else_exits = self._asm_seq_exits(
                            toks[end + 1:stmt_end], head,
                            asm_fns, capture,
                            depth_exact=depth_exact)
                        i = stmt_end
                    else:
                        return unknown_all()
                else:
                    else_exits = {'fall': head, 'break': None,
                                  'continue': None,
                                  'return': None}
                    i = end
                exits['fall'] = self._asm_join_maybe(
                    then_exits['fall'], else_exits['fall'])
                merge_into(then_exits)
                merge_into(else_exits)
                continue
            parts = self._asm_loop_header(text, header)
            if parts is None:
                return unknown_all()
            head = self._asm_expr_transition(
                parts[0], exits['fall'], asm_fns) \
                if parts[0] else exits['fall']
            loop_exits = self._asm_loop_exits(
                text, header, inner, head, asm_fns, capture,
                depth_exact=depth_exact)
            exits['fall'] = loop_exits['fall']
            merge_into(loop_exits)
            i = end
        return exits

    def _asm_gap_seq(self, toks, state, asm_fns,
                     depth_exact=False):
        """Fallthrough state after a token sequence, or
        unknown when no fallthrough path exists (the next
        block is unreachable on every path, or only reached
        via a break/continue/return whose target state is
        not modelled here)."""
        fall = self._asm_seq_exits(
            toks, state, asm_fns,
            depth_exact=depth_exact)['fall']
        return fall if fall is not None \
            else self._ASM_STATE_UNKNOWN

    def _asm_gap_transition(self, gap, state, asm_fns,
                            skip=frozenset(),
                            depth_exact=False):
        """Loop/ZP/round state after the non-asm tokens
        between two asm blocks (compiler30; conditional
        transitions and the round component compiler32;
        exit kinds, headers and short-circuit may-resets
        compiler33)."""
        if gap is None:
            return self._ASM_STATE_UNKNOWN
        if skip:
            return self._asm_expr_transition(
                gap, state, asm_fns, skip)
        return self._asm_gap_seq(gap, state, asm_fns,
                                 depth_exact=depth_exact)

    def _asm_compose_segments(self, segments, state, asm_fns,
                              depth_exact=False):
        """Exits of composed ('seq', toks) / ('expr', toks)
        segments (compiler33): fallthrough threads through,
        break/continue/return accumulate per kind."""
        exits = {'fall': state, 'break': None,
                 'continue': None, 'return': None}
        for kind, toks in segments:
            if exits['fall'] is None:
                break
            if kind == 'expr':
                exits['fall'] = self._asm_expr_transition(
                    toks, exits['fall'], asm_fns)
                continue
            other = self._asm_seq_exits(
                toks, exits['fall'], asm_fns,
                depth_exact=depth_exact)
            exits['fall'] = other['fall']
            for k in ('break', 'continue', 'return'):
                exits[k] = self._asm_join_maybe(
                    exits[k], other[k])
        return exits

    @staticmethod
    def _asm_structure_span(body, element):
        """(brace_index, end_index) of a structure path element
        (kind, keyword_index), end just past the closing
        brace, or None if not found."""
        _kind, idx = element
        depth = 0
        j = idx + 1
        while j < len(body):
            text = body[j].text
            if text == '(':
                depth += 1
            elif text == ')':
                depth -= 1
            elif text == '{' and depth == 0:
                end = _brace_span(body, j)
                return (j, end) if end is not None else None
            j += 1
        return None

    @classmethod
    def _asm_corresponding_if(cls, body, else_element):
        """The ('if', index) element whose then-branch the
        given else element follows, or None."""
        idx = else_element[1]
        if idx < 1 or body[idx - 1].text != '}':
            return None
        depth = 0
        j = idx - 1
        while j >= 0:
            if body[j].text == '}':
                depth += 1
            elif body[j].text == '{':
                depth -= 1
                if depth == 0:
                    break
            j -= 1
        if j < 1:
            return None
        k = j - 1
        if body[k].text == ')':
            depth = 0
            while k >= 0:
                if body[k].text == ')':
                    depth += 1
                elif body[k].text == '(':
                    depth -= 1
                    if depth == 0:
                        break
                k -= 1
            k -= 1
        if k < 0 or body[k].text != 'if':
            return None
        return ('if', k)

    @classmethod
    def _asm_chain_arms(cls, body, if_element):
        """Then elements of the else-if chain ending at
        if_element, head first (compiler93), or None when
        a link does not parse (each then branch's closing
        brace immediately before its `else`, that `else`
        immediately before the next `if`).  A plain if is
        the one-arm case."""
        arms = [if_element]
        element = if_element
        while element[1] > 0 \
                and body[element[1] - 1].text == 'else':
            prev_if = cls._asm_corresponding_if(
                body, ('else', element[1] - 1))
            if prev_if is None:
                return None
            sp = cls._asm_structure_span(body, prev_if)
            if sp is None or sp[1] != element[1] - 1:
                return None
            arms.append(prev_if)
            element = prev_if
        arms.reverse()
        return arms

    def _asm_block_entry(self, rkey, body, path, span, asm_fns):
        """Proven loop/ZP/round entry state for one asm block,
        from the preceding block in the same context
        (compiler30, join refinement compiler31, round
        component and asm-free conditional gap transitions
        compiler32, exit kinds / header parts / short-circuit
        may-resets compiler33).

        Formerly every block was analysed from loop=1/ZP=[1,1,1]
        regardless of what a preceding block left behind, so
        `asm { PUSHB[0] 2; SLOOP[]; } asm { PUSHB[0] 0; SHP[1]; }`
        was accepted although the second block pops 2 at
        runtime, the balanced 2-point form was TH115, and a
        preceding SZP2=0 was forgotten for twilight accounting.
        Rules (conservative; unproven is unknown, never assumed
        1), by path change from the preceding block.  The
        first block in a context starts from the context
        entry state the generation path proves
        (self.entry_states, compiler38: INIT with round=RTG
        where proven, unknown where not, e.g. a Modify glyph
        over a kept existing prep) and crosses the preceding
        scalar stream through the same gap transition the
        later blocks use (compiler37):
        - same path: exit state through the gap transition
          (break/continue/return paths in the gap do not reach
          the block; only the fallthrough state carries);
        - entering structures: the entry state of each is the
          state after its header and is recorded, with the
          loop head state (before cond, after any for-init)
          recorded separately.  A for entry crosses init and
          cond only, never update: the former whole-header
          scan applied an update asm-fn call before the first
          body and accepted the leaking SHP 1-point form under
          a proven loop=2 (measured, compiler33).  Header
          expressions are short-circuit aware;
        - an else sibling re-enters from the recorded if entry
          (compiler31: the former recording included the
          then-branch tokens before its first asm block, so a
          Shift / asm-fn call there contaminated the else entry
          with a reset the else path never executed -- an
          else SHP 1-point form under a proven loop=2 was
          accepted and the balanced 2-point form was TH115);
        - leaving an if (merge) joins the then fallthrough
          with the else fallthrough, or with the entry state
          when there is no else (skip path), componentwise; a
          branch that only breaks/returns contributes no
          fallthrough to the merge;
        - an else-if chain (compiler93): the path model
          flattens it, so leaving a then arm for the next
          arm (or for the final else after one asm-free
          arm) records that arm's fallthrough and re-enters
          from the arm's recorded entry state, letting the
          entered loop apply the next header; leaving the
          final else, or a then arm for a block after the
          chain, joins the fallthrough of every earlier arm
          as well (an arm whose fallthrough was never
          recorded -- it held no asm block before this one
          -- joins as unknown).  Formerly entering the next
          arm returned unknown and the merge joined only
          the last pair, so a chain whose arms all CLEAR
          still left ZP unknown at the merge and the
          DEPTH contour reference there was TH109 even
          with the exact-depth proof;
        - leaving a while/for evaluates the whole loop from
          the recorded head state (_asm_loop_exits: cond at
          head and exit, update after fallthrough/continue
          only, break bypassing both), so a resetting cond
          pins the exit state and a break state joins in;
        - leaving a when/stab/compose structure that itself
          contains the preceding asm block (an illegal
          placement, diagnosed elsewhere) and every other
          unproven transition are unknown; a when/stab/
          compose statement in the gap between blocks is
          the identity transition (compiler36, Phase 4/7 /
          structure declaration, never Phase 3).  A
          structure containing no
          asm block at all no longer breaks the chain by
          itself (compiler32): the gap transition evaluates
          its conditional Shift / asm-fn call branchwise and
          joins, including else-if chains and, since
          compiler33, break/continue/return exits and
          resetting while/for headers.
        """
        depth_exact = self.depth_exact.get(rkey[0], False)
        rec = self._asm_state.get(rkey)
        first = rec is None
        if first:
            rec = {'state': self._ASM_STATE_UNKNOWN, 'path': (),
                   'span': (0, 0), 'body': body,
                   'entry': {}, 'then_exit': {}, 'head': {}}
            self._asm_state[rkey] = rec
        rec.setdefault('entry', {})
        rec.setdefault('then_exit', {})
        rec.setdefault('head', {})
        if rec['body'] is not body or rec['span'][1] > span[0]:
            return self._ASM_STATE_UNKNOWN
        prev_path = rec['path']
        entry = self.entry_states.get(
            rkey[0], self._ASM_STATE_UNKNOWN)
        state = entry if first else rec['state']
        cursor = rec['span'][1]
        common = 0
        while common < len(prev_path) and common < len(path) \
                and prev_path[common] == path[common]:
            common += 1
        exited = prev_path[common:]
        entered = path[common:]

        def gap_fall(upto, st):
            return self._asm_seq_exits(
                body[cursor:upto], st, asm_fns,
                depth_exact=depth_exact)['fall']

        def header_entry(element, brace, st):
            """(entry_state, head_state) after entering the
            structure at element, from state st before its
            keyword; head is None for non-loops."""
            kind, idx = element
            header = body[idx + 1:brace]
            if kind == 'if':
                return (self._asm_expr_transition(
                    header, st, asm_fns), None)
            parts = self._asm_loop_header(kind, header)
            if parts is None:
                return (self._ASM_STATE_UNKNOWN,
                        self._ASM_STATE_UNKNOWN)
            init, cond, _update = parts
            head = self._asm_expr_transition(
                init, st, asm_fns) if init else st
            entry = self._asm_expr_transition(
                cond, head, asm_fns) if cond else head
            return (entry, head)

        # An else entered directly from its then branch records
        # the then exit instead of merging yet.
        else_target = None
        if entered and entered[0][0] == 'else' and exited \
                and exited[0][0] == 'if':
            sp = self._asm_structure_span(body, exited[0])
            if sp is not None and sp[1] == entered[0][1]:
                else_target = exited[0]
        merge_list = exited[1:] if else_target else exited

        def earlier_chain_arms(if_element):
            """Then elements of the else-if arms before
            if_element in its chain (compiler93), or None
            when the chain does not parse back."""
            arms = self._asm_chain_arms(body, if_element)
            return arms[:-1] if arms is not None else None

        def join_earlier_arms(st, if_element):
            arms = earlier_chain_arms(if_element) \
                if if_element is not None else None
            if arms is None:
                return self._asm_join_maybe(
                    st, self._ASM_STATE_UNKNOWN)
            for arm in arms:
                st = self._asm_join_maybe(
                    st, rec['then_exit'].get(
                        arm, self._ASM_STATE_UNKNOWN))
            return st

        for merge_pos, element in enumerate(
                reversed(merge_list)):
            sp = self._asm_structure_span(body, element)
            if sp is None:
                return self._ASM_STATE_UNKNOWN
            brace, end = sp
            kind = element[0]
            if kind == 'if' and end < len(body) \
                    and body[end].text == 'else':
                # compiler93: leaving a then arm for the
                # next else-if arm (or for the final else
                # after one asm-free arm) records this
                # arm's fallthrough and re-enters from its
                # recorded entry; the entered loop applies
                # the next header (and, for the final else,
                # records the skipped arm's fallthrough).
                next_if = ('if', end + 1) \
                    if end + 1 < len(body) \
                    and body[end + 1].text == 'if' else None
                if next_if is not None and entered \
                        and merge_pos == len(merge_list) - 1 \
                        and (entered[0] == next_if
                             or (entered[0][0] == 'else'
                                 and self
                                 ._asm_corresponding_if(
                                     body, entered[0])
                                 == next_if)):
                    rec['then_exit'][element] = gap_fall(
                        end - 1, state)
                    state = rec['entry'].get(
                        element, self._ASM_STATE_UNKNOWN)
                    cursor = end + 1
                    continue
                # Else branch exists but holds no asm block
                # before this one (nested-in-else forms
                # have the entered structure inside the
                # else span and stay unknown).
                else_sp = self._asm_structure_span(
                    body, ('else', end))
                if else_sp is None or (entered
                        and end < entered[0][1] < else_sp[1]):
                    return self._ASM_STATE_UNKNOWN
                then_fall = gap_fall(end - 1, state)
                entry_state = rec['entry'].get(
                    element, self._ASM_STATE_UNKNOWN)
                else_fall = self._asm_seq_exits(
                    body[else_sp[0] + 1:else_sp[1] - 1],
                    entry_state, asm_fns,
                    depth_exact=depth_exact)['fall']
                state = join_earlier_arms(
                    self._asm_join_maybe(
                        then_fall, else_fall), element)
                if state is None:
                    state = self._ASM_STATE_UNKNOWN
                cursor = else_sp[1]
            elif kind == 'else':
                if_element = self._asm_corresponding_if(
                    body, element)
                else_fall = gap_fall(end - 1, state)
                then_fall = rec['then_exit'].get(
                    if_element, self._ASM_STATE_UNKNOWN) \
                    if if_element is not None \
                    else self._ASM_STATE_UNKNOWN
                state = join_earlier_arms(
                    self._asm_join_maybe(
                        then_fall, else_fall), if_element)
                if state is None:
                    state = self._ASM_STATE_UNKNOWN
                cursor = end
            elif kind == 'if':
                branch_fall = gap_fall(end - 1, state)
                entry_state = rec['entry'].get(
                    element, self._ASM_STATE_UNKNOWN)
                state = self._asm_join_maybe(
                    entry_state, branch_fall)
                cursor = end
            elif kind in ('while', 'for'):
                head = rec['head'].get(element)
                if head is None:
                    return self._ASM_STATE_UNKNOWN
                loop_exits = self._asm_loop_exits(
                    kind, body[element[1] + 1:brace],
                    body[brace + 1:end - 1], head, asm_fns,
                    depth_exact=depth_exact)
                state = loop_exits['fall']
                if state is None:
                    state = self._ASM_STATE_UNKNOWN
                cursor = end
            else:
                return self._ASM_STATE_UNKNOWN
        if else_target is not None:
            sp = self._asm_structure_span(body, else_target)
            if sp is None:
                return self._ASM_STATE_UNKNOWN
            rec['then_exit'][else_target] = gap_fall(
                sp[1] - 1, state)
            state = rec['entry'].get(
                else_target, self._ASM_STATE_UNKNOWN)
            cursor = sp[1]

        def chain_entry(arms, record_last_then_exit):
            """Entry state of the last arm of an else-if
            chain entered from before its head (compiler93):
            the gap to the head, then each header in order
            (a later arm's path evaluated every earlier
            header, never an earlier arm's body).  Each
            arm's entry is recorded, and the fallthrough of
            every arm before the last (and of the last too
            when entering the final else) is recorded over
            its body tokens, so the merge can join every
            arm.  None when an arm does not parse."""
            st = self._asm_gap_transition(
                body[cursor:arms[0][1]], state, asm_fns,
                depth_exact=depth_exact)
            for arm in arms:
                arm_sp = self._asm_structure_span(body, arm)
                if arm_sp is None:
                    return None
                entry_state, _head = header_entry(
                    arm, arm_sp[0], st)
                rec['entry'][arm] = entry_state
                if arm != arms[-1] or record_last_then_exit:
                    rec['then_exit'][arm] = \
                        self._asm_seq_exits(
                            body[arm_sp[0] + 1:arm_sp[1] - 1],
                            entry_state, asm_fns,
                            depth_exact=depth_exact)['fall']
                st = entry_state
            return st

        for depth, element in enumerate(entered):
            sp = self._asm_structure_span(body, element)
            if sp is None:
                return self._ASM_STATE_UNKNOWN
            brace, end = sp
            if element[0] == 'else' and depth == 0 \
                    and else_target is None:
                # First asm block is in the else branch; the
                # then branch held none.  Record the if entry
                # and the then fallthrough over its tokens
                # (None when the then branch only
                # breaks/returns).
                if_element = self._asm_corresponding_if(
                    body, element)
                if if_element is None:
                    return self._ASM_STATE_UNKNOWN
                arms = self._asm_chain_arms(body, if_element)
                if arms is not None and len(arms) > 1 \
                        and cursor <= arms[0][1]:
                    # First asm block is in the final else
                    # of an else-if chain (compiler93).
                    st = chain_entry(arms, True)
                    if st is None:
                        return self._ASM_STATE_UNKNOWN
                    rec['entry'][element] = st
                    state = st
                    cursor = brace + 1
                    continue
                if_sp = self._asm_structure_span(body, if_element)
                if if_sp is None:
                    return self._ASM_STATE_UNKNOWN
                before = self._asm_gap_transition(
                    body[cursor:if_element[1]], state, asm_fns,
                    depth_exact=depth_exact)
                entry_state, _head = header_entry(
                    if_element, if_sp[0], before)
                rec['entry'][if_element] = entry_state
                rec['then_exit'][if_element] = \
                    self._asm_seq_exits(
                        body[if_sp[0] + 1:if_sp[1] - 1],
                        entry_state, asm_fns,
                        depth_exact=depth_exact)['fall']
                rec['entry'][element] = entry_state
                state = entry_state
                cursor = brace + 1
                continue
            if element[0] == 'else':
                # Entered from the then branch (else_target)
                # or nested in an else-if chain: state is
                # already the if entry.
                rec['entry'][element] = state
                cursor = brace + 1
                continue
            if element[0] in ('when', 'stab', 'compose'):
                rec['entry'][element] = self._ASM_STATE_UNKNOWN
                state = self._ASM_STATE_UNKNOWN
                cursor = brace + 1
                continue
            if element[0] == 'if':
                arms = self._asm_chain_arms(body, element)
                if arms is not None and len(arms) > 1 \
                        and cursor <= arms[0][1]:
                    # Entering a later else-if arm from
                    # before the chain head (compiler93):
                    # the gap tokens up to this arm include
                    # the earlier arms' bodies, which this
                    # path never executed.
                    st = chain_entry(arms, False)
                    if st is None:
                        return self._ASM_STATE_UNKNOWN
                    state = st
                    cursor = brace + 1
                    continue
            before = self._asm_gap_transition(
                body[cursor:element[1]], state, asm_fns,
                depth_exact=depth_exact)
            entry_state, head = header_entry(
                element, brace, before)
            rec['entry'][element] = entry_state
            if head is not None:
                rec['head'][element] = head
            state = entry_state
            cursor = brace + 1
        if first:
            # The scalar stream (glyph Phase 3, prep, fn body)
            # executes in source order interleaved with asm
            # blocks, while geometry statements are Phase 2
            # and when/stab/compose are Phase 4/7 / structure
            # declarations (compiler36), so the gap transition
            # over everything before this block, evaluated
            # from the proven context entry state, is the
            # block entry state (compiler37/38).  Where the
            # entry is proven INIT, nothing before the first
            # block can move loop/ZP away from it (scalar code
            # does not write them, geometry SLOOP batches are
            # consumed, Shift / asm-fn calls reset to it), so
            # loop/ZP stay proven even when a recorded
            # structure entry above is unmodelled; the round
            # component is the gap transition's proven
            # component, so a block the gap model cannot
            # reach (fallthrough absent, e.g. after return)
            # keeps round unknown.  Where the entry is not
            # proven (Modify glyph/prep over kept existing
            # code), the whole gap state carries: a Shift
            # before the block proves loop/ZP only, a
            # direct-asm fn call on every path proves the
            # full reset, and a conditional call joins with
            # the unknown entry and proves nothing.
            gap_state = self._asm_gap_transition(
                body[cursor:span[0]], state, asm_fns,
                depth_exact=depth_exact)
            if entry in (self._ASM_STATE_INIT,
                         self._ASM_STATE_RESET):
                # Proven context entry (compiler38; prep/fn
                # also prove RP=(0,0,0), compiler41).
                return (1, (1, 1, 1), gap_state[2],
                        gap_state[3])
            return gap_state
        return self._asm_gap_transition(
            body[cursor:span[0]], state, asm_fns,
            depth_exact=depth_exact)

    def _asm_loop_segments(self, body, path, span):
        """(loop_element, header_toks, prefix_segments,
        suffix_segments) for the innermost enclosing while/for
        of an asm block (compiler33), or None when unmodelled
        (nested loops, the block itself inside a
        when/stab/compose structure in the loop, or a
        structure span that does not parse; a when/stab/
        compose statement in a prefix/suffix segment is the
        identity transition, compiler36).  Prefix segments
        compose from the loop body head to the block (entering
        if/else headers included; a later else-if arm's
        prefix crosses the chain head and every earlier
        header, never an earlier arm's body, compiler93);
        suffix segments compose
        from the block back to the loop body end.  Each segment
        is a complete token sequence, so break/continue in a
        segment belongs to this loop or to a loop nested
        inside the segment, never to a fragment boundary."""
        loop_at = None
        for n, (kind, _idx) in enumerate(path):
            if kind in ('while', 'for'):
                if loop_at is not None:
                    return None
                loop_at = n
        if loop_at is None:
            return None
        element = path[loop_at]
        sp = self._asm_structure_span(body, element)
        if sp is None:
            return None
        brace, end = sp
        inner_path = path[loop_at + 1:]
        prefix = []
        cursor = brace + 1
        for el in inner_path:
            esp = self._asm_structure_span(body, el)
            if esp is None:
                return None
            ebrace, _eend = esp
            if el[0] in ('if', 'else'):
                # compiler93: a later else-if arm (or the
                # final else) is reached through the chain
                # head and every earlier header, not through
                # an earlier arm's body, which the former
                # prefix included as a stray-else fragment
                # and unknowned.
                if_element = el if el[0] == 'if' else \
                    self._asm_corresponding_if(body, el)
                if if_element is None:
                    return None
                arms = self._asm_chain_arms(body, if_element)
                if arms is None or cursor > arms[0][1]:
                    return None
                prefix.append(
                    ('seq', body[cursor:arms[0][1]]))
                for arm in arms:
                    arm_sp = self._asm_structure_span(
                        body, arm)
                    if arm_sp is None:
                        return None
                    prefix.append(('expr',
                                   body[arm[1] + 1:arm_sp[0]]))
                cursor = ebrace + 1
            else:
                return None
        prefix.append(('seq', body[cursor:span[0]]))
        suffix = []
        cursor = span[1]
        for el in reversed(inner_path):
            esp = self._asm_structure_span(body, el)
            if esp is None:
                return None
            _ebrace, eend = esp
            suffix.append(('seq', body[cursor:eend - 1]))
            if el[0] == 'if':
                full = self._asm_if_span(body, el[1])
                cursor = full if full is not None else eend
            elif el[0] == 'else':
                cursor = eend
            else:
                return None
        suffix.append(('seq', body[cursor:end - 1]))
        return (element, body[element[1] + 1:brace],
                prefix, suffix)

    def _asm_loop_next_entry(self, body, path, span, entry,
                             exit_state, asm_fns, head0,
                             depth_exact=False):
        """Proven entry state of an asm block on later
        iterations of its enclosing loop (compiler33), or
        `entry` itself when no later iteration can reach the
        block.  The former fixed-point guard compared only
        the block's own exit with its entry, so a Shift, an
        asm-fn call, another asm block or a for update after
        the block changed the state between iterations
        unnoticed and the leaking form was accepted (measured:
        CONS2 block followed by Shift in a while body).
        Here the rest of the iteration is composed exactly:
        suffix fallthrough/continue arrivals and prefix
        continue arrivals re-enter through update (for) and
        cond, then the prefix fallthrough is the next entry;
        break/return arrivals never reach it.  The head
        arrival state is iterated to a fixed point (joins
        only unknown components).  Nested loops and other
        unmodelled shapes return unknown."""
        seg = self._asm_loop_segments(body, path, span)
        if seg is None or head0 is None:
            return self._ASM_STATE_UNKNOWN
        element, header, prefix, suffix = seg
        parts = self._asm_loop_header(element[0], header)
        if parts is None:
            return self._ASM_STATE_UNKNOWN
        _init, cond, update = parts
        suffix_exits = self._asm_compose_segments(
            suffix, exit_state, asm_fns,
            depth_exact=depth_exact)
        arrivals = self._asm_join_maybe(
            suffix_exits['fall'], suffix_exits['continue'])
        # Prefix continue on the first iteration also reaches
        # later iterations, even when the block path itself
        # always breaks/returns after the block.
        first_prefix = self._asm_compose_segments(
            prefix,
            self._asm_expr_transition(cond, head0, asm_fns)
            if cond else head0, asm_fns,
            depth_exact=depth_exact)
        head = self._asm_join_maybe(
            arrivals, first_prefix['continue'])
        if head is None:
            return entry
        next_entry = None
        for _pass in range(16):
            reentry = head
            if update:
                reentry = self._asm_expr_transition(
                    update, reentry, asm_fns)
            if cond:
                reentry = self._asm_expr_transition(
                    cond, reentry, asm_fns)
            prefix_exits = self._asm_compose_segments(
                prefix, reentry, asm_fns,
                depth_exact=depth_exact)
            next_entry = prefix_exits['fall']
            new_head = self._asm_join_maybe(
                head, prefix_exits['continue'])
            if new_head == head:
                break
            head = new_head
        else:
            return self._ASM_STATE_UNKNOWN
        return next_entry if next_entry is not None else entry

    def _asm_nested_loop_entry(self, body, path, span,
                               exit_state, asm_fns, head0,
                               depth_exact=False):
        """Joined entry state of an asm block over every
        iteration of two or more enclosing loops
        (compiler35), or unknown when unmodelled.

        Formerly _asm_loop_segments returned None for nested
        loops, so the caller joined the entry with unknown
        and every entry-dependent block in a nested loop was
        TH115 in both its balanced and its leaking form
        (measured: SHP 1-point under loop=1 and SHP 2-point
        under a proven loop=2 alike).  No loop enclosing the
        outermost one can re-enter it (it is the first loop
        on the path; anything outside it runs at most once
        per context execution), so every arrival at the
        block is generated inside that loop's execution.
        Evaluating the whole outermost loop from its recorded
        head state with the exit-kind model therefore reaches
        the block under a componentwise join of all its
        iteration entries: inner-loop heads, outer suffix /
        prefix, break/continue/return, for update, cond
        re-evaluation, branch joins, short-circuit may-resets
        and other asm blocks are all composed by the same
        _asm_seq_exits / _asm_loop_exits fixed points the
        single-loop and gap models already use, and a known
        captured component is one every modelled arrival
        agrees on.  The target block itself continues with
        `exit_state`, proved by the caller for its current
        joined entry; the caller joins this capture back
        into that entry and re-analyses until stable (each
        change unknowns a component), so the verdict is only
        taken at a fixed point where the exit matches the
        joined entry.  An unmodelled structure anywhere in
        the outermost loop (unparseable header/body,
        non-converging head; a when/stab/compose statement
        is the identity transition, compiler36, but a
        target block inside one is never reached by the
        model) or a block the model never reaches keeps
        the former unknown entry: no arrival is assumed
        away."""
        loop_els = [el for el in path
                    if el[0] in ('while', 'for')]
        if len(loop_els) < 2 or head0 is None:
            return self._ASM_STATE_UNKNOWN
        element = loop_els[0]
        sp = self._asm_structure_span(body, element)
        if sp is None:
            return self._ASM_STATE_UNKNOWN
        brace, end = sp
        capture = {'token': body[span[0]], 'exit': exit_state,
                   'entry': None, 'unmodelled': False}
        self._asm_loop_exits(
            element[0], body[element[1] + 1:brace],
            body[brace + 1:end - 1], head0, asm_fns, capture,
            depth_exact=depth_exact)
        if capture['unmodelled'] or capture['entry'] is None:
            return self._ASM_STATE_UNKNOWN
        return capture['entry']

    @classmethod
    def _asm_depth_carryover(cls, body, path, span, prev,
                             neutral_fns=(), residual=None):
        """Whether the preceding asm block proves the exact
        physical stack depth at this block's entry
        (compiler90).

        compiler84 proved DEPTH only inside the block that
        CLEARs on every path (or in a context whose entry
        depth is proven): a fn / Modify keep-append block
        `asm { CLEAR[]; } asm { DEPTH[]; SHC[0]; }` was
        TH108 although the CLEAR leaves the physical depth
        at the tracked residual and the scalar stream
        between the blocks is depth-neutral.  The proof
        carries to the next block only when every path
        reaching it passed the preceding block in the same
        execution of the enclosing structures and nothing
        between them can move the depth:

        - the preceding block's exit depth is exact (its
          own entry was proven, or it CLEARs on every
          path: the _asm_analyze exit flag), its stack
          effect is proven (known, no underflow) and
          balanced (net 0, so the tracked residual is the
          physical depth; a leaking / unknown-effect block
          is TH115 anyway and proves nothing here);
        - this block is at the same structure path as the
          preceding one, or enters only if/else structures
          from it (the header expression is depth-neutral,
          so a branch entry keeps the proof).  Exiting a
          structure does not carry: the skip / other-branch
          / zero-iteration path never ran the preceding
          block, and entering a while/for does not carry
          either (later iterations re-enter past the rest
          of the loop body, which this proof does not
          model).  Same-path blocks inside a loop do
          carry: reaching this block in an iteration means
          the preceding block ran earlier in that same
          iteration, since any structure that could skip
          it would also enclose this block and change the
          path.  when/stab/compose placements never carry
          (they do not execute in the Phase 3 stream);
        - the tokens between the blocks contain no plain
          call (an ident followed by '(' not preceded by
          '.') other than a call to a transitively
          asm-free fn (compiler91, neutral_fns: a declared
          fn that neither contains asm nor calls, directly
          or transitively, a fn that does -- the asm_fns
          closure of stab_asm_stage).  Such a callee is
          generated scalar code only, whose call/return
          is depth-neutral on every returning path (the
          same invariant the gap scalar statements rely
          on; a non-returning path does not reach this
          block), so the tracked residual survives it.
          Any other plain call still breaks the proof: an
          asm-containing or asm-calling callee may CLEAR
          or leak under AllowStackGlitch, and a name that
          is not a declared fn (a kept Modify fpgm fn, a
          builtin, an undefined or shadowed name) has no
          proven body here, so its return depth is not
          the caller's tracked residual.  Method calls
          (geometry selectors, Phase 2 and depth-neutral),
          structure headers and scalar statements are
          depth-neutral on every fallthrough path, and
          break/continue/return paths in the gap do not
          reach this block.

        compiler92 adds the merge of an if/else whose both
        branches prove the exact depth: formerly
        `if { asm { CLEAR[]; } } else { asm { CLEAR[]; } }`
        followed by `asm { DEPTH[]; SHC[0]; }` in a fn was
        TH108 although every path reaching the merge ran a
        CLEAR (the preceding block alone is the else one,
        and exiting a structure never carried).  The merge
        carries only when the preceding block is the last
        asm block of the else branch, the last asm block of
        the then branch sits directly in that branch (a
        deeper last block may be skipped by its own
        structure) with an exact balanced exit at the same
        tracked residual this block enters with, this block
        is at the merge path or enters only if/else
        structures from it (entering a while/for still does
        not carry: later iterations re-enter past the rest
        of the loop body), and neither branch tail after
        its proving block nor the tokens from the else
        proving block to this block contain a plain call
        other than a transitively asm-free one (compiler91
        neutrality).  Calls before a branch's proving
        block, the if header included, do not matter: the
        proving block's CLEAR / exact entry is after them.
        A branch with no asm block and a merge out of a
        loop keep the former verdict.

        compiler93 extends the merge to an else-if chain
        whose every arm proves the exact depth.  The path
        model flattens a chain (each `else if` then branch
        sits at the outer path, not inside an else), so
        compiler92 excluded it: the inner pair's proof
        alone is bypassed by the outer then path.  The
        chain is instead walked back link by link from
        the final else (each then branch's closing brace
        immediately before its `else`, each `else`
        immediately before the next `if`), and every arm
        -- each then branch and the final else -- must
        meet the compiler92 conditions: its last asm
        block sits directly in the arm with an exact
        balanced exit at the same tracked residual, no
        asm block follows it in the arm, and the arm tail
        after it (the final else tail plus the merge gap,
        for the last arm) contains no plain call other
        than a transitively asm-free one.  Every path
        reaching the merge then ran exactly one arm's
        proving block after every header it evaluated
        (a later arm's header is evaluated only on paths
        that then run that arm or a later one, each of
        which proves the depth again), so the residual is
        the physical depth at the merge.  A chain with no
        final else (the all-false path reaches the merge
        unproven), an arm with no proving block, and a
        merge out of a loop keep the former verdict.

        compiler94 makes the arm proof recursive, for a
        nested merge: formerly
        `if { asm { CLEAR[]; } } else { if { asm { CLEAR[]; } }`
        `else { asm { CLEAR[]; } } }` followed by
        `asm { DEPTH[]; SHC[0]; }` in a fn was TH108 although
        every path reaching the outer merge ran a CLEAR (the
        outer else arm held no direct proving block, only
        the inner merge), and an else-if arm whose only
        proof was such a nested merge was likewise excluded.
        An arm now proves the exact depth at its exit when
        either it meets the compiler92/93 direct condition,
        or its body contains, directly in the arm, an
        if/else statement (or else-if chain) whose every
        arm recursively proves it, with no asm block in the
        arm after that statement's merge and a neutral tail
        from the merge to the arm end.  A statement directly
        in the arm is reached on every fallthrough path
        through the arm (a return/break/continue before it
        does not reach the merge; a statement inside a
        while/for or when/stab/compose structure is not
        directly in the arm and does not count), and its
        headers are evaluated before its arms prove the
        depth again, so the residual is the physical depth
        at the arm exit.  The merge carried over is the
        statement directly under a common prefix of the
        preceding block's path and this block's path, this
        block entering only if/else structures from that
        prefix, with a neutral gap from the statement's
        merge to this block; entering a while/for, leaving
        a loop, a statement with no final else, an arm with
        no proving block or nested merge, and a non-neutral
        call in an arm tail or the gap keep the former
        verdict.

        compiler95 carries a proof established before the
        merge into an arm with no asm block, and into the
        skip path of a statement with no final else:
        formerly `asm { CLEAR[]; } if { asm { PUSHB[0] 9;`
        `POP[]; } } else { var a: int = 1; }` followed by
        `asm { DEPTH[]; SHC[0]; }` in a fn was TH108
        although the pre-merge CLEAR left the physical
        depth at the tracked residual, the balanced arm
        preserved it, and the scalar arm cannot move it
        (likewise a CLEAR inside an arm before a nested
        BAL/scalar merge, an else-if chain with a scalar
        arm, and a no-else statement whose arm proves it:
        the skip path keeps the pre-merge proof).  An arm
        now also proves the exact depth when its entry is
        proven, it contains no asm block at all, and its
        whole body is neutral (no plain call other than a
        transitively asm-free one, compiler91 neutrality);
        a statement proves it when every arm does and
        either it has a final else or its entry is proven
        with every header neutral (the skip path).  Entry
        proof for a statement is a direct exact balanced
        block at the statement's own structure level
        before it, at the same tracked residual, with no
        asm block between it and the statement and a
        neutral gap, or (for a nested statement) the
        enclosing arm's proven entry carried over a
        neutral, asm-free arm prefix; each arm's entry
        additionally requires every header evaluated on
        the paths reaching that arm to be neutral (an
        asm-calling header before a scalar arm may have
        moved the depth the scalar arm then preserves,
        while a later header does not affect an earlier
        arm).  No pre-merge proof, a non-neutral header /
        gap / scalar arm, an asm block between the
        proving block and the statement, a proof
        established only by a preceding merge, and a
        proof from an enclosing structure's entry keep
        the former verdict.

        compiler96 lets a preceding merge establish that
        entry proof: formerly `if { asm { CLEAR[]; } }`
        `else { asm { CLEAR[]; } } if { asm { PUSHB[0] 9;`
        `POP[]; } } else { var a: int = 1; }` followed by
        `asm { DEPTH[]; SHC[0]; }` in a fn was TH108
        although the first merge left the physical depth
        at the tracked residual on every path, the
        balanced arm of the second statement preserved
        it, and its scalar arm cannot move it (likewise
        a pre-merge CLEAR, a CLEAR/scalar merge and then
        a BAL/scalar merge, a chain of three merges, a
        no-else statement after a merge, and the same
        sequence nested in an arm).  Entry proof for a
        statement now also comes from an if/else
        statement (or else-if chain) directly under the
        same structure level before it whose merge
        recursively proves the exact depth at the same
        tracked residual (prove_statement, with that
        statement's own entry proof obtained the same
        way, so merges chain), with no asm block
        between its merge and this statement and a
        neutral gap.  Every path reaching this statement
        passed that merge earlier in the same execution
        of the enclosing structures (a break/continue/
        return in the gap does not reach this statement
        in that iteration, and a later iteration passes
        the preceding merge again first), so the
        residual is the physical depth at its entry.  A
        preceding merge that does not prove it (a
        BAL/scalar merge with no entry proof, an
        asm-calling header before its scalar arm), a
        non-neutral gap or an asm block between the
        merge and the statement, a merge inside a
        while/for or when/stab/compose structure, and a
        proof from an enclosing structure's entry keep
        the former verdict.

        compiler97 counts an arm that cannot fall through
        to the merge: formerly `if { asm { CLEAR[]; } }`
        `else { return 1; }` followed by
        `asm { DEPTH[]; SHC[0]; }` in a fn was TH108
        although only the CLEAR arm reaches the merge
        (likewise a return arm in an else-if chain or a
        nested merge, a scalar / balanced statement
        before the return, and a break / continue arm
        whose merge and DEPTH block sit inside the loop
        it exits or re-enters).  An arm now also proves
        the exact depth at its exit when it contains a
        return / break / continue statement directly in
        the arm (at the arm's own brace / paren / bracket
        level, at a statement boundary): every path
        through the arm either leaves before it, loops
        or exits at it, or never reaches the merge,
        because no statement can jump over a direct
        statement of the arm, so whatever the arm did to
        the depth before the exit (an asm call in the
        return expression included) is not carried to
        the merge.  The other arms, and the skip path of
        a statement with no final else, must still prove
        it as before, and a leaking asm block in the arm
        keeps its own TH115.  A conditional exit (inside
        a nested if / while / for, a bare block, or an
        unsafe / compute wrapper), an exit arm whose
        sibling arm proves nothing, and a merge carried
        out of a loop keep the former verdict.

        compiler98 records each block's balanced effect
        (known, no underflow, net 0) in the history and
        counts it where the entry is proven, and lets
        the merge proof run when the preceding block
        sits inside the statement but its own exit was
        not proven: formerly `asm { CLEAR[]; }`
        `if { asm { PUSHB[0] 9; POP[]; } }`
        `else { asm { PUSHB[0] 9; POP[]; } }` followed
        by `asm { DEPTH[]; SHC[0]; }` in a fn was TH108
        although the pre-merge CLEAR proved both arm
        entries and a balanced block preserves the
        depth (likewise a scalar arm holding a nested
        no-else balanced block, a nested balanced /
        balanced merge, or a scalar prefix before a
        direct balanced block, where the balanced
        block's entry proof was lost because a sibling
        arm's block intervenes in source order), and
        `if { asm { CLEAR[]; } }`
        `else { asm { PUSHB[0] 9; POP[]; } return 1; }`
        followed by the DEPTH block was TH108 although
        compiler97 counts the exit arm, because the
        preceding block is the balanced block inside
        that arm and the proof never ran.  An arm now
        also proves the exact depth when its entry is
        proven (headers neutral, as compiler95), its
        last direct asm block is balanced at the same
        tracked residual, no asm block precedes it in
        the arm, the prefix before it and the tail
        after it are neutral, and no asm block follows
        it in the arm; a balanced direct block likewise
        establishes the entry proof of a nested
        statement when the enclosing entry is proven
        and the prefix before the block is neutral and
        asm-free.  The merge proof no longer requires
        the preceding block's own exit to be proven
        when that block lies inside the statement:
        every arm must still prove the merge (a direct
        exact or entry-proven balanced block, a nested
        merge, a proven-entry scalar arm, or a
        non-fallthrough arm), so the preceding block's
        effect reaches the merge only through an arm
        that proves it, and a leaking block keeps its
        own TH115.  The direct same-path carry still
        requires the preceding block's proven exit, so
        an unproven balanced block before a statement
        or inside an arm, a balanced block after an
        asm-calling header / prefix / tail, two
        balanced blocks in one arm, a while/for merge,
        and a proof from an enclosing structure's entry
        alone keep the former verdict.

        Anything else keeps the compiler84 interval
        [tracked depth, unproven] and its existing
        diagnostics (TH108/TH025/TH109/TH105/TH115).
        """
        if not prev or prev.get('body') is not body:
            return False
        prev_path = prev.get('path') or ()
        prev_span = prev.get('span')
        if prev_span is None or prev_span[1] > span[0]:
            return False
        if any(kind in ('when', 'stab', 'compose')
               for kind, _i in path + prev_path):
            return False

        def gap_neutral(gap):
            return not any(
                tok.kind == 'ident'
                and i + 1 < len(gap)
                and gap[i + 1].text == '('
                and (i == 0 or gap[i - 1].text != '.')
                and tok.text not in neutral_fns
                for i, tok in enumerate(gap))

        def enters_if_else(base):
            return len(path) >= len(base) \
                and path[:len(base)] == base \
                and all(kind in ('if', 'else')
                        for kind, _i in path[len(base):])

        # The direct carry still requires the preceding
        # block's own proven exit (compiler98: an
        # unproven balanced block carries only through
        # the merge proof below, where every arm must
        # prove the merge).
        if prev.get('depth_exit') \
                and enters_if_else(prev_path):
            return gap_neutral(body[prev_span[1]:span[0]])
        # compiler92/93/94/95/96/97/98: both-branch /
        # else-if chain / nested merge / pre-merge proof
        # into a scalar arm or skip path / preceding-merge
        # entry proof / non-fallthrough arm / balanced
        # effect with a proven entry (see docstring).
        if residual is None or not prev_path:
            return False
        history = [entry for entry
                   in prev.get('depth_blocks') or ()
                   if entry[0] is body]

        def statement_arms(element):
            """(arms, merge_end, has_final_else) of the
            if/else statement or else-if chain one of whose
            arm elements (a then 'if' or an 'else') is
            element, arms in source order as (element, span)
            with the final else last when present, or None
            when a link does not parse.  A plain if/else is
            the one-link case; a statement with no final
            else (compiler95) returns its then arms only,
            and the caller must prove the skip path."""
            el = element
            else_element = None
            last_then = None
            while True:
                if el[0] == 'else':
                    if el[1] + 1 < len(body) \
                            and body[el[1] + 1].text == 'if':
                        el = ('if', el[1] + 1)
                        continue
                    else_element = el
                    break
                then_span = cls._asm_structure_span(body, el)
                if then_span is None:
                    return None
                last_then = (el, then_span)
                if then_span[1] < len(body) \
                        and body[then_span[1]].text == 'else':
                    el = ('else', then_span[1])
                    continue
                break
            arms = []
            if else_element is not None:
                else_span = cls._asm_structure_span(
                    body, else_element)
                cur = cls._asm_corresponding_if(
                    body, else_element)
                if else_span is None or cur is None:
                    return None
                merge_end = else_span[1]
            else:
                else_span = None
                cur = last_then[0]
                merge_end = last_then[1][1]
            while True:
                then_span = cls._asm_structure_span(body, cur)
                if then_span is None:
                    return None
                arms.append((cur, then_span))
                if cur[1] > 0 \
                        and body[cur[1] - 1].text == 'else':
                    prev_if = cls._asm_corresponding_if(
                        body, ('else', cur[1] - 1))
                    if prev_if is None:
                        return None
                    prev_span = cls._asm_structure_span(
                        body, prev_if)
                    if prev_span is None \
                            or prev_span[1] != cur[1] - 1:
                        return None
                    cur = prev_if
                    continue
                break
            arms.reverse()
            if else_element is not None:
                arms.append((else_element, else_span))
            return arms, merge_end, else_element is not None

        before_memo = {}

        def prove_before(position, parent_path, parent_entry,
                         region_start):
            """Memoised prove_before_uncached (compiler96:
            a chain of preceding merges would otherwise
            re-prove every earlier merge for each later
            one; the recursion only moves to an earlier
            position or a longer parent path, and the
            in-progress entry keeps any re-entry at the
            former verdict)."""
            key = (position, parent_path, parent_entry,
                   region_start)
            if key in before_memo:
                return before_memo[key]
            before_memo[key] = False
            result = prove_before_uncached(
                position, parent_path, parent_entry,
                region_start)
            before_memo[key] = result
            return result

        def prove_before_uncached(position, parent_path,
                                  parent_entry,
                                  region_start):
            """Whether the exact depth at the tracked
            residual is proven at position, directly under
            parent_path (compiler95): the enclosing entry
            carried over a neutral asm-free prefix, or a
            direct exact balanced block at this structure
            level before position with no asm block between
            it and position and a neutral gap; or
            (compiler96) a preceding if/else statement
            directly under parent_path whose merge
            recursively proves it, with no asm block
            between that merge and position and a neutral
            gap; or (compiler98) a direct balanced block
            preserving the proven enclosing entry over a
            neutral asm-free prefix.  A proof from an
            enclosing structure's entry alone does not
            count."""
            if parent_entry \
                    and not any(
                        region_start <= entry[2][0] < position
                        for entry in history) \
                    and gap_neutral(
                        body[region_start:position]):
                return True
            for entry in history:
                if entry[1] != parent_path:
                    continue
                _b, _p, block_span, block_exit, \
                    block_final, block_balanced = entry
                if block_final != residual \
                        or not (region_start <= block_span[0]
                                and block_span[1]
                                <= position):
                    continue
                # compiler98: a balanced block whose own
                # exit was not recorded exact still
                # preserves a proven enclosing entry when
                # the prefix before it is neutral and
                # asm-free (its entry proof was lost only
                # because a sibling arm's block intervenes
                # in source order).
                if not block_exit and not (
                        parent_entry and block_balanced
                        and not any(
                            region_start <= other[2][0]
                            < block_span[0]
                            for other in history)
                        and gap_neutral(body[
                            region_start:block_span[0]])):
                    continue
                if any(block_span[0] < other[2][0] < position
                       for other in history):
                    continue
                if gap_neutral(body[block_span[1]:position]):
                    return True
            # compiler96: a preceding merge directly under
            # parent_path proves the entry when the merge
            # itself recursively proves the exact depth
            # (its own entry proof is obtained the same
            # way, so merges chain), no asm block sits
            # between its merge and position, and the gap
            # is neutral.  A merge inside a while/for or
            # when/stab/compose structure directly under
            # parent_path has that structure as its first
            # element below parent_path and never matches.
            seen = set()
            for entry in history:
                entry_path = entry[1]
                if len(entry_path) <= len(parent_path) \
                        or entry_path[:len(parent_path)] \
                        != parent_path:
                    continue
                element = entry_path[len(parent_path)]
                if element[0] not in ('if', 'else'):
                    continue
                stmt = statement_arms(element)
                if stmt is None:
                    continue
                arms, merge_end, has_else = stmt
                if merge_end in seen \
                        or merge_end > position \
                        or arms[0][0][1] < region_start:
                    continue
                seen.add(merge_end)
                if any(merge_end <= other[2][0] < position
                       for other in history):
                    continue
                if not gap_neutral(
                        body[merge_end:position]):
                    continue
                prev_entry = prove_before(
                    arms[0][0][1], parent_path,
                    parent_entry, region_start)
                if prove_statement(arms, has_else,
                                   parent_path, prev_entry):
                    return True
            return False

        arm_memo = {}

        def arm_exits(arm_span):
            """Whether the arm contains a return / break /
            continue statement directly in the arm
            (compiler97): at the arm's own brace / paren /
            bracket level and at a statement boundary, so
            no fallthrough path through the arm reaches
            its end.  A conditional exit inside a nested
            structure or wrapper block does not count."""
            brace = paren = bracket = 0
            for i in range(arm_span[0] + 1, arm_span[1] - 1):
                tok = body[i]
                text = tok.text
                if brace == paren == bracket == 0 \
                        and tok.kind in ('ident', 'keyword') \
                        and text in ('return', 'break',
                                     'continue') \
                        and body[i - 1].text in ('{', ';', '}') \
                        and (text == 'return'
                             or (i + 1 < arm_span[1] - 1
                                 and body[i + 1].text == ';')):
                    return True
                if text == '{':
                    brace += 1
                elif text == '}':
                    brace -= 1
                elif text == '(':
                    paren += 1
                elif text == ')':
                    paren -= 1
                elif text == '[':
                    bracket += 1
                elif text == ']':
                    bracket -= 1
                if brace < 0 or paren < 0 or bracket < 0:
                    return False
            return False

        def prove_arm(arm_path, arm_span, entry_proven=False):
            """Whether every fallthrough path through the
            arm leaves the physical depth at the tracked
            residual (compiler92/93 direct block, a nested
            merge directly in the arm, compiler94, a
            proven entry preserved by an asm-free neutral
            arm, compiler95, an arm with no fallthrough
            path at all, compiler97, or a proven entry
            preserved by a balanced direct block,
            compiler98)."""
            key = (arm_path, arm_span, entry_proven)
            if key in arm_memo:
                return arm_memo[key]
            arm_memo[key] = False
            # compiler97: an arm with a direct return /
            # break / continue never reaches the merge, so
            # it proves the merge vacuously whatever it
            # did to the depth before the exit.
            result = arm_exits(arm_span)
            # compiler95: a proven entry survives an arm
            # with no asm block at all whose whole body is
            # neutral (scalar statements, method calls and
            # transitively asm-free calls cannot move the
            # depth; return/break/continue paths do not
            # reach the merge).
            if entry_proven \
                    and not any(
                        entry[1][:len(arm_path)] == arm_path
                        and arm_span[0] < entry[2][0]
                        < arm_span[1]
                        for entry in history) \
                    and gap_neutral(body[
                        arm_span[0] + 1:arm_span[1] - 1]):
                result = True
            direct = [entry for entry in history
                      if entry[1] == arm_path]
            if not result and direct:
                _b, _p, block_span, block_exit, \
                    block_final, block_balanced = max(
                        direct,
                        key=lambda entry: entry[2][0])
                # No asm block after the proving one in
                # the arm (a deeper one could move the
                # depth on the paths that run it), and a
                # neutral tail to the arm end.
                # compiler98: a balanced block also proves
                # the arm when the arm entry is proven, no
                # asm block precedes it in the arm, and
                # the prefix before it is neutral (the
                # block preserves the proven entry depth
                # even though its own exit was not
                # recorded exact).
                if block_final == residual \
                        and arm_span[0] < block_span[0] \
                        and block_span[1] <= arm_span[1] \
                        and not any(
                            entry[1][:len(arm_path)]
                            == arm_path
                            and entry[2][0] > block_span[0]
                            for entry in history) \
                        and gap_neutral(body[
                            block_span[1]:arm_span[1] - 1]) \
                        and (block_exit or (
                            entry_proven and block_balanced
                            and not any(
                                entry[1][:len(arm_path)]
                                == arm_path
                                and arm_span[0]
                                < entry[2][0]
                                < block_span[0]
                                for entry in history)
                            and gap_neutral(body[
                                arm_span[0] + 1:
                                block_span[0]]))):
                    result = True
            if not result:
                seen = set()
                for entry in history:
                    entry_path = entry[1]
                    if len(entry_path) <= len(arm_path) \
                            or entry_path[:len(arm_path)] \
                            != arm_path:
                        continue
                    element = entry_path[len(arm_path)]
                    if element[0] not in ('if', 'else'):
                        continue
                    stmt = statement_arms(element)
                    if stmt is None:
                        continue
                    arms, merge_end, has_else = stmt
                    if merge_end in seen:
                        continue
                    seen.add(merge_end)
                    # The nested statement sits directly in
                    # the arm, no asm block in the arm
                    # follows its merge, and the tail from
                    # the merge to the arm end is neutral.
                    if not (arm_span[0] < arms[0][0][1]
                            and merge_end
                            <= arm_span[1] - 1):
                        continue
                    if any(entry[1][:len(arm_path)]
                           == arm_path
                           and entry[2][0] >= merge_end
                           for entry in history):
                        continue
                    if not gap_neutral(body[
                            merge_end:arm_span[1] - 1]):
                        continue
                    nested_entry = prove_before(
                        arms[0][0][1], arm_path,
                        entry_proven, arm_span[0] + 1)
                    if prove_statement(arms, has_else,
                                       arm_path,
                                       nested_entry):
                        result = True
                        break
            arm_memo[key] = result
            return result

        def prove_statement(arms, has_else, parent_path,
                            entry_proven):
            """Whether every path reaching the statement's
            merge leaves the physical depth at the tracked
            residual: every arm proves it (an arm's entry
            proof additionally requires every header
            evaluated on the paths reaching that arm to be
            neutral), and a statement with no final else
            also needs its proven entry, with every header
            neutral, for the skip path (compiler95)."""
            headers_neutral = True
            for el, el_span in arms:
                if el[0] == 'if':
                    header_neutral = gap_neutral(
                        body[el[1] + 1:el_span[0]])
                else:
                    header_neutral = True
                if not prove_arm(
                        parent_path + (el,), el_span,
                        entry_proven and headers_neutral
                        and header_neutral):
                    return False
                headers_neutral = headers_neutral \
                    and header_neutral
            return has_else or (entry_proven
                                and headers_neutral)

        # The merge carried over is the statement directly
        # under a common prefix of the preceding block's
        # path and this block's path (innermost first),
        # this block entering only if/else structures from
        # that prefix.  A merge out of a loop has a
        # while/for as the first exited element and never
        # matches.
        for k in range(min(len(path), len(prev_path) - 1),
                       -1, -1):
            base = path[:k]
            if prev_path[:k] != base \
                    or not enters_if_else(base):
                continue
            element = prev_path[k]
            if element[0] not in ('if', 'else'):
                continue
            stmt = statement_arms(element)
            if stmt is None:
                continue
            arms, merge_end, has_else = stmt
            if merge_end > span[0] \
                    or not (arms[0][0][1] <= prev_span[0]
                            and prev_span[1] <= merge_end):
                continue
            # No asm block between the merge and this block
            # (it would be the preceding block instead) and
            # a neutral gap, entered headers included.
            if any(merge_end <= entry[2][0] < span[0]
                   for entry in history):
                continue
            if not gap_neutral(body[merge_end:span[0]]):
                continue
            entry_proven = prove_before(
                arms[0][0][1], base, False, 0)
            if prove_statement(arms, has_else, base,
                               entry_proven):
                return True
        return False

    def stab_asm_stage(self, result):
        # asm permission + encoding validation everywhere
        contexts = []
        glyph_entry = 0
        for label, body in self.entries:
            # Glyph entries appear in glyph declaration order (the
            # label alone cannot identify unnamed/duplicate glyphs);
            # prep/top/top-level compute are prep context.
            if label.startswith('glyph:'):
                ctx, gi = 'glyph', glyph_entry
                glyph_entry += 1
            else:
                ctx, gi = 'prep', None
            flags = self.glyph_flags[gi] if gi is not None \
                and gi < len(self.glyph_flags) else set()
            contexts.append((body, flags, ctx, gi, None))
        for fn in self.fns.values():
            contexts.append((fn.body, set(), 'fn', None, fn.name))
        # Direct-asm fns reset GS (incl. round=RTG) on every
        # call; a fn that may transitively call one may or
        # may not have reset it (compiler32: the former
        # direct-only set preserved a proven loop across a
        # transitive call, accepting the leaking form).
        # Compiler34 then refines each 'may' entry to a
        # proven per-component summary when the callee body
        # resets (or preserves) on every returning path;
        # unproven components keep the 'may' join.
        asm_fns = {name: 'always'
                   for name, fn in self.fns.items()
                   if any(t.text == 'asm' for t in fn.body)}
        changed = True
        while changed:
            changed = False
            for name, fn in self.fns.items():
                if name in asm_fns:
                    continue
                body = fn.body
                if any(t.kind == 'ident' and t.text in asm_fns
                       and (i == 0 or body[i - 1].text != '.')
                       and i + 1 < len(body)
                       and body[i + 1].text == '('
                       for i, t in enumerate(body)):
                    asm_fns[name] = 'may'
                    changed = True
        self._asm_refine_fn_summaries(asm_fns)
        for body, flags, ctx, gi, fn_name in contexts:
            walk, found = self._scan_blocks(body, 'asm')
            walk(body, flags, ctx)
            for inner, fl, pos, _c, path, span in found:
                if 'AllowStackGlitch' not in fl:
                    self.diag('TH048', pos, glyph=gi)
                rkey = (ctx, gi, fn_name)
                try:
                    self._encode_asm(inner)
                except ValueError:
                    self.diag('TH001', pos, glyph=gi)
                    # An unencodable block breaks state tracking:
                    # the next block must not inherit a proven
                    # state across it.
                    rec = self._asm_state.setdefault(
                        rkey, {'entry': {}})
                    rec.update(state=self._ASM_STATE_UNKNOWN,
                               path=path, span=span, body=body,
                               depth_exit=False)
                    rec.setdefault('depth_blocks', []).append(
                        (body, path, span, False, None,
                         False))
                    continue
                # Exact entry depth carried from the preceding
                # block (compiler90; see _asm_depth_carryover),
                # captured before _asm_block_entry records this
                # block's structure entries in the same record.
                # compiler91: a gap call to a transitively
                # asm-free declared fn (not in the asm_fns
                # closure) is depth-neutral and keeps the
                # proof; every other plain call breaks it.
                # compiler92/93/94: an if/else merge (or an
                # else-if chain) whose every arm ends in an
                # exact balanced block at this residual, or
                # in a nested merge that recursively proves
                # it, also keeps it (the block history in
                # the record proves the then arms).
                depth_exact_block = self.depth_exact.get(
                    ctx, False) or self._asm_depth_carryover(
                        body, path, span,
                        self._asm_state.get(rkey),
                        neutral_fns=set(self.fns)
                        - set(asm_fns),
                        residual=self._asm_residual.get(
                            rkey, 0))
                # Loop/ZP entry state proven from the preceding
                # block in this context (compiler30; formerly
                # every block restarted at loop=1/ZP=[1,1,1]).
                entry_loop, entry_zp, entry_round, entry_rp = \
                    self._asm_block_entry(
                        rkey, body, path, span, asm_fns)
                # Compose sequentially within the context: the
                # entry depth is the residual left by preceding
                # asm blocks (compute/geo statements between
                # them are depth-neutral), so peak is absolute
                # and net is relative to that entry (K06 round7).
                entry_depth = self._asm_residual.get(rkey, 0)

                def analyse(loop_in, zp_in, round_in, rp_in):
                    accesses = []
                    unknown = []
                    zstate = {'zp': list(zp_in), 'zone0': [],
                              'cvt': [], 'cvt_bad': [],
                              'zone0_bad': [], 'zone_bad': [],
                              'contour_refs': [],
                              'point_refs': [],
                              'rp': list(rp_in)}
                    net, peak, known, under, final_depth, \
                        exit_loop, exit_round, exit_depth = \
                        self._asm_stack_effect(
                            inner, accesses, unknown, zstate,
                            entry_depth=entry_depth,
                            entry_loop=loop_in,
                            entry_round=round_in,
                            depth_exact=depth_exact_block)
                    exit_state = (exit_loop,
                                  tuple(zstate['zp']),
                                  exit_round,
                                  tuple(zstate['rp'])) \
                        if known else self._ASM_STATE_UNKNOWN
                    return (net, peak, known, under, final_depth,
                            accesses, unknown, zstate, exit_state,
                            exit_depth)

                entry_state = (entry_loop, entry_zp,
                               entry_round, entry_rp)
                (net, peak, known, under, final_depth, accesses,
                 unknown, zstate, exit_state,
                 exit_depth) = analyse(*entry_state)
                if any(kind in ('while', 'for')
                       for kind, _i in path):
                    # Loop body (compiler33; nested loops
                    # compiler35): the entry state must be
                    # invariant over the whole rest of the
                    # iteration (suffix, for update, cond,
                    # prefix), not just over the block itself.
                    # Join the proven entry with the proven
                    # next-iteration entry (single loop) or
                    # the joined entry over every iteration
                    # of the outermost loop (nested loops)
                    # and re-analyse until stable; joins only
                    # unknown components, so this converges in
                    # a few passes and keeps components that
                    # do agree (the block may still be provably
                    # balanced independent of the components
                    # that do not).  A head recorded for a
                    # different body under the same context key
                    # is not this loop's head and is not used.
                    rec0 = self._asm_state.get(rkey) or {}
                    heads = rec0.get('head') or {}
                    loop_els = [el for el in path
                                if el[0] in ('while', 'for')]
                    head0 = heads.get(loop_els[0]) \
                        if rec0.get('body') is body else None
                    for _pass in range(8):
                        if len(loop_els) == 1:
                            next_entry = \
                                self._asm_loop_next_entry(
                                    body, path, span,
                                    entry_state, exit_state,
                                    asm_fns, head0,
                                    depth_exact=self.depth_exact
                                    .get(ctx, False))
                        else:
                            next_entry = \
                                self._asm_nested_loop_entry(
                                    body, path, span,
                                    exit_state, asm_fns, head0,
                                    depth_exact=self.depth_exact
                                    .get(ctx, False))
                        joined = self._asm_join_state(
                            entry_state, next_entry)
                        if joined == entry_state:
                            break
                        entry_state = joined
                        (net, peak, known, under, final_depth,
                         accesses, unknown, zstate,
                         exit_state, exit_depth) = analyse(
                             *entry_state)
                    else:
                        entry_state = self._ASM_STATE_UNKNOWN
                        (net, peak, known, under, final_depth,
                         accesses, unknown, zstate,
                         exit_state, exit_depth) = analyse(
                             *entry_state)
                rec = self._asm_state.setdefault(rkey, {'entry': {}})
                rec.update(state=exit_state, path=path, span=span,
                           body=body,
                           depth_exit=bool(
                               exit_depth and known
                               and not under and net == 0))
                # compiler92: per-block history for the
                # both-branch merge proof (body, path, span,
                # exact balanced exit, final tracked depth;
                # compiler98 adds the balanced effect --
                # known, no underflow, net 0 -- so a block
                # whose entry proof is only recovered at
                # the merge still counts there).
                rec.setdefault('depth_blocks', []).append(
                    (body, path, span, rec['depth_exit'],
                     final_depth,
                     bool(known and not under
                          and net == 0)))
                self._asm_residual[rkey] = final_depth
                self._asm_timeline.setdefault(rkey, []).append(
                    (pos, final_depth))
                if zstate['zone0']:
                    self._asm_zone0.append(
                        (ctx, fn_name, max(zstate['zone0'])))
                if zstate.get('cvt'):
                    self._asm_cvt.append(
                        (ctx, fn_name, max(zstate['cvt'])))
                if zstate.get('zone0_bad') and known \
                        and not under and net == 0:
                    # Only a block whose stack effect is proven
                    # reaches the Zone 0 check (compiler77/78,
                    # as
                    # for cvt_bad below): an unknown-effect /
                    # leaking / underflowing block is already
                    # TH115 below, and the point interval inside
                    # it (entry-stack forms included) must not
                    # replace that diagnostic.  A proven bound
                    # over 65,534 is already counted above and
                    # reaches TH109 through the requirement,
                    # keeping the compiler76 priority.  Reach-
                    # ability (dead functions) is decided in
                    # resource_stage, as for _asm_zone0.
                    self._asm_zone0_bad.append(
                        (ctx, fn_name, pos, gi))
                if zstate.get('zone_bad') and known \
                        and not under and net == 0:
                    # Same gate as zone0_bad above
                    # (compiler79): only a block whose stack
                    # effect is proven reaches the zone-number
                    # check; an unknown-effect / leaking /
                    # underflowing block is already TH115
                    # below.  Reachability (dead functions)
                    # is decided in resource_stage.
                    self._asm_zone_bad.append(
                        (ctx, fn_name, pos, gi))
                if zstate.get('contour_refs') and known \
                        and not under and net == 0:
                    # Same gate as zone_bad above
                    # (compiler80): only a block whose stack
                    # effect is proven reaches the SHC
                    # contour check; an unknown-effect /
                    # leaking / underflowing block is already
                    # TH115 below.  The contour count of the
                    # execution context (and dead-function
                    # reachability) is decided in
                    # resource_stage.
                    self._asm_contour_refs.append(
                        (ctx, fn_name, pos, gi,
                         tuple(zstate['contour_refs'])))
                if zstate.get('point_refs') and known \
                        and not under and net == 0:
                    # Same gate as contour_refs above
                    # (compiler81/82): only a block whose stack
                    # effect is proven reaches the glyph-zone
                    # point check; an unknown-effect /
                    # leaking / underflowing block is already
                    # TH115 below.  The point count of the
                    # execution context (and dead-function
                    # reachability) is decided in
                    # resource_stage.
                    self._asm_point_refs.append(
                        (ctx, fn_name, pos, gi,
                         tuple(zstate['point_refs'])))
                if zstate.get('cvt_bad') and known and not under \
                        and net == 0:
                    # Only a block whose stack effect is proven
                    # reaches the CVT check (compiler74): an
                    # unknown-effect / leaking / underflowing
                    # block is already TH115 below, and the
                    # index interval inside it (entry-stack or
                    # undecodable forms included) must not
                    # replace that diagnostic.  Reachability
                    # (dead functions) is decided in
                    # resource_stage, as for _asm_cvt.
                    self._asm_cvt_bad.append(
                        (ctx, fn_name, pos, gi))
                for kind, slot in accesses:
                    record = (ctx, fn_name, pos, gi, slot,
                               self._asm_access_seq)
                    self._asm_access_seq += 1
                    if kind == 'WS':
                        self.asm_ws_writes.append(record)
                    else:
                        self.asm_rs_reads.append(record)
                self.asm_effects.append((net, peak, known))
                self.asm_peak = max(self.asm_peak, peak)
                if peak > self._asm_peak_by_key.get(rkey, 0):
                    self._asm_peak_by_key[rkey] = peak
                if (known and (net != 0 or under)) or (
                        not known and any(
                            u != 'modify-call' for u in unknown)):
                    # E09: leaked / underflowing asm, or a stack
                    # effect that cannot be statically determined
                    # (undecodable BYTE, absolute CALL/LOOPCALL,
                    # non-constant loop/delta count, IF/ELSE merge
                    # mismatch, jump/FDEF/IDEF/DEBUG/GETVARIATION,
                    # dynamic CINDEX/MINDEX), is TH115 at statement
                    # level.  The sole exception is a Modify-profile
                    # absolute CALL/LOOPCALL, whose unknown effect
                    # is stopped by the profile phase as TH073
                    # (spec 5.7.7.2); TH116 still takes priority.
                    self.diag('TH115', pos, glyph=gi)
        # stab placement + properties
        for gi, (name, body, _text, pos) in enumerate(self.glyphs):
            walk, found = self._scan_blocks(body, 'stab')
            walk(body, self.glyph_flags[gi] if gi < len(self.glyph_flags)
                 else set(), 'glyph')
            compose = any(t.text == 'compose' for t in body)
            if len(found) > 1:
                self.diag('TH046', found[1][2], glyph=gi)
            for inner, fl, spos, ctx, _p, _s in found[:1]:
                if compose:
                    pass  # TH032 from geometry Checker
                elif ctx in ('compute', 'control'):
                    self.diag('TH046', spos, glyph=gi)
                elif 'AllowCorruptor' not in fl:
                    self.diag('TH047', spos, glyph=gi)
                info = self._parse_stab(inner, spos, gi, fl)
                if info is not None:
                    info['_pos'] = spos
                    self.stab_info[name] = info
                    result.stab[name] = {k: v for k, v in info.items()
                                         if k not in ('exceptions',
                                                      '_pos')}
                    result.stab[name]['exceptions'] = [
                        (a, b) for a, b in info.get('exceptions', [])]
        for label, body in self.entries:
            if label == 'prep':
                walk, found = self._scan_blocks(body, 'stab')
                walk(body, set(), 'prep')
                for _i, _f, spos, _c, _p, _s in found:
                    self.diag('TH022', spos)
        for fn in self.fns.values():
            walk, found = self._scan_blocks(fn.body, 'stab')
            walk(fn.body, set(), 'fn')
            for _i, _f, spos, _c, _p, _s in found:
                self.diag('TH022', spos)

    def _stab_lhs_nonselector(self, toks, env, token_env):
        """True when a stab exceptions LHS is a known
        non-selector form (spec 5.6.2(6)): a scalar / tape /
        function-name or call-result expression, a literal, or
        a geometric method-call result.  Those are TH014, ahead
        of TH007/TH044/TH104; syntax and undefined-identifier
        errors (TH001/TH005/TH010/TH057, arity TH016) and the
        nonexistent-selector extraction TH004 (unknown
        uppercase chain head, index form on a handle,
        Contour.Extremes without an index) keep their existing
        diagnosis, so unknown heads return False here.  The
        raw_pt(...) member form must be caught here: the
        _chain_handle raw_pt pattern greedily absorbs
        '.AlignToGrid()' into the index text and reports a
        PointRef, so the exception was accepted and then
        silently dropped at generation (compiler110 B)."""
        toks = list(toks)
        while len(toks) >= 2 and toks[0].text == '(' \
                and toks[-1].text == ')':
            depth, wraps = 0, True
            for i, t in enumerate(toks):
                depth += (t.text == '(') - (t.text == ')')
                if depth == 0 and i < len(toks) - 1:
                    wraps = False
                    break
            if not wraps:
                break
            toks = toks[1:-1]
        i = 0
        while i < len(toks) and toks[i].text == '(':
            i += 1
        if i >= len(toks):
            return False
        head = toks[i]
        if head.text == 'raw_pt' and i + 1 < len(toks) \
                and toks[i + 1].text == '(':
            depth, close = 0, None
            for j in range(i + 1, len(toks)):
                depth += (toks[j].text == '(') \
                    - (toks[j].text == ')')
                if depth == 0:
                    close = j
                    break
            if close is None:
                return False
            j = close + 1
            while j < len(toks) and toks[j].text == ')':
                j += 1    # grouping parens: (raw_pt(0)).Method()
            return j < len(toks) and toks[j].text == '.'
        if head.kind in ('int', 'funits', 'px', 'frames',
                         'string'):
            return True
        if head.text in ('true', 'false', 'ppem', 'cast'):
            return True
        if head.kind == 'op':
            return True
        if head.kind not in ('ident', 'keyword'):
            return False
        name = head.text
        if name == 'Tokens':
            return False    # TH005 / token_candidate TH014 paths
        # geometric method call '.name(' outside any [...] index
        method_call, bracket = False, 0
        for j, t in enumerate(toks):
            bracket += (t.text == '[') - (t.text == ']')
            if bracket == 0 and t.text == '.' \
                    and j + 2 < len(toks) \
                    and toks[j + 1].kind in ('ident', 'keyword') \
                    and toks[j + 2].text == '(':
                method_call = True
                break
        if name in ('VerticalPair', 'HorizontalBar', 'Baseline',
                    'CapHeight', 'Contour'):
            return method_call
        if name in env or name in token_env:
            return method_call
        if name in self.fns:
            if i + 1 < len(toks) and toks[i + 1].text == '(':
                depth, close = 0, None
                for j in range(i + 1, len(toks)):
                    depth += (toks[j].text == '(') \
                        - (toks[j].text == ')')
                    if depth == 0:
                        close = j
                        break
                if close is not None:
                    inner = toks[i + 2:close]
                    argc, depth = (1 if inner else 0), 0
                    for t in inner:
                        depth += (t.text in '([{') \
                            - (t.text in ')]}')
                        if depth == 0 and t.text == ',':
                            argc += 1
                    if argc != len(self.fns[name].params):
                        return False    # arity TH016 keeps priority
            return True
        if self._var_type_at(name, head.pos) is not None:
            return True
        if self._tape_elem_type(name, head.pos) is not None:
            return True
        return name in (getattr(self, '_globals', None) or ())

    def _stab_lhs_base_diag(self, toks):
        """Diagnosis for a stab exceptions LHS headed by the
        Tokens namespace or the Contour selector base, or None
        to keep the existing classification (compiler111 B).

        Tokens.<name>: an undeclared name is the undefined-
        identifier error TH005 (3.2.2 parenthetical, 5.6.2(6)
        exclusion, E16(5)), not the TokenRef TH014 that
        _chain_handle's token_candidate produced for every
        Tokens.<name> alike.  A declared token is a TokenRef /
        px non-selector LHS, so a trailing member / call /
        index form stays TH014 like other known non-selector
        LHS forms (xi.Foo, xi()); it was TH005, mislabelling a
        declared token as undefined.  The exact declared form
        keeps the existing token_candidate TH014 (None here).

        Contour without an index (Contour.Extremes[.Top],
        Contour.Foo) and the call form Contour(0) are TH014
        (3.2.2, as in value contexts), not the extraction
        TH004 the h-is-None fallback produced.  Contour[i]...
        forms and the bare Contour intermediate keep their
        existing classification (None here)."""
        toks = list(toks)
        while len(toks) >= 2 and toks[0].text == '(':
            depth, close = 0, None
            for i, t in enumerate(toks):
                depth += (t.text == '(') - (t.text == ')')
                if depth == 0:
                    close = i
                    break
            if close is None:
                break
            rest = toks[close + 1:]
            if rest and rest[0].text != '.':
                break
            toks = toks[1:close] + rest
        if len(toks) >= 3 and toks[0].text == 'Tokens' \
                and toks[1].text == '.' \
                and toks[2].kind in ('ident', 'keyword'):
            if toks[2].text not in self.token_defs:
                return 'TH005'
            return 'TH014' if len(toks) > 3 else None
        if len(toks) >= 2 and toks[0].text == 'Contour' \
                and toks[1].text in ('.', '('):
            return 'TH014'
        return None

    def _parse_stab(self, toks, pos, gi, flags):
        info = dict(select='All', stepping='Discrete', inject=False,
                    default=0, exceptions=[])
        seen = set()
        i = 0
        def expr_until(i, stops):
            j, depth = i, 0
            while j < len(toks) and not (depth == 0 and toks[j].text in stops):
                depth += (toks[j].text in '([{') - (toks[j].text in ')]}')
                j += 1
            return toks[i:j], j
        while i < len(toks):
            t = toks[i]
            if t.text == 'displacement':
                if 'displacement' in seen:
                    self.diag('TH050', t.pos, glyph=gi)
                seen.add('displacement')
                if i + 1 >= len(toks) or toks[i + 1].text != '{':
                    self.diag('TH001', t.pos, glyph=gi); return None
                end = _brace_span(toks, i + 1)
                inner = toks[i + 2:end - 1]
                j = 0
                dseen = set()
                while j < len(inner):
                    prop = inner[j].text
                    if prop in dseen:
                        self.diag('TH050', inner[j].pos, glyph=gi)
                    dseen.add(prop)
                    if prop == 'default' and j + 1 < len(inner) \
                            and inner[j + 1].text == '=':
                        k = j + 2; depth = 0
                        while k < len(inner) and not (depth == 0 and inner[k].text == ';'):
                            depth += (inner[k].text in '([{') - (inner[k].text in ')]}')
                            k += 1
                        got = self._constexpr_check(
                            'stab.displacement', inner[j + 2:k], inner[j].pos)
                        if got is not None:
                            info['default'] = got[0]
                        j = k + 1
                    elif prop == 'exceptions' and j + 2 < len(inner) \
                            and inner[j + 1].text == '=' and inner[j + 2].text == '{':
                        eend = _brace_span(inner, j + 2)
                        arms = inner[j + 3:eend - 1]
                        # split arms on top-level commas
                        parts, depth, start = [], 0, 0
                        for q, x in enumerate(arms):
                            depth += (x.text in '([{') - (x.text in ')]}')
                            if depth == 0 and x.text == ',':
                                parts.append(arms[start:q]); start = q + 1
                        if start < len(arms):
                            parts.append(arms[start:])
                        for part in parts:
                            if not part:
                                continue
                            arrow = next((q for q, x in enumerate(part)
                                          if x.text == '=>'), None)
                            if arrow is None:
                                self.diag('TH001', part[0].pos, glyph=gi)
                                continue
                            lhs_toks = part[:arrow]
                            lhs = ''.join(x.text for x in lhs_toks)
                            # exceptions LHS must be a concrete
                            # EdgeRef/PointRef (5.6.2): TH014 >
                            # TH007 (raw_pt flag) > TH044 > TH104
                            env = self.geo_envs[gi] \
                                if gi < len(self.geo_envs) else {}
                            tenv = self.token_envs[gi] \
                                if gi < len(self.token_envs) else {}
                            h, herr = self._chain_handle(lhs, env, tenv)
                            lhs_bad = False
                            base_diag = self._stab_lhs_base_diag(
                                lhs_toks)
                            if base_diag is not None:
                                # Tokens.<undeclared> TH005 /
                                # declared-token trailing form and
                                # index-less Contour TH014
                                # (compiler111 B; see helper).
                                self.diag(base_diag, part[0].pos,
                                          glyph=gi)
                                lhs_bad = True
                            elif self._stab_lhs_nonselector(
                                    lhs_toks, env, tenv):
                                # non-selector type expression /
                                # function name / method result:
                                # TH014 (5.6.2(6)), not the
                                # extraction TH004; the raw_pt
                                # method form was even accepted
                                # and its exception dropped.
                                self.diag('TH014', part[0].pos, glyph=gi)
                                lhs_bad = True
                            elif herr or h is not None and (
                                    h['kind'] in ('intermediate',
                                                  'width',
                                                  'token_candidate')
                                    or h['static'] not in (
                                        'EdgeRef', 'PointRef')):
                                self.diag('TH014', part[0].pos, glyph=gi)
                                lhs_bad = True
                            elif h is None:
                                self.diag(
                                    'TH005' if lhs.startswith('Tokens.')
                                    else 'TH004', part[0].pos, glyph=gi)
                                lhs_bad = True
                            elif lhs.startswith('raw_pt') \
                                    and 'RawPoints' not in flags:
                                self.diag('TH007', part[0].pos, glyph=gi)
                                lhs_bad = True
                            elif self._validate_index_toks(lhs_toks, gi):
                                lhs_bad = True
                            if lhs_bad:
                                continue
                            got = self._constexpr_check(
                                'stab.displacement', part[arrow + 1:],
                                part[0].pos, glyph=gi)
                            if got is not None:
                                # Store the resolved concrete chain,
                                # not the written LHS: an alias (or
                                # parenthesized / index-expression)
                                # LHS has no concrete form for the
                                # generation stage to resolve, and
                                # storing it verbatim silently dropped
                                # the exception there (K06).
                                norm = lhs
                                if h is not None and h.get('head'):
                                    norm = h['head'] + ''.join(
                                        '.' + m
                                        for m in h.get('members', ()))
                                info['exceptions'].append((norm, got[0]))
                        j = eend
                        if j < len(inner) and inner[j].text == ';':
                            j += 1
                    else:
                        self.diag('TH001', inner[j].pos, glyph=gi)
                        return None
                i = end
                continue
            if t.text not in ('interval', 'select', 'stepping',
                              'inject_bytecode_glitch'):
                self.diag('TH001', t.pos, glyph=gi); return None
            if t.text in seen:
                self.diag('TH050', t.pos, glyph=gi)
            seen.add(t.text)
            if i + 1 >= len(toks) or toks[i + 1].text != '=':
                self.diag('TH001', t.pos, glyph=gi); return None
            expr, j = expr_until(i + 2, (';',))
            if t.text == 'interval':
                got = self._constexpr_check('stab.interval', expr, t.pos)
                if got is not None:
                    info['interval'] = got[0]
            elif t.text == 'inject_bytecode_glitch':
                got = self._constexpr_check('stab.inject', expr, t.pos)
                if got is not None:
                    info['inject'] = bool(got[0])
                    if info['inject'] and 'AllowStackGlitch' not in flags:
                        self.diag('TH048', t.pos, glyph=gi)
            elif t.text == 'select':
                v = expr[0].text if len(expr) == 1 else ''
                if v not in ('RandomSinglePoint', 'All'):
                    self.diag('TH001', t.pos, glyph=gi)
                else:
                    info['select'] = v
            else:
                v = expr[0].text if len(expr) == 1 else ''
                if v not in ('Discrete', 'Continuous'):
                    self.diag('TH001', t.pos, glyph=gi)
                else:
                    info['stepping'] = v
            i = j + 1
        if 'interval' not in seen:
            self.diag('TH053', pos, glyph=gi)
            return None
        return info

    # Every OpenType 1.9.1 standard mnemonic (spec 4.4): asm
    # identifiers are mnemonics only, never variable/function/
    # selector references; anything not in this table (plus the
    # PUSHB/PUSHW/NPUSHB/NPUSHW/BYTE special forms) is TH001.
    _ASM_OPS = dict(OP)
    _ASM_OPS.update(DELTAP1=0x5D, DELTAP2=0x71, DELTAP3=0x72,
                    DELTAC1=0x73, DELTAC2=0x74, DELTAC3=0x75,
                    MDRP=0xC0, MIRP=0xE0, ROUND=0x68, NROUND=0x6C,
                    SHP=0x32, MDAP=0x2E, MIAP=0x3E, GC=0x46, MD=0x49,
                    IUP=0x30, SVTCA=0x00, SPVTCA=0x02, SFVTCA=0x04,
                    SPVTL=0x06, SFVTL=0x08, SPVFS=0x0A, SFVFS=0x0B,
                    GPV=0x0C, GFV=0x0D, SFVTPV=0x0E, ISECT=0x0F,
                    RTHG=0x19, SHC=0x34, SHZ=0x36, MSIRP=0x3A,
                    DEBUG=0x4F, SROUND=0x76, S45ROUND=0x77,
                    ROFF=0x7A, RUTG=0x7C,
                    RDTG=0x7D, SANGW=0x7E, AA=0x7F, FLIPPT=0x80,
                    FLIPRGON=0x81, FLIPRGOFF=0x82, SDPVTL=0x86,
                    GETINFO=0x88, IDEF=0x89, ROLL=0x8A,
                    GETVARIATION=0x91)
    _ASM_FLAG_MAX = {'SVTCA': 1, 'SPVTCA': 1, 'SFVTCA': 1, 'MDAP': 1,
                     'MIAP': 1, 'SHP': 1, 'GC': 1, 'MD': 1, 'IUP': 1,
                     'ROUND': 2, 'NROUND': 2, 'MDRP': 31, 'MIRP': 31,
                     'SPVTL': 1, 'SFVTL': 1, 'SHC': 1, 'SHZ': 1,
                     'MSIRP': 1, 'SDPVTL': 1}

    # (pops, pushes); None = dynamic/unknown (MayLeakAsm)
    _ASM_EFFECT = {
        'POP': (1, 0), 'CLEAR': None, 'SWAP': (2, 2), 'DEPTH': (0, 1),
        'CINDEX': (1, 1), 'MINDEX': (2, 1), 'ROLL': (3, 3),
        'ADD': (2, 1), 'SUB': (2, 1), 'DIV': (2, 1), 'MUL': (2, 1),
        'EQ': (2, 1), 'NEQ': (2, 1), 'LT': (2, 1), 'LTEQ': (2, 1),
        'GT': (2, 1), 'GTEQ': (2, 1), 'AND': (2, 1), 'OR': (2, 1),
        'NOT': (1, 1), 'NEG': (1, 1), 'ABS': (1, 1), 'FLOOR': (1, 1),
        'CEILING': (1, 1), 'MAX': (2, 1), 'MIN': (2, 1),
        'DUP': (1, 2), 'RS': (1, 1), 'WS': (2, 0), 'RCVT': (1, 1),
        'WCVTP': (2, 0), 'WCVTF': (2, 0), 'MPPEM': (0, 1),
        'MPS': (0, 1), 'GC': (1, 1), 'MD': (2, 1), 'ROUND': (1, 1),
        'NROUND': (1, 1), 'SVTCA': (0, 0), 'SPVTCA': (0, 0),
        'SFVTCA': (0, 0), 'SPVTL': (2, 0), 'SFVTL': (2, 0),
        'SZP0': (1, 0), 'SZP1': (1, 0), 'SZP2': (1, 0),
        'SZPS': (1, 0), 'SLOOP': (1, 0), 'SRP0': (1, 0),
        'SRP1': (1, 0), 'SRP2': (1, 0), 'SMD': (1, 0),
        'SCVTCI': (1, 0), 'SSWCI': (1, 0), 'SSW': (1, 0),
        'SDB': (1, 0), 'SDS': (1, 0), 'RTG': (0, 0), 'RTHG': (0, 0),
        'RTDG': (0, 0), 'RDTG': (0, 0), 'ROFF': (0, 0),
        'FLIPON': (0, 0), 'FLIPOFF': (0, 0), 'MDAP': (1, 0),
        'MIAP': (2, 0), 'MDRP': (1, 0), 'MIRP': (2, 0),
        'SHP': None, 'SHPIX': None, 'IP': None, 'IUP': (0, 0),
        'DELTAP1': None, 'DELTAP2': None, 'DELTAP3': None,
        'DELTAC1': None, 'DELTAC2': None, 'DELTAC3': None,
        'IF': (1, 0), 'ELSE': (0, 0), 'EIF': (0, 0),
        'CALL': None, 'LOOPCALL': None, 'FDEF': (1, 0),
        'ENDF': (0, 0), 'IDEF': (1, 0), 'JMPR': (1, 0),
        'JROT': (2, 0), 'JROF': (2, 0), 'GETINFO': (1, 1),
        'SCANCTRL': (1, 0), 'SCANTYPE': (1, 0), 'INSTCTRL': (2, 0),
        'SANGW': (1, 0), 'AA': (1, 0), 'ALIGNRP': None,
        'FLIPPT': None, 'FLIPRGON': (2, 0), 'FLIPRGOFF': (2, 0),
        'UTP': (1, 0), 'MSIRP': (2, 0), 'ALIGNPTS': (2, 0),
        'SETCA': (2, 0), 'EVEN': (1, 1), 'ODD': (1, 1),
        'SCFS': (2, 0), 'GPV': (0, 2), 'GFV': (0, 2),
        'SPVFS': (2, 0), 'SFVFS': (2, 0), 'SFVTPV': (0, 0),
        'ISECT': (5, 0), 'SROUND': (1, 0), 'S45ROUND': (1, 0),
        'SDPVTL': (2, 0),
        # SHC/SHZ pop one contour/zone number (fixed effect);
        # they do not consume the loop register (compiler29:
        # the former loop-pop treatment accepted a leaking
        # SLOOP 2 form and rejected the balanced form).
        'SHC': (1, 0), 'SHZ': (1, 0), 'RUTG': (0, 0),
    }

    # BYTE opcodes not in vtlib.OP: fixed/loop effects are in
    # _ASM_EFFECT; DEBUG/GETVARIATION/IDEF are named so the analyser
    # can reject them as unknown-effect (TH115) instead of guessing.
    _BYTE_EXTRA = {0x06: 'SPVTL', 0x07: 'SPVTL', 0x08: 'SFVTL',
                   0x09: 'SFVTL', 0x0A: 'SPVFS', 0x0B: 'SFVFS',
                   0x0C: 'GPV', 0x0D: 'GFV', 0x0E: 'SFVTPV',
                   0x0F: 'ISECT', 0x19: 'RTHG', 0x34: 'SHC',
                   0x35: 'SHC', 0x36: 'SHZ', 0x37: 'SHZ',
                   0x4F: 'DEBUG', 0x76: 'SROUND', 0x77: 'S45ROUND',
                   0x7A: 'ROFF',
                   0x7C: 'RUTG', 0x7D: 'RDTG', 0x7E: 'SANGW',
                   0x7F: 'AA', 0x80: 'FLIPPT', 0x81: 'FLIPRGON',
                   0x82: 'FLIPRGOFF', 0x86: 'SDPVTL',
                   0x87: 'SDPVTL', 0x88: 'GETINFO', 0x89: 'IDEF',
                   0x8A: 'ROLL', 0x91: 'GETVARIATION'}

    def _decode_byte_asm(self, data):
        """BYTE stream -> [(name,args)] or None if undecodable.

        For non-PUSH instructions args carries the opcode flag
        as [flag] when the encoding has one (compiler40: the
        Zone 0 indirect reference and RP update of SHP/SHC/
        SHZ/MDRP/MIRP/MSIRP depend on it); PUSH args are the
        pushed values, as before."""
        rev = {}
        for name, code in OP.items():
            rev.setdefault(code, name)
        out, i = [], 0
        while i < len(data):
            b = data[i]; i += 1
            if 0xB0 <= b <= 0xB7:
                n = b - 0xB0 + 1
                if i + n > len(data): return None
                out.append(('PUSHB', list(data[i:i + n]))); i += n
            elif 0xB8 <= b <= 0xBF:
                n = b - 0xB8 + 1
                if i + 2 * n > len(data): return None
                out.append(('PUSHW', [int.from_bytes(
                    data[i + 2 * j:i + 2 * j + 2], 'big', signed=True)
                    for j in range(n)])); i += 2 * n
            elif b in (0x40, 0x41):
                if i >= len(data): return None
                n = data[i]; i += 1
                w = 1 if b == 0x40 else 2
                if i + w * n > len(data): return None
                if w == 1:
                    out.append(('NPUSHB', list(data[i:i + n])))
                else:
                    out.append(('NPUSHW', [int.from_bytes(
                        data[i + 2 * j:i + 2 * j + 2], 'big',
                        signed=True) for j in range(n)]))
                i += w * n
            elif 0xC0 <= b <= 0xDF:
                out.append(('MDRP', [b - 0xC0]))
            elif 0xE0 <= b <= 0xFF:
                out.append(('MIRP', [b - 0xE0]))
            elif 0x68 <= b <= 0x6B:
                out.append(('ROUND', [b - 0x68]))
            elif 0x6C <= b <= 0x6F:
                out.append(('NROUND', [b - 0x6C]))
            elif b in self._BYTE_EXTRA:
                out.append((self._BYTE_EXTRA[b], [b & 1]))
            elif b in (0x5D, 0x71, 0x72):
                out.append(('DELTAP1', []))
            elif b in (0x73, 0x74, 0x75):
                out.append(('DELTAC1', []))
            elif b in rev:
                name = rev[b]
                flag = []
                for suf in ('0', '1'):
                    if name.endswith(suf) and name[:-1] in self._ASM_EFFECT:
                        flag = [int(suf)]
                        name = name[:-1]
                out.append((name, flag))
            else:
                return None
        return out

    # Plain round-state setters (compiler31, matching
    # tsc._ROUND_MODES): ODD/EVEN fold only under a proven
    # mode (in-block setter, preceding block / gap
    # transition, or the proven context entry of
    # compiler38) and a non-tie operand.
    # SROUND/S45ROUND reset the known mode to unknown;
    # ROUND/NROUND never fold (engine compensation amount
    # is not fixed by the instruction-set prose).
    _ASM_ROUND_MODES = {'RTG': 'RTG', 'RTHG': 'RTHG',
                        'RTDG': 'RTDG', 'RUTG': 'RUTG',
                        'RDTG': 'RDTG', 'ROFF': 'ROFF'}

    @staticmethod
    def _asm_round_value(mode, v):
        # tsc._round_value と同一規則 (同点は None)。
        if mode == 'RTG':
            if v % 64 == 32: return None
            r = ((v + 32) // 64) * 64
        elif mode == 'RTHG':
            if v % 64 == 0: return None
            r = (v // 64) * 64 + 32
        elif mode == 'RTDG':
            if v % 32 == 16: return None
            r = ((v + 16) // 32) * 32
        elif mode == 'RUTG':
            r = -((-v) // 64) * 64
        elif mode == 'RDTG':
            r = (v // 64) * 64
        elif mode == 'ROFF':
            r = v
        else:
            return None
        return ((r + 2 ** 31) % 2 ** 32) - 2 ** 31

    @classmethod
    def _asm_interval(cls, name, x, y=None, round_mode=None):
        """Proven interval (lo, hi) of one asm result
        (compiler42; either end may be None = unproven).

        x is the operand interval (lo, hi); for a binary op
        y is the top-of-stack operand and x the one below
        it.  This extends the compiler41 upper-bound stack
        with lower bounds, so a value clamped on both sides
        (MAX(MIN(v, 5), 0) and the like) keeps a proven
        interval through ABS/NEG/ADD/SUB/MUL/DIV, and an
        interval that collapses to one point
        (MAX(MIN(v, 2), 2), MUL by 0, AND with 0, a
        comparison the intervals decide, ...) proves the
        exact value even though the operand is dynamic --
        including a ROUND/NROUND or SROUND-ODD result
        clamped to a single point, whose own value stays
        unproven.  Only rules that hold for every operand
        value, signed-32-bit wrap included, are used: an
        ADD/SUB interval needs the whole sum/difference
        range inside int32 (otherwise wrap can carry the
        result past either end), apart from the one-sided
        constant-sign rules of compiler41 and their lower
        mirrors; ABS/NEG prove nothing when the operand
        may be -2**31 (its negation wraps); MUL/DIV need
        an intermediate product inside int32, and the
        result is bracketed by floor/ceil of the exact
        F26Dot6 quotient range, so no rounding
        convention (nearest, truncating, floor or
        ceiling) can leave the interval.  compiler44:
        an ADD/SUB end proven on both operands, a MUL
        end attained at a corner of proven operand ends,
        and a DIV with a proven-sign divisor (the
        dividend interval itself proven) also prove
        their end when only the other end is unproven:
        the unproven end is read as the int32 extreme
        it cannot pass for the wrap/intermediate check
        only, and that implicit extreme is never itself
        claimed as an end (MPPEM itself still has no
        upper bound; the DIV far corner quotient has
        absolute value below 1 by the intermediate
        bound, so the end it determines is only the
        -1/0/1 sign end).
        ROUND/NROUND prove no interval (engine
        compensation is not fixed by the prose), and
        neither do the measurement reads here; the one
        proven measurement bound, MPPEM >= 0 (spec
        7.3.4 item 1 states ppem = MPPEM[] >= 0), is
        supplied by the caller for the 0-pop MPPEM
        result (compiler43).  MPS/GETINFO/GC/MD/RS/RCVT
        have no such stated bound and stay unproven.
        tsc._interval_fixed and the
        storage_plan copy carry the same rules for raw
        columns."""
        xlo, xhi = x
        wrap = lambda v: ((v + 2 ** 31) % 2 ** 32) - 2 ** 31
        single = lambda iv: iv[0] is not None and iv[0] == iv[1]
        nonzero = lambda iv: (iv[0] is not None and iv[0] > 0) \
            or (iv[1] is not None and iv[1] < 0)
        if y is None:
            if name in ('ODD', 'EVEN'):
                if single(x):
                    rv = cls._asm_round_value(
                        round_mode, xlo)
                    if rv is not None:
                        odd = (rv >> 6) & 1
                        v = int(odd if name == 'ODD'
                                else not odd)
                        return (v, v)
                return (0, 1)
            if name == 'NOT':
                if single(x) and xlo == 0:
                    return (1, 1)
                if nonzero(x):
                    return (0, 0)
                return (0, 1)
            if name == 'ABS':
                if single(x):
                    v = wrap(abs(xlo))
                    return (v, v)
                if xlo is not None and xlo >= 0:
                    return (xlo, xhi)
                if xlo is not None and xlo > -2 ** 31:
                    if xhi is not None and xhi <= 0:
                        return (-xhi, -xlo)
                    if xhi is not None:
                        return (0, max(-xlo, xhi))
                    return (0, None)
                return (None, None)
            if name == 'NEG':
                if single(x):
                    v = wrap(-xlo)
                    return (v, v)
                if xlo is not None and xlo > -2 ** 31:
                    return (-xhi if xhi is not None else None,
                            -xlo)
                return (None, None)
            if name == 'FLOOR':
                # compiler43: the upper end is floor64(xhi),
                # not xhi, so FLOOR of [64, 127] collapses
                # to the single point 64.
                return ((xlo >> 6) << 6
                        if xlo is not None else None,
                        (xhi >> 6) << 6
                        if xhi is not None else None)
            if name == 'CEILING':
                # compiler43: both ends are ceil64 of the
                # operand ends (CEILING of [65, 128] is the
                # single point 128), but only when no input
                # can overflow int32: ceil64(2**31 - 1) is
                # 2**31, outside the stack value range, and
                # whether a VM wraps or saturates there is
                # not fixed, so an interval that may reach
                # it proves neither end (the former rule
                # returned lo = 2**31 for a near-max input
                # and lo = ceil64(xlo) even with xhi
                # unproven, which an overflowing input
                # could leave below).
                if xhi is None or -((-xhi >> 6) << 6) \
                        > 2 ** 31 - 1:
                    return (None, None)
                return (-((-xlo >> 6) << 6)
                        if xlo is not None else None,
                        -((-xhi >> 6) << 6))
            return (None, None)
        ylo, yhi = y
        if name == 'MIN':
            his = [v for v in (xhi, yhi) if v is not None]
            return (min(xlo, ylo)
                    if xlo is not None and ylo is not None
                    else None,
                    min(his) if his else None)
        if name == 'MAX':
            los = [v for v in (xlo, ylo) if v is not None]
            return (max(los) if los else None,
                    max(xhi, yhi)
                    if xhi is not None and yhi is not None
                    else None)
        if name == 'ADD':
            # compiler44: a proven end on each operand
            # (xhi and yhi, or xlo and ylo) proves that
            # end of the sum when the whole sum range,
            # with an unproven end read as the int32
            # extreme it cannot pass, stays inside
            # int32, so no wrap can carry the result
            # past the claimed end.  The implicit
            # extreme itself is never claimed.  The
            # former rule needed both intervals or a
            # single constant operand, so e.g.
            # MIN(MPPEM, 5) + MIN(MPS, 0) (<= 5) had
            # no upper bound and its MAX(..., 0) Zone 0
            # point was counted as zero twilight.  The
            # single-constant rules are kept and merged
            # so no formerly proven end is lost.
            lo = hi = None
            if xlo is not None and ylo is not None \
                    and xlo + ylo >= -2 ** 31 \
                    and (xhi if xhi is not None
                         else 2 ** 31 - 1) \
                    + (yhi if yhi is not None
                       else 2 ** 31 - 1) <= 2 ** 31 - 1:
                lo = xlo + ylo
            if xhi is not None and yhi is not None \
                    and xhi + yhi <= 2 ** 31 - 1 \
                    and (xlo if xlo is not None
                         else -2 ** 31) \
                    + (ylo if ylo is not None
                       else -2 ** 31) >= -2 ** 31:
                hi = xhi + yhi
            for civ, oiv in ((x, y), (y, x)):
                if single(civ):
                    c = civ[0]
                    if c >= 0 and oiv[1] is not None \
                            and oiv[1] + c <= 2 ** 31 - 1:
                        v = oiv[1] + c
                        hi = v if hi is None else min(hi, v)
                    if c <= 0 and oiv[0] is not None \
                            and oiv[0] + c >= -2 ** 31:
                        v = oiv[0] + c
                        lo = v if lo is None else max(lo, v)
            return (lo, hi)
        if name == 'SUB':
            # compiler44: as for ADD, xhi - ylo (or
            # xlo - yhi) is proven when both ends are
            # proven and the whole difference range,
            # unproven ends read as int32 extremes,
            # stays inside int32.  The former rule
            # needed both intervals or a single
            # subtrahend, so 5 - MPPEM (<= 5, since
            # MPPEM >= 0) had no upper bound and its
            # MAX(..., 0) Zone 0 point was counted as
            # zero twilight, and MAX(5 - MPPEM, 5)
            # did not collapse to the single point 5.
            # The single-subtrahend rules are kept and
            # merged so no formerly proven end is lost.
            lo = hi = None
            if xlo is not None and yhi is not None \
                    and xlo - yhi >= -2 ** 31 \
                    and (xhi if xhi is not None
                         else 2 ** 31 - 1) \
                    - (ylo if ylo is not None
                       else -2 ** 31) <= 2 ** 31 - 1:
                lo = xlo - yhi
            if xhi is not None and ylo is not None \
                    and xhi - ylo <= 2 ** 31 - 1 \
                    and (xlo if xlo is not None
                         else -2 ** 31) \
                    - (yhi if yhi is not None
                       else 2 ** 31 - 1) >= -2 ** 31:
                hi = xhi - ylo
            if single(y):
                c = ylo
                if c <= 0 and xhi is not None \
                        and xhi - c <= 2 ** 31 - 1:
                    v = xhi - c
                    hi = v if hi is None else min(hi, v)
                if c >= 0 and xlo is not None \
                        and xlo - c >= -2 ** 31:
                    v = xlo - c
                    lo = v if lo is None else max(lo, v)
            return (lo, hi)
        if name in ('LT', 'LTEQ', 'GT', 'GTEQ', 'EQ', 'NEQ'):
            if name == 'LT':
                t = xhi is not None and ylo is not None \
                    and xhi < ylo
                f = xlo is not None and yhi is not None \
                    and xlo >= yhi
            elif name == 'LTEQ':
                t = xhi is not None and ylo is not None \
                    and xhi <= ylo
                f = xlo is not None and yhi is not None \
                    and xlo > yhi
            elif name == 'GT':
                t = xlo is not None and yhi is not None \
                    and xlo > yhi
                f = xhi is not None and ylo is not None \
                    and xhi <= ylo
            elif name == 'GTEQ':
                t = xlo is not None and yhi is not None \
                    and xlo >= yhi
                f = xhi is not None and ylo is not None \
                    and xhi < ylo
            elif name == 'EQ':
                t = single(x) and single(y) and xlo == ylo
                f = (xhi is not None and ylo is not None
                     and xhi < ylo) \
                    or (yhi is not None and xlo is not None
                        and yhi < xlo)
            else:
                t = (xhi is not None and ylo is not None
                     and xhi < ylo) \
                    or (yhi is not None and xlo is not None
                        and yhi < xlo)
                f = single(x) and single(y) and xlo == ylo
            if t:
                return (1, 1)
            if f:
                return (0, 0)
            return (0, 1)
        if name == 'AND':
            if (single(x) and xlo == 0) \
                    or (single(y) and ylo == 0):
                return (0, 0)
            if nonzero(x) and nonzero(y):
                return (1, 1)
            return (0, 1)
        if name == 'OR':
            if nonzero(x) or nonzero(y):
                return (1, 1)
            if single(x) and xlo == 0 \
                    and single(y) and ylo == 0:
                return (0, 0)
            return (0, 1)
        if name == 'MUL':
            if (single(x) and xlo == 0) \
                    or (single(y) and ylo == 0):
                return (0, 0)
            # compiler44: the product range is taken
            # over the operand rectangles with an
            # unproven end read as the int32 extreme
            # it cannot pass, for the intermediate
            # product check; an end of the result is
            # claimed only when the extreme product
            # is attained at a corner whose both
            # coordinates are proven operand ends, so
            # the implicit extreme's magnitude is
            # never claimed (MIN(MPPEM, 1) * MPPEM
            # proves lo = 0 but no upper bound, and
            # its MIN(..., 5) ABS Zone 0 point is now
            # counted; formerly both intervals had to
            # be proven and it counted as zero).
            xs = [(xlo, True) if xlo is not None
                  else (-2 ** 31, False),
                  (xhi, True) if xhi is not None
                  else (2 ** 31 - 1, False)]
            ys = [(ylo, True) if ylo is not None
                  else (-2 ** 31, False),
                  (yhi, True) if yhi is not None
                  else (2 ** 31 - 1, False)]
            corners = [(a * b, pa and pb)
                       for a, pa in xs for b, pb in ys]
            pmin = min(p for p, _pr in corners)
            pmax = max(p for p, _pr in corners)
            if abs(pmin) <= 2 ** 31 - 1 \
                    and abs(pmax) <= 2 ** 31 - 1:
                lo = pmin // 64 if any(
                    p == pmin and pr
                    for p, pr in corners) else None
                hi = -((-pmax) // 64) if any(
                    p == pmax and pr
                    for p, pr in corners) else None
                return (lo, hi)
            return (None, None)
        if name == 'DIV':
            if single(x) and xlo == 0 and nonzero(y):
                return (0, 0)
            # compiler44: the divisor needs only a
            # proven sign (ylo > 0 or yhi < 0); its
            # unproven far end is read as the int32
            # extreme it cannot pass for the quotient
            # range.  That far corner quotient has
            # absolute value below 1 (the numerator
            # is below 2**31 in absolute value by
            # the intermediate bound), so the end it
            # determines is only the -1/0/1 sign end,
            # never the implicit extreme's magnitude.
            # The dividend interval itself must still
            # be proven on both ends (an unproven end
            # could overflow x * 64).  Formerly both
            # intervals had to be proven, so e.g.
            # MIN(MPPEM, 5) / MAX(MPPEM, 1) (<= 320)
            # had no upper bound and its Zone 0
            # point was counted as zero twilight.
            if xlo is not None and xhi is not None \
                    and ((ylo is not None and ylo > 0)
                         or (yhi is not None
                             and yhi < 0)) \
                    and xlo >= -(2 ** 31 - 1) // 64 \
                    and xhi <= (2 ** 31 - 1) // 64:
                # Exact quotient range of (x * 64) / y over
                # the corners, as (num, den) with den > 0.
                corners = []
                for a in (xlo * 64, xhi * 64):
                    for b in (ylo if ylo is not None
                              else -2 ** 31,
                              yhi if yhi is not None
                              else 2 ** 31 - 1):
                        corners.append((a, b) if b > 0
                                       else (-a, -b))
                lo = min(n // d for n, d in corners)
                hi = max(-((-n) // d) for n, d in corners)
                if all(n % d == 0 for n, d in corners) \
                        and len({n // d
                                 for n, d in corners}) == 1:
                    v = corners[0][0] // corners[0][1]
                    return (v, v)
                return (lo, hi)
            return (None, None)
        return (None, None)

    def _asm_analyze(self, instrs, stack, loop_const, accesses=None,
                     unknown=None, zstate=None, rstate=None,
                     bounds=None, lowers=None,
                     depth_exact=False):
        """Abstract interpretation over [(name,args)].

        Stack elements are int constants or None (unknown);
        parallel bounds/lowers lists carry each element's
        proven upper/lower bound (int) or None (compiler41
        upper bounds for Zone 0 accounting, compiler42
        intervals: a two-sided clamp keeps its interval
        through ABS/NEG/ADD/SUB/MUL/DIV for Zone 0
        accounting, and an interval collapsed to one point
        proves the exact value for a loop/delta count, a
        CINDEX/MINDEX index, a zone register and an RP
        assignment -- but not for a WS[]/RS[] slot, which
        stays dynamic-slot classified so the E03 guard
        keeps applying instead of a TH116 reclassification
        of a form the guard already makes safe).
        Returns (stack, loop_const, known, underflow, peak,
        bounds, lowers, depth_exact).  depth_exact says the
        physical stack depth at entry is the tracked depth
        (compiler84; see Compiler.__init__), so DEPTH is
        that exact constant; otherwise DEPTH is only the
        interval [tracked depth, unproven], the tracked
        depth being a lower bound because the unproven
        entry residue below it is non-negative.  A CLEAR
        executed on every path restores exactness for the
        rest of the block; an unknown-effect instruction
        or an IF merge of unequal depths loses it.
        When accesses is a list, each WS[]/RS[] appends
        (kind, slot) with the statically known slot (int) or None
        for a dynamic/unknown slot, in analysis order;
        undecodable BYTE, FDEF/IDEF bodies and unknown CALL
        targets append unknown WS[] and RS[] (neither a write nor
        a read there can be excluded).
        Dynamic effects (SHP/IP/SHPIX loop count, DELTAP pair
        count, IF/ELSE merge) are resolved when operands are
        constant; otherwise known=False and a reason is appended
        to unknown (E09: the caller diagnoses TH115, except a
        Modify-profile absolute CALL/LOOPCALL, reason
        'modify-call', which the profile phase stops as TH073).
        Absolute CALL/LOOPCALL/FDEF/IDEF/ENDF, jumps, DEBUG and
        GETVARIATION are always unknown-effect: their destination
        signature / control flow is not source-determinable."""
        def unk(reason):
            if unknown is not None:
                unknown.append(reason)
        stack = list(stack); known = True; under = False
        peak = len(stack)
        bounds = list(bounds) if bounds is not None else \
            [v if isinstance(v, int) else None for v in stack]
        if len(bounds) != len(stack):
            bounds = [None] * len(stack)
        lowers = list(lowers) if lowers is not None else \
            [v if isinstance(v, int) else None for v in stack]
        if len(lowers) != len(stack):
            lowers = [None] * len(stack)
        popped_bounds = []
        popped_lowers = []
        # Zone registers for the twilight (Zone 0) requirement,
        # TH109 (spec 3.2.2): zstate['zp'] is [ZP0, ZP1, ZP2]
        # (int or None when not statically known; default 1) and
        # zstate['zone0'] collects required twilight point counts
        # (referenced Zone 0 point index + 1).
        zp = zstate['zp'] if zstate is not None else [1, 1, 1]
        # Reference-point registers RP0/RP1/RP2 (compiler40,
        # spec 5.2 items 2-3): zstate['rp'] carries the proven
        # entry values in and the exit values out, like zp.
        # A component is a constant, ('iv', lower, bound)
        # with either proven interval end (compiler41 upper
        # end, compiler78 lower end too), or None when
        # neither end is proven (an unknown glyph entry RP).
        rp = zstate['rp'] if zstate is not None \
            and 'rp' in zstate else [None, None, None]
        if zstate is not None:
            zstate['rp'] = rp
        # Proven round mode within this block (compiler31);
        # rstate['mode'] carries it in/out like zstate['zp'].
        round_mode = rstate['mode'] if rstate is not None else None

        def zone0_ref(zone, point, bound=None, lower=None,
                      entry_rp=False,
                      zone0_lower_unproven=False):
            # compiler30: an unknown zone register (dynamic SZP
            # value, or an entry state that could not be proven
            # across asm blocks / control flow) cannot exclude
            # Zone 0, so the twilight requirement is counted
            # (over-counting is the safe direction for TH109
            # accounting; under-counting leaves Zone 0 points
            # unallocated).  compiler41: a dynamic point number
            # with a proven upper bound (MIN clamp, comparison
            # result, IF join of constants, ...) is counted at
            # that bound, so every non-negative value it can
            # take is allocated; the former analysis accepted
            # e.g. MIN(MPPEM, 5) as a Zone 0 point with zero
            # twilight points.  compiler76: a bound-only
            # requirement is no longer capped at the 65,535
            # allocation maximum (the compiler41 residual:
            # MIN(MPPEM, 65535) was allocated 65,535 points,
            # indices 0..65,534, and a runtime value of
            # 65,535 still accessed an unallocated Zone 0
            # point, while the constant 65,535 was TH109).
            # The uncapped bound+1 requirement flows into
            # resource_stage exactly like a constant point's,
            # so a proven bound over 65,534 stops the
            # reachable prep/glyph/function forms as TH109,
            # the existing twilight allocation diagnostic
            # (a dead function's asm does not count, as for
            # the constant requirement; TH116 still outranks
            # it in the resource phase).  This is the
            # compiler75 CVT-cap boundary on the Zone 0 side:
            # only a reference proven inside the allocatable
            # range passes.  compiler77 closes the remaining
            # direct-reference gap (the compiler74 CVT boundary
            # on the Zone 0 side): a negative constant, a lower
            # end below / not proven at 0 (MIN(MPS, 5) was
            # counted at 6 points while a negative runtime
            # value still accessed an unallocated point), or an
            # unproven upper end (MPPEM itself was accepted
            # with zero twilight points) cannot be covered by
            # any allocation, so a direct reference is recorded
            # in zstate['zone0_bad'] (when the caller collects
            # it: stab_asm_stage) and resource_stage stops the
            # reachable ones as TH109, the existing twilight
            # allocation diagnostic.  A proven upper bound is
            # still counted at bound+1 even when the lower end
            # is unproven, so a bound over 65,534 keeps the
            # compiler76 TH109 through the requirement itself.
            # Modify source asm records the same way (unlike
            # cvt_ref): the twilight allocation is this
            # program's own there too, and a constant point
            # over 65,534 already stops Modify as TH109.
            # compiler78 closes the indirect RP form of the
            # same gap: the RP component now carries its
            # proven interval, so an RP reference through
            # SHP/IP/ALIGNRP/MDRP/MIRP/MSIRP/SHC/SHZ whose
            # RP is unknown (glyph entry, a one-branch SRP
            # join), negative, unbounded, or lower-unproven
            # records and stops exactly like a direct point,
            # while a proven [0, bound] RP (MIN clamp, IF
            # join of non-negative constants, prep/fn entry
            # or reset 0) counts bound+1 as before.
            # compiler81 closes the glyph-zone side of the
            # same gap for direct references, and compiler82
            # closes its indirect RP form (as the Zone 0
            # direct form, compiler77, preceded its RP form,
            # compiler78): a reference whose zone register is
            # proven 1, or unknown (so it may be 1), is also
            # recorded with its proven interval and zone in
            # zstate['point_refs'] (when the caller collects
            # it: stab_asm_stage), and resource_stage stops
            # the ones it cannot prove inside
            # [0, outline points + 4 phantom points) of
            # every reaching context (no glyph-zone point
            # in prep; an unknown zone must fit both zones)
            # as TH025, the existing index-out-of-bounds
            # diagnostic.  Formerly a constant 100 / -1, an
            # unbounded MPPEM, or a lower-unproven
            # MIN(MPS, 7) under the default ZP=1 was
            # accepted and emitted for a four-point glyph,
            # prep accepted a glyph-zone point 0 with
            # no glyph loaded, and an RP set to 8 / 100 / -1
            # / an unbounded or lower-unproven value was
            # accepted through SHP/IP/ALIGNRP/MDRP/MIRP/
            # MSIRP/SHC/SHZ under a glyph-zone register.
            # Direct references (popped points, loop points
            # and DELTAP points) and indirect RP references
            # (zone0_rp_ref below, carrying the RP
            # component's proven interval) both record here,
            # except a proven-entry RP the program has not
            # set (entry_rp='proven'): a glyph entry RP
            # there is a valid point of that glyph, set by
            # the generated phases or still the initial 0,
            # and the interval framework cannot prove which,
            # so it is not diagnosed under a glyph-zone
            # register (under a twilight register it is
            # still unproven, compiler78).  compiler83: an
            # unproven-entry RP (entry_rp='unknown', a glyph
            # context over kept Modify code with no GS_INIT
            # / restore intervening) records as an unproven
            # interval under a register proven 1, so it
            # stops as TH025 like a set-but-unproven RP;
            # formerly it was accepted and emitted although
            # the kept prep could leave it at 100 for a
            # 16-point glyph.  Under an unknown register it
            # keeps the compiler78 TH109 below instead of
            # also recording here, so that boundary's
            # diagnostic does not change.  A proven Zone 0
            # register records nothing here (the twilight
            # accounting below owns it), and Modify source
            # asm records the same way (as contour_ref):
            # the emitted point reference is this program's
            # own there too, against the input glyph's
            # point count.
            if zstate is None:
                return
            if entry_rp != 'proven' \
                    and (zp[zone] == 1
                         or (zp[zone] is None
                             and entry_rp != 'unknown')) \
                    and 'point_refs' in zstate:
                if entry_rp == 'unknown':
                    lo = hi = None
                else:
                    lo = point if isinstance(point, int) \
                        else lower
                    hi = point if isinstance(point, int) \
                        else bound
                zstate['point_refs'].append(
                    (lo, hi, zp[zone]))
            if zp[zone] not in (0, None):
                return
            if isinstance(point, int):
                if point >= 0:
                    zstate['zone0'].append(point + 1)
                    return
            elif isinstance(bound, int) and bound >= 0:
                zstate['zone0'].append(bound + 1)
                if isinstance(lower, int) and lower >= 0 \
                        and not zone0_lower_unproven:
                    return
            if 'zone0_bad' in zstate:
                zstate['zone0_bad'].append((point, lower, bound))

        def zone0_rp_ref(zone, rp_index):
            # Indirect reference through RP0/RP1/RP2 (spec 5.2
            # item 3, compiler40): counted at the proven
            # upper bound (compiler41) and, since compiler78,
            # recorded as unproven when the RP interval is
            # not proven inside [0, 65534], exactly like a
            # direct point.  Since compiler82 the same
            # interval is also recorded for the glyph-zone
            # check in zone0_ref, so an RP that cannot be
            # proven inside the reaching context's glyph
            # points stops as TH025, like a direct point
            # (compiler81).  compiler83: the entry value is
            # split by provenance -- None is the
            # proven-entry value (not diagnosed under a
            # glyph-zone register), while an unproven-entry
            # component (_rp_entry_unknown) records there
            # as unproven; both stay unproven under a
            # twilight / unknown register (compiler78).
            v = rp[rp_index]
            zone0_ref(zone, v if isinstance(v, int) else None,
                      self._rp_bound(v), self._rp_lower(v),
                      entry_rp='proven' if v is None else
                      'unknown' if self._rp_entry_unknown(v)
                      else False,
                      zone0_lower_unproven=
                      isinstance(v, tuple)
                      and (len(v) == 4
                           or v == self._RP_ENTRY_UNKNOWN))
        def zone_ref(value, bound=None, lower=None):
            # Zone-number operand (compiler79): SZP0/SZP1/
            # SZP2/SZPS pop the zone to point at and SHZ pops
            # the zone to shift; the only zones are 0
            # (twilight) and 1 (glyph), and any other SZP
            # value is an error in the instruction set.
            # Formerly an unproven operand merely made the
            # tracked ZP register unknown, so a constant 2
            # or -1, an unbounded MPPEM, a lower-unproven
            # MIN(MPS, 1), or a GC/RCVT result was accepted
            # and emitted (counting later references as
            # twilight does not cover the invalid zone
            # selection itself), and SHZ with zone 2/-1/
            # MPPEM was likewise accepted.  An operand
            # whose interval is proven inside [0, 1] (a
            # constant 0/1, MIN(MPPEM, 1), a clamp, a
            # comparison result, an IF join of 0/1) passes
            # exactly as before -- which zone it is stays
            # unknown unless the value itself is proven,
            # so later references keep counting as
            # twilight.  Anything else is recorded in
            # zstate['zone_bad'] (when the caller collects
            # it: stab_asm_stage) and resource_stage stops
            # the reachable ones as TH109, the existing
            # zone/twilight diagnostic.  Modify source asm
            # records the same way (as zone0_ref): the
            # emitted zone selection is this program's own
            # there too.
            if zstate is None or 'zone_bad' not in zstate:
                return
            if isinstance(lower, int) and lower >= 0 \
                    and isinstance(bound, int) and bound <= 1:
                return
            zstate['zone_bad'].append((value, lower, bound))
        def contour_ref(bound=None, lower=None):
            # SHC contour number (compiler80): SHC pops the
            # contour to shift in the zone ZP2 points at.
            # The valid range depends on that zone and on
            # the execution context -- contour 0 only in
            # the twilight zone, [0, contour_count) in the
            # glyph zone, no glyph contour in prep -- which
            # this analysis does not know (a function's
            # callers decide its glyph), so every SHC is
            # recorded with its proven interval and the
            # proven ZP2 (0, 1, or None) and resource_stage
            # stops the ones it cannot prove inside the
            # range of every reaching context as TH108,
            # the existing contour index diagnostic.
            # Formerly the popped contour number was not
            # checked at all (compiler79 left it as a
            # residual), so a constant 100 / -1, an
            # unbounded MPPEM, a lower-unproven
            # MIN(MPS, 0), or contour 1 under ZP2=0 was
            # accepted and emitted.  Modify source asm
            # records the same way (as zone_ref): the
            # emitted contour reference is this program's
            # own there too, against the input glyph's
            # contour count.
            if zstate is None or 'contour_refs' not in zstate:
                return
            zstate['contour_refs'].append((lower, bound, zp[2]))
        def cvt_ref(index, bound=None, lower=None):
            # CVT index reference (compiler46): RCVT/WCVTP/
            # WCVTF/MIAP/MIRP/DELTAC pop a CVT index, and the
            # emitted cvt table must cover it, exactly as a
            # Zone 0 point must be covered by maxTwilightPoints
            # (compiler40/41).  Formerly only token entries
            # were emitted, so a constant RCVT[100] with no
            # tokens was accepted into a font with no cvt
            # table and the VM read/wrote out of range.  A
            # constant (or interval-singleton) index counts
            # index+1 entries (over 65,535 is TH105 in
            # resource_stage); a dynamic index whose interval
            # is proven inside [0, bound] counts bound+1
            # entries.  compiler75: a proven bound over
            # 65,534 needs over 65,535 entries, which no cvt
            # table can hold, so it is no longer capped at
            # the 65,535 allocation maximum (the compiler46
            # residual: MIN(MPPEM, 65535) was padded to
            # 65,535 entries and a runtime value of 65,535
            # still read/wrote out of range, while the
            # constant 65,535 was TH105).  It joins the
            # unproven forms below as a recorded cvt_bad
            # reference and resource_stage stops the
            # reachable ones as TH105.  (compiler76 removes
            # the analogous Zone 0 twilight cap in
            # zone0_ref, as TH109.)
            # compiler74: the lower end matters too.  The
            # former rule counted any proven upper bound, so
            # MIN(MPS, 5) / 5 - MPPEM were padded to 6 entries
            # while a negative runtime value still read/wrote
            # out of range, and a negative constant or an
            # unbounded index (MPPEM itself) was accepted with
            # no cvt table at all.  An index that cannot be
            # proven inside [0, 65534] (compiler75 adds the
            # allocation maximum to the compiler74 finite
            # upper bound) cannot be covered by padding;
            # it is recorded in zstate['cvt_bad'] (when the
            # caller collects it:
            # stab_asm_stage) and resource_stage stops the
            # reachable ones as TH105, the existing CVT
            # allocation diagnostic.  This is the compiler73
            # interval-proof boundary on the Standalone side:
            # only a proven reference passes, with the padding
            # allocation in place of a fixed output count.
            # Modify validation (asm_call_unknown) does not
            # count or record: there the absolute CVT
            # reference is stopped as TH073 by the profile /
            # generation phase, and the existing font's
            # BaseCVT is not this program's allocation.
            if zstate is None or self.asm_call_unknown:
                return
            if isinstance(index, int):
                if index >= 0:
                    zstate.setdefault('cvt', []).append(index + 1)
                    return
            elif isinstance(lower, int) and lower >= 0 \
                    and isinstance(bound, int) \
                    and 0 <= bound <= 65534:
                zstate.setdefault('cvt', []).append(bound + 1)
                return
            if 'cvt_bad' in zstate:
                zstate['cvt_bad'].append((index, lower, bound))
        def pop(n=1):
            nonlocal under, popped_bounds, popped_lowers
            vals = []; popped_bounds = []; popped_lowers = []
            for _ in range(n):
                if stack:
                    vals.append(stack.pop())
                    popped_bounds.append(bounds.pop())
                    popped_lowers.append(lowers.pop())
                else:
                    under = True; vals.append(None)
                    popped_bounds.append(None)
                    popped_lowers.append(None)
            return vals
        def push(v, bound=None, lower=None):
            nonlocal peak
            stack.append(v)
            bounds.append(bound if bound is not None else
                          v if isinstance(v, int) else None)
            lowers.append(lower if lower is not None else
                          v if isinstance(v, int) else None)
            peak = max(peak, len(stack))
        def effval(v, lo, hi):
            # Exact value of a popped operand: its constant,
            # or a proven interval collapsed to one point
            # (compiler42).  WS[]/RS[] slots deliberately do
            # not use this (see the docstring).
            if isinstance(v, int):
                return v
            return lo if lo is not None and lo == hi else None
        i = 0
        while i < len(instrs):
            name, args = instrs[i]; i += 1
            # Opcode flag (compiler40): args[0] for non-PUSH
            # instructions, or the 0/1 name suffix of a BYTE
            # decoding that did not separate it.
            flag = args[0] if args and name not in (
                'PUSHB', 'PUSHW', 'NPUSHB', 'NPUSHW') else None
            if name[-1:] in ('0', '1') and name[:-1] in (
                    'SHP', 'MDAP', 'MIAP', 'GC', 'MD', 'IUP',
                    'SVTCA', 'SPVTCA', 'SFVTCA', 'MSIRP',
                    'ROUND', 'NROUND'):
                if flag is None:
                    flag = int(name[-1])
                name = name[:-1]
            if name in ('PUSHB', 'PUSHW', 'NPUSHB', 'NPUSHW'):
                for a in args: push(a)
                continue
            if name == 'BYTE_UNKNOWN':
                known = False; unk('byte-undecodable')
                if accesses is not None:
                    accesses += [('WS', None), ('RS', None)]
                continue
            if name in ('FDEF', 'IDEF'):
                known = False; unk('fdef')
                if accesses is not None:
                    accesses += [('WS', None), ('RS', None)]
                pop(1)
                depth = 1
                while i < len(instrs) and depth:
                    if instrs[i][0] in ('FDEF', 'IDEF'): depth += 1
                    elif instrs[i][0] == 'ENDF': depth -= 1
                    i += 1
                continue
            if name == 'IF':
                pop(1)
                # split then/else at matching ELSE/EIF
                depth, j, else_at = 1, i, None
                while j < len(instrs):
                    if instrs[j][0] == 'IF': depth += 1
                    elif instrs[j][0] == 'EIF':
                        depth -= 1
                        if depth == 0: break
                    elif instrs[j][0] == 'ELSE' and depth == 1:
                        else_at = j
                    j += 1
                if j >= len(instrs):
                    known = False; unk('if-unmatched'); break
                then = instrs[i:else_at if else_at is not None else j]
                els = instrs[else_at + 1:j] if else_at is not None else []
                z1 = {'zp': list(zp), 'rp': list(rp),
                      'zone0': zstate['zone0'],
                      'cvt': zstate.setdefault('cvt', [])} \
                    if zstate is not None else None
                z2 = {'zp': list(zp), 'rp': list(rp),
                      'zone0': zstate['zone0'],
                      'cvt': zstate['cvt']} \
                    if zstate is not None else None
                if zstate is not None and 'cvt_bad' in zstate:
                    # Both branches share the unproven-index
                    # collection (compiler74), as they share
                    # the requirement list: a bad index in
                    # either branch is reachable.
                    z1['cvt_bad'] = zstate['cvt_bad']
                    z2['cvt_bad'] = zstate['cvt_bad']
                if zstate is not None and 'zone0_bad' in zstate:
                    # Same sharing for unproven direct Zone 0
                    # points (compiler77).
                    z1['zone0_bad'] = zstate['zone0_bad']
                    z2['zone0_bad'] = zstate['zone0_bad']
                if zstate is not None and 'zone_bad' in zstate:
                    # Same sharing for unproven zone-number
                    # operands (compiler79).
                    z1['zone_bad'] = zstate['zone_bad']
                    z2['zone_bad'] = zstate['zone_bad']
                if zstate is not None \
                        and 'contour_refs' in zstate:
                    # Same sharing for SHC contour numbers
                    # (compiler80); each branch records its
                    # own proven ZP2 with the reference.
                    z1['contour_refs'] = zstate['contour_refs']
                    z2['contour_refs'] = zstate['contour_refs']
                if zstate is not None \
                        and 'point_refs' in zstate:
                    # Same sharing for glyph-zone point
                    # numbers (compiler81); each branch
                    # records its own proven zone with the
                    # reference.
                    z1['point_refs'] = zstate['point_refs']
                    z2['point_refs'] = zstate['point_refs']
                r1 = {'mode': round_mode}
                r2 = {'mode': round_mode}
                s1, l1, k1, u1, p1, b1, lo1, d1 = \
                    self._asm_analyze(
                        then, stack, loop_const, accesses,
                        unknown, z1, r1, bounds, lowers,
                        depth_exact=depth_exact)
                s2, l2, k2, u2, p2, b2, lo2, d2 = \
                    self._asm_analyze(
                        els, stack, loop_const, accesses,
                        unknown, z2, r2, bounds, lowers,
                        depth_exact=depth_exact)
                depth_exact = d1 and d2
                round_mode = r1['mode'] \
                    if r1['mode'] == r2['mode'] else None
                if zstate is not None:
                    for q in range(3):
                        zp[q] = z1['zp'][q] \
                            if z1['zp'][q] == z2['zp'][q] else None
                        rp[q] = self._rp_join(z1['rp'][q],
                                              z2['rp'][q])
                known = known and k1 and k2
                under = under or u1 or u2
                peak = max(peak, p1, p2)
                if len(s1) != len(s2):
                    known = False; unk('if-merge-mismatch')
                    depth_exact = False
                    stack = [None] * max(len(s1), len(s2))
                    bounds = [None] * len(stack)
                    lowers = [None] * len(stack)
                else:
                    stack = [a if a == b else None
                             for a, b in zip(s1, s2)]
                    # compiler41: the join of two proven upper
                    # bounds is their maximum (e.g. 5 in one
                    # branch, 7 in the other bounds the merged
                    # point number by 7); compiler42 joins
                    # lower bounds by their minimum, so two
                    # branches clamping to [0, 5] / [0, 7]
                    # merge to [0, 7] and branches both
                    # proving one point merge to that point.
                    bounds = [max(x, y) if isinstance(x, int)
                              and isinstance(y, int) else None
                              for x, y in zip(b1, b2)]
                    lowers = [min(x, y) if isinstance(x, int)
                              and isinstance(y, int) else None
                              for x, y in zip(lo1, lo2)]
                loop_const = l1 if l1 == l2 else None
                i = j + 1
                continue
            if name in ('ELSE', 'EIF', 'ENDF', 'DEBUG',
                        'GETVARIATION'):
                known = False; unk(name.lower() + '-unknown')
                continue
            if name == 'CLEAR':
                stack = []; bounds = []; lowers = []
                depth_exact = True; continue
            if name == 'SLOOP':
                v = effval(pop(1)[0], popped_lowers[0],
                        popped_bounds[0])
                loop_const = v if isinstance(v, int) and v >= 1 else None
                continue
            if name in ('SHP', 'IP', 'ALIGNRP', 'FLIPPT', 'SHPIX'):
                # SHPIX pops loop point numbers plus the
                # displacement; the others pop loop point numbers.
                # The popped points are in ZP2 for SHP/IP/SHPIX,
                # ZP1 for ALIGNRP and ZP0 for FLIPPT (spec 5.2
                # item 3; compiler40 -- the former uniform ZP2
                # both missed ALIGNRP/FLIPPT Zone 0 references
                # and over-counted them under SZP2=0).  SHC/SHZ
                # are not loop consumers: they pop one contour/
                # zone number via the fixed-effect path below
                # and leave loop unchanged (compiler29).
                # Indirect RP references (spec 5.2 item 3):
                # SHP[1] uses RP1 in ZP0, SHP[0] RP2 in ZP1,
                # IP both, ALIGNRP RP0 in ZP0; an unknown SHP
                # flag counts both (over-counting is safe).
                if name == 'SHP':
                    if flag != 0:
                        zone0_rp_ref(0, 1)
                    if flag != 1:
                        zone0_rp_ref(1, 2)
                elif name == 'IP':
                    zone0_rp_ref(0, 1)
                    zone0_rp_ref(1, 2)
                elif name == 'ALIGNRP':
                    zone0_rp_ref(0, 0)
                if loop_const is None:
                    known = False; unk('loop-count')
                    depth_exact = False
                else:
                    vals = pop(loop_const
                               + (1 if name == 'SHPIX' else 0))
                    bvals = popped_bounds
                    lvals = popped_lowers
                    pts = vals[1:] if name == 'SHPIX' else vals
                    bpts = bvals[1:] if name == 'SHPIX' else bvals
                    lpts = lvals[1:] if name == 'SHPIX' else lvals
                    zone = {'ALIGNRP': 1, 'FLIPPT': 0}.get(name, 2)
                    for pt, bpt, lpt in zip(pts, bpts, lpts):
                        zone0_ref(zone, effval(pt, lpt, bpt),
                                  bpt, lpt)
                loop_const = 1
                continue
            if name.startswith(('DELTAP', 'DELTAC')):
                v = effval(pop(1)[0], popped_lowers[0],
                        popped_bounds[0])
                if isinstance(v, int) and v >= 0:
                    vals = pop(2 * v)
                    if name.startswith('DELTAC'):
                        # Pairs are pushed (arg_i, cvt_i), so
                        # the pop order is cvt, arg, cvt, arg
                        # and cvt_i is a CVT index reference
                        # (compiler46), not a point.
                        for ci, bci, lci in zip(
                                vals[0::2],
                                popped_bounds[0::2],
                                popped_lowers[0::2]):
                            cvt_ref(effval(ci, lci, bci), bci, lci)
                    if name.startswith('DELTAP'):
                        # Pairs are pushed (arg_i, pt_i), so
                        # the pop order is pt, arg, pt, arg...
                        # and pt_i is in ZP0 (spec 5.2 item 3,
                        # compiler40).  DELTAC pairs are CVT
                        # indices, not points.
                        for pt, bpt, lpt in zip(
                                vals[0::2],
                                popped_bounds[0::2],
                                popped_lowers[0::2]):
                            zone0_ref(0, effval(pt, lpt, bpt),
                                      bpt, lpt)
                else:
                    known = False; unk('delta-count')
                    depth_exact = False
                continue
            if name in ('CALL', 'LOOPCALL'):
                pop(1)
                if name == 'LOOPCALL':
                    pop(1)
                # Absolute Function ID: the destination signature
                # is not source-determinable (user/helper ID
                # allocation is compiler-internal; under Modify
                # existing FDEFs occupy the low IDs), so the
                # effect is unknown in both profiles.  Standalone
                # diagnoses TH115; Modify stops it as TH073.
                known = False
                unk('modify-call' if self.asm_call_unknown
                    else 'absolute-call')
                if accesses is not None:
                    accesses += [('WS', None), ('RS', None)]
                continue
            if name in ('JMPR', 'JROT', 'JROF'):
                pop(1 if name == 'JMPR' else 2)
                known = False; unk('jump')
                depth_exact = False
                continue
            if name == 'DEPTH':
                if depth_exact:
                    push(len(stack))
                else:
                    # compiler84: the caller / kept-prefix
                    # residue below the tracked stack is
                    # unproven, so only the lower bound is.
                    push(None, None, len(stack))
                continue
            if name == 'DUP':
                v = pop(1)[0]
                bv, lv = popped_bounds[0], popped_lowers[0]
                push(v, bv, lv); push(v, bv, lv); continue
            if name == 'SWAP':
                a, b = pop(2)
                ba, bb = popped_bounds
                la, lb = popped_lowers
                push(a, ba, la); push(b, bb, lb); continue
            if name == 'ROLL':
                a, b, c = pop(3)
                ba, bb, bc = popped_bounds
                la, lb, lc = popped_lowers
                push(b, bb, lb); push(a, ba, la)
                push(c, bc, lc); continue
            if name == 'CINDEX':
                idx = effval(pop(1)[0], popped_lowers[0],
                          popped_bounds[0])
                if isinstance(idx, int) and 1 <= idx <= len(stack):
                    push(stack[-idx], bounds[-idx],
                         lowers[-idx])
                else:
                    if isinstance(idx, int): under = True
                    else: known = False; unk('cindex-dynamic')
                    push(None)
                continue
            if name == 'MINDEX':
                idx = effval(pop(1)[0], popped_lowers[0],
                          popped_bounds[0])
                if isinstance(idx, int) and 1 <= idx <= len(stack):
                    stack.append(stack.pop(-idx))
                    bounds.append(bounds.pop(-idx))
                    lowers.append(lowers.pop(-idx))
                else:
                    if isinstance(idx, int): under = True
                    else: known = False; unk('mindex-dynamic')
                    stack = [None] * len(stack)
                    bounds = [None] * len(bounds)
                    lowers = [None] * len(lowers)
                continue
            eff = self._ASM_EFFECT.get(name)
            if eff is None:
                known = False; unk('unknown-opcode'); continue
            pops, pushes = eff
            if name in ('WS', 'RS'):
                # E03 generation-time guard (spec 5.5.1): a
                # dynamic-slot access is rewritten with a
                # canonical guard whose accounted peak is
                # depth_before + 5 (WS) / + 3 (RS), depth_before
                # including the slot (and value for WS).
                slot = stack[-2] if name == 'WS' and len(stack) >= 2 \
                    else stack[-1] if name == 'RS' and stack else None
                if slot is None:
                    peak = max(peak, len(stack)
                               + (5 if name == 'WS' else 3))
            vals = pop(pops)
            bvals = popped_bounds
            lvals = popped_lowers
            if name in ('SZP0', 'SZP1', 'SZP2', 'SZPS'):
                # The popped zone number itself must be
                # proven inside [0, 1] (compiler79); an
                # unproven-but-valid interval (MIN(MPPEM, 1))
                # still leaves the register unknown below.
                if vals:
                    zone_ref(effval(vals[0], lvals[0],
                                    bvals[0]),
                             bvals[0], lvals[0])
                v = effval(vals[0], lvals[0], bvals[0]) \
                    if vals else None
                v = v if v in (0, 1) else None
                if name == 'SZPS':
                    zp[0] = zp[1] = zp[2] = v
                else:
                    zp[int(name[-1])] = v
            if name in self._ASM_ROUND_MODES:
                round_mode = self._ASM_ROUND_MODES[name]
            elif name in ('SROUND', 'S45ROUND'):
                round_mode = None
            # Zone 0 direct references (spec 5.2 item 3,
            # compiler40): (vals index, zone register) per
            # popped point operand, vals[0] being the first
            # pop.  The former table covered only MDAP/MIAP/
            # UTP/MDRP/MIRP/MSIRP, so a constant Zone 0 point
            # under GC/SCFS/FLIPRGON/FLIPRGOFF/ALIGNPTS/MD/
            # SPVTL/SFVTL/SDPVTL/ISECT was accepted with the
            # twilight requirement uncounted (and maxp wrote
            # 0; see fullfont).  Two-operand point forms stack
            # [point, cvt/distance/value], so the point is
            # vals[1]; MD/SPVTL/SFVTL/SDPVTL pop the ZP1/ZP2
            # point first and the ZP0/ZP1 point second, per
            # the spec table's pop order.  ISECT pops the
            # line-B endpoints (ZP0), the line-A endpoints
            # (ZP1) and the moved point (ZP2).
            _pt_zone = {
                'MDAP': ((0, 0),), 'UTP': ((0, 0),),
                'MIAP': ((1, 0),), 'MDRP': ((0, 1),),
                'MIRP': ((1, 1),), 'MSIRP': ((1, 1),),
                'GC': ((0, 2),), 'SCFS': ((1, 2),),
                'FLIPRGON': ((0, 0), (1, 0)),
                'FLIPRGOFF': ((0, 0), (1, 0)),
                'ALIGNPTS': ((0, 0), (1, 1)),
                'MD': ((0, 1), (1, 0)),
                'SPVTL': ((0, 2), (1, 1)),
                'SFVTL': ((0, 2), (1, 1)),
                'SDPVTL': ((0, 2), (1, 1)),
                'ISECT': ((0, 0), (1, 0), (2, 1), (3, 1),
                          (4, 2)),
            }
            for vi, zone in _pt_zone.get(name, ()):
                if vi < len(vals):
                    zone0_ref(zone,
                              effval(vals[vi], lvals[vi],
                                     bvals[vi]),
                              bvals[vi], lvals[vi])
            # CVT index references (compiler46): vals index of
            # the popped CVT index.  RCVT pops the index;
            # WCVTP/WCVTF stack [index, value] so the index
            # is the second pop; MIAP/MIRP stack [point, cvt]
            # so the index is the first pop (the point is
            # vals[1] in _pt_zone above).
            _cvt_idx = {'RCVT': 0, 'WCVTP': 1, 'WCVTF': 1,
                        'MIAP': 0, 'MIRP': 0}
            if name in _cvt_idx:
                vi = _cvt_idx[name]
                if vi < len(vals):
                    cvt_ref(effval(vals[vi], lvals[vi],
                                   bvals[vi]),
                            bvals[vi], lvals[vi])
            # Indirect RP references (spec 5.2 item 3):
            # MDRP/MIRP/MSIRP read RP0 in ZP0; SHC/SHZ read
            # RP1 in ZP0 under flag 1 and RP2 in ZP1 under
            # flag 0 (their popped contour/zone number is
            # not a point index); an unknown flag counts both.
            if name in ('MDRP', 'MIRP', 'MSIRP'):
                zone0_rp_ref(0, 0)
            elif name in ('SHC', 'SHZ'):
                if flag != 0:
                    zone0_rp_ref(0, 1)
                if flag != 1:
                    zone0_rp_ref(1, 2)
                if name == 'SHZ' and vals:
                    # The popped zone to shift must likewise
                    # be proven inside [0, 1] (compiler79).
                    zone_ref(effval(vals[0], lvals[0],
                                    bvals[0]),
                             bvals[0], lvals[0])
                if name == 'SHC' and vals:
                    # The popped contour number is recorded
                    # with its interval and the proven ZP2
                    # for the context-dependent range check
                    # in resource_stage (compiler80).
                    contour_ref(bvals[0], lvals[0])
            # RP updates (spec 5.2 item 2): SRP0/1/2 assign,
            # MDAP/MIAP set RP0=RP1=point, MDRP/MIRP/MSIRP set
            # RP1=old RP0 and RP2=point, and RP0=point only
            # under MDRP/MIRP flag bit 4 or MSIRP[1]; an
            # unknown flag joins the two RP0 outcomes.  A
            # dynamic point keeps its proven interval in the
            # RP component (compiler41 upper end, compiler78
            # lower end too); a point whose interval
            # collapses to one value is the exact RP
            # constant (compiler42).
            if name in ('SRP0', 'SRP1', 'SRP2'):
                rp[int(name[-1])] = self._rp_repr(
                    effval(vals[0], lvals[0], bvals[0])
                    if vals else None,
                    bvals[0] if bvals else None,
                    lvals[0] if lvals else None)
            elif name in ('MDAP', 'MIAP'):
                vi = 0 if name == 'MDAP' else 1
                rp[0] = rp[1] = self._rp_repr(
                    effval(vals[vi], lvals[vi], bvals[vi])
                    if vi < len(vals) else None,
                    bvals[vi] if vi < len(bvals) else None,
                    lvals[vi] if vi < len(lvals) else None)
            elif name in ('MDRP', 'MIRP', 'MSIRP'):
                vi = 0 if name == 'MDRP' else 1
                pt = self._rp_repr(
                    effval(vals[vi], lvals[vi], bvals[vi])
                    if vi < len(vals) else None,
                    bvals[vi] if vi < len(bvals) else None,
                    lvals[vi] if vi < len(lvals) else None)
                old_rp0 = rp[0]
                rp[1] = old_rp0
                rp[2] = pt
                sets_rp0 = (flag & 16) != 0 \
                    if name in ('MDRP', 'MIRP') \
                    and flag is not None else \
                    flag == 1 if name == 'MSIRP' \
                    and flag is not None else None
                if sets_rp0 is True:
                    rp[0] = pt
                elif sets_rp0 is None:
                    rp[0] = self._rp_join(pt, old_rp0)
            if accesses is not None and name in ('WS', 'RS'):
                # WS stack [..., slot, value]: vals[1] is the slot;
                # RS stack [..., slot]: vals[0] is the slot.
                # The slot is the constant-stack value only:
                # an interval-singleton slot stays dynamic
                # here (compiler42, see the docstring), so
                # the E03 guard classification is unchanged.
                accesses.append((name, vals[1] if name == 'WS'
                                 and len(vals) > 1 else
                                 vals[0] if vals else None))
            result = None
            if pushes == 1 and pops >= 1 and all(
                    isinstance(v, int) for v in vals):
                a = vals[0]
                b = vals[1] if len(vals) > 1 else None
                # vals[0] is top of stack, vals[1] below it.
                # compiler30: fold only exact integer arithmetic,
                # matching tsc._fold_fixed.  MUL/DIV are F26Dot6
                # operations with implementation-defined rounding
                # (spec 7.3.2), so they fold only when the
                # mathematical result is exact and the
                # intermediate product fits in signed 32 bits;
                # the former floor/trunc fold accepted a
                # non-exact count as proven (e.g. MUL(12,12)
                # as SLOOP 2), which another VM may round to a
                # different pop count.  ADD/SUB/NEG/ABS wrap to
                # signed 32 bits, as in tsc.
                def wrap32(v):
                    return ((v + 2 ** 31) % 2 ** 32) - 2 ** 31
                try:
                    if name == 'MUL':
                        p = b * a
                        result = p // 64 if p % 64 == 0 \
                            and abs(p) <= 2 ** 31 - 1 else None
                    elif name == 'DIV':
                        result = (b * 64) // a if a \
                            and (b * 64) % a == 0 \
                            and abs(b * 64) <= 2 ** 31 - 1 \
                            else None
                    elif pops == 2:
                        result = {
                            'ADD': wrap32(b + a),
                            'SUB': wrap32(b - a),
                            'EQ': int(b == a), 'NEQ': int(b != a),
                            'LT': int(b < a), 'LTEQ': int(b <= a),
                            'GT': int(b > a), 'GTEQ': int(b >= a),
                            'AND': int(bool(b) and bool(a)),
                            'OR': int(bool(b) or bool(a)),
                            'MAX': max(b, a), 'MIN': min(b, a),
                        }.get(name)
                    else:
                        # Unary folds.  (The former single dict
                        # evaluated b+a with b=None for unary ops
                        # and the TypeError discarded every unary
                        # fold; compiler30 splits by pops so
                        # NOT/NEG/ABS/FLOOR/CEILING fold as in
                        # tsc._fold_fixed.)
                        if name in ('ODD', 'EVEN'):
                            # compiler31: fold only under a
                            # proven in-block round mode with
                            # a non-tie operand (tsc と同一)。
                            rv = self._asm_round_value(
                                round_mode, a)
                            result = None if rv is None else int(
                                ((rv >> 6) & 1) if name == 'ODD'
                                else not ((rv >> 6) & 1))
                        else:
                            result = {
                                'NOT': int(not a),
                                'NEG': wrap32(-a),
                                'ABS': wrap32(abs(a)),
                                'FLOOR': (a >> 6) << 6,
                                # compiler43: CEILING of a
                                # near-max constant would be
                                # 2**31, outside int32; wrap
                                # vs saturate is not fixed,
                                # so it does not fold.
                                'CEILING': -((-a >> 6) << 6)
                                if -((-a >> 6) << 6)
                                <= 2 ** 31 - 1 else None,
                            }.get(name)
                except Exception:
                    result = None
            # Proven interval of a single result
            # (compiler41 upper bounds, compiler42 lower
            # bounds and exact singletons; see
            # _asm_interval).  An exact constant fold above
            # is its own singleton interval.  The stack
            # element itself stays None for a dynamic
            # operand even when the interval collapses to
            # one point, so the WS[]/RS[] slot
            # classification above is unchanged; the
            # collapsed value is read back through effval
            # at the count/zone/RP use sites.
            result_lo = result_hi = None
            if pushes == 1:
                if isinstance(result, int):
                    result_lo = result_hi = result
                elif pops == 1:
                    result_lo, result_hi = self._asm_interval(
                        name, (lvals[0], bvals[0]),
                        round_mode=round_mode)
                elif pops == 2:
                    result_lo, result_hi = self._asm_interval(
                        name, (lvals[1], bvals[1]),
                        (lvals[0], bvals[0]),
                        round_mode=round_mode)
                elif pops == 0 and name == 'MPPEM':
                    # compiler43: spec 7.3.4 item 1 states
                    # ppem = MPPEM[] >= 0, so the result
                    # interval is [0, unproven].  Without
                    # it MIN(MPPEM, 5) had no lower bound
                    # and its ABS / NEG+5 / -1 forms were
                    # accepted as Zone 0 points with zero
                    # twilight counted.  MPS has no stated
                    # bound in the spec text and is not
                    # given one here.
                    result_lo, result_hi = 0, None
            for _ in range(pushes):
                push(result,
                     result_hi if pushes == 1 else None,
                     result_lo if pushes == 1 else None)
            peak = max(peak, len(stack))
        if rstate is not None:
            rstate['mode'] = round_mode
        return (stack, loop_const, known, under, peak,
                bounds, lowers, depth_exact)

    def _asm_stack_effect(self, toks, accesses=None, unknown=None,
                          zstate=None, entry_depth=0,
                          entry_loop=1, entry_round=None,
                          depth_exact=False):
        """-> (net, peak, known, underflow, final_depth,
        exit_loop, exit_round, exit_depth_exact), with net
        relative to entry_depth and
        peak/final_depth absolute (K06 round7 sequential
        composition; CLEAR[] resets the composed depth, popping
        into the residual is consumption, not underflow).
        Abstract interpretation; BYTE streams are decoded,
        dynamic opcodes resolved when their operands are
        statically constant. WS[]/RS[] accesses are appended to
        accesses when given as (kind, slot|None).  entry_loop is
        the proven loop register at block entry (int >= 1 or
        None for unknown; compiler30 block-to-block state
        tracking in stab_asm_stage) and exit_loop the proven
        value at block exit (None when not proven).  The entry
        ZP registers arrive via zstate['zp'] and the exit values
        are left there.  exit_depth_exact is the _asm_analyze
        flag: the physical depth at block exit is the tracked
        final_depth (entry proven, or CLEAR on every path;
        compiler84/90)."""
        instrs, i = [], 0
        while i < len(toks):
            name = toks[i].text; i += 1
            flag = None
            if i < len(toks) and toks[i].text == '[':
                i += 1
                if i < len(toks) and toks[i].text != ']':
                    if toks[i].kind == 'int':
                        flag = toks[i].value
                    i += 1
                i += 1
            args = []
            while i < len(toks) and toks[i].text != ';':
                sign = 1
                if toks[i].text == '-':
                    sign = -1; i += 1
                if i < len(toks) and toks[i].kind == 'int':
                    args.append(sign * toks[i].value); i += 1
                else:
                    i += 1
                if i < len(toks) and toks[i].text == ',':
                    i += 1
            i += 1
            if name == 'BYTE':
                decoded = self._decode_byte_asm(bytes(args)) \
                    if all(0 <= a <= 255 for a in args) else None
                if decoded is None:
                    instrs.append(('BYTE_UNKNOWN', []))
                else:
                    instrs += decoded
            else:
                # Non-PUSH args carries the [flag] value
                # (compiler40, see _decode_byte_asm); PUSH
                # args are the pushed values.
                if flag is not None and name not in (
                        'PUSHB', 'PUSHW', 'NPUSHB', 'NPUSHW'):
                    args = [flag]
                instrs.append((name, args))
        rstate = {'mode': entry_round}
        stack, exit_loop, known, under, peak, _bounds, \
            _lowers, exit_depth_exact = self._asm_analyze(
                instrs, [None] * entry_depth, entry_loop,
                accesses, unknown, zstate, rstate,
                depth_exact=depth_exact)
        return (len(stack) - entry_depth, peak, known, under,
                len(stack), exit_loop, rstate['mode'],
                exit_depth_exact)

    def _encode_asm(self, toks):
        """Structured asm subset -> bytes. ValueError on TH001 forms."""
        out = b''
        i = 0
        while i < len(toks):
            name = toks[i].text; i += 1
            flag = None
            if i < len(toks) and toks[i].text == '[':
                i += 1
                if i < len(toks) and toks[i].text != ']':
                    if toks[i].kind != 'int':
                        raise ValueError(name)
                    flag = toks[i].value; i += 1
                if i >= len(toks) or toks[i].text != ']':
                    raise ValueError(name)
                i += 1
            args = []
            while i < len(toks) and toks[i].text != ';':
                sign = 1
                if toks[i].text == '-':
                    sign = -1; i += 1
                if i >= len(toks) or toks[i].kind != 'int':
                    raise ValueError(name)
                args.append(sign * toks[i].value); i += 1
                if i < len(toks) and toks[i].text == ',':
                    i += 1
                elif i < len(toks) and toks[i].text != ';':
                    raise ValueError(name)
            if i >= len(toks):
                raise ValueError(name)
            i += 1  # ';'
            if name == 'BYTE':
                if not args or any(not 0 <= a <= 255 for a in args):
                    raise ValueError(name)
                out += bytes(args); continue
            if name in ('PUSHB', 'PUSHW'):
                if flag is None or not 0 <= flag <= 7 or len(args) != flag + 1:
                    raise ValueError(name)
                if name == 'PUSHB':
                    if any(not 0 <= a <= 255 for a in args):
                        raise ValueError(name)
                    out += bytes([0xB0 + flag]) + bytes(args)
                else:
                    if any(not -32768 <= a <= 65535 for a in args):
                        raise ValueError(name)
                    out += pushw([a - 65536 if a > 32767 else a for a in args])
                continue
            if name in ('NPUSHB', 'NPUSHW'):
                if not 1 <= len(args) <= 255:
                    raise ValueError(name)
                if name == 'NPUSHB':
                    if any(not 0 <= a <= 255 for a in args):
                        raise ValueError(name)
                    out += bytes([0x40, len(args)]) + bytes(args)
                else:
                    if any(not -32768 <= a <= 65535 for a in args):
                        raise ValueError(name)
                    out += bytes([0x41, len(args)]) + b''.join(
                        (a & 0xFFFF).to_bytes(2, 'big') for a in args)
                continue
            if name not in self._ASM_OPS or args:
                raise ValueError(name)
            base = self._ASM_OPS[name]
            if name in self._ASM_FLAG_MAX:
                # flagged mnemonic requires an explicit [n]
                # (spec 4.4): [] or omission is TH001, not flag 0.
                if flag is None \
                        or not 0 <= flag <= self._ASM_FLAG_MAX[name]:
                    raise ValueError(name)
                f = flag
                out += bytes([base + f])
            else:
                if flag is not None:
                    raise ValueError(name)
                out += bytes([base])
        return out

    # ---------- geometry ----------
    def _outline_missing(self, gi, name):
        """True when an outline was supplied but has no item for
        this glyph (spec 1.1.2(4): TH071, distinct from an explicit
        empty outline and from contours=None, the reference-model
        RECT default where no outline input exists at all)."""
        if isinstance(self.contours, dict):
            return name not in self.contours
        if isinstance(self.contours, list):
            return gi is None or gi >= len(self.contours)
        return False

    def _contours_for(self, gi, name):
        if isinstance(self.contours, dict):
            return self.contours.get(name, [])
        if isinstance(self.contours, list):
            return self.contours[gi] if gi < len(self.contours) else []
        return RECT

    def _cap_height_ref(self):
        """CapHeight reference y0 (spec 6.1 / 3.6.1 item 9): the
        expanded ymax of a contoured declared 'H' glyph if one
        exists, else font-wide head.yMax over all declared glyphs
        plus the auto-synthesized .notdef (ymax 1400, 5.2.5/5.2.6).
        Cached; glyphs/contours do not change after parse."""
        if self.cap_ref_override is not None:
            return self.cap_ref_override
        ref = getattr(self, '_cap_ref_cache', None)
        if ref is not None:
            return ref
        ymax = 1400
        ref = None
        for gi, (name, _body, _text, _pos) in enumerate(self.glyphs):
            contours = self._contours_for(gi, name)
            ys = [q[1] for c in contours for q in c]
            if not ys:
                continue
            ymax = max(ymax, max(ys))
            if name == 'H':
                ref = max(ys)
        if ref is None:
            ref = ymax
        self._cap_ref_cache = ref
        return ref

    def raw_pt_stage(self):
        """raw_pt requires unsafe(RawPoints) in simple glyphs (TH007);
        prep/fn/top contexts are TH022; composite is TH032 and
        compute/control/when placement is TH056/TH014 (geometry-type
        stage), so TH007 is not double-reported there: context and
        permission priority is TH022 > TH032 > TH056 > TH014 >
        TH007 > TH008/TH027 (spec 6.3).  A legal-form displacement
        (when/control Shift) without the flag is still TH007.
        The same holds through a val alias bound to raw_pt(...)
        (spec 3.6.1: alias metadata must not change diagnostics):
        in compute/control the binding alone was not diagnosed
        (only a Shift* method on the call itself was), so
        compute { val p = raw_pt(0); p.ShiftX(1.px); } was
        accepted and generated byte-identically to the
        unsafe(RawPoints) form (compiler121 residual B)."""
        def walk(body, flags, gi, compose, ctx='glyph',
                 aliases=None):
            if aliases is None:
                aliases = {}
            i = 0
            while i < len(body):
                t = body[i]
                if t.text in ('unsafe', 'compute', 'if', 'while',
                              'for', 'else', 'when', 'stab', 'asm'):
                    j = i + 1; fl = set(flags); hdr = None
                    if t.text == 'unsafe' and j < len(body) \
                            and body[j].text == '(':
                        depth = 0
                        while j < len(body):
                            if body[j].text == '(':
                                depth += 1
                            elif body[j].text == ')':
                                depth -= 1
                                if depth == 0:
                                    break
                            elif depth == 1 and body[j].kind == 'ident':
                                fl.add(body[j].text)
                            j += 1
                        j += 1
                    elif j < len(body) and body[j].text == '(':
                        depth = 0
                        while j < len(body):
                            depth += (body[j].text == '(') \
                                - (body[j].text == ')')
                            j += 1
                            if depth == 0:
                                break
                        hdr = body[i + 2:j - 1]
                    if t.text == 'for' and hdr is not None:
                        # The header parentheses are skipped
                        # above, but ForUpdate is a legal Shift
                        # position (5.1), so a raw_pt displacement
                        # there (for (...; raw_pt(0).ShiftX(1.px))
                        # was accepted and generated byte-identically
                        # to the unsafe(RawPoints) form without the
                        # flag (compiler120 residual B).  Scan only
                        # the update segment (after the second
                        # top-level ';') as control context; the
                        # init/condition forms keep their existing
                        # TH001/TH107, and a bare/member update
                        # keeps TH014 (only Shift* is TH007 here,
                        # as in a control body).
                        segs, depth, start = [], 0, 0
                        for q, x in enumerate(hdr):
                            depth += (x.text in '([{') \
                                - (x.text in ')]}')
                            if depth == 0 and x.text == ';':
                                segs.append(hdr[start:q])
                                start = q + 1
                        segs.append(hdr[start:])
                        if len(segs) >= 3:
                            walk(segs[2], fl, gi, compose,
                                 'control' if ctx == 'glyph'
                                 else ctx, dict(aliases))
                    if j < len(body) and body[j].text == '{':
                        end = _brace_span(body, j)
                        if end is None:
                            return
                        nctx = ctx
                        if t.text == 'compute':
                            nctx = 'compute'
                        elif t.text in ('if', 'while', 'for', 'else'):
                            nctx = 'control' if ctx == 'glyph' else ctx
                        elif t.text in ('when', 'stab', 'asm'):
                            nctx = t.text if ctx == 'glyph' else ctx
                        # Copy: bindings made inside the block
                        # do not leak to siblings/after the block
                        # (scope ends there, TH010), while outer
                        # bindings stay visible inside.
                        walk(body[j + 1:end - 1], fl, gi, compose,
                             nctx, dict(aliases))
                        i = end; continue
                # val alias binding to exactly raw_pt(...) (or
                # to another such alias), optionally parenthesized
                # and/or annotated PointRef.  Any other binding of
                # the name (selector, scalar, Selector/EdgeRef
                # annotation keeping TH014/TH104, member RHS
                # keeping TH014) clears the alias.  var/assignment
                # forms keep their existing TH054 and are not
                # tracked.  An unused binding is not diagnosed
                # here, as before; only a Shift* use below is.
                if t.text == 'val' and i + 1 < len(body) \
                        and body[i + 1].kind == 'ident':
                    name = body[i + 1].text
                    k = i + 2
                    while k < len(body) and body[k].text not in (
                            '=', ';', '{', '}'):
                        k += 1
                    bound = None
                    if k < len(body) and body[k].text == '=':
                        annot = [x.text for x in body[i + 2:k]]
                        if not annot or annot == [':', 'PointRef']:
                            r = k + 1; opens = 0
                            while r < len(body) \
                                    and body[r].text == '(':
                                opens += 1; r += 1
                            if r < len(body) and \
                                    body[r].text == 'raw_pt' and \
                                    r + 1 < len(body) and \
                                    body[r + 1].text == '(':
                                depth, q = 0, r + 1
                                while q < len(body):
                                    depth += (body[q].text == '(') \
                                        - (body[q].text == ')')
                                    q += 1
                                    if depth == 0:
                                        break
                                for _ in range(opens):
                                    if q < len(body) and \
                                            body[q].text == ')':
                                        q += 1
                                if q < len(body) and \
                                        body[q].text == ';':
                                    bound = body[r].pos
                            elif r < len(body) and \
                                    body[r].text in aliases:
                                q = r + 1
                                for _ in range(opens):
                                    if q < len(body) and \
                                            body[q].text == ')':
                                        q += 1
                                if q < len(body) and \
                                        body[q].text == ';':
                                    bound = aliases[body[r].text]
                    if bound is None:
                        aliases.pop(name, None)
                    else:
                        aliases[name] = bound
                # Shift* displacement through a raw_pt alias in
                # a legal-form position (compute/control/when,
                # incl. for-update via the segment walk above)
                # needs the flag at the use, exactly like the
                # direct call; glyph level is already TH007 at
                # the binding.  Static/member uses keep their
                # TH056/TH014, as the direct form does.
                if t.text in aliases and not compose \
                        and 'RawPoints' not in flags \
                        and aliases[t.text] not in getattr(
                            self, '_th069_suppress_th007', ()) \
                        and ctx in ('when', 'control', 'compute') \
                        and not (i > 0 and body[i - 1].text in (
                            '.', 'val', 'var')):
                    j = i + 1
                    k = i
                    while k > 0 and body[k - 1].text == '(':
                        k -= 1
                    if k < i and not (k > 0 and (
                            body[k - 1].kind in ('ident', 'keyword')
                            or body[k - 1].text in (')', ']'))):
                        for _ in range(i - k):
                            if j < len(body) \
                                    and body[j].text == ')':
                                j += 1
                            else:
                                break
                    if j + 1 < len(body) and body[j].text == '.' \
                            and body[j + 1].text in (
                                'Shift', 'ShiftX', 'ShiftY'):
                        self.diag('TH007', t.pos, glyph=gi)
                if t.text == 'raw_pt' and not compose \
                        and not (i >= 2 and body[i - 1].text == '.'
                                 and body[i - 2].text == 'Tokens') \
                        and 'RawPoints' not in flags \
                        and t.pos not in getattr(
                            self, '_th069_suppress_th007', ()) \
                        and ctx in ('glyph', 'when', 'control',
                                    'compute'):
                    # following .Method, if any
                    j = i + 1
                    if j < len(body) and body[j].text == '(':
                        depth = 0
                        while j < len(body):
                            depth += (body[j].text == '(') \
                                - (body[j].text == ')')
                            j += 1
                            if depth == 0:
                                break
                    # A parenthesized receiver
                    # ((raw_pt(0)).ShiftX(1.px);) is the same
                    # displacement: the method lookup used to
                    # stop at the grouping ')', so in
                    # compute/control/when (where only Shift*
                    # is TH007) it was accepted and generated
                    # as the unsafe(RawPoints) form
                    # (compiler120 residual B).  Skip exactly
                    # the grouping parens that wrap the raw_pt
                    # call itself; a call argument
                    # (f(raw_pt(0)).ShiftX(...), TH059/TH014)
                    # is not a grouping receiver.
                    k = i
                    while k > 0 and body[k - 1].text == '(':
                        k -= 1
                    if k < i and not (k > 0 and (
                            body[k - 1].kind in ('ident', 'keyword')
                            or body[k - 1].text in (')', ']'))):
                        for _ in range(i - k):
                            if j < len(body) \
                                    and body[j].text == ')':
                                j += 1
                            else:
                                break
                    method = body[j + 1].text if j + 1 < len(body) \
                        and body[j].text == '.' else None
                    if ctx == 'glyph' or method in (
                            'Shift', 'ShiftX', 'ShiftY'):
                        self.diag('TH007', t.pos, glyph=gi)
                i += 1
        for gi, (name, body, _text, _pos) in enumerate(self.glyphs):
            compose = any(t.text == 'compose' for t in body)
            walk(body, self.glyph_flags[gi]
                 if gi < len(self.glyph_flags) else set(), gi, compose)
        # Tokens.raw_pt is a tokens-namespace name (spec 2.5.2),
        # not the built-in raw_pt function.
        for label, body in self.entries:
            if label in ('prep', 'top', 'compute'):
                for q, t in enumerate(body):
                    if t.text == 'raw_pt' and not (
                            q >= 2 and body[q - 1].text == '.'
                            and body[q - 2].text == 'Tokens'):
                        self.diag('TH022', t.pos)
        for fn in self.fns.values():
            for q, t in enumerate(fn.body):
                if t.text == 'raw_pt' and not (
                        q >= 2 and fn.body[q - 1].text == '.'
                        and fn.body[q - 2].text == 'Tokens'):
                    self.diag('TH022', t.pos)

    def context_geo_stage(self):
        """Context/permission priority for geometric references (C06).

        Spec 3.4.3/5.5.6(4)/7.1: within one construct, context
        prohibition outranks internal name/type errors -- TH032 in a
        composite (compose) glyph, TH022 in prep/fpgm/top-level.
        The geometry Checker already emits TH032 for composite
        glyphs, but name/type stages ran first and their TH057/
        TH104/TH010/TH011 for the same construct (call argument,
        return, control header, ConstrainTo argument, shadowing
        alias) outranked it in diagnostic ordering; compose-offset
        geometric/dynamic expressions and prep/fpgm geometric
        statements were not diagnosed at all.  This stage emits the
        context code at the reference position and records the
        construct span (statement segment, or when/stab block) so
        _finish can drop competing same-construct fatals.  Separate
        constructs are untouched (7.1 local priority only)."""
        heads = {'VerticalPair', 'HorizontalBar', 'Contour',
                 'Baseline', 'CapHeight', 'raw_pt'}
        ops = {'AlignToGrid', 'ConstrainTo', 'InterpolateBetween',
               'Touch', 'Shift', 'ShiftX', 'ShiftY'}
        members = {'Outer', 'Inner', 'Left', 'Right', 'Top',
                   'Bottom', 'Width', 'Height', 'Extremes',
                   'Leftmost', 'Rightmost', 'Middle'}

        def segments(body):
            seg = []
            for t in body:
                seg.append(t)
                if t.text in (';', '{', '}'):
                    yield seg; seg = []
            if seg:
                yield seg

        def scan(body, code, glyph=None, extra_known=()):
            # names declared in this body, so a parenthesized
            # receiver (x).AlignToGrid() is told apart from an
            # unknown head (zz).AlignToGrid() (TH010 stands)
            declared = set(extra_known)
            for i, t in enumerate(body):
                if t.text in ('val', 'var') and \
                        i + 1 < len(body) and \
                        body[i + 1].kind in ('ident', 'keyword'):
                    declared.add(body[i + 1].text)
                elif t.text == 'tape' and i + 1 < len(body) \
                        and body[i + 1].text == '<':
                    depth, j = 0, i + 1
                    while j < len(body):
                        depth += (body[j].text == '<') \
                            - (body[j].text == '>')
                        j += 1
                        if depth == 0:
                            break
                    if j < len(body) and body[j].kind in \
                            ('ident', 'keyword'):
                        declared.add(body[j].text)
            known = declared | set(self.fns) | heads | \
                KNOWN_TYPES | GEO_TYPES | \
                {'Tokens', 'ppem', 'true', 'false', 'cast'} | \
                set(getattr(self, '_globals', ()) or ()) | \
                set(getattr(self, '_all_tape_names', ()) or ())

            def recv_hit(seg, i):
                """Geometric call at seg[i] whose receiver the
                chain scan above cannot see: subscript
                (arr[0].AlignToGrid(), compiler105), void call
                result (fv()...), parenthesized non-selector
                ((1)..., (x)..., (Tokens.W)...), or member
                call result (Tokens.W()..., vp.Outer()...)
                (compiler106).  A non-void call result keeps
                TH059, an unknown callee TH057, a variable
                call TH065, and an unknown parenthesized head
                TH010/TH004.  The receiver may end in
                .Width/.Height (fv().Width.ConstrainTo(...),
                !(1).Width.ConstrainTo(...)) or be a literal
                (1.AlignToGrid(), x + 1.AlignToGrid();
                compiler107): looking only at the token before
                .Method missed both, in operand and statement
                form alike."""
                if i < 2:
                    return False
                r = i - 2
                if seg[r].text in ('Width', 'Height') and \
                        r >= 2 and seg[r - 1].text == '.':
                    r -= 2
                if seg[r].kind in _LITERAL_KINDS:
                    return True
                if any(x.text == ']' for x in seg[:r + 1]):
                    return True
                if seg[r].text != ')':
                    return False
                depth, p = 0, r
                while p >= 0:
                    depth += (seg[p].text == ')') \
                        - (seg[p].text == '(')
                    if depth == 0:
                        break
                    p -= 1
                if p < 0:
                    return False
                start = p
                while start > 0:
                    prev = seg[start - 1]
                    if prev.text == '.' and start >= 2 and \
                            seg[start - 2].kind in \
                            ('ident', 'keyword'):
                        start -= 2
                    elif prev.text in (')', ']'):
                        open_t = '(' if prev.text == ')' else '['
                        depth, q = 0, start - 1
                        while q >= 0:
                            depth += (seg[q].text == prev.text) \
                                - (seg[q].text == open_t)
                            if depth == 0:
                                break
                            q -= 1
                        if q < 0:
                            break
                        start = q
                    elif prev.kind in ('ident', 'keyword') and \
                            seg[start].text == '(':
                        start -= 1
                    else:
                        break
                if seg[start].text == '(':
                    return all(
                        x.text in known or
                        (q > start and seg[q - 1].text == '.')
                        for q, x in enumerate(seg)
                        if start <= q < r + 1 and
                        x.kind in ('ident', 'keyword'))
                if start + 1 == p:
                    head = seg[start].text
                    return head in self.fns and \
                        self.fn_ret.get(head) is None
                return seg[start].text in known

            def operand_prefix_ok(seg, start):
                # Geometric call receiver at seg[start] used as
                # an operator operand of an expression
                # statement (compiler107), not in a value
                # context (assignment / declaration / control
                # header / return keep their existing codes).
                return start > 0 and seg[start - 1].text in (
                    '!', '-', '~', '+', '*', '/', '%', '&&',
                    '||', '<', '>', '<=', '>=', '==', '!=',
                    '&', '|', '^', '<<', '>>', '(') and \
                    not any(x.text in (
                        '=', '+=', '-=', '*=', '/=', '%=',
                        '<<=', '>>=', '&=', '|=', '^=', 'val',
                        'var', 'return', 'if', 'while', 'for')
                        for x in seg[:start])

            def call_ends_segment(seg, open_idx):
                depth, k = 0, open_idx
                while k < len(seg):
                    depth += (seg[k].text == '(') - \
                        (seg[k].text == ')')
                    k += 1
                    if depth == 0:
                        break
                while k < len(seg) and seg[k].text == ')':
                    k += 1
                return k < len(seg) and seg[k].text == ';'

            def nonvoid_operand(seg, i):
                # !my_fn().AlignToGrid(); in prep/fn/composite:
                # the non-void call result keeps TH059 (as in
                # statement form), but the type stage does not
                # see it as a statement operand (compiler107).
                r = i - 2
                if r >= 2 and seg[r].text in ('Width', 'Height') \
                        and seg[r - 1].text == '.':
                    r -= 2
                if r < 1 or seg[r].text != ')':
                    return False
                depth, p = 0, r
                while p >= 0:
                    depth += (seg[p].text == ')') - \
                        (seg[p].text == '(')
                    if depth == 0:
                        break
                    p -= 1
                if p < 1 or seg[p - 1].text not in self.fns or \
                        self.fn_ret.get(seg[p - 1].text) is None:
                    return False
                argc, depth = 0, 0
                for x in seg[p + 1:r]:
                    depth += (x.text in '([{') - (x.text in ')]}')
                    if depth == 0 and x.text == ',':
                        argc += 1
                if p + 1 < r:
                    argc += 1
                return argc == len(
                    self.fns[seg[p - 1].text].params) and \
                    operand_prefix_ok(seg, p - 1) and \
                    call_ends_segment(seg, i + 1)

            # when/stab placement itself is prohibited here
            for i, t in enumerate(body):
                if t.text in ('when', 'stab'):
                    end = t.pos
                    j = i + 1
                    while j < len(body) and body[j].text != '{':
                        j += 1
                    if j < len(body):
                        k = _brace_span(body, j)
                        if k:
                            end = body[k - 1].pos
                    self.diag(code, t.pos, glyph=glyph)
                    self._ctx_spans.append((t.pos, end, code))
            aliases = set()
            for seg in segments(body):
                lo, hi = seg[0].pos, seg[-1].pos
                hit = False
                for i, t in enumerate(seg):
                    if t.text in heads and \
                            (i == 0 or seg[i - 1].text not in
                             ('val', 'var', 'fn', '>', '.')):
                        # a protected name in declaration position
                        # (tape<int, 4> Baseline;) is TH011, not a
                        # geometric reference
                        self.diag(code, t.pos, glyph=glyph); hit = True
                    elif t.text in aliases and \
                            (i == 0 or seg[i - 1].text not in
                             ('val', 'var', '.')):
                        # bare geo-alias use (argument, return, ...)
                        self.diag(code, t.pos, glyph=glyph); hit = True
                    elif t.kind in ('ident', 'keyword') and \
                            t.text not in ('Tokens', 'compose') and \
                            (i == 0 or seg[i - 1].text != '.') and \
                            i + 2 < len(seg) and seg[i + 1].text == '.':
                        # unknown/alias geometric-looking chain
                        chain = [t.text]; j = i
                        while j + 2 < len(seg) and \
                                seg[j + 1].text == '.' and \
                                seg[j + 2].kind in ('ident', 'keyword'):
                            chain.append(seg[j + 2].text); j += 2
                        if len(chain) >= 2 and (chain[-1] in ops or
                                any(c in members or c in ops
                                    for c in chain[1:])):
                            self.diag(code, t.pos, glyph=glyph)
                            hit = True
                    elif not hit and t.text == 'Tokens' and \
                            (i == 0 or
                             operand_prefix_ok(seg, i)) and \
                            i + 2 < len(seg) and \
                            seg[i + 1].text == '.':
                        # Tokens.W.AlignToGrid(); (bare statement
                        # form, compiler108) and
                        # !Tokens.W.AlignToGrid(); /
                        # x + Tokens.W.Width.ConstrainTo(...);
                        # (operand form, compiler107) in
                        # prep/fn/composite: the chain scan
                        # excludes Tokens (a Tokens.W value use
                        # is legal here), so the geometric call
                        # escaped the context prohibition and
                        # was silently dropped in prep/fn
                        # (composite already reached TH032).
                        # Segment-initial position is statement
                        # form; value contexts (declaration /
                        # assignment / condition / return / for
                        # header) keep their existing codes via
                        # operand_prefix_ok and call_ends_segment.
                        chain = [t.text]; j = i
                        while j + 2 < len(seg) and \
                                seg[j + 1].text == '.' and \
                                seg[j + 2].kind in \
                                ('ident', 'keyword'):
                            chain.append(seg[j + 2].text); j += 2
                        if chain[-1] in ops and \
                                j + 1 < len(seg) and \
                                seg[j + 1].text == '(' and \
                                call_ends_segment(seg, j + 1):
                            self.diag(code, t.pos, glyph=glyph)
                            hit = True
                    elif not hit and t.text in ops and \
                            i >= 2 and seg[i - 1].text == '.' and \
                            i + 1 < len(seg) and \
                            seg[i + 1].text == '(' and \
                            nonvoid_operand(seg, i):
                        self.diag('TH059', t.pos, glyph=glyph)
                    elif not hit and t.text in ops and \
                            i >= 2 and seg[i - 1].text == '.' and \
                            i + 1 < len(seg) and \
                            seg[i + 1].text == '(' and \
                            recv_hit(seg, i):
                        # subscript / void-call / parenthesized /
                        # member-call receiver (arr[0]...,
                        # fv()..., (1)..., Tokens.W()...): the
                        # chain scan above requires ident '.' so
                        # this geometric call escaped the context
                        # prohibition entirely (compiler105/106
                        # residual B)
                        self.diag(code, t.pos, glyph=glyph)
                        hit = True
                if hit:
                    self._ctx_spans.append((lo, hi, code))
                    # track geo alias bindings for later bare uses
                    for i, t in enumerate(seg[:-1]):
                        if t.text in ('val', 'var') and \
                                seg[i + 1].kind in ('ident', 'keyword'):
                            aliases.add(seg[i + 1].text)
                    if len(seg) > 2 and seg[1].text == '=' and \
                            seg[0].kind in ('ident', 'keyword'):
                        aliases.add(seg[0].text)

        for gi, (name, body, _text, _pos) in enumerate(self.glyphs):
            if not any(t.text == 'compose' for t in body):
                continue
            scan(body, 'TH032', glyph=gi)
            # compose @(x, y) offset ConstExpr validation (TH041 >
            # TH104 > TH063, geometric TH032 above) is in
            # design_stage, after token values are known.
        for label, body in self.entries:
            if label in ('prep', 'top'):
                scan(body, 'TH022')
        for fn in self.fns.values():
            scan(fn.body, 'TH022',
                 extra_known=list(fn.params) + list(fn.locals) +
                 list(fn.tapes))

    @staticmethod
    def _checker_text(text):
        """Glyph text for the stage-4 Checker, with a hex
        non-`in` MatchRange bound (< 0x10 => ...) rewritten to a
        same-length decimal token (K06).  The Checker's lexer
        splits 0x10 into `0` + `x10` and its when-arm parser
        consumes exactly one bound token, so the leftover x10
        made the arm action a bogus TH004 selector.  The bound
        value itself is interval semantics owned by this module,
        never by the Checker; same length keeps every Checker
        (line, col) position identical.  Matches are located on
        the comment/string-blanked text so a bound-looking
        comment or string is never rewritten."""
        blanked = strip_comments_preserve(text)
        out = list(text)
        for m in re.finditer(
                r'(?:<=|>=|==|<|>)\s*(0[xX][0-9a-fA-F]+)\s*=>',
                blanked):
            lit = m.group(1)
            dec = str(int(lit, 16))
            repl = dec.rjust(len(lit), '0') \
                if len(dec) <= len(lit) else '9' * len(lit)
            out[m.start(1):m.end(1)] = repl
        return ''.join(out)

    def geometry_stage(self):
        class _DofChecker(Checker):
            """Checker + per-point DoF recording (spec 5.3/F05).

            The Checker anchors axes glyph-wide; DoF is per
            contour and axis, counting only actually touched
            in-range vertices.  Align/Touch/ConstrainTo touch the
            representative plus SHP followers, and ConstrainTo
            touches both pair edges (outer MDAP[0]+SHP, inner
            MIRP+SHP), so those expand to the resolved object's
            constituent points.  Shift already constrains per
            point (anchor=False when conditional; when/stab never
            reach constrain).  InterpolateBetween counts its
            target point/axis only."""
            def __init__(s, *a, **kw):
                super().__init__(*a, **kw)
                s.dof_pts = set()
                s._last_obj = None
            def resolve_chain(s, p, env, defer_pair=False):
                obj = super().resolve_chain(p, env,
                                            defer_pair=defer_pair)
                if obj is not None:
                    s._last_obj = obj
                return obj
            def constrain(s, pt, axis, opkey, pos, anchor=True):
                if anchor and not s.in_when and axis in ('X', 'Y'):
                    pts = {pt}
                    obj = s._last_obj
                    if obj is not None and not obj.get('diagged') \
                            and not opkey.startswith('Shift') \
                            and opkey != 'InterpolateBetween':
                        pts |= set(obj.get('pts') or [])
                        if obj.get('kind') == 'pair':
                            for side in ('outer', 'inner',
                                         'left', 'right',
                                         'bottom', 'top'):
                                edge = obj.get(side)
                                if isinstance(edge, dict):
                                    pts |= set(edge.get('pts') or [])
                    s.dof_pts |= {(q, axis) for q in pts}
                super().constrain(pt, axis, opkey, pos, anchor=anchor)
        for gi, (name, body, text, pos) in enumerate(self.glyphs):
            composite = any(t.text == 'compose' for t in body)
            if self._outline_missing(gi, name) and not composite:
                # Spec 1.1.2(4)(5): a supplied outline with no item
                # for a declared simple glyph is TH071 (profile
                # phase); contour-dependent geometry diagnostics
                # for it must not be guessed.
                self.diag('TH071', pos, glyph=gi)
                continue
            contours = self._contours_for(gi, name)
            if not contours:
                if not composite:
                    # Explicit empty outline (1.1.2(5)): a selector
                    # has no candidate, TH004.  IgnoreDof exempts
                    # only TH002 (5.3), never extraction.  Scan
                    # selector heads directly on zero contours.
                    for q, t in enumerate(body):
                        if t.text in ('VerticalPair', 'HorizontalBar',
                                      'Baseline', 'CapHeight') and \
                                (q == 0 or body[q - 1].text not in
                                 ('.', 'val', 'var', 'fn')):
                            self.diag('TH004', t.pos, glyph=gi)
                continue
            checker = _DofChecker(
                contours, cap_ref=self._cap_height_ref(),
                selector_band=self.selector_band,
                const_tokens={n: d['value']
                              for n, d in self.token_defs.items()
                              if d['kind'] == 'const'
                              and d['type'] == 'int'
                              and isinstance(d['value'], int)})
            try:
                diags = checker.check(self._checker_text(text))
            except Exception as e:  # stage2 Diag or parse failure
                code = getattr(e, 'code', 'TH001')
                # The EBNF syntax stage already ran: a Checker
                # TH001 here is its parser subset rejecting a
                # grammatically valid construct (e.g. bare
                # raw_pt, TH058 in the scope stage), not a syntax
                # error.  Do not let it outrank an existing fatal
                # diagnostic for this glyph.
                if code == 'TH001' and body and any(
                        not d.is_warning
                        and body[0].pos <= d.pos <= body[-1].pos
                        for d in self.diags):
                    continue
                self.diag(code, pos, glyph=gi)
                continue
            # Resolved InterpolateBetween axes for generation
            # (3.6.1(3)): generation must emit IP on exactly the
            # axes the Checker resolved, not re-derive an axis.
            if not hasattr(self, '_interp_plan'):
                self._interp_plan = {}
            self._interp_plan[gi] = [
                (rec['target'], tuple(rec['refs'] or ()),
                 tuple(rec['axes']))
                for rec in checker.interps]
            # Per-contour DoF (5.3): every contour needs an X and a
            # Y touched in-range vertex.  The Checker's glyph-wide
            # axis verdict misses a contour anchored on neither
            # axis while another contour is, and counts an
            # out-of-range raw_pt as an anchor; add TH002 for
            # those.  Never remove a Checker TH002.  Composite,
            # glyph-decl IgnoreDof and selector failure keep their
            # existing verdicts.  There is no geo_used gate: a
            # contoured simple glyph with no geometric op at all
            # (empty, compute-only, block-only IgnoreDof) is
            # unanchored on both axes and is TH002; only the
            # glyph-declaration unsafe(IgnoreDof) exempts it.
            if not composite \
                    and not checker.selector_failed \
                    and not (gi < len(self.glyph_flags)
                             and 'IgnoreDof' in self.glyph_flags[gi]) \
                    and not any(d[0] == 'TH002' for d in diags):
                anchored, start = set(), 0
                ranges = []
                for contour in contours:
                    ranges.append((start, start + len(contour)))
                    start += len(contour)
                for pt, axis in checker.dof_pts:
                    for ci, (lo, hi) in enumerate(ranges):
                        if lo <= pt < hi:
                            anchored.add((ci, axis))
                if any((ci, axis) not in anchored
                       for ci in range(len(contours))
                       for axis in ('X', 'Y')):
                    self.diag('TH002',
                              body[-1].pos if body else pos, glyph=gi)
            lines = text.split('\n')
            for code, line, col, _msg in diags:
                if code == 'TH002' and gi < len(self.glyph_flags) \
                        and 'IgnoreDof' in self.glyph_flags[gi]:
                    # Spec 5.3/5.6.1: unsafe(IgnoreDof) on the glyph
                    # declaration exempts DoF validation (TH002)
                    # only; extraction/conflict codes stand.
                    continue
                # TH069 handled in type stage; Checker does not emit it.
                # Convert Checker (line, col) in the glyph decl text
                # to a real byte offset so phase/source ordering and
                # local-priority spans compare like positions.
                def _byte_at(ln, cl):
                    prefix = '\n'.join(lines[:ln - 1])
                    if ln > 1:
                        prefix += '\n'
                    if 1 <= ln <= len(lines):
                        prefix += lines[ln - 1][:cl - 1]
                    return pos + len(prefix.encode())
                detail = None
                if code == 'TH068':
                    # compiler178 F2: carry the Checker's
                    # exact conflict records (vertex, axis,
                    # counterpart statement) to the CLI;
                    # no record / no counterpart stays
                    # candidate-less there, never guessed.
                    recs = getattr(
                        checker, 'conflict_info', {}).get(
                            (line, col), [])
                    detail = {
                        'glyph': name,
                        'records': [
                            {'pt': r['pt'],
                             'axis': r['axis'],
                             'kind': r['kind'],
                             'other_pos': (
                                 _byte_at(*r['other'])
                                 if r['other'] else None)}
                            for r in recs],
                    }
                self.diags.append(Diagnostic(
                    code, _byte_at(line, col), glyph=gi,
                    detail=detail))

    # ---------- resource ----------
    def _expr_summary(self, expr, fn_summary=None):
        """Expression stack summary (peak, net, may_leak, const)
        relative to the evaluation base (spec 5.2; K06 round9).

        peak: canonical relative peak (leaf 1; binary
        max(relPeak(A), net(A) + relPeak(B),
        net(A) + net(B) + opRelPeak(op)), which reduces to the
        round8 formula when both nets are 1; when B is
        MayLeakAsm the 5.5.1(3) s_lhs spill column applies
        instead (round10, as generated): max(relPeak(A),
        net(A) + 1, net(A) - 1 + relPeak(B),
        net(A) + net(B) + opRelPeak(op)); opRelPeak
        +,-,comparisons 0, * 3, / 4, % 5, &,|,^ 3, dynamic
        << 2, >> 62; fully constant subexpressions fold).
        net: stack height after evaluation (1 + leaked
        elements for a value expression).  may_leak:
        MayLeakAsm -- the expression may call a function that
        (transitively) leaks or resets the stack (tsc
        may_leak_fns; a provably balanced asm callee is not
        MayLeakAsm), so operand-protection columns apply.  A user-function call
        composes the callee summary at the call-site base
        (round9; before, fn-body floors were entry-relative
        and the call expression counted argument evaluation
        only): argument evaluation with the MayLeakAsm spill
        column (preceding args spilled to scratch slots,
        PCS slot + SWAP + WS, then re-pushed PCS + RS in
        reverse -- generation always spills for N >= 2), the
        call transition N + w(fid), the FDEF prologue
        max_i((N-i+1) + w(slot_i)), and peak_internal(callee),
        all on the post-argument leak base.  fn_summary(name)
        returns dict(internal, leak, may_leak, ret, prologue,
        w_fid) or None for a non-user callee."""
        pos = [0]
        op_rel = {'*': 3, '/': 4, '%': 5, '&': 3, '|': 3, '^': 3,
                  '<<': 2, '>>': 62}

        def parse_atom():
            if pos[0] >= len(expr):
                return 1, 1, False, True
            t = expr[pos[0]]; pos[0] += 1
            if t.text == '(':
                v = parse_level(0)
                if pos[0] < len(expr) and expr[pos[0]].text == ')':
                    pos[0] += 1
                return v
            if t.text in ('-', '!', '~', '+'):
                return parse_atom()
            if t.text == 'cast':
                # cast<T>(expr): peak of the operand
                depth = 0
                while pos[0] < len(expr):
                    x = expr[pos[0]]; pos[0] += 1
                    depth += (x.text == '<') - (x.text == '>')
                    if depth == 0:
                        break
                if pos[0] < len(expr) and expr[pos[0]].text == '(':
                    pos[0] += 1
                    v = parse_level(0)
                    if pos[0] < len(expr) \
                            and expr[pos[0]].text == ')':
                        pos[0] += 1
                    return v[0], v[1], v[2], False
                return 1, 1, False, False
            peak, net, may = 1, 1, False
            const = t.kind in ('int',) + UNITS \
                or t.text in ('true', 'false')
            # postfix: member access, index, call
            while pos[0] < len(expr):
                x = expr[pos[0]]
                if x.text == '.' and pos[0] + 1 < len(expr):
                    pos[0] += 2
                    const = False
                elif x.text == '[':
                    pos[0] += 1
                    v = parse_level(0)
                    # tape read: idx, clamp push, base push
                    # (widths 1 in the normal range; the exact
                    # tape column floor is added separately)
                    peak = max(peak, v[0], v[1] + 1)
                    net, may = v[1], may or v[2]
                    const = False
                    if pos[0] < len(expr) \
                            and expr[pos[0]].text == ']':
                        pos[0] += 1
                elif x.text == '(':
                    pos[0] += 1
                    args = []
                    while pos[0] < len(expr) \
                            and expr[pos[0]].text != ')':
                        args.append(parse_level(0))
                        if pos[0] < len(expr) \
                                and expr[pos[0]].text == ',':
                            pos[0] += 1
                    pos[0] += 1
                    const = False
                    summ = fn_summary(t.text) \
                        if fn_summary is not None else None
                    n = len(args)
                    leak = 0
                    for k, a in enumerate(args):
                        cand = leak + a[0]
                        if n >= 2 and k < n - 1:
                            # spill column: PCS s_k on top of
                            # the evaluated arg (+ SWAP/WS)
                            cand = max(cand, leak + a[1] + 1)
                        peak = max(peak, cand)
                        leak += a[1] - 1
                        may = may or a[2]
                    if n >= 2:
                        # reload column: last arg + leak base,
                        # re-push spilled args in reverse
                        peak = max(peak, leak + n)
                    if summ is not None:
                        peak = max(
                            peak,
                            leak + n + summ.get('w_fid', 1),
                            leak + summ.get('prologue', 0),
                            leak + summ.get('internal', 0))
                        net = leak + summ.get('leak', 0) \
                            + summ.get('ret', 1)
                        may = may or summ.get('may_leak', False)
                    else:
                        peak = max(peak, leak + n + 1)
                        net = leak + 1
                else:
                    break
            return peak, net, may, const

        levels = [('||',), ('&&',), ('|',), ('^',), ('&',),
                  ('==', '!='), ('<', '<=', '>', '>='),
                  ('<<', '>>'), ('+', '-'), ('*', '/', '%')]

        def parse_level(lv):
            if lv >= len(levels):
                return parse_atom()
            left = parse_level(lv + 1)
            while pos[0] < len(expr) \
                    and expr[pos[0]].text in levels[lv]:
                op = expr[pos[0]].text; pos[0] += 1
                right = parse_level(lv + 1)
                if op in ('&&', '||'):
                    # DUP/IF/POP column, then B on the leak
                    # base left by A
                    peak = max(left[0], left[1] + 1,
                               left[1] - 1 + right[0])
                    net = max(left[1], left[1] - 1 + right[1])
                elif left[3] and right[3]:
                    peak = max(left[0], 1 + right[0])
                    net = 1
                else:
                    rel = op_rel.get(op, 0)
                    if op == '<<' and right[3]:
                        rel = 0
                    if right[2]:
                        # MayLeakAsm B: A spilled to s_lhs first
                        # (spill push net(A)+1, B on the leak
                        # base net(A)-1, reload + op tail on
                        # net(A)+net(B)); as generated.
                        peak = max(left[0], left[1] + 1,
                                   left[1] - 1 + right[0],
                                   left[1] + right[1] + rel)
                    else:
                        peak = max(left[0], left[1] + right[0],
                                   left[1] + right[1] + rel)
                    net = left[1] + right[1] - 1
                left = (peak, net, left[2] or right[2],
                        left[3] and right[3])
            return left

        return parse_level(0) if expr else (0, 0, False, True)

    def _expr_peak(self, expr, fn_summary=None):
        return self._expr_summary(expr, fn_summary)[0]

    # ---------- canonical Storage allocation plan ----------
    _HELPER_DEPS = {
        'tdiv_pos': (), 'signed_tdiv': ('tdiv_pos',),
        'signed_mod': ('tdiv_pos',), 'mod_mul_div': ('tdiv_pos',),
        'lerp32': ('signed_tdiv', 'mod_mul_div'),
        'schrage': ('tdiv_pos',), 'bitop': (), 'shl5': (),
        'ashr_spec': (), 'cast_px': ('signed_tdiv', 'mod_mul_div'),
        'cast_funits': ('signed_tdiv', 'mod_mul_div'),
    }
    _BIN_HELPER = {'/': 'signed_tdiv', '%': 'signed_mod',
                   '&': 'bitop', '|': 'bitop', '^': 'bitop',
                   '<<': 'shl5', '>>': 'ashr_spec'}

    @classmethod
    def _ast_walk(cls, node):
        if isinstance(node, tuple):
            yield node
            for x in node[1:]:
                yield from cls._ast_walk(x)
        elif isinstance(node, list):
            for x in node:
                yield from cls._ast_walk(x)

    @classmethod
    def _scratch_demand(cls, node, may_fns=None, functions=None):
        """Max simultaneously-live spill slots in an AST:
        call-arg spills plus MayLeakAsm operand spills
        (tsc.scratch_demand, spec 5.2 need()).  Omitted may_fns
        is conservative / derived from functions= (round12);
        internal callers pass the derived set explicitly."""
        return _tsc_scratch_demand(node, may_fns,
                                   functions=functions)

    def _context_info(self, stmts, may_fns=None, functions=None):
        names, tapes, helpers, calls = [], [], set(), []
        for node in self._ast_walk(stmts):
            if not node:
                continue
            if node[0] in ('decl', 'assign') and node[1] not in names:
                names.append(node[1])
            elif node[0] == 'var' and node[1] not in names:
                names.append(node[1])
            elif node[0] == 'tape':
                # Non-shared allocation (3.3): every declaration
                # occurrence contributes its length; sibling
                # same-name tapes arrive renamed name#occ, and a
                # duplicate plain name is likewise summed, never
                # merged into one slot range.
                tapes.append((node[1], node[2]))
            elif node[0] == 'bin' and node[1] in self._BIN_HELPER:
                helpers.add(self._BIN_HELPER[node[1]])
            elif node[0] == 'tcompound' and node[3] in self._BIN_HELPER:
                helpers.add(self._BIN_HELPER[node[3]])
            elif node[0] == 'cast':
                if node[1] == 'cpx':
                    helpers.add('cast_px')
                elif node[1] == 'cfu':
                    helpers.add('cast_funits')
                elif node[1] == 'cinp':
                    helpers.add('signed_tdiv')
            elif node[0] == 'cast2':
                ity = node[3] if len(node) > 3 else None
                if (node[1], ity) == ('px', 'funits') or \
                        (ity is None and node[1] == 'px'):
                    helpers.add('cast_px')
                elif (node[1], ity) == ('funits', 'px') or \
                        (ity is None and node[1] == 'funits'):
                    helpers.add('cast_funits')
                elif (node[1], ity) == ('int', 'px'):
                    helpers.add('signed_tdiv')
            elif node[0] == 'hcall':
                helpers.add(node[1])
            elif node[0] == 'call':
                calls.append(node[1])
        return dict(names=names, tapes=tapes, helpers=helpers,
                    calls=calls,
                    scratch=self._scratch_demand(
                        stmts, may_fns, functions=functions))

    # ---------- shadow identity / allocation plan ----------
    # G (global identity set) is the prep scalar globals in
    # declaration order followed by every global tape element in
    # tape-declaration/index order; an identity is ('scalar', name)
    # or ('tape', name, index).  S (shadow set) is a size-s subset
    # of G chosen by the fixed-point search in _shadow_fixed_point:
    # language-level glyph-context writes and unknown asm WS[]
    # (S = G) are mandatory, a known glyph-context asm WS[] into G
    # adds that identity, and s itself shifts the tape/glyph/frame
    # regions, so classification is evaluated per candidate s.

    def _glyph_effective(self, gi, name, body):
        """Contour glyph or composite glyph (spec 5.5.1 S/R scope).
        A contourless simple glyph emits no program, so its writes
        do not expand S and it never receives a restore column."""
        if any(t.text == 'compose' for t in body):
            return True
        try:
            contours = self._contours_for(gi, name)
            return bool(contours) and any(len(c) for c in contours)
        except Exception:
            return False

    def _call_closure(self, starts):
        seen, stack = set(), [n for n in starts if n in self.fns]
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            stack += [c for c, _p in self.fns[n].calls if c in self.fns]
        return seen

    def _language_access(self, stmts, prep_globals, global_tapes,
                         params=()):
        """Scalar-AST global access of one glyph/fn context.

        Returns (read_or_write, write_identities).  A decl is a
        local (glyph/fn decls never write a global); an assign to a
        prep-global name writes that scalar (compound assign is an
        assign whose RHS reads the var); a tape write with a lit
        index writes that element (clamped as generation clamps),
        any other index expression writes every element of the
        tape; tcompound also reads.  var/tread of a global reads.
        Locally declared names (incl. params) shadow nothing in a
        valid program; treating them as local keeps the analysis
        deterministic for already-diagnosed programs."""
        local = set(params)
        for node in self._ast_walk(stmts):
            if node and node[0] in ('decl', 'tape') \
                    and isinstance(node[1], str):
                local.add(node[1])
        tape_len = dict(global_tapes)
        read = False
        writes = set()
        for node in self._ast_walk(stmts):
            if not node:
                continue
            kind = node[0]
            if kind == 'assign' and node[1] in prep_globals \
                    and node[1] not in local:
                writes.add(('scalar', node[1]))
            elif kind in ('twrite', 'tcompound') \
                    and node[1] in tape_len and node[1] not in local:
                n = tape_len[node[1]]
                idx = node[2]
                if isinstance(idx, tuple) and len(idx) == 2 \
                        and idx[0] == 'lit' \
                        and isinstance(idx[1], int) and n > 0:
                    writes.add(('tape', node[1],
                                min(max(idx[1], 0), n - 1)))
                else:
                    writes |= {('tape', node[1], i) for i in range(n)}
                if kind == 'tcompound':
                    read = True
            elif kind == 'var' and node[1] in prep_globals \
                    and node[1] not in local:
                read = True
            elif kind == 'tread' and node[1] in tape_len \
                    and node[1] not in local:
                read = True
        return (read or bool(writes)), writes

    def _plan_base(self, reachable):
        """s-independent part of the canonical Storage plan.

        Raises ValueError when scalar translation is outside the
        subset.  Cached per reachable set: the fixed-point search
        evaluates many candidate shadow sizes s against one base."""
        key = (tuple(reachable), len(self.asm_ws_writes),
               len(self.asm_rs_reads))
        if key in self._plan_base_cache:
            return self._plan_base_cache[key]
        prep_body = next((b for label, b in self.entries
                          if label == 'prep'), [])
        top_stmts = []
        for label, body in self.entries:
            if label == 'top':
                top_stmts += self._scalar_stmts(body, context='top')
        prep_stmts = self._scalar_stmts(
            prep_body, context='prep') if prep_body else []
        glyph_stmts_list = [
            self._scalar_stmts(
                body, context='glyph',
                unsafe=(gi < len(self.glyph_unsafe)
                        and self.glyph_unsafe[gi]))
            for gi, (_n, body, _t, _p) in enumerate(self.glyphs)]
        glyph_stmts = {name: glyph_stmts_list[gi]
                       for gi, (name, _b, _t, _p)
                       in enumerate(self.glyphs)}
        fn_stmts = {n: self._scalar_stmts(
                        self.fns[n].body, context='fn',
                        env=dict(zip(self.fns[n].params,
                                     self.fn_param_types.get(n, []))))
                    for n in reachable}
        # MayLeakAsm fns (reachable bodies): operand-protection
        # spills are part of each context's scratch demand.
        may_fns = _may_leak_fns(
            {n: dict(body=fn_stmts[n]) for n in reachable})
        top_info = self._context_info(top_stmts, may_fns)
        prep_info = self._context_info(prep_stmts, may_fns)
        prep_globals = list(dict.fromkeys(top_info['names']
                                          + prep_info['names']))
        glyph_info, stab_vars = [], {}
        stab_slots, stab_points = {}, {}
        for gi, (name, _b, _t, _p) in enumerate(self.glyphs):
            info = self._context_info(glyph_stmts_list[gi], may_fns)
            glyph_info.append(info)
            vars_ = []
            sinfo = self.stab_info.get(name)
            contours = self._contours_for(gi, name)
            points = sum(len(c) for c in contours) if contours else 0
            required = 0
            if sinfo and contours:
                # Stab accounting (K06 round 2): a flat 20 slots
                # for every stepping/select, O(1) in P.  The
                # parallel-RNG generation below uses exactly the
                # 20 named vars and stores no per-point field, so
                # the old Continuous max(20, 16 + 4P) reservation
                # (spec draft 5.6.2(8), inherited from the Modify
                # field-tape layout) was dummy inflation: planned
                # with names generation never looked up, shifting
                # the glyph-ephemeral/frame layout and TH101 by
                # 4P for no emitted code.  This diverges from the
                # current spec draft text; reports/round2-k06.md
                # proposes rewriting 5.6.2(8) to the flat 20 (and
                # the Modify storage_plan equivalent, which is
                # outside this change's ownership).
                required = 20
                vars_ = ['__stab_t', '__stab_s', '__stab_x', '__stab_u',
                         '__stab_r', '__stab_d0', '__stab_d1', '__stab_d',
                         '__stab_pt0', '__stab_pt1', '__stab_ux0',
                         '__stab_uy0', '__stab_ux1', '__stab_uy1',
                         '__stab_x0', '__stab_x1', '__stab_pt',
                         '__stab_ax', '__stab_ay', '__stab_aa']
                info['helpers'] |= {'signed_tdiv', 'signed_mod', 'bitop',
                                    'schrage'}
                if sinfo.get('stepping') == 'Continuous' \
                        and sinfo.get('interval', 1) >= 2:
                    info['helpers'].add('lerp32')
            stab_vars[name] = vars_
            stab_slots[name] = required
            stab_points[name] = points
            # EdgeRef Phase 3 Shift stores the displacement once
            # in s_tmp (spec 5.3(3)), and a promoted/out-of-band
            # EdgeRef when Shift does the same (spec 5.4(5), K06):
            # reserve one scratch slot in the glyph ephemeral
            # layout when either exists.  A pure in-band DELTAP
            # when needs no slot and reserves none.
            if contours and info['scratch'] < 1:
                binding_objs = self._binding_objs(gi, contours)
                for node in self._ast_walk(glyph_stmts_list[gi]):
                    if node and node[0] == 'shift':
                        obj = self._shift_obj(gi, contours,
                                              binding_objs, node)
                        if obj is not None and len(obj['pts']) > 1:
                            info['scratch'] = 1
                            break
                if info['scratch'] < 1 and any(
                        self._when_shpix_needed(o['pts'],
                                                o['intervals'],
                                                o['disp'])
                        for o in self._when_ops_info(
                            gi, contours, binding_objs)):
                    info['scratch'] = 1
        fn_info = {n: self._context_info(fn_stmts[n], may_fns)
                   for n in reachable}
        # referenced helpers, dependency closure
        helpers = set()
        for info in [top_info, prep_info, *glyph_info,
                     *fn_info.values()]:
            helpers |= info['helpers']
        closure = set()
        def close(h):
            if h not in closure:
                closure.add(h)
                for d in self._HELPER_DEPS.get(h, ()):
                    close(d)
        for h in sorted(helpers):
            close(h)
        helpers = sorted(closure)
        # frame sizes and interference offsets (longest caller chain)
        frame_size_of = {}
        fn_locals = {}
        for n in reachable:
            fn = self.fns[n]
            locals_ = [x for x in fn_info[n]['names']
                       if x not in fn.params and x not in prep_globals]
            fn_locals[n] = list(fn.params) + locals_
            frame_size_of[('fn', n)] = (len(fn_locals[n])
                                        + fn_info[n]['scratch']
                                        + sum(l for _t, l
                                              in fn_info[n]['tapes']))
        for h in helpers:
            frame_size_of[('helper', h)] = _H.fns[h][0].nslots
        callers = {k: set() for k in frame_size_of}
        def add_edges(caller, info):
            for c in info['calls']:
                if ('fn', c) in callers and caller is not None:
                    callers[('fn', c)].add(caller)
            for h in info['helpers']:
                if ('helper', h) in callers and caller is not None:
                    callers[('helper', h)].add(caller)
        for n in reachable:
            add_edges(('fn', n), fn_info[n])
        for h in helpers:
            for d in self._HELPER_DEPS.get(h, ()):
                if ('helper', d) in callers:
                    callers[('helper', d)].add(('helper', h))
        offsets, visiting = {}, set()
        def offset(k):
            if k in offsets:
                return offsets[k]
            if k in visiting:      # recursion: already TH019
                return 0
            visiting.add(k)
            offsets[k] = max([offset(c) + frame_size_of[c]
                              for c in callers[k]] + [0])
            visiting.discard(k)
            return offsets[k]
        for k in frame_size_of:
            offset(k)
        frame_size = max([offsets[k] + frame_size_of[k]
                          for k in frame_size_of] + [0])
        global_tapes = list(self.top_tapes) + \
            [t for t in prep_info['tapes']
             if t[0] not in [x[0] for x in self.top_tapes]]
        # glyph ephemeral layouts (offsets from the glyph base;
        # stab vars and scratch are compiler scratch, user
        # locals and glyph tapes are glyph-owned)
        glyph_layouts = []
        glyph_eph = 0
        for gi, (name, _b, _t, _p) in enumerate(self.glyphs):
            info = glyph_info[gi]
            locals_ = [x for x in info['names'] if x not in prep_globals]
            locals_ += [v for v in stab_vars[name] if v not in locals_]
            scratch_off = len(locals_)
            tape_off = scratch_off + info['scratch']
            tapes, at = [], tape_off
            for tname, n in info['tapes']:
                tapes.append((tname, at, n)); at += n
            glyph_layouts.append(dict(
                locals=locals_, scratch=info['scratch'],
                scratch_off=scratch_off, tapes=tapes, size=at,
                stab_names=list(stab_vars[name])))
            glyph_eph = max(glyph_eph, at)
        # own-frame offsets (params/locals/tapes; scratch excluded)
        own_frame_offsets = {}
        for n in reachable:
            base_off = offsets[('fn', n)]
            own = {base_off + i for i in range(len(fn_locals[n]))}
            at = base_off + len(fn_locals[n]) + fn_info[n]['scratch']
            for _tname, n_ in fn_info[n]['tapes']:
                own |= set(range(at, at + n_)); at += n_
            own_frame_offsets[n] = own
        # ---- reachability / language access / mandatory shadow ----
        glyph_effective = [self._glyph_effective(gi, name, body)
                           for gi, (name, body, _t, _p)
                           in enumerate(self.glyphs)]
        glyph_reachable = []
        for _name, body, _t, _p in self.glyphs:
            starts = [c for c, _pos in self._resolve(body)[0]]
            glyph_reachable.append(self._call_closure(starts))
        glyph_context_fns = set()
        for gi, fns in enumerate(glyph_reachable):
            if glyph_effective[gi]:
                glyph_context_fns |= fns
        prep_starts = []
        for label, body in self.entries:
            if not label.startswith('glyph:'):
                prep_starts += [c for c, _pos in self._resolve(body)[0]]
        prep_reachable = self._call_closure(prep_starts)
        prep_global_set = set(prep_globals)
        glyph_lang = [self._language_access(stmts, prep_global_set,
                                            global_tapes)
                      for stmts in glyph_stmts_list]
        fn_lang = {n: self._language_access(
                       fn_stmts[n], prep_global_set, global_tapes,
                       params=self.fns[n].params)
                   for n in reachable}
        global_identities = [('scalar', n) for n in prep_globals]
        for tname, n in global_tapes:
            global_identities += [('tape', tname, i) for i in range(n)]
        language_writes = set()
        for gi, (_rw, writes) in enumerate(glyph_lang):
            if glyph_effective[gi]:
                language_writes |= writes
        for n in glyph_context_fns:
            if n in fn_lang:
                language_writes |= fn_lang[n][1]
        unknown_ws = any(
            slot is None and self._asm_glyph_context(
                ctx, fn_name, gi, glyph_effective, glyph_context_fns)
            for ctx, fn_name, _pos, gi, slot, _seq in self.asm_ws_writes)
        mandatory = set(global_identities) if unknown_ws \
            else set(language_writes)
        # tz zero-init helpers (spec 3.3/5.2): referenced by every
        # global tape and every effective (contour/composite)
        # glyph tape longer than 16; a contourless glyph emits no
        # program, so its tapes reference nothing (5.2 helper
        # reference table).  funcStorage is 0, so tz stages take
        # no frame slots, but they count for depth (k+1),
        # function_count/TH110, fpgm length/TH111 and peak.
        tz_lengths = [n for _t, n in global_tapes] + [
            n for gi, layout in enumerate(glyph_layouts)
            if glyph_effective[gi]
            for _t, _off, n in layout['tapes']]
        tz_k = max(((n // 16).bit_length() - 1
                    for n in tz_lengths if n > 16), default=None)
        tz_helpers = ([f'tz_{j}' for j in range(tz_k + 1)]
                      if tz_k is not None else [])
        base = dict(
            tz_k=tz_k, tz_helpers=tz_helpers,
            prep_stmts=prep_stmts, glyph_stmts=glyph_stmts,
            glyph_stmts_list=glyph_stmts_list, fn_stmts=fn_stmts,
            prep_globals=prep_globals, prep_scratch=prep_info['scratch'],
            entry_helpers=(set(top_info['helpers'])
                           | set(prep_info['helpers'])),
            global_tapes=global_tapes, glyph_info=glyph_info,
            fn_info=fn_info, fn_locals=fn_locals, helpers=helpers,
            offsets=offsets, frame_size=frame_size,
            glyph_layouts=glyph_layouts, glyph_eph=glyph_eph,
            own_frame_offsets=own_frame_offsets,
            stab_slots=stab_slots, stab_points=stab_points,
            glyph_effective=glyph_effective,
            glyph_reachable=glyph_reachable,
            glyph_context_fns=glyph_context_fns,
            prep_reachable=prep_reachable,
            glyph_lang=glyph_lang, fn_lang=fn_lang,
            global_identities=global_identities,
            language_writes=language_writes, mandatory=mandatory,
            reachable_set=set(reachable), may_leak_fns=may_fns)
        self._plan_base_cache[key] = base
        return base

    @staticmethod
    def _asm_glyph_context(ctx, fn_name, gi, glyph_effective,
                           glyph_context_fns):
        """Glyph context for S expansion: direct asm in a contour/
        composite glyph, or asm in a fn reachable from such a glyph
        (prep-only and dead fns are not glyph context)."""
        if ctx == 'glyph':
            return gi is not None and gi < len(glyph_effective) \
                and glyph_effective[gi]
        if ctx == 'fn':
            return fn_name in glyph_context_fns
        return False

    def _layout_for_s(self, base, s):
        """Region boundaries for shadow size s (arithmetic only, so
        the fixed-point search stays cheap for a huge global tape).
        Offsets into glyph/frame regions are s-independent."""
        n_scalar = len(base['prep_globals'])
        prep_scratch_base = 1 + n_scalar
        shadow_base = prep_scratch_base + base['prep_scratch']
        tape_base = shadow_base + s
        tape_total = sum(n for _t, n in base['global_tapes'])
        glyph_base = tape_base + tape_total
        frame_base = glyph_base + base['glyph_eph']
        tape_ranges, at = [], 0
        for tname, n in base['global_tapes']:
            tape_ranges.append((tname, at, n)); at += n
        glyph_scratch_offsets, glyph_owned_offsets = set(), set()
        per_glyph_scratch = []
        for layout in base['glyph_layouts']:
            stab = set(layout['stab_names'])
            scratch = {i for i, x in enumerate(layout['locals'])
                       if x in stab}
            scratch |= set(range(layout['scratch_off'],
                                 layout['scratch_off']
                                 + layout['scratch']))
            owned = {i for i, x in enumerate(layout['locals'])
                     if x not in stab}
            for _tname, off, n in layout['tapes']:
                owned |= set(range(off, off + n))
            per_glyph_scratch.append(scratch)
            glyph_scratch_offsets |= scratch
            glyph_owned_offsets |= owned
        return dict(
            shadow=s, shadow_base=shadow_base,
            prep_scratch_base=prep_scratch_base,
            prep_scratch=base['prep_scratch'],
            tape_base=tape_base, tape_total=tape_total,
            tape_ranges=tape_ranges, glyph_base=glyph_base,
            glyph_ephemeral=base['glyph_eph'], frame_base=frame_base,
            frame_size=base['frame_size'],
            total=frame_base + base['frame_size'],
            scalar_slots={1 + i: ('scalar', name)
                          for i, name in enumerate(base['prep_globals'])},
            per_glyph_scratch=per_glyph_scratch,
            glyph_scratch_offsets=glyph_scratch_offsets,
            glyph_owned_offsets=glyph_owned_offsets,
            own_frame_offsets=base['own_frame_offsets'])

    def _classify_asm_access(self, layout, kind, ctx, fn_name, gi, slot):
        """Classify one known asm WS[]/RS[] slot under a layout.

        Returns (forbidden, identity|None, category).  RS[] is
        forbidden only outside the allocation range [0, total);
        any in-range read (reserved/shadow/scratch/frame included)
        is allowed.  WS[] is forbidden for reserved slot 0, shadow,
        compiler scratch (prep scratch, stab vars, glyph
        scratch), a frame slot outside the containing fn's own
        frame, a region the context does not own (prep asm into
        glyph ephemeral/frame, glyph asm into frame, fn asm into
        glyph ephemeral), and out-of-range slots.  WS[] into G or
        into a context-owned non-scratch slot (glyph ephemeral for
        glyph asm, own frame for fn asm) is allowed; the G identity
        is returned for shadow accounting."""
        total = layout['total']
        if slot < 0 or slot >= total:
            return True, None, 'out-of-range'
        if slot == 0:
            return kind == 'WS', None, 'reserved'
        identity = layout['scalar_slots'].get(slot)
        if identity is None and layout['tape_base'] <= slot \
                < layout['tape_base'] + layout['tape_total']:
            rel = slot - layout['tape_base']
            for tname, start, n in layout['tape_ranges']:
                if start <= rel < start + n:
                    identity = ('tape', tname, rel - start)
                    break
        if identity is not None:
            return False, identity, 'global'
        if kind == 'RS':
            return False, None, 'in-range'
        if layout['shadow_base'] <= slot \
                < layout['shadow_base'] + layout['shadow']:
            return True, None, 'shadow'
        if layout['prep_scratch_base'] <= slot \
                < layout['prep_scratch_base'] + layout['prep_scratch']:
            return True, None, 'scratch'
        if layout['glyph_base'] <= slot \
                < layout['glyph_base'] + layout['glyph_ephemeral']:
            if ctx != 'glyph':
                return True, None, 'context'
            off = slot - layout['glyph_base']
            if gi is not None and gi < len(layout['per_glyph_scratch']):
                if off in layout['per_glyph_scratch'][gi]:
                    return True, None, 'scratch'
            elif off in layout['glyph_scratch_offsets'] \
                    and off not in layout['glyph_owned_offsets']:
                return True, None, 'scratch'
            return False, None, 'glyph-ephemeral'
        if layout['frame_base'] <= slot < total:
            off = slot - layout['frame_base']
            if ctx == 'fn' and off in layout['own_frame_offsets'].get(
                    fn_name, ()):
                return False, None, 'own-frame'
            return True, None, 'frame'
        return True, None, 'unowned'

    def _allocation_plan(self, reachable, shadow_size=None,
                         shadow_identities=None):
        """Canonical Storage plan (spec draft 5.2 region order) for
        a given shadow size s = shadow_size and identity set S =
        shadow_identities (identity order = global slot order).

        Regions: reserved slot 0, prep globals, prep scratch+shadow,
        global tape, glyph-shared ephemeral (max over glyphs,
        overlaid), unified frame space (user + referenced-helper
        frames placed by call-graph interference).  Generation
        consumes exactly this plan; TH101 is judged on its total.
        With shadow_size=None the fixed-point search chooses s/S
        (without emitting TH116; resource_stage owns the diag).
        Raises ValueError when scalar translation is outside the
        subset."""
        if shadow_size is None:
            plan, _th116 = self._shadow_fixed_point(reachable)
            return plan
        base = self._plan_base(reachable)
        layout = self._layout_for_s(base, shadow_size)
        slot_map, tape_map, scratch_pools = {}, {}, {}
        for i, name in enumerate(base['prep_globals']):
            slot_map[('main', name)] = 1 + i
        scratch_pools['main'] = (layout['prep_scratch_base'],
                                 base['prep_scratch'])
        for tname, start, n in layout['tape_ranges']:
            tape_map[('global', tname)] = (layout['tape_base'] + start, n)
        for gi, (name, _b, _t, _p) in enumerate(self.glyphs):
            glyph_layout = base['glyph_layouts'][gi]
            for i, x in enumerate(glyph_layout['locals']):
                slot_map[(f'glyph:{name}', x)] = layout['glyph_base'] + i
            scratch_pools[f'glyph:{name}'] = (
                layout['glyph_base'] + glyph_layout['scratch_off'],
                glyph_layout['scratch'])
            for tname, off, n in glyph_layout['tapes']:
                tape_map[(f'glyph:{name}', tname)] = \
                    (layout['glyph_base'] + off, n)
        helper_bases = {}
        for n in reachable:
            at = layout['frame_base'] + base['offsets'][('fn', n)]
            for x in base['fn_locals'][n]:
                slot_map[(n, x)] = at; at += 1
            scratch_pools[n] = (at, base['fn_info'][n]['scratch'])
            at += base['fn_info'][n]['scratch']
            for tname, n_ in base['fn_info'][n]['tapes']:
                tape_map[(n, tname)] = (at, n_); at += n_
        for h in base['helpers']:
            helper_bases[h] = layout['frame_base'] \
                + base['offsets'][('helper', h)]
        identities = list(shadow_identities or [])
        global_slot = {}
        for slot, identity in layout['scalar_slots'].items():
            global_slot[identity] = slot
        for tname, start, n in layout['tape_ranges']:
            for i in range(n):
                global_slot[('tape', tname, i)] = \
                    layout['tape_base'] + start + i
        shadow_targets = [(global_slot[identity],
                           layout['shadow_base'] + i)
                          for i, identity in enumerate(identities)]
        plan = dict(layout)
        # E03 guard allowed intervals per context: G plus
        # context-owned non-scratch slots, as maximal contiguous
        # runs (spec 5.5.1).  Exactly the slots _classify_asm_access
        # allows for a known WS[] in that context.
        g_intervals = []
        if base['prep_globals']:
            g_intervals.append((1, 1 + len(base['prep_globals'])))
        if layout['tape_total']:
            g_intervals.append((layout['tape_base'],
                                layout['tape_base']
                                + layout['tape_total']))
        glyph_intervals = []
        for gi in range(len(self.glyphs)):
            owned = [layout['glyph_base'] + off
                     for off in range(layout['glyph_ephemeral'])
                     if off not in layout['per_glyph_scratch'][gi]]
            glyph_intervals.append(ws_guard.merge_intervals(
                g_intervals + ws_guard.merge_runs(owned)))
        plan['ws_guard_intervals'] = dict(
            prep=ws_guard.merge_intervals(g_intervals),
            glyph=glyph_intervals,
            fn={n: ws_guard.merge_intervals(
                    g_intervals + ws_guard.merge_runs(
                        layout['frame_base'] + off
                        for off in base['own_frame_offsets'].get(n, ())))
                for n in base['fn_stmts']})
        plan.update(
            slot_map=slot_map, tape_map=tape_map,
            scratch_pools=scratch_pools, helpers=base['helpers'],
            entry_helpers=base.get('entry_helpers', set()),
            fn_info=base.get('fn_info', {}),
            glyph_info=base.get('glyph_info', []),
            helper_bases=helper_bases,
            prep_globals=base['prep_globals'],
            global_tapes=base['global_tapes'],
            prep_stmts=base['prep_stmts'],
            glyph_stmts=base['glyph_stmts'],
            glyph_stmts_list=base['glyph_stmts_list'],
            fn_stmts=base['fn_stmts'],
            shadow_identities=identities,
            shadow_targets=shadow_targets,
            global_identities=base['global_identities'],
            language_writes=base['language_writes'],
            mandatory_shadow=base['mandatory'],
            restore_glyphs=[], restore_glyph_indices=[],
            tz_k=base['tz_k'], tz_helpers=base['tz_helpers'],
            glyph_effective=base['glyph_effective'],
            may_leak_fns=base.get('may_leak_fns', frozenset()),
            stab_slots=base['stab_slots'],
            stab_points=base['stab_points'],
            regions=dict(reserved=1,
                         prep_globals=len(base['prep_globals']),
                         prep_scratch=base['prep_scratch'],
                         shadow=shadow_size,
                         global_tape=layout['tape_total'],
                         glyph_ephemeral=base['glyph_eph'],
                         frame=base['frame_size']))
        return plan

    def _shadow_fixed_point(self, reachable):
        """Choose (s, S) and classify known asm WS[]/RS[].

        s = |S| ranges over |L|..|G| ascending, where L is the
        mandatory set (glyph-context language writes, or all of G
        for a glyph-context unknown WS[]).  Under the s layout,
        R(s) = L plus the G identities of known glyph-context
        WS[] writes.  s is valid when |R(s)| <= s, no known WS[]
        is forbidden, and every known RS[] is in range.  The
        smallest valid s wins; S is then the lexicographically
        smallest size-s identity list (identity order) containing
        R(s).  If no s is valid, the plan uses the smallest s with
        |R(s)| <= s and the first forbidden known WS[]/RS[] in
        source order at that s is returned for a TH116 diag.
        Dead-fn accesses are neither classified nor expanded;
        prep-only accesses are classified but never expand S.
        Returns (plan, th116_record|None)."""
        base = self._plan_base(reachable)
        accesses = []
        for kind, records in (('WS', self.asm_ws_writes),
                              ('RS', self.asm_rs_reads)):
            for ctx, fn_name, pos, gi, slot, seq in records:
                if ctx == 'fn' and fn_name not in base['reachable_set']:
                    continue      # dead fn: not emitted/classified
                accesses.append((pos, seq, kind, ctx, fn_name, gi, slot))
        accesses.sort(key=lambda a: (a[0], a[1]))
        mandatory = base['mandatory']
        chosen = None
        first_fitting = None
        for s in range(len(mandatory),
                       len(base['global_identities']) + 1):
            layout = self._layout_for_s(base, s)
            required = set(mandatory)
            forbidden = []
            for pos, seq, kind, ctx, fn_name, gi, slot in accesses:
                if slot is None:
                    continue
                bad, identity, _cat = self._classify_asm_access(
                    layout, kind, ctx, fn_name, gi, slot)
                if kind == 'WS' and identity is not None and \
                        self._asm_glyph_context(
                            ctx, fn_name, gi, base['glyph_effective'],
                            base['glyph_context_fns']):
                    required.add(identity)
                if bad:
                    forbidden.append((pos, seq, kind, ctx, fn_name,
                                      gi, slot))
            if len(required) <= s:
                if first_fitting is None:
                    first_fitting = (s, required, forbidden)
                if not forbidden:
                    chosen = (s, required, None)
                    break
        if chosen is None:
            s, required, forbidden = first_fitting
            chosen = (s, required, forbidden[0])
        s, required, th116 = chosen
        extras = [identity for identity in base['global_identities']
                  if identity not in required]
        identity_order = {identity: i for i, identity
                          in enumerate(base['global_identities'])}
        identities = sorted(
            set(required) | set(extras[:s - len(required)]),
            key=identity_order.__getitem__)
        plan = self._allocation_plan(reachable, s, identities)
        plan['shadow_required'] = [identity for identity
                                   in base['global_identities']
                                   if identity in required]
        plan['shadow_valid'] = th116 is None
        # Restore set R: contour/composite glyphs that directly or
        # via a reachable fn read/write G (language level, known
        # WS[]/RS[] into G, or unknown WS[]/RS[]).  All of S is
        # restored, in global slot order, at each R glyph head;
        # non-R glyphs get no restore column.
        restore_indices = []
        for gi, (name, _b, _t, _p) in enumerate(self.glyphs):
            if not base['glyph_effective'][gi]:
                continue
            hit = base['glyph_lang'][gi][0] or any(
                base['fn_lang'].get(n, (False, ()))[0]
                for n in base['glyph_reachable'][gi])
            if not hit:
                for _pos, _seq, _kind, ctx, fn_name, agi, slot \
                        in accesses:
                    direct = ctx == 'glyph' and agi == gi
                    via_fn = ctx == 'fn' and fn_name in \
                        base['glyph_reachable'][gi]
                    if not (direct or via_fn):
                        continue
                    if slot is None:
                        hit = True
                        break
                    _bad, identity, _cat = self._classify_asm_access(
                        plan, _kind, ctx, fn_name, agi, slot)
                    if identity is not None:
                        hit = True
                        break
            if hit:
                restore_indices.append(gi)
        plan['restore_glyph_indices'] = restore_indices
        plan['restore_glyphs'] = [self.glyphs[gi][0]
                                  for gi in restore_indices]
        return plan, th116


    def _outline_count_helpers(self):
        """(declared, components, base, flatten) for outline counts.

        flatten(name) is the saturating memoized DAG sum of
        (points, contours, depth) over compose components
        (compiler85), or None when a component outline cannot
        be proven here.  Shared by the maxp overflow check and
        by the asm point/contour reference proof (compiler89):
        a composite glyph's glyph zone holds its flattened
        outline points plus the four phantom points, and its
        contours are the flattened contours, so a reference
        proven inside those counts is proven, exactly as for a
        simple glyph.  Formerly the asm proof used only direct
        contours, so every glyph-zone point/contour reference
        in a composite glyph (standalone compose, or a Modify
        glyph whose compose matches the input composite, whose
        components' direct contours are in the contours map)
        was unproven and stopped as TH025/TH108 even at point
        0 / contour 0.  A component that maps to no direct
        contours in Modify (empty and composite alike), a
        missing outline, an undeclared name, or a cycle still
        makes the flattened total unproven (None) and keeps
        the existing diagnostic."""
        cap = 65536
        declared = {}
        for gi, (name, body, _text, pos) in enumerate(self.glyphs):
            declared.setdefault(name, (gi, body, pos))

        def components(body):
            comps, i = [], 0
            while i < len(body):
                if body[i].text == 'compose' and i + 1 < len(body) \
                        and body[i + 1].text == '(':
                    depth, j = 0, i + 1
                    while j < len(body):
                        x = body[j]
                        depth += (x.text == '(') - (x.text == ')')
                        if depth == 0:
                            break
                        if depth == 1 and x.kind == 'string':
                            comps.append(x.text.strip('"'))
                        j += 1
                    i = j
                i += 1
            return comps

        def base(name):
            # (kind, points, contours, components); kind is
            # simple / empty / composite / unknown.
            if name == '.notdef' and name not in declared:
                return ('simple', 8, 2, None)
            if name in declared:
                gi, body, _pos = declared[name]
                comps = components(body)
                if comps:
                    return ('composite', 0, 0, tuple(comps))
                if self._outline_missing(gi, name):
                    return ('unknown', 0, 0, None)
                contours = self._contours_for(gi, name)
                if contours:
                    return ('simple',
                            min(cap, sum(len(c) for c in contours)),
                            min(cap, len(contours)), None)
                if self.known_glyph_names:
                    # Modify: an input composite and an empty
                    # glyph both map to no direct contours here.
                    return ('unknown', 0, 0, None)
                return ('empty', 0, 0, None)
            if isinstance(self.contours, dict) \
                    and name in self.contours:
                contours = self.contours[name]
                if contours:
                    return ('simple',
                            min(cap, sum(len(c) for c in contours)),
                            min(cap, len(contours)), None)
                if self.known_glyph_names:
                    return ('unknown', 0, 0, None)
                return ('empty', 0, 0, None)
            return ('unknown', 0, 0, None)

        flat = {}

        def flatten(root):
            if root in flat:
                return flat[root]
            kind, points, contours, comps = base(root)
            if kind != 'composite':
                flat[root] = (points, contours, 0) \
                    if kind in ('simple', 'empty') else None
                return flat[root]
            stack = [[root, comps, 0, 0, 0, 0]]
            path = {root}
            while stack:
                frame = stack[-1]
                name, fcomps, idx = frame[0], frame[1], frame[2]
                if idx >= len(fcomps):
                    result = (frame[3], frame[4],
                              min(cap, frame[5] + 1))
                    flat[name] = result
                    stack.pop()
                    path.discard(name)
                    if stack:
                        parent = stack[-1]
                        parent[3] = min(cap, parent[3] + result[0])
                        parent[4] = min(cap, parent[4] + result[1])
                        parent[5] = max(parent[5], result[2])
                    continue
                frame[2] = idx + 1
                comp = fcomps[idx]
                if comp in flat:
                    sub = flat[comp]
                elif comp in path:
                    sub = None  # cycle: TH026 already owns it
                else:
                    ckind, cpoints, ccontours, ccomps = base(comp)
                    if ckind in ('simple', 'empty'):
                        sub = (cpoints, ccontours, 0)
                        flat[comp] = sub
                    elif ckind == 'composite':
                        stack.append([comp, ccomps, 0, 0, 0, 0])
                        path.add(comp)
                        continue
                    else:
                        sub = None
                        flat[comp] = None
                if sub is None:
                    for f in stack:
                        flat[f[0]] = None
                    return None
                frame[3] = min(cap, frame[3] + sub[0])
                frame[4] = min(cap, frame[4] + sub[1])
                frame[5] = max(frame[5], sub[2])
            return flat[root]

        return declared, components, base, flatten

    def _maxp_outline_overflow(self):
        """TH063 when an outline maxp field cannot hold the actual
        count (spec 5.2, compiler85).

        maxPoints / maxContours (simple glyphs, auto .notdef
        included), maxCompositePoints / maxCompositeContours
        (flattened composite totals), maxComponentElements and
        maxComponentDepth are uint16 fields; a count over 65,535
        (spec example: three 30,000-point glyphs composed into
        90,000 flattened points) is TH063 BinaryFieldOverflow,
        computed by saturating memoized DAG summation so diamond
        composites do not expand exponentially.  Formerly such a
        program was accepted and the synthesized maxp simply did
        not cover the declared outline (composite fields stayed
        0).  An empty glyph counts 0 points / 0 contours.  A
        component whose outline this stage cannot prove (missing
        outline item, a Modify input glyph that maps to no direct
        contours, an undeclared name) makes only that flattened
        total unproven and is not guessed here; the Modify
        generation route checks the input font's actual counts
        itself (generate._check_outline_maxp_overflow).  Counts at
        or below 65,535 keep the existing bytes."""
        _declared, components, _base, flatten = \
            self._outline_count_helpers()

        for gi, (name, body, _text, pos) in enumerate(self.glyphs):
            comps = components(body)
            over = len(comps) > 65535
            if not self._outline_missing(gi, name):
                contours = self._contours_for(gi, name)
                if contours and (sum(len(c) for c in contours)
                                 > 65535 or len(contours) > 65535):
                    over = True
            if comps:
                result = flatten(name)
                if result is not None and any(
                        v > 65535 for v in result):
                    over = True
            if over:
                self.diag('TH063', pos, glyph=gi)
                return

    def resource_stage(self, toks):
        self._maxp_outline_overflow()
        reach, memo = set(), {}
        def fn_depth(n, stack=()):
            reach.add(n)
            if n in stack:
                return 0  # recursion: TH019 already; do not crash
            if n not in memo:
                memo[n] = 1 + max(
                    [fn_depth(c, stack + (n,))
                     for c, _ in self.fns[n].calls] + [0])
            return memo[n]
        depth = 0
        for label, (calls, _l, _tp) in self.entry_info.items():
            for c, _ in calls:
                depth = max(depth, fn_depth(c))
        th112_emitted = depth > 32
        if th112_emitted:
            self.diag('TH112', 0)
        frame_memo = {}
        def frame_chain(n, stack=()):
            if n in stack:
                return 0
            if n not in frame_memo:
                fn = self.fns[n]
                own = len(fn.params) + len(fn.locals) + \
                    sum(l for _, l in fn.tapes)
                frame_memo[n] = own + max(
                    [frame_chain(c, stack + (n,))
                     for c, _ in fn.calls] + [0])
            return frame_memo[n]
        frame = max([frame_chain(c) for calls, _l, _t in
                     self.entry_info.values() for c, _ in calls] + [0])
        prep_locals = self.entry_info.get('prep', ([], [], []))[1]
        prep_tapes = self.entry_info.get('prep', ([], [], []))[2]
        glyph_eph = 0
        for label, (_c, locals_, tapes) in self.entry_info.items():
            if label.startswith('glyph:'):
                glyph_eph = max(glyph_eph, len(locals_) +
                                sum(l for _, l in tapes))
        shadow = len(prep_locals) if self.has_asm else 0
        total = (1 + len(prep_locals) + shadow
                 + sum(l for _, l in self.top_tapes)
                 + sum(l for _, l in prep_tapes) + glyph_eph + frame)
        # The canonical shadow fixed-point plan is authoritative
        # whenever it can be built, including for programs that
        # already carry a fatal diagnostic: the reported Storage
        # total is then the plan value, not the formula above.
        # Only a plan-construction exception (scalar translation
        # outside the subset) falls back to the formula, and that
        # fallback is reported explicitly in the resource dict.
        self._plan = None
        storage_fallback = False
        try:
            self._plan, th116 = self._shadow_fixed_point(sorted(reach))
        except Exception:
            self._plan, th116 = None, None
            storage_fallback = True
        if self._plan is not None:
            total = self._plan['total']
            frame = self._plan['frame_size']
            glyph_eph = self._plan['glyph_ephemeral']
            shadow = self._plan['shadow']
            if th116 is not None:
                _pos, _seq, _kind, _ctx, _fn, gi, _slot = th116
                self.diag('TH116', _pos, glyph=gi)
        if total > 65535:
            self.diag('TH101', 0)
        # tz call depth (spec 3.3: tz_k depth k+1 <= 12, root is
        # the prep/glyph program): counted in depth/TH112 like
        # any referenced helper, not silently dropped.
        plan0 = self._plan or {}
        if plan0.get('tz_k') is not None:
            depth = max(depth, plan0['tz_k'] + 1)
            if depth > 32 and not th112_emitted:
                self.diag('TH112', 0)
                th112_emitted = True
        # Shared-helper call depth (spec 5.2 table / 5.5.3(9), K08):
        # total depth includes helper chains, e.g. a user chain of
        # 31 whose leaf divides is 31 + depth(signed_tdiv)=2 = 33
        # and must be TH112.  Helper depth from the dependency
        # table: tdiv_pos/bitop/shl5/ashr_spec=1, signed_tdiv/
        # signed_mod/mod_mul_div/schrage=2, lerp32/cast_*=3.
        if self._plan is not None:
            hdepth_memo = {}
            def helper_depth(h):
                if h not in hdepth_memo:
                    hdepth_memo[h] = 1 + max(
                        [helper_depth(d)
                         for d in self._HELPER_DEPS.get(h, ())] + [0])
                return hdepth_memo[h]
            fn_info = plan0.get('fn_info', {})
            total_memo = {}
            def fn_total(n, stack=()):
                if n in stack or n not in self.fns:
                    return 0
                if n not in total_memo:
                    own_helpers = fn_info.get(n, {}).get('helpers', ())
                    total_memo[n] = 1 + max(
                        [fn_total(c, stack + (n,))
                         for c, _ in self.fns[n].calls]
                        + [helper_depth(h) for h in own_helpers]
                        + [0])
                return total_memo[n]
            for label, (calls, _l, _tp) in self.entry_info.items():
                for c, _ in calls:
                    depth = max(depth, fn_total(c))
            for h in plan0.get('entry_helpers', ()):
                depth = max(depth, helper_depth(h))
            eff = plan0.get('glyph_effective', [])
            for gi, info in enumerate(plan0.get('glyph_info', [])):
                if gi < len(eff) and not eff[gi]:
                    continue
                for h in info.get('helpers', ()):
                    depth = max(depth, helper_depth(h))
            if depth > 32 and not th112_emitted:
                self.diag('TH112', 0)
                th112_emitted = True
        # Static peak floors, composed uniformly on the asm
        # residual depth d_cur at each component's execution
        # point (spec 5.2; K06 round8, extended round9).
        # Phase 3 scalar code runs in source order interleaved
        # with asm, so those components take the residual of
        # the last preceding asm block in the same context;
        # Phase 4 when, Phase 5 interpolate and Phase 7 stab
        # run after Phase 3, so they take the final glyph
        # residual.  Phase 0 shadow restore, Phase 1 preserve
        # setup and Phase 2 align/touch/constrain run before
        # Phase 3 at entry depth 0.  Tape zero-init stays
        # entry depth 0 (emitted at the prep/glyph head and
        # at fn entry).  Round9 closes the round8 residual
        # non-uniformity that is implementable in this floor
        # model: (a) user-function call sites compose
        # peak_internal(callee) -- itself the max of the fn
        # body's floors, its asm peak, its tape-access floor
        # and, for direct-asm fns, the RestoreDefaultGS entry
        # (+1) / exit (ret + leak + 1) columns -- on the
        # call-site base via _expr_summary, including the
        # MayLeakAsm spill/reload protection columns of a
        # multi-arg call and the dx-first SWAP/store column
        # of a MayLeakAsm Shift displacement; (b) Phase 2
        # SHP batches (<=254 points), Phase 5 interpolate,
        # shadow save/restore and GS-restore columns carry
        # floors.  Round10 lowers the MayLeakAsm protection
        # columns of 5.5.1/5.5.2 in generation (assign/decl
        # RHS-first SWAP store, binary s_lhs spill, tape
        # s_addr/s_old spills, while/for condition-first
        # SWAP/JROF; if/short-circuit/unary/return/tape-read
        # operands are already top-of-stack) and models the
        # same columns here and in _expr_summary, with the
        # spill slots in the planned scratch pool
        # (tsc.scratch_demand).  Remaining non-uniformity
        # (documented, not hidden): spill/slot
        # widths are 1 in the normal range (exact where the
        # plan gives the slot); a CLEAR inside a callee makes
        # the leak sum an overestimate; shared-helper peaks
        # remain the spec table values via opRelPeak.  A
        # nonzero residual is itself TH115; peak_pos tracks
        # the exceeding component so source order decides the
        # first fatal diagnostic in the resource phase.
        peak = 0
        peak_pos = 0
        def consider(cand, pos):
            nonlocal peak, peak_pos
            if cand > peak:
                peak, peak_pos = cand, pos
        consider(self.asm_peak, 0)
        def residual_before(rkey, pos):
            res = 0
            for apos, after in self._asm_timeline.get(rkey, ()):
                if apos < pos:
                    res = after
                else:
                    break
            return res
        # (body, rkey, scope, kind) for prep/glyph entries
        # and fns.  Scope names match the allocation plan.
        peak_contexts = []
        glyph_entry = 0
        for label, body in self.entries:
            if label.startswith('glyph:'):
                gname = self.glyphs[glyph_entry][0] \
                    if glyph_entry < len(self.glyphs) else label
                peak_contexts.append(
                    (body, ('glyph', glyph_entry, None),
                     f'glyph:{gname}', 'glyph'))
                glyph_entry += 1
            else:
                peak_contexts.append(
                    (body, ('prep', None, None), 'main', 'prep'))
        for fn in self.fns.values():
            peak_contexts.append(
                (fn.body, ('fn', None, fn.name), fn.name, 'fn'))
        # Tape-access column floors per scope (spec 3.3 /
        # 5.5.1), composed on the residual at the access
        # occurrence; tape zero-init at entry depth 0.
        tape_floor = {}   # scope -> (cand, pos)
        if self._plan is not None:
            def _w(v):
                return 1 if v < 32768 else 2
            eff = self._plan.get('glyph_effective', [])
            glyph_scope_ok = {
                f'glyph:{name}' for gi, (name, _b, _t, _p)
                in enumerate(self.glyphs)
                if gi < len(eff) and eff[gi]}
            for (scope, _name), (base, n) in \
                    self._plan['tape_map'].items():
                if scope != 'global' and scope not in glyph_scope_ok \
                        and scope not in self.fns:
                    continue
                if n > 16 or base + n - 1 >= 32768:
                    consider(3, 0)
                elif n:
                    consider(2, 0)
            tape_residual = {}
            for body, rkey, scope, _kind in peak_contexts:
                for idx in range(len(body) - 1):
                    if body[idx + 1].text == '[':
                        key = (scope, body[idx].text)
                        res = residual_before(rkey, body[idx].pos)
                        if res > tape_residual.get(
                                key, (-1, 0))[0]:
                            tape_residual[key] = (res, body[idx].pos)
            contexts = [('main', self._plan['prep_stmts'])]
            contexts += [(f'glyph:{name}', stmts)
                         for (name, _b, _t, _p), stmts
                         in zip(self.glyphs,
                                self._plan['glyph_stmts_list'])]
            contexts += [(n, stmts) for n, stmts
                         in self._plan['fn_stmts'].items()]
            for scope, stmts in contexts:
                for node in self._ast_walk(stmts):
                    if not node or node[0] not in (
                            'tread', 'twrite', 'tcompound'):
                        continue
                    hit = self._plan['tape_map'].get((scope, node[1])) \
                        or self._plan['tape_map'].get(
                            ('global', node[1]))
                    if hit is None:
                        continue
                    base, n = hit
                    unsafe = (len(node) > 3 and node[3]) \
                        if node[0] == 'tread' else \
                        (len(node) > 4 and node[4]) \
                        if node[0] == 'twrite' else \
                        (len(node) > 5 and node[5])
                    if unsafe:
                        floor = 1 + _w(base)
                    else:
                        floor = max(2, 1 + _w(max(n - 1, 0)),
                                    1 + _w(base))
                    res, pos = tape_residual.get(
                        (scope, node[1]), (0, 0))
                    if res + floor > tape_floor.get(
                            scope, (0, 0))[0]:
                        tape_floor[scope] = (res + floor, pos)
        assign_ops = ('=', '+=', '-=', '*=', '/=', '%=',
                      '<<=', '>>=', '&=', '|=', '^=')
        op_rel = {'*': 3, '/': 4, '%': 5, '&': 3, '|': 3,
                  '^': 3, '<<': 2, '>>': 62}
        fn_summaries = {}
        fn_visiting = set()
        def fn_summary(name):
            if name not in self.fns:
                return None
            if name in fn_summaries:
                return fn_summaries[name]
            if name in fn_visiting:
                # Recursion is TH019 already; do not let the
                # peak model diverge or invent a TH102.
                return dict(internal=0, leak=0, may_leak=False,
                            ret=1, prologue=0, w_fid=1)
            fn_visiting.add(name)
            fn = self.fns[name]
            scan = scan_context(fn.body, ('fn', None, name), name)
            direct_asm = any(t.text == 'asm' for t in fn.body)
            ret = 0 if self.fn_ret.get(name) == 'void' else 1
            leak = max(0, self._asm_residual.get(
                ('fn', None, name), 0)) + scan['stmt_leak'] \
                + max(0, scan['return_leak'])
            internal = max(
                scan['peak'],
                self._asm_peak_by_key.get(('fn', None, name), 0),
                tape_floor.get(name, (0, 0))[0])
            if direct_asm:
                # RestoreDefaultGS at entry (after arg spill,
                # stack empty: +1) and at the shared return
                # label (return value + leak under the
                # restore pushes: ret + leak + 1).
                internal = max(internal, 1, ret + leak + 1)
            slot_map = (self._plan or {}).get('slot_map', {})
            prologue = 0
            for i, p in enumerate(fn.params):
                slot = slot_map.get((name, p),
                                    slot_map.get(('main', p), 1))
                prologue = max(prologue, len(fn.params) - i
                               + self._pcs_width(slot))
            fn_order = list((self._plan or {}).get(
                'fn_stmts', self.fns))
            fid = 20 + (fn_order.index(name)
                        if name in fn_order else 0)
            summ = dict(
                internal=internal, leak=leak,
                # Exact MayLeakAsm (tsc.may_leak_fns via the
                # plan): a provably balanced asm callee is not
                # MayLeakAsm and gets no protection column.
                may_leak=bool(
                    name in (self._plan or {}).get(
                        'may_leak_fns', frozenset())
                    or scan['may'] or leak > 0
                    or (self._plan is None and direct_asm)),
                ret=ret, prologue=prologue,
                w_fid=self._pcs_width(fid))
            fn_visiting.discard(name)
            fn_summaries[name] = summ
            return summ
        def scan_context(body, rkey, scope):
            """Peak floors of one context, entry-relative
            (prep/glyph: absolute, entry depth 0).  Returns
            peak/pos plus leak accounting for fn summaries."""
            out = dict(peak=0, pos=0, stmt_leak=0,
                       return_leak=0, may=False)
            def cand(c, pos):
                if c > out['peak']:
                    out['peak'], out['pos'] = c, pos
            def summ(toks):
                v = self._expr_summary(toks, fn_summary)
                out['may'] = out['may'] or v[2]
                return v
            # when-block token spans: Shift displacement there
            # is Phase 4 and covered by the when floor below.
            when_spans = []
            i = 0
            while i < len(body):
                if body[i].text == 'when':
                    j = i + 1
                    while j < len(body) and body[j].text != '{':
                        j += 1
                    if j < len(body):
                        end = _brace_span(body, j)
                        if end is not None:
                            when_spans.append((i, end))
                            i = end
                            continue
                i += 1
            def in_when(idx):
                return any(a <= idx < b for a, b in when_spans)
            def slice_to(i, stops):
                k, depth_ = i, 0
                while k < len(body):
                    x = body[k].text
                    if depth_ == 0 and x in stops:
                        break
                    if x in '([{':
                        depth_ += 1
                    elif x in ')]}':
                        if depth_ == 0:
                            break
                        depth_ -= 1
                    k += 1
                return k
            i = 0
            while i < len(body):
                t = body[i]
                if t.text in assign_ops and not in_when(i):
                    k = slice_to(i + 1, (';', ','))
                    if k > i + 1:
                        v = summ(body[i + 1:k])
                        res = residual_before(rkey, t.pos)
                        # Store columns as generated (5.5.1,
                        # round10): non-MayLeakAsm RHS is
                        # slot/address-first (d_cur + 1 +
                        # relPeak(RHS); compound stacks old
                        # value, tape address + old, under the
                        # RHS plus the operator tail).  A
                        # MayLeakAsm RHS is evaluated first /
                        # with s_addr/s_old spilled, so the
                        # peak is max(relPeak(RHS), net(RHS)
                        # + 1 [+ op tail]) on d_cur (tape
                        # address/spill push floor 2; the idx
                        # column itself is tape_floor).
                        if v[2]:
                            c = res + max(v[0], v[1] + 1)
                            if t.text != '=':
                                rel = op_rel.get(t.text[:-1], 0)
                                c = res + max(2, v[0],
                                              v[1] + 1 + rel)
                            elif i > 0 and body[i - 1].text == ']':
                                c = res + max(2, v[0], v[1] + 1)
                        else:
                            c = res + 1 + v[0]
                            if t.text != '=':
                                rel = op_rel.get(t.text[:-1], 0)
                                if i > 0 and body[i - 1].text == ']':
                                    c = max(c, res + 2 + v[0],
                                            res + 3 + rel)
                                else:
                                    c = max(c, res + 2 + v[0],
                                            res + 1 + 2 + rel)
                        cand(c, t.pos)
                        out['stmt_leak'] += max(0, v[1] - 1)
                    i = k
                    continue
                if t.text == 'return' and i + 1 < len(body) \
                        and body[i + 1].text != ';':
                    k = slice_to(i + 1, (';',))
                    v = summ(body[i + 1:k])
                    cand(residual_before(rkey, t.pos) + v[0],
                         t.pos)
                    out['return_leak'] = max(
                        out['return_leak'], v[1] - 1)
                    i = k
                    continue
                if t.text in ('if', 'while') \
                        and i + 1 < len(body) \
                        and body[i + 1].text == '(':
                    k, depth_ = i + 1, 0
                    while k < len(body):
                        depth_ += (body[k].text == '(') \
                            - (body[k].text == ')')
                        k += 1
                        if depth_ == 0:
                            break
                    v = summ(body[i + 2:k - 1])
                    # while: JROF offset under the condition
                    # (case A), or condition first + offset
                    # push/SWAP when MayLeakAsm (5.5.2 case B,
                    # as generated).  if: IF pops the condition
                    # on top, no offset column either way.
                    if t.text == 'while' and v[2]:
                        cand(residual_before(rkey, t.pos)
                             + max(v[0], v[1] + 1), t.pos)
                    else:
                        cand(residual_before(rkey, t.pos) + v[0]
                             + (1 if t.text == 'while' else 0),
                             t.pos)
                    out['stmt_leak'] += max(0, v[1] - 1)
                    i += 1
                    continue
                if t.text == 'for' and i + 1 < len(body) \
                        and body[i + 1].text == '(':
                    k, depth_ = i + 1, 0
                    while k < len(body):
                        depth_ += (body[k].text == '(') \
                            - (body[k].text == ')')
                        k += 1
                        if depth_ == 0:
                            break
                    seg, segs = [], []
                    for x in body[i + 2:k - 1]:
                        if x.text == ';':
                            segs.append(seg); seg = []
                        else:
                            seg.append(x)
                    segs.append(seg)
                    for si, seg in enumerate(segs[1:]):
                        if seg:
                            v = summ(seg)
                            # for condition: same JROF columns
                            # as while (5.5.2 case A/B).
                            if si == 0 and v[2]:
                                cand(residual_before(rkey, t.pos)
                                     + max(v[0], v[1] + 1), t.pos)
                            else:
                                cand(residual_before(rkey, t.pos)
                                     + v[0]
                                     + (1 if si == 0 else 0),
                                     t.pos)
                            out['stmt_leak'] += max(0, v[1] - 1)
                    i += 1
                    continue
                if t.kind == 'ident' and not in_when(i) \
                        and (i == 0 or body[i - 1].text
                             in (';', '{', '}')) \
                        and i + 1 < len(body) \
                        and body[i + 1].text in ('(', '.'):
                    k = slice_to(i, (';',))
                    # Static geo ops (Phase 2/5) are floored
                    # by the geo column section at their
                    # execution depth, not as Phase 3
                    # expression statements at the source
                    # position residual.
                    geo_static = any(
                        body[m].text in ('AlignToGrid', 'Touch',
                                         'ConstrainTo',
                                         'InterpolateBetween')
                        and m > i and body[m - 1].text == '.'
                        for m in range(i, k))
                    if not geo_static and not any(
                            x.text in assign_ops
                            for x in body[i:k]):
                        v = summ(body[i:k])
                        cand(residual_before(rkey, t.pos)
                             + v[0], t.pos)
                        out['stmt_leak'] += max(0, v[1] - 1)
                        # Shift* displacement inside the
                        # statement: s_tmp store / pt-first
                        # +1, or the MayLeakAsm dx-first
                        # SWAP/store column (dx evaluated
                        # first, then pt/s_tmp pushed on the
                        # leak base).  Without the +1 the
                        # plain receiver form undercounted
                        # versus the parenthesized form
                        # (round8; identical bytecode).
                        for m in range(i, k - 1):
                            if body[m].text in ('Shift', 'ShiftX',
                                                'ShiftY') \
                                    and body[m + 1].text == '(':
                                e, depth_ = m + 1, 0
                                while e < k:
                                    depth_ += \
                                        (body[e].text == '(') \
                                        - (body[e].text == ')')
                                    e += 1
                                    if depth_ == 0:
                                        break
                                if e - 1 > m + 2:
                                    dv = summ(body[m + 2:e - 1])
                                    res = residual_before(
                                        rkey, body[m].pos)
                                    cand(res + (max(dv[0],
                                                    dv[1] + 1)
                                                if dv[2] else
                                                1 + dv[0]),
                                         body[m].pos)
                    i = k
                    continue
                if t.text in ('Shift', 'ShiftX', 'ShiftY') \
                        and not in_when(i) \
                        and i + 1 < len(body) \
                        and body[i + 1].text == '(':
                    k, depth_ = i + 1, 0
                    while k < len(body):
                        depth_ += (body[k].text == '(') \
                            - (body[k].text == ')')
                        k += 1
                        if depth_ == 0:
                            break
                    if k - 1 > i + 2:
                        dv = summ(body[i + 2:k - 1])
                        res = residual_before(rkey, t.pos)
                        cand(res + (max(dv[0], dv[1] + 1)
                                    if dv[2] else 1 + dv[0]),
                             t.pos)
                    i = k
                    continue
                i += 1
            return out
        # Entry contexts compose callee internals at their
        # call sites; reachable fn internals also floor the
        # total entry-relative (a call site the token scan
        # does not reach must not drop the old floor).  Dead
        # fns contribute nothing (spec 5.2).
        for body, rkey, scope, kind in peak_contexts:
            if kind == 'fn':
                continue
            scan = scan_context(body, rkey, scope)
            consider(scan['peak'], scan['pos'])
            if scope in tape_floor:
                consider(*tape_floor[scope])
        if 'global' in tape_floor:
            consider(*tape_floor['global'])
        for name in sorted(reach):
            if name in self.fns:
                consider(fn_summary(name)['internal'],
                         self.fns[name].pos)
        # Shadow save/restore and GS-restore columns.
        plan_d = self._plan or {}
        shadow_targets = plan_d.get('shadow_targets', [])
        prep_residual = self._asm_residual.get(
            ('prep', None, None), 0)
        prep_body = next((b for label, b in self.entries
                          if label == 'prep'), [])
        prep_pos = prep_body[-1].pos if prep_body else 0
        if shadow_targets:
            # prep-end save: PCS s_bak; PCS s; RS; WS on the
            # prep exit residual.
            consider(prep_residual + max(
                max(self._pcs_width(shadow),
                    1 + self._pcs_width(gslot))
                for gslot, shadow in shadow_targets), prep_pos)
        if any(t.text == 'asm' for t in prep_body):
            consider(prep_residual + 1, prep_pos)
        reachable_asm = any(
            any(t.text == 'asm' for t in self.fns[n].body)
            for n in reach if n in self.fns)
        restore_idx = set(plan_d.get('restore_glyph_indices', []))
        # when fragment peak (spec 5.4(5), K06) and the
        # Phase 2/5/3-exit geometry columns, per glyph.
        for gi, (name, body, text, _pos) in enumerate(self.glyphs):
            contours = self._contours_for(gi, name)
            if not contours:
                continue
            s_tmp = 1
            if self._plan is not None:
                s_tmp = self._plan.get('scratch_pools', {}).get(
                    f'glyph:{name}', (1, 0))[0] or 1
            residual = self._asm_residual.get(
                ('glyph', gi, None), 0)
            preserve = gi < len(self.glyph_preserve) \
                and self.glyph_preserve[gi]
            if preserve:
                consider(1, _pos)
            if gi in restore_idx and shadow_targets:
                # Phase 0 restore at entry depth 0:
                # PCS s; PCS s_bak; RS; WS per identity.
                consider(max(
                    max(self._pcs_width(gslot),
                        1 + self._pcs_width(shadow))
                    for gslot, shadow in shadow_targets), _pos)
            direct_asm = any(t.text == 'asm' for t in body)
            if direct_asm or (preserve and reachable_asm):
                # Phase 3 exit RestoreDefaultGS / preserve
                # SCANCTRL+SCANTYPE re-issue: +1 on d_cur.
                consider(residual + 1, _pos)
            # Phase 2 align/touch/constrain SHP batches,
            # Phase 5 interpolate, Phase 3 Shift batches.
            # The max over geo matches equals the max over
            # emitted fragments: a merged/subsumed op's batch
            # is dominated by the covering op's batch on the
            # same points (generation dedupe, spec 3.6.1).
            def batch_peak(pts, with_s_tmp=False):
                best = 0
                pts = list(pts)
                for ci in range(0, len(pts), 254):
                    ch = pts[ci:ci + 254]
                    best = max(
                        best, self._pcs_width(len(ch)),
                        max([j + self._pcs_width(pt)
                             for j, pt in enumerate(ch)] + [0]))
                    if with_s_tmp:
                        best = max(best, len(ch)
                                   + self._pcs_width(s_tmp))
                return best
            binding_objs = self._binding_objs(gi, contours)
            gtext = strip_comments_preserve(text)
            when_spans = []
            for m in re.finditer(
                    r'when\s*\(\s*ppem\s*\)\s*\{', gtext):
                depth, k = 1, m.end()
                while k < len(gtext) and depth:
                    depth += {'{': 1, '}': -1}.get(gtext[k], 0)
                    k += 1
                when_spans.append((m.start(), k))
            total_pts = sum(len(c) for c in contours)
            for m in self._GEO_RE.finditer(gtext):
                if any(a <= m.start() < b for a, b in when_spans):
                    continue
                method = m.group('method')
                pos = _pos + m.start()
                aliases, token_aliases = self._aliases_at(
                    binding_objs, pos)
                try:
                    obj = self._geo_object(
                        contours, m.group('head'),
                        m.group('members'), aliases)
                except Exception:
                    obj = None
                if obj is None or not obj.get('pts'):
                    continue
                if method in ('AlignToGrid', 'Touch',
                              'ConstrainTo'):
                    if obj['kind'] == 'pair':
                        outer, inner = obj['outer'], obj['inner']
                        c = max(
                            self._pcs_width(min(outer['pts'])),
                            batch_peak(
                                [p for p in outer['pts']
                                 if p != min(outer['pts'])]),
                            self._pcs_width(min(inner['pts'])),
                            batch_peak(
                                [p for p in inner['pts']
                                 if p != min(inner['pts'])]))
                        if method == 'ConstrainTo':
                            # MIRP: pt push, CVT index push
                            arg_n = re.sub(
                                r'\s+', '', m.group('arg'))
                            while arg_n.startswith('(') \
                                    and arg_n.endswith(')'):
                                arg_n = arg_n[1:-1]
                            tm = re.fullmatch(
                                r'Tokens\.(\w+)', arg_n)
                            tok = tm.group(1) if tm else \
                                token_aliases.get(arg_n)
                            d = self.token_defs.get(tok) \
                                if tok else None
                            idx = (d['index'] or 0) if d else 0
                            c = max(c, 1 + self._pcs_width(idx))
                        consider(c, pos)
                    elif obj['kind'] == 'edge':
                        consider(max(
                            self._pcs_width(obj['rep']),
                            batch_peak(
                                [p for p in obj['pts']
                                 if p != obj['rep']])), pos)
                    else:
                        consider(self._pcs_width(obj['rep']), pos)
                elif method == 'InterpolateBetween':
                    # SRP1/SRP2/SLOOP/IP column on the Phase 3
                    # exit residual (spec 5.3(5)).
                    consider(residual + max(
                        1, self._pcs_width(max(total_pts - 1, 0))),
                        pos)
                else:  # Shift / ShiftX / ShiftY batch column
                    # Displacement summary from the token
                    # slice at the method token.
                    dv = (1, 1, False, False)
                    for ti, tok in enumerate(body):
                        if tok.text == method \
                                and pos <= tok.pos < _pos + m.end() \
                                and ti + 1 < len(body) \
                                and body[ti + 1].text == '(':
                            k, depth_ = ti + 1, 0
                            while k < len(body):
                                depth_ += \
                                    (body[k].text == '(') \
                                    - (body[k].text == ')')
                                k += 1
                                if depth_ == 0:
                                    break
                            if k - 1 > ti + 2:
                                dv = self._expr_summary(
                                    body[ti + 2:k - 1], fn_summary)
                            break
                    res = residual_before(('glyph', gi, None), pos)
                    leak_base = max(0, dv[1] - 1) if dv[2] else 0
                    if len(obj['pts']) > 1:
                        consider(res + leak_base + batch_peak(
                            obj['pts'], with_s_tmp=True), pos)
                    else:
                        consider(res + leak_base + 1
                                 + self._pcs_width(obj['pts'][0])
                                 if dv[2] else
                                 res + self._pcs_width(
                                     obj['pts'][0]), pos)
            if name in self.stab_info:
                consider(residual + 9,
                         self.stab_info[name].get('_pos', _pos))
            binding_objs = self._binding_objs(gi, contours)
            for o in self._when_ops_info(gi, contours,
                                         binding_objs):
                consider(residual + self._when_peak(
                    o['pts'], o['intervals'], o['disp'],
                    s_tmp=s_tmp), o.get('pos', 0))
        if peak > 256:
            # Position: the exceeding component (so an
            # earlier asm TH115 in the same resource phase
            # still wins by source order).
            self.diag('TH102', peak_pos)
        # Twilight points (spec 3.2.2): Zone 0 references in
        # prep/glyph asm and in reachable functions, counted
        # at a constant point or a proven upper bound
        # (compiler41); a dead function's asm does not
        # count.  compiler76: the bound-only requirement is
        # no longer capped at 65,535 in zone0_ref, so a
        # proven bound over 65,534 reaches this TH109 like
        # a constant point over 65,534.
        twilight = max([n for ctx, fn_name, n in self._asm_zone0
                        if ctx != 'fn' or fn_name in reach] + [0])
        if twilight > 65535:
            self.diag('TH109', 0)
        # Unproven Zone 0 points (compiler77 direct,
        # compiler78 indirect RP): a negative constant, a
        # lower end below / not proven
        # at 0, or an unproven upper end cannot be covered
        # by the twilight allocation above, so the reachable
        # ones stop as TH109 (the existing twilight
        # allocation diagnostic, in this resource phase:
        # TH116 still outranks it, and an unknown-effect
        # block was already TH115 in stab_asm_stage and is
        # not recorded here).  A dead function's asm is not
        # emitted and does not diagnose, as for the
        # requirement.  The first such block in source order
        # is reported.
        zone0_bad = [(pos, gi) for ctx, fn_name, pos, gi
                     in self._asm_zone0_bad
                     if ctx != 'fn' or fn_name in reach]
        # Unproven zone-number operands (compiler79) stop
        # the same way: a SZP*/SHZ operand that cannot be
        # proven inside [0, 1] selects a zone that does not
        # exist, which no twilight allocation covers.  The
        # first such block (Zone 0 point or zone number) in
        # source order is reported, as TH109.
        zone0_bad += [(pos, gi) for ctx, fn_name, pos, gi
                      in self._asm_zone_bad
                      if ctx != 'fn' or fn_name in reach]
        if zone0_bad and twilight <= 65535:
            pos, gi = min(zone0_bad)
            self.diag('TH109', pos, glyph=gi)
        # Proven (points, contours) of a declared glyph for
        # the asm reference proofs below (compiler89): a
        # composite (compose) glyph's counts are its
        # flattened component totals, not its direct
        # contours (which Modify maps to none and the RECT
        # default would misstate); a simple glyph's are its
        # direct contours.  None when unproven (missing
        # outline, empty direct contours, or a component
        # whose outline cannot be proven here).
        _count_helpers = None

        def glyph_outline_counts(gi):
            nonlocal _count_helpers
            if gi is None or gi >= len(self.glyphs):
                return None
            name, body = self.glyphs[gi][0], self.glyphs[gi][1]
            if _count_helpers is None:
                _count_helpers = self._outline_count_helpers()
            _declared, components, _base, flatten = \
                _count_helpers
            if components(body):
                result = flatten(name)
                return result[:2] if result is not None else None
            if self._outline_missing(gi, name):
                return None
            contours = self._contours_for(gi, name)
            if not contours:
                return None
            return (sum(len(c) for c in contours), len(contours))

        # SHC contour numbers (compiler80): the popped
        # contour must be proven inside the range of the
        # zone ZP2 points at in every execution context
        # that can reach the block.  The twilight zone's
        # points form its single contour 0, so ZP2=0
        # admits contour 0 only; the glyph zone admits
        # [0, contour_count), where the count is the
        # declared glyph's (the RECT default is one
        # contour; a Modify glyph's count comes from the
        # input font; a composite glyph's count is its
        # flattened component total, compiler89) and prep
        # admits no glyph contour, zone 1 there having no
        # outline.  An unproven ZP2 must satisfy both
        # zones, so only contour 0 in a glyph with at
        # least one contour passes.  A glyph with no
        # proven count (empty, missing outline, or a
        # component whose outline cannot be proven here)
        # is unproven, so a glyph-zone SHC there is not
        # proven either.  A negative
        # or lower-unproven contour, or one with no
        # proven upper bound, is unproven in every
        # context.  A function is judged against every
        # entry context that can call it, transitively
        # (prep included); a dead function's asm is not
        # emitted and does not diagnose.  The first such
        # block in source order is reported, as TH108,
        # the existing contour index diagnostic (this
        # resource phase: TH116 still outranks it, and an
        # unknown-effect block was already TH115 in
        # stab_asm_stage and is not recorded here).
        if self._asm_contour_refs:
            def glyph_count(gi):
                counts = glyph_outline_counts(gi)
                return counts[1] if counts is not None else None
            fn_counts = {}
            queue = []
            glyph_entry = 0
            for label, _body in self.entries:
                if label.startswith('glyph:'):
                    count = glyph_count(glyph_entry)
                    glyph_entry += 1
                else:
                    count = 0
                calls = self.entry_info.get(
                    label, ([], [], []))[0]
                queue += [(c, count) for c, _p in calls]
            while queue:
                fn_name, count = queue.pop()
                seen = fn_counts.setdefault(fn_name, set())
                if count in seen or fn_name not in self.fns:
                    continue
                seen.add(count)
                queue += [(c, count)
                          for c, _p in self.fns[fn_name].calls]
            contour_bad = []
            for ctx, fn_name, pos, gi, refs \
                    in self._asm_contour_refs:
                if ctx == 'glyph':
                    counts = {glyph_count(gi)}
                elif ctx == 'fn':
                    counts = fn_counts.get(fn_name, set())
                else:
                    counts = {0}
                for lower, bound, zp2 in refs:
                    for count in counts:
                        if zp2 == 0:
                            limit = 0
                        elif count is None:
                            limit = None
                        elif zp2 == 1:
                            limit = count - 1
                        else:
                            limit = min(0, count - 1)
                        if not isinstance(lower, int) \
                                or lower < 0 \
                                or not isinstance(bound, int) \
                                or limit is None \
                                or bound > limit:
                            contour_bad.append((pos, gi))
                            break
                    else:
                        continue
                    break
            if contour_bad:
                pos, gi = min(contour_bad)
                self.diag('TH108', pos, glyph=gi)
        # Glyph-zone point numbers (compiler81 direct,
        # compiler82 indirect RP, compiler83 unproven-entry
        # RP under a register proven 1): a point
        # reference whose zone register is proven 1, or
        # unknown, must be proven inside the glyph zone of
        # every execution context that can reach the block.
        # The glyph zone holds the outline points plus the
        # four phantom points, so the declared glyph (the
        # RECT default is four outline points; a Modify
        # glyph's count comes from the input font; a
        # composite glyph's count is its flattened
        # component total, compiler89) admits
        # [0, outline points + 4), and prep admits no
        # glyph-zone point, no glyph being loaded there.
        # An unproven zone must satisfy both zones, so it
        # additionally fits the twilight range above.  A
        # glyph with no proven count (empty, missing
        # outline, or a component whose outline cannot be
        # proven here) is unproven, so a glyph-zone point
        # there is not proven either.  A negative or
        # lower-unproven point, or one with no proven upper
        # bound, is unproven in every context.  A function
        # is judged against every entry context that can
        # call it, transitively (prep included); a dead
        # function's asm is not emitted and does not
        # diagnose.  The first such block in source order
        # is reported, as TH025, the existing index-out-of-
        # bounds diagnostic, in this resource phase (its
        # tape-index form is a type-phase diagnostic; the
        # point-count decision here is a resource decision
        # like the TH108 contour count above, so TH116
        # still outranks it, and an unknown-effect block
        # was already TH115 in stab_asm_stage and is not
        # recorded here).
        if self._asm_point_refs:
            def glyph_point_limit(gi):
                counts = glyph_outline_counts(gi)
                return counts[0] + 3 if counts is not None \
                    else None
            fn_limits = {}
            queue = []
            glyph_entry = 0
            for label, _body in self.entries:
                if label.startswith('glyph:'):
                    limit = glyph_point_limit(glyph_entry)
                    glyph_entry += 1
                else:
                    limit = -1
                calls = self.entry_info.get(
                    label, ([], [], []))[0]
                queue += [(c, limit) for c, _p in calls]
            while queue:
                fn_name, limit = queue.pop()
                seen = fn_limits.setdefault(fn_name, set())
                if limit in seen or fn_name not in self.fns:
                    continue
                seen.add(limit)
                queue += [(c, limit)
                          for c, _p in self.fns[fn_name].calls]
            point_bad = []
            for ctx, fn_name, pos, gi, refs \
                    in self._asm_point_refs:
                if ctx == 'glyph':
                    limits = {glyph_point_limit(gi)}
                elif ctx == 'fn':
                    limits = fn_limits.get(fn_name, set())
                else:
                    limits = {-1}
                for lower, bound, zpv in refs:
                    for limit in limits:
                        if limit is not None and zpv is None:
                            limit = min(limit, 65534)
                        if not isinstance(lower, int) \
                                or lower < 0 \
                                or not isinstance(bound, int) \
                                or limit is None \
                                or bound > limit:
                            point_bad.append((pos, gi))
                            break
                    else:
                        continue
                    break
            if point_bad:
                pos, gi = min(point_bad)
                self.diags.append(Diagnostic(
                    'TH025', pos, phase='resource', glyph=gi))
        # CVT entries required by asm CVT references
        # (compiler46): prep/glyph asm and reachable functions
        # count, a dead function's asm does not (as twilight).
        # The emitted table is the token entries padded with
        # zero entries up to this requirement (generate), so
        # a constant index over 65,534 needs over 65,535
        # entries and is TH105, like a token overflow; a
        # bounded dynamic index over 65,534 is recorded by
        # cvt_ref as cvt_bad instead of being capped at
        # 65,535 (compiler75) and diagnoses just below.
        asm_cvt = max([n for ctx, fn_name, n in self._asm_cvt
                       if ctx != 'fn' or fn_name in reach] + [0])
        if asm_cvt > 65535:
            self.diag('TH105', 0)
        # Unproven / uncoverable CVT indices (compiler74,
        # compiler75): a negative constant, a lower end
        # below / not proven at 0, an unproven upper end,
        # or a proven upper end over 65,534 cannot be
        # covered by the padding above, so the reachable
        # ones stop as
        # TH105 (the existing CVT allocation diagnostic, in
        # this resource phase: TH116 still outranks it, and
        # an unknown-effect block was already TH115 in
        # stab_asm_stage and is not recorded here).  A dead
        # function's asm is not emitted and does not
        # diagnose, as for the requirement.  The first such
        # block in source order is reported.
        cvt_bad = [(pos, gi) for ctx, fn_name, pos, gi
                   in self._asm_cvt_bad
                   if ctx != 'fn' or fn_name in reach]
        if cvt_bad and asm_cvt <= 65535:
            pos, gi = min(cvt_bad)
            self.diag('TH105', pos, glyph=gi)
        plan = self._plan or {}
        # Output function count (spec 5.7.7.2): reachable user
        # functions plus referenced shared helpers, tz stages
        # included.  Diagnosed in the resource phase so TH110
        # precedes the generation phase's TH111 bytecode-length
        # diagnostic (7.1.2).
        function_count = len(reach) + len(plan.get('helpers', [])) \
            + len(plan.get('tz_helpers', []))
        if function_count > 65535:
            self.diag('TH110', 0)
        return {'depth': depth, 'storage': total, 'frame': frame,
                'peak': peak, 'reachable': sorted(reach),
                'glyph_ephemeral': glyph_eph, 'shadow': shadow,
                'asm_peak': self.asm_peak,
                'fn_peak_internal': {
                    n: fn_summaries[n]['internal']
                    for n in sorted(reach)
                    if n in fn_summaries},
                'asm_residual_glyph': [
                    self._asm_residual.get(('glyph', gi, None), 0)
                    for gi in range(len(self.glyphs))],
                'asm_ws_writes': [(c, f, s)
                                  for c, f, _p, _g, s, _q
                                  in self.asm_ws_writes],
                'asm_ws_dynamic': sum(
                    1 for _c, _f, _p, _g, s, _q in self.asm_ws_writes
                    if s is None),
                'asm_rs_reads': [(c, f, s)
                                 for c, f, _p, _g, s, _q
                                 in self.asm_rs_reads],
                'asm_rs_dynamic': sum(
                    1 for _c, _f, _p, _g, s, _q in self.asm_rs_reads
                    if s is None),
                'storage_regions': plan.get('regions'),
                'storage_fallback': storage_fallback,
                'storage_source': 'fallback' if storage_fallback
                else 'plan',
                'shadow_identities': plan.get('shadow_identities', []),
                'shadow_targets': plan.get('shadow_targets', []),
                'shadow_required': plan.get('shadow_required', []),
                'restore_glyphs': plan.get('restore_glyphs', []),
                'stab_slots': plan.get('stab_slots', {}),
                'helpers': plan.get('helpers', [])
                + plan.get('tz_helpers', []),
                'tz_k': plan.get('tz_k'),
                'tz_helpers': plan.get('tz_helpers', []),
                'twilight': twilight,
                'asm_cvt': asm_cvt,
                'function_count': function_count,
                'cvt_count': len(getattr(self, '_cvt_count', []) or [])}


    # ---------- scalar source -> tsc AST -> bytecode ----------
    def _scalar_expr(self, toks):
        """Token slice -> tsc AST tuple. Raises ValueError outside subset.

        In typed mode (K05 round4, _scalar_stmts(typed=True)) literal
        nodes carry their scalar type as a trailing element
        ('lit', value, type) so the Modify Program validator can
        re-check unit consistency downstream.  A plain int literal 0
        stays unannotated: it is zero-polymorphic in comparisons
        (spec 2.6.1/3.4), and annotating it 'int' would make the
        validator reject e.g. px == 0 with TH038.  Untyped mode
        (internal plan/generation) emits the legacy form unchanged.
        Typed mode also constant-folds the spec 2.6.1 unary-minus
        exception directly: a '-' immediately before a literal whose
        internal value is exactly 2147483648 (int / funits / frames /
        px raw) becomes ('lit', -2147483648, type), because the
        Modify Program form requires every lit to be a signed
        32-bit integer and the source value is the minimum, not
        the out-of-range positive intermediate (spec 2.6.1: negative
        literals are parsed as unary minus and constant-folded).
        Parenthesised or doubled forms do not fold here; they are
        TH049 in the source diagnostics, which stop the Modify
        source route before this AST is built."""
        _state = getattr(self, '_scalar_state', None)
        typed = bool(_state and _state.get('typed'))
        def lit(value, ty=None):
            if typed and ty in KNOWN_TYPES:
                return ('lit', value, ty)
            return ('lit', value)
        pos = [0]
        def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
        def nxt():
            t = peek(); pos[0] += 1; return t
        def primary():
            t = nxt()
            if t is None:
                raise ValueError('eof')
            if t.text == '(':
                v = or_expr()
                if not peek() or nxt().text != ')':
                    raise ValueError('paren')
                return v
            if t.kind in UNITS:
                return lit(t.value, t.kind)
            if t.kind == 'int':
                # 0 stays unannotated (zero-polymorphic, see above)
                return lit(t.value, 'int' if t.value != 0 else None)
            if t.text in ('true', 'false'):
                return lit(1 if t.text == 'true' else 0, 'bool')
            if t.text == 'ppem':
                return ('ppem',)
            if t.text == 'Tokens':
                if not peek() or nxt().text != '.':
                    raise ValueError('Tokens')
                name = nxt().text
                d = self.token_defs.get(name)
                if d is None:
                    self.diag('TH005', t.pos); return ('lit', 0)
                if d['kind'] == 'const':
                    return lit(d['value'] or 0, d.get('type'))
                return ('rcvt', d['index'] or 0)
            if t.text == 'cast':
                if not peek() or nxt().text != '<':
                    raise ValueError('cast')
                target = nxt().text
                if not peek() or nxt().text != '>':
                    raise ValueError('cast')
                if not peek() or nxt().text != '(':
                    raise ValueError('cast')
                start = pos[0]
                depth = 1
                j = start
                while j < len(toks) and depth:
                    depth += (toks[j].text == '(') - (toks[j].text == ')')
                    j += 1
                inner_toks = toks[start:j - 1] if depth == 0 else toks[start:]
                ity = self._infer(
                    inner_toks, emit=False,
                    env=getattr(self, '_scalar_env', None))[0] \
                    if inner_toks else None
                inner = or_expr()
                if not peek() or nxt().text != ')':
                    raise ValueError('cast')
                return ('cast2', target, inner, ity)
            if t.kind in ('ident', 'keyword'):
                name = t.text
                # tape index / member
                if peek() and peek().text == '[':
                    nxt(); idx = or_expr()
                    if not peek() or nxt().text != ']':
                        raise ValueError('index')
                    uniq, _n = self._tape_resolve(name)
                    return ('tread', uniq, idx, self._in_unsafe())
                if peek() and peek().text == '.':
                    nxt(); member = nxt().text
                    if member == 'length':
                        _uniq, n = self._tape_resolve(name)
                        # ident.length is a plain int constant, not
                        # zero-polymorphic (spec 3.4.3), even when 0
                        return lit(n if n is not None
                                   else self._tape_len(name), 'int')
                    raise ValueError('member')
                if peek() and peek().text == '(':
                    nxt(); args = []
                    if peek() and peek().text != ')':
                        while True:
                            args.append(or_expr())
                            if peek() and peek().text == ',':
                                nxt(); continue
                            break
                    if not peek() or nxt().text != ')':
                        raise ValueError('call')
                    return ('call', name, args)
                return ('var', name)
            raise ValueError(t.text)
        def unary():
            t = peek()
            if t and t.text in ('-', '+', '!', '~'):
                nxt()
                if t.text == '-' and typed:
                    nt = peek()
                    if nt is not None and nt.kind in ('int',) + UNITS \
                            and isinstance(nt.value, int) \
                            and not isinstance(nt.value, bool) \
                            and nt.value == 2147483648:
                        nxt()
                        return lit(-2147483648,
                                   nt.kind if nt.kind in UNITS
                                   else 'int')
                v = unary()
                if t.text == '+':
                    return v
                if t.text == '~':
                    return ('bin', '^', v, lit(-1, 'int'))
                return ('un', t.text, v)
            return primary()
        def level(sub, ops, node='bin'):
            def parse():
                v = sub()
                while peek() and peek().text in ops:
                    o = nxt().text; v2 = sub()
                    if o == '&&':
                        v = ('and', v, v2)
                    elif o == '||':
                        v = ('or', v, v2)
                    else:
                        v = ('bin', o, v, v2)
                return v
            return parse
        mul = level(unary, ('*', '/', '%'))
        add = level(mul, ('+', '-'))
        shift = level(add, ('<<', '>>'))
        rel = level(shift, ('<', '>', '<=', '>='))
        eq = level(rel, ('==', '!='))
        band = level(eq, ('&',))
        bxor = level(band, ('^',))
        bor = level(bxor, ('|',))
        land = level(bor, ('&&',))
        or_expr = level(land, ('||',))
        v = or_expr()
        if pos[0] != len(toks):
            raise ValueError('trailing')
        return v

    def _tape_len(self, name):
        for n, length in self.top_tapes:
            if n == name:
                return length
        for fn in self.fns.values():
            for n, length in fn.tapes:
                if n == name:
                    return length
        for _label, (_c, _l, tapes) in getattr(self, 'entry_info', {}).items():
            for n, length in tapes:
                if n == name:
                    return length
        return 0

    def _tape_resolve(self, name):
        """Lexical tape identity: (unique_name, length|None).

        Each non-global tape declaration occurrence is renamed
        ``name#occ`` at translation (spec 3.3 non-shared
        allocation: sibling compute blocks redeclaring the same
        name get distinct slots, summed in tapeLen).  A reference
        resolves to the innermost visible declaration; with none
        visible it keeps the plain name, i.e. a global (prep/top)
        tape, whose declaration keeps its plain name so glyph/fn
        references match it."""
        state = getattr(self, '_scalar_state', None)
        if state is not None:
            for scope in reversed(state['scopes']):
                if name in scope:
                    return scope[name]
        return name, None

    def _in_unsafe(self):
        state = getattr(self, '_scalar_state', None)
        return bool(state and state['unsafe'] > 0)

    def _scalar_block(self, toks, unsafe_block=False):
        """Translate a nested block with a fresh tape scope.

        unsafe depth is lexical: it is entered only by an unsafe
        block (or the glyph unsafe modifier, passed as the initial
        depth) and never crosses a fn/compute/glyph boundary,
        because each context translation starts a fresh state."""
        state = self._scalar_state
        state['scopes'].append({})
        state['block_depth'] += 1
        if unsafe_block:
            state['unsafe'] += 1
        try:
            return self._scalar_stmts_inner(toks)
        finally:
            if unsafe_block:
                state['unsafe'] -= 1
            state['block_depth'] -= 1
            state['scopes'].pop()

    def _scalar_stmts(self, toks, env=None, context=None,
                      unsafe=False, typed=False):
        """env: extra name->type map (fn params) for cast dispatch.
        context: 'prep'/'top' (direct tape decls are global, plain
        name), 'glyph'/'fn' (every tape decl is a distinct
        occurrence).  unsafe: initial lexical unsafe depth (glyph
        unsafe modifier).  typed (K05 round4): emit trailing scalar
        type annotations on decl/lit/tape nodes (the Modify direct
        API annotation form) so a source-derived Program carries
        its unit types into downstream validation; the type
        environment is the one type_stage built (_infer over scoped
        / global declarations, fn param env, tape element types).
        Internal plan/generation callers keep typed=False and the
        legacy AST, so their bytecode is unchanged.  A nested call
        (for-init/update) inherits the outer state's typed flag."""
        if getattr(self, '_scalar_state', None) is not None:
            return self._scalar_stmts_inner(toks)
        self._scalar_state = dict(
            context=context, scopes=[{}], unsafe=1 if unsafe else 0,
            block_depth=0, typed=typed)
        saved = getattr(self, '_scalar_env', None)
        if env is not None:
            self._scalar_env = env
        try:
            return self._scalar_stmts_inner(toks)
        finally:
            self._scalar_env = saved
            self._scalar_state = None

    def _scalar_stmts_inner(self, toks):
        """Statement token slice -> tsc AST statement list (subset).
        Geometric/when/stab/compose statements are skipped here (they
        are generated by the geometry/phase path); asm becomes raw."""
        out = []
        i = 0
        def stmt_end(i):
            depth = 0
            while i < len(toks):
                if toks[i].text in '([{':
                    depth += 1
                elif toks[i].text in ')]}':
                    depth -= 1
                elif depth == 0 and toks[i].text == ';':
                    return i
                i += 1
            return i
        while i < len(toks):
            t = toks[i]
            if t.text == ';':
                i += 1; continue
            if t.text in ('var', 'val') and i + 1 < len(toks):
                # selector / TokenRef binding: not scalar
                end = stmt_end(i)
                seg = toks[i:end]
                if any(x.text in ('VerticalPair', 'HorizontalBar', 'Contour',
                                  'Baseline', 'CapHeight', 'raw_pt',
                                  'TokenRef') or x.text in GEO_TYPES or
                       self._geo_handle_at(x.text, x.pos)
                       is not None or
                       x.text in self._geo_env_at(x.pos)[1]
                       for x in seg):
                    i = end + 1; continue
                name = toks[i + 1].text
                eq = next((q for q in range(i, end) if toks[q].text == '='),
                          None)
                ann = None
                if self._scalar_state.get('typed'):
                    if i + 3 < end and toks[i + 2].text == ':' \
                            and toks[i + 3].text in KNOWN_TYPES:
                        ann = toks[i + 3].text
                    elif eq is not None:
                        # unannotated decl: the initializer's
                        # inferred type is the binding type
                        try:
                            _ty = self._infer(
                                toks[eq + 1:end], t.pos, emit=False,
                                env=getattr(self, '_scalar_env',
                                            None))[0]
                        except Exception:  # noqa: BLE001 - ann is best-effort
                            _ty = None
                        if _ty in KNOWN_TYPES:
                            ann = _ty
                if eq is None:
                    decl = ('decl', name, ('lit', 0))
                else:
                    decl = ('decl', name,
                            self._scalar_expr(toks[eq + 1:end]))
                out.append(decl + (ann,) if ann else decl)
                i = end + 1; continue
            if t.text == 'tape' and i + 1 < len(toks) and toks[i + 1].text == '<':
                # tape < T , N > name ;
                span = self._tape_span(toks, i)
                if span is None:
                    raise ValueError('tape')
                v, _ty, c, _err = self._const_eval(span['length'])
                name = span['name_tok'].text
                length = v if c else 0
                state = self._scalar_state
                if state['context'] in ('prep', 'top') \
                        and state['block_depth'] == 0:
                    uniq = name     # global tape: plain identity
                else:
                    self._tape_occ += 1
                    uniq = f'{name}#{self._tape_occ}'
                state['scopes'][-1][name] = (uniq, length)
                elem = span['elem'][0].text if span['elem'] else None
                if state.get('typed') and elem in KNOWN_TYPES:
                    out.append(('tape', uniq, length, elem))
                else:
                    out.append(('tape', uniq, length))
                i = span['end']; continue
            if t.text == '{':
                end = _brace_span(toks, i)
                if end is None:
                    raise ValueError('block')
                out += self._scalar_block(toks[i + 1:end - 1])
                i = end; continue
            if t.text in ('compute', 'unsafe'):
                j = i + 1; flags = set()
                if t.text == 'unsafe' and j < len(toks) and toks[j].text == '(':
                    depth = 0
                    while j < len(toks):
                        depth += (toks[j].text == '(') - (toks[j].text == ')')
                        j += 1
                        if depth == 0:
                            break
                if j < len(toks) and toks[j].text == '{':
                    end = _brace_span(toks, j)
                    out += self._scalar_block(
                        toks[j + 1:end - 1],
                        unsafe_block=(t.text == 'unsafe'))
                    i = end; continue
                i += 1; continue
            if t.text == 'asm':
                if i + 1 < len(toks) and toks[i + 1].text == '{':
                    end = _brace_span(toks, i + 1)
                    out.append(('raw', self._encode_asm(toks[i + 2:end - 1])))
                    i = end; continue
                i += 1; continue
            if t.text in ('when', 'stab'):
                j = i + 1
                if t.text == 'when' and j < len(toks) and toks[j].text == '(':
                    depth = 0
                    while j < len(toks):
                        depth += (toks[j].text == '(') - (toks[j].text == ')')
                        j += 1
                        if depth == 0:
                            break
                if j < len(toks) and toks[j].text == '{':
                    i = _brace_span(toks, j); continue
                i += 1; continue
            if t.text == 'if':
                j = i + 1
                if j >= len(toks) or toks[j].text != '(':
                    raise ValueError('if')
                depth, k = 0, j
                while k < len(toks):
                    depth += (toks[k].text == '(') - (toks[k].text == ')')
                    k += 1
                    if depth == 0:
                        break
                cond = self._scalar_expr(toks[j + 1:k - 1])
                if k >= len(toks) or toks[k].text != '{':
                    raise ValueError('if block')
                end = _brace_span(toks, k)
                then = self._scalar_block(toks[k + 1:end - 1])
                els = None; i = end
                if i < len(toks) and toks[i].text == 'else':
                    if i + 1 < len(toks) and toks[i + 1].text == 'if':
                        # else-if: parse rest as nested if statement
                        # in the else branch's own tape scope
                        state = self._scalar_state
                        state['scopes'].append({})
                        state['block_depth'] += 1
                        try:
                            els = self._scalar_stmts_inner(toks[i + 1:])
                        finally:
                            state['block_depth'] -= 1
                            state['scopes'].pop()
                        i = len(toks)
                    elif i + 1 < len(toks) and toks[i + 1].text == '{':
                        eend = _brace_span(toks, i + 1)
                        els = self._scalar_block(toks[i + 2:eend - 1])
                        i = eend
                out.append(('if', cond, then, els)); continue
            if t.text == 'while':
                j = i + 1
                depth, k = 0, j
                while k < len(toks):
                    depth += (toks[k].text == '(') - (toks[k].text == ')')
                    k += 1
                    if depth == 0:
                        break
                cond = self._scalar_expr(toks[j + 1:k - 1])
                end = _brace_span(toks, k)
                body = self._scalar_block(toks[k + 1:end - 1])
                out.append(('while', cond, body)); i = end; continue
            if t.text == 'for':
                j = i + 1
                depth, k = 0, j
                while k < len(toks):
                    depth += (toks[k].text == '(') - (toks[k].text == ')')
                    k += 1
                    if depth == 0:
                        break
                header = toks[j + 1:k - 1]
                parts, depth, start = [], 0, 0
                for q, x in enumerate(header):
                    depth += (x.text in '([{') - (x.text in ')]}')
                    if depth == 0 and x.text == ';':
                        parts.append(header[start:q]); start = q + 1
                parts.append(header[start:])
                if len(parts) != 3:
                    raise ValueError('for header')
                init = self._scalar_stmts(parts[0] + [type(t)('op', ';', t.pos)]) \
                    if parts[0] else ('decl', '__for', ('lit', 0))
                init = init[0] if isinstance(init, list) and init else init
                cond = self._scalar_expr(parts[1]) if parts[1] else \
                    (('lit', 1, 'bool')
                     if self._scalar_state.get('typed') else ('lit', 1))
                upd = self._scalar_stmts(parts[2] + [type(t)('op', ';', t.pos)]) \
                    if parts[2] else ('assign', '__for', ('lit', 0))
                upd = upd[0] if isinstance(upd, list) and upd else upd
                end = _brace_span(toks, k)
                body = self._scalar_block(toks[k + 1:end - 1])
                out.append(('for', init, cond, upd, body)); i = end; continue
            if t.text in ('break', 'continue'):
                out.append((t.text,)); i = stmt_end(i) + 1; continue
            if t.text == 'return':
                end = stmt_end(i)
                if end == i + 1:
                    out.append(('returnvoid',))
                else:
                    out.append(('return', self._scalar_expr(toks[i + 1:end])))
                i = end + 1; continue
            if t.text == 'compose':
                i = stmt_end(i) + 1; continue
            # assignment / compound / tape write / call / geo op
            end = stmt_end(i)
            seg = toks[i:end]
            geo_m = [q for q, x in enumerate(seg)
                     if x.text in ('AlignToGrid', 'ConstrainTo',
                                   'InterpolateBetween', 'Shift',
                                   'ShiftX', 'ShiftY', 'Touch')
                     and q >= 2 and seg[q - 1].text == '.'
                     and q + 1 < len(seg) and seg[q + 1].text == '(']
            if geo_m:
                q = geo_m[0]
                if seg[q].text in ('Shift', 'ShiftX', 'ShiftY') \
                        and seg[-1].text == ')':
                    # Phase 3 dynamic displacement as a statement
                    # in the scalar stream, so var/assign/call/asm/
                    # compute/control interleaving keeps source
                    # order and the displacement argument is a
                    # general (dynamic) px expression evaluated
                    # once at generation (spec 5.3(3)).
                    recv = ''.join(x.text for x in seg[:q - 1])
                    out.append(('shift', recv, seg[q].text,
                                self._scalar_expr(seg[q + 2:-1]),
                                seg[0].pos))
                # static ops (Phase 2/5) and when/stab actions are
                # generated by the phase path, not here
                i = end + 1; continue
            assign_ops = ('=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=',
                          '<<=', '>>=')
            ai = next((q for q, x in enumerate(seg)
                       if x.text in assign_ops), None)
            if ai is not None:
                lhs, rhs = seg[:ai], self._scalar_expr(seg[ai + 1:])
                o = seg[ai].text
                if len(lhs) == 1 and lhs[0].kind in ('ident', 'keyword'):
                    if o != '=':
                        rhs = ('bin', o[:-1], ('var', lhs[0].text), rhs)
                    out.append(('assign', lhs[0].text, rhs))
                elif len(lhs) >= 4 and lhs[1].text == '[' and lhs[-1].text == ']':
                    idx = self._scalar_expr(lhs[2:-1])
                    uniq, _n = self._tape_resolve(lhs[0].text)
                    if o != '=':
                        out.append(('tcompound', uniq, idx,
                                    o[:-1], rhs, self._in_unsafe()))
                    else:
                        out.append(('twrite', uniq, idx, rhs,
                                    self._in_unsafe()))
                else:
                    raise ValueError('lvalue')
            elif seg:
                expr = self._scalar_expr(seg)
                if expr[0] == 'call':
                    out.append(('exprpop', expr))
                # pure expression statements are diagnosed elsewhere
            i = end + 1
        return out

    def _build_scalar(self, result):
        """Compile reachable fns + prep + glyph phase-3 fragments.

        All slots come from the canonical allocation plan, so the
        generated Storage total equals the accounted total by
        construction (unplanned allocations are recorded, not hidden).
        Returns (comp, glyph_fragments) or raises ValueError."""
        plan = self._plan
        if plan is None:
            raise ValueError('no allocation plan')
        guard = plan['ws_guard_intervals']

        def guarded(stmts, intervals):
            try:
                return ws_guard.guard_stmts(
                    stmts, intervals, plan['total'])[0]
            except ws_guard.GuardError as e:
                if self.asm_call_unknown:
                    # Modify validation mode: absolute CALL etc. is
                    # stopped as TH073 by the profile phase and this
                    # bytecode is discarded; do not mask that diag.
                    return stmts
                e.code = 'TH115'
                raise

        comp = _FullComp({n: dict(
                              params=self.fns[n].params,
                              body=guarded(
                                  plan['fn_stmts'][n],
                                  guard['fn'].get(n, guard['prep'])))
                          for n in plan['fn_stmts']})
        comp.token_index = {n: d['index'] for n, d in self.token_defs.items()
                            if d['kind'] == 'val'}
        comp.slot_map = dict(plan['slot_map'])
        comp.tape_map = dict(plan['tape_map'])
        comp.scratch_pools = dict(plan['scratch_pools'])
        comp.unplanned = []
        comp.next = plan['total']
        comp.asm_fns = frozenset(
            n for n, fn in self.fns.items()
            if any(t.text == 'asm' for t in fn.body))
        # Operand-protection trigger from the plan (unguarded
        # bodies; comp.fns bodies are guard-transformed).
        comp.may_leak_fns = plan.get('may_leak_fns', frozenset())
        prep_items = [comp.tape_init_at(name, n,
                                        plan['tape_map'][('global', name)][0])
                      for name, n in plan['global_tapes']]
        # fpgm: referenced helpers only, relocated to their planned
        # frame slots (FID unchanged); tz only when a tape needs it.
        mmd_slot = None
        if 'mod_mul_div' in plan['helper_bases']:
            fobj = _H.fns['mod_mul_div'][0]
            mmd_slot = (plan['helper_bases']['mod_mul_div']
                        + fobj.slot['s_mmd_rem'] - min(fobj.slot.values()))
        def relocate(node):
            if isinstance(node, tuple):
                if node and node[0] == 'raw_rs' and mmd_slot is not None:
                    return ('raw_rs', mmd_slot)
                return tuple(relocate(x) for x in node)
            if isinstance(node, list):
                return [relocate(x) for x in node]
            return node
        helper_code = b''
        with _H.RELOC_LOCK:
            for name in plan['helpers']:
                fobj, body, ret = _H.fns[name]
                orig = dict(fobj.slot)
                delta = plan['helper_bases'][name] - min(orig.values())
                try:
                    fobj.slot = {k: v + delta for k, v in orig.items()}
                    helper_code += fobj.define(relocate(body), ret)[0]
                finally:
                    fobj.slot = orig
        # tz stages only up to the largest referenced tape's k
        # (spec 3.3; plan accounting and generation agree, and a
        # contourless glyph's tapes reference nothing)
        tz_k = plan.get('tz_k')
        reachable = result.resource.get('reachable', [])
        result.fpgm_bytecode = helper_code + \
            (tz_fpgm(tz_k) if tz_k is not None else b'') \
            + b''.join(comp.compile_fn(n) for n in reachable
                       if n in comp.fns)
        prep_stmts = guarded(plan['prep_stmts'], guard['prep'])
        items = ([b''.join(prep_items)] if prep_items else []) + \
            comp.B([st for st in prep_stmts if st[0] != 'tape'],
                   'main', None)
        # Shadow backup save (spec 5.5.1): every S identity (prep
        # scalar or global tape element, global slot ascending) ->
        # its shadow slot, at prep end after all user prep
        # statements and before any RestoreDefaultGS column.
        # Required with or without asm: language-level glyph global
        # writes are shadowed too.
        if plan['shadow']:
            save = b''
            for gslot, shadow_slot in plan['shadow_targets']:
                save += PCS(shadow_slot) + PCS(gslot) \
                    + op('RS') + op('WS')
            items = items + [save]
        prep_body = next((b for label, b in self.entries
                          if label == 'prep'), [])
        if any(t.text == 'asm' for t in prep_body):
            items = items + [restore_default_gs()]
        # INSTCTRL head (spec 4.1.1/5.5.4): synthesized prep when any
        # effective hint/compute/when/stab/asm/preserve output exists,
        # unless PreserveClearTypeV40 suppresses it.
        effective = bool(items) or any(
            # a contourless glyph emits no program at all, so its
            # [PreserveNativeOutlines] alone is not an effective
            # hint output for the INSTCTRL head (spec 5.3(1)/(7))
            (p and self._contours_for(gi, _n))
            or re.search(r'AlignToGrid|ConstrainTo|Touch|Shift|when|'
                         r'stab|asm|compute|InterpolateBetween',
                         strip_comments_preserve(text))
            for gi, ((_n, _b, text, _p), p) in enumerate(zip(
                self.glyphs,
                self.glyph_preserve + [False] * len(self.glyphs))))
        if effective and not self.render['PreserveClearTypeV40']:
            items = [pushb([4, 3]) + op('INSTCTRL')] + items
        result.prep_bytecode = comp.assemble(items) if items else b''
        glyph_frags = {}
        for gi, (name, body, text, _p) in enumerate(self.glyphs):
            stmts = guarded(
                plan['glyph_stmts_list'][gi]
                if gi < len(plan.get('glyph_stmts_list', []))
                else plan['glyph_stmts'].get(name, []),
                guard['glyph'][gi])
            contours = self._contours_for(gi, name)
            binding_objs = self._binding_objs(gi, contours) \
                if contours else []
            direct_asm = any(t.text == 'asm' for t in body)
            comp.shift_handler = (
                lambda stmt, scope, gi=gi, name=name,
                contours=contours, binding_objs=binding_objs,
                direct_asm=direct_asm:
                self._shift_code(comp, gi, name, contours,
                                 binding_objs, direct_asm, stmt,
                                 scope))
            # Glyph tapes zero-init in bulk at glyph start through
            # the canonical column (inline N<=16, tz hierarchy
            # N>16; spec 3.3), each declaration occurrence at its
            # own non-shared base, before the scalar stream.
            frag_items = []
            for st in stmts:
                if st[0] == 'tape':
                    base, n = plan['tape_map'][(f'glyph:{name}', st[1])]
                    frag_items.append(comp.tape_init_at(st[1], n, base))
            for st in stmts:
                if st[0] != 'tape':
                    frag_items += comp.S(st, f'glyph:{name}', None)
            glyph_frags[name] = comp.assemble(frag_items) if frag_items else b''
        comp.shift_handler = None
        self._scalar = (comp, glyph_frags)
        return comp, glyph_frags

    # ---------- Phase generation ----------
    _CHAIN = re.compile(
        r'(VerticalPair|HorizontalBar)\.(\w+)(?:\.(\w+))?'
        r'\.(AlignToGrid|ShiftX|ShiftY|Shift)\(([^)]*)\)')

    def _resolve_pt(self, contours, head, which, member):
        # Used-part tie judgement (spec 3.6.1 item 7, K04 round2
        # integration): pass the used member so a tie differing only
        # on the unused side does not raise TH067.
        pair = sel_pair(contours, which, (1, 1), member=member) \
            if head == 'VerticalPair' \
            else sel_bar(contours, which, (1, 1), member=member)
        if member is None:
            outer, _inner = pair['outer'], pair['inner']
            return min(outer['pts']), pair
        return edge_of(pair, member)['rep'], pair

    # Whitespace/newlines around chain punctuation are insignificant
    # (comments/strings are blanked before generation scanning).
    # A parenthesized receiver -- (chain).Method(...) and
    # (chain).Member.Method(...) -- is the same chain (K06: when
    # arms accept it exactly as Phase 3 does); grouping parens may
    # close before any member segment or before the method.
    _GEO_RE = re.compile(
        r'(?P<head>\(*\s*(?:VerticalPair\s*\.\s*\w+|HorizontalBar\s*\.\s*\w+'
        r'|Contour\s*\[[^\]]+\]\s*\.\s*Extremes\s*\.\s*\w+'
        r'|Baseline|CapHeight'
        r'|raw_pt\s*\([^)]*\)|[A-Za-z_]\w*))'
        r'(?P<members>(?:\s*\)*\s*\.\s*(?:Outer|Inner|Left|Right|Top|Bottom|Width|Height))*)'
        r'\s*\)*\s*\.\s*(?P<method>AlignToGrid|ConstrainTo|InterpolateBetween|Touch|'
        r'ShiftX|ShiftY|Shift)\s*\((?P<arg>[^;]*?)\)\s*;')

    def _geo_object(self, contours, head, members, aliases):
        """Resolve chain head+members -> dict(kind,axis,pts,rep,pair,edge)."""
        head = re.sub(r'\s+', '', head).lstrip('(')
        member_list = [m.strip(' \t\r\n()')
                       for m in members.split('.')
                       if m.strip(' \t\r\n()')]
        width = 'Width' in member_list or 'Height' in member_list
        member_list = [m for m in member_list if m not in ('Width', 'Height')]
        if head.startswith(('VerticalPair.', 'HorizontalBar.')):
            kind_head, which = head.split('.', 1)
            # Used-part tie judgement (spec 3.6.1 item 7): a chain
            # naming a single member uses only that member, so the
            # tie is judged on its constituents alone and the unused
            # side must not reach generation.  No member (pair
            # AlignToGrid / Width.ConstrainTo) judges the whole pair.
            used = member_list[0] if member_list and not width else None
            pair = sel_pair(contours, which, (1, 1), member=used) \
                if kind_head == 'VerticalPair' \
                else sel_bar(contours, which, (1, 1), member=used)
            if not member_list:
                outer, inner = pair['outer'], pair['inner']
                return dict(kind='pair', axis=pair['axis'], pair=pair,
                            outer=outer, inner=inner, width=width,
                            pts=outer['pts'] + inner['pts'],
                            rep=min(outer['pts']))
            edge = edge_of(pair, member_list[0])
            return dict(kind='edge', axis=pair['axis'], pair=pair, edge=edge,
                        pts=edge['pts'], rep=edge['rep'], width=width)
        if head.startswith('Contour['):
            m = re.fullmatch(r'Contour\[(.+)\]\.Extremes\.(\w+)', head)
            idx = self._const_index_value(m.group(1))
            which = m.group(2)
            if idx is None or not 0 <= idx < len(contours):
                return None
            c = contours[idx]
            if not c:
                return None
            on = [(i, q) for i, q in enumerate(c) if q[2]]
            pool = on or list(enumerate(c))
            pick = {'Top': lambda z: (-z[1][1], z[0]),
                    'Bottom': lambda z: (z[1][1], z[0]),
                    'Left': lambda z: (z[1][0], z[0]),
                    'Right': lambda z: (-z[1][0], z[0])}[which]
            pt = min(pool, key=pick)[0] + sum(len(x) for x in contours[:idx])
            return dict(kind='point', axis='Y' if which in ('Top', 'Bottom')
                        else 'X', pts=[pt], rep=pt, width=width)
        if head in ('Baseline', 'CapHeight'):
            # Same extraction as the Checker (spec 3.6.1 item 9):
            # horizontal-candidate-edge union around y0, never
            # vertices near this glyph's own ymin/ymax.  Empty
            # union was already diagnosed TH004; generation then
            # has no object to emit for.
            try:
                pts = baseline_cap_pts(
                    contours, head, cap_ref=self._cap_height_ref(),
                    band=self.selector_band)
            except Exception:
                return None
            return dict(kind='edge', axis='Y', pts=pts, rep=min(pts),
                        width=width)
        if head.startswith('raw_pt('):
            pt = self._const_index_value(head[7:-1])
            if pt is None:
                return None
            return dict(kind='point', axis=None, pts=[pt], rep=pt, width=width)
        if head in aliases:
            obj = dict(aliases[head])
            if obj.get('_deferred_pair') and (width
                                              or not member_list):
                # Whole-pair / Width use of a deferred pair alias
                # was diagnosed TH067 by the Checker; emit
                # nothing rather than a placeholder edge.
                return None
            if member_list and obj['kind'] == 'pair' \
                    and obj.get('_head'):
                # Pair alias used through one member: re-resolve with
                # member= so the used-part tie rule applies here too
                # (Checker judges the same way at the use site,
                # spec 3.6.1 item 7 round3).
                try:
                    obj = self._geo_object(
                        contours, obj['_head'],
                        ''.join('.' + x for x in obj.get('_members', ()))
                        + '.' + member_list[0], {})
                    obj['width'] = width or obj.get('width', False)
                    return obj
                except Exception:
                    if obj.get('_deferred_pair'):
                        return None
                    obj = dict(aliases[head])
            if member_list and obj['kind'] == 'pair':
                edge = edge_of(obj['pair'], member_list[0])
                obj = dict(kind='edge', axis=obj['axis'], pair=obj['pair'],
                           edge=edge, pts=edge['pts'], rep=edge['rep'])
            obj['width'] = width or obj.get('width', False)
            return obj
        return None

    @staticmethod
    def _shp_batch(pts, sh):
        out = b''
        pts = list(pts)
        for i in range(0, len(pts), 254):
            ch = pts[i:i + 254]
            out += P(len(ch)) + op('SLOOP') + b''.join(PC32(p) for p in ch) \
                + bytes([0x32 + sh])
        return out

    @staticmethod
    def _intervals_subtract(intervals, cut):
        """intervals/cut: list of [lo, hi|None]; return intervals - cut."""
        out = []
        for lo, hi in intervals:
            segs = [(lo, hi)]
            for clo, chi in cut:
                nxt = []
                for a, b in segs:
                    if (chi is not None and chi < a) or (b is not None and clo > b):
                        nxt.append((a, b)); continue
                    if clo > a:
                        nxt.append((a, clo - 1))
                    if chi is not None and (b is None or chi < b):
                        nxt.append((chi + 1, b))
                segs = nxt
            out += [(a, b) for a, b in segs if b is None or a <= b]
        return out

    @staticmethod
    def _intervals_overlap(a_list, b_list):
        for a, b in a_list:
            for c, d in b_list:
                lo = max(a, c)
                hi = min(x for x in (b, d) if x is not None) \
                    if (b is not None or d is not None) else None
                if hi is None or lo <= hi:
                    return True
        return False

    @staticmethod
    def _matchrange_value(text):
        """MatchRange IntLiteral value: 0x.. is hex, a leading-zero
        decimal (016, 09) is decimal -- never Python base-0, which
        raises ValueError on leading zeros (K06)."""
        if text[:2] in ('0x', '0X'):
            return int(text, 16)
        return int(text, 10)

    @classmethod
    def _when_raw_intervals(cls, arm):
        """Raw ppem intervals of one arm_re match, clipped to the
        effective domain 1..65535 (spec 5.4).  Groups: 1/2 = in
        bounds, 3 = comparison operator, 4 = its bound."""
        if arm.group(1) is not None:
            lo = max(cls._matchrange_value(arm.group(1)), 1)
            hi = min(cls._matchrange_value(arm.group(2)), 65535)
            return [(lo, hi)] if lo <= hi else []
        o = arm.group(3)
        n = cls._matchrange_value(arm.group(4))
        return {'<': [(1, min(n - 1, 65535))] if n > 1 else [],
                '<=': [(1, min(n, 65535))] if n >= 1 else [],
                '>': [(n + 1, 65535)] if n < 65535 else [],
                '>=': [(max(n, 1), 65535)] if n <= 65535 else [],
                '==': [(n, n)] if 1 <= n <= 65535 else []}[o]

    @staticmethod
    def _pcs_width(v):
        """PushConst32 peak width w(v) (spec 5.5.3(6))."""
        if -32768 <= v <= 32767:
            return 1
        return 3 if v == 65535 else 2

    @classmethod
    def _when_bands(cls, intervals, disp):
        """(promoted, in_band, out_band) split of spec 5.4(5)."""
        promoted = disp % 8 != 0 or abs(disp) > 64
        if promoted:
            return True, [], list(intervals)
        in_band = cls._intervals_subtract(intervals,
                                          [(1, 8), (57, None)])
        out_band = cls._intervals_subtract(intervals, [(9, 56)])
        return False, in_band, out_band

    @classmethod
    def _when_shpix_needed(cls, pts, intervals, disp):
        """True when the canonical SHPIX form needs the s_tmp
        scratch slot: a multi-point (EdgeRef) receiver whose
        displacement is promoted or reaches out of band."""
        if disp == 0 or not intervals or len(pts) <= 1:
            return False
        return bool(cls._when_bands(intervals, disp)[2])

    @classmethod
    def _when_peak(cls, pts, intervals, disp, s_tmp=1):
        """Stack peak of the canonical when fragment at entry
        depth 0 (spec 5.4(5)): DELTAP batches of <=127 (arg, pt)
        pairs peak at 2k+1; the promoted/out-of-band SHPIX form
        peaks at the s_tmp store or a <=254-point batch; the
        MPPEM condition column is counted exactly.  This is
        the relative peak; the caller adds the residual asm
        depth d_cur of the same glyph (K06 round7)."""
        if disp == 0 or not intervals or not pts:
            return 0
        _promoted, in_band, out_band = cls._when_bands(intervals,
                                                       disp)
        peak = 0
        for b, (blo, bhi) in enumerate(((9, 24), (25, 40),
                                        (41, 56))):
            ppems = sum(max(0, min(hi, bhi) - max(lo, blo) + 1)
                        for lo, hi in in_band)
            pairs = ppems * len(pts)
            if pairs:
                peak = max(peak, 2 * min(127, pairs) + 1)
        if out_band:
            cond_peak = 0
            if not any(lo <= 1 and hi is None
                       for lo, hi in out_band):
                conds = []
                for lo, hi in out_band:
                    c = 1 + cls._pcs_width(lo)
                    if hi is not None:
                        c = max(c, 2 + cls._pcs_width(hi))
                    conds.append(c)
                cond_peak = conds[0]
                if len(conds) > 1:
                    cond_peak = max(cond_peak,
                                    1 + max(conds[1:]))
            if len(pts) <= 1:
                body_peak = max(cls._pcs_width(pts[0]),
                                1 + cls._pcs_width(disp))
            else:
                body_peak = max(cls._pcs_width(s_tmp),
                                1 + cls._pcs_width(disp))
                for i in range(0, len(pts), 254):
                    ch = pts[i:i + 254]
                    batch = max(
                        [j + cls._pcs_width(pt)
                         for j, pt in enumerate(ch)]
                        + [len(ch) + cls._pcs_width(s_tmp)])
                    body_peak = max(body_peak, batch)
            peak = max(peak, cond_peak, body_peak)
        return peak

    def _when_fragment(self, pts, axis, intervals, disp, pos, gi,
                       s_tmp=None):
        """DELTAP in-band / SHPIX out-of-band for effective intervals.

        Canonical form (spec 5.4(5), K06): native DELTAP is split
        into batches of at most 127 (arg, pt) pairs per DELTAP1..3
        band with the pair count pushed last; a multi-point
        (EdgeRef) SHPIX stores the displacement once in the
        planned scratch slot s_tmp and emits <=254-point SLOOP
        batches read back with RS.  A single point keeps the
        direct pt/disp SHPIX form."""
        if disp == 0 or not intervals:
            return b''
        warnings = []
        promoted, in_band, out_band = self._when_bands(intervals,
                                                       disp)
        if promoted:
            warnings.append('TH237')
        if out_band and not promoted:
            warnings.append('TH206')
        elif out_band and any(a < 9 or (b is None or b > 56)
                              for a, b in intervals):
            warnings.append('TH206')
        for w in sorted(set(warnings)):
            self.diags.append(Diagnostic(w, pos, glyph=gi))
        code = op('SVTCA1') if axis == 'X' else op('SVTCA0')
        pairs_by_band = [[], [], []]
        steps = disp // 8
        mag = 7 + steps if steps > 0 else 8 + steps
        for lo, hi in in_band:
            for ppem in range(lo, hi + 1):
                b = 0 if ppem <= 24 else 1 if ppem <= 40 else 2
                arg = ((ppem - (9 + 16 * b)) << 4) | mag
                pairs_by_band[b] += [(arg, pt) for pt in pts]
        for b, pairs in enumerate(pairs_by_band):
            for i in range(0, len(pairs), 127):
                ch = pairs[i:i + 127]
                code += b''.join(P(arg) + PCS(pt)
                                 for arg, pt in ch) \
                    + P(len(ch)) + bytes([[0x5D, 0x71, 0x72][b]])
        if out_band:
            conds = []
            for lo, hi in out_band:
                if lo <= 1 and hi is None:
                    conds = None; break
                c = op('MPPEM') + PCS(lo) + bytes([0x53])  # GTEQ
                if hi is not None:
                    c += op('MPPEM') + PCS(hi) + bytes([0x51]) + op('AND')
                conds.append(c)
            if len(pts) > 1 and s_tmp is not None:
                body = PCS(s_tmp) + PCS(disp) + op('WS')
                for i in range(0, len(pts), 254):
                    ch = pts[i:i + 254]
                    body += P(len(ch)) + op('SLOOP') \
                        + b''.join(PCS(pt) for pt in ch) \
                        + PCS(s_tmp) + op('RS') + op('SHPIX')
            else:
                body = b''.join(PCS(pt) + PCS(disp) + op('SHPIX')
                                for pt in pts)
            if conds is None:
                code += body
            else:
                cond = conds[0]
                for c in conds[1:]:
                    cond += c + op('OR')
                code += cond + op('IF') + body + op('EIF')
        return code

    def _stab_fragment(self, comp, name, gi, contours):
        info = self.stab_info.get(name)
        if not info or not contours:
            return b''
        pts_total = sum(len(c) for c in contours)
        if pts_total == 0:
            # Defensive only: a stab block in a contour-count-0
            # glyph is TH069 (spec 5.3) and generation does not
            # run; there is no P=0 stab semantics (K06 round7
            # removed the dead spec clauses).
            return b''
        scope = f'glyph:{name}'
        gid = gi + 1
        k = info.get('interval', 1)
        # per-point amplitude / axis mask from exceptions (first match)
        amps = [(info.get('default', 0), None)] * pts_total
        seen_exc = {}
        for lhs, val in info.get('exceptions', []):
            m = self._GEO_RE.match(lhs + '.Touch();') if False else None
            # lhs is a chain without method; resolve via Touch dummy
            mm = re.fullmatch(
                r'(VerticalPair\.\w+|HorizontalBar\.\w+'
                r'|Contour\[\d+\]\.Extremes\.\w+|Baseline|CapHeight'
                r'|raw_pt\(\d+\))'
                r'((?:\.(?:Outer|Inner|Left|Right|Top|Bottom))*)', lhs)
            if not mm:
                continue
            try:
                obj = self._geo_object(contours, mm.group(1), mm.group(2), {})
            except Exception:
                continue
            for pt in obj['pts']:
                if pt in seen_exc:
                    self.diags.append(Diagnostic('TH203', 0, glyph=gi))
                    continue
                seen_exc[pt] = val
                amps[pt] = (val, obj['axis'])
        def V(n): return ('var', n)
        def L(v): return ('lit', v)
        def B(o, a, b): return ('bin', o, a, b)
        continuous = info.get('stepping') == 'Continuous' and k >= 2
        items = []
        for var in ('__stab_t', '__stab_s', '__stab_x', '__stab_u',
                    '__stab_r', '__stab_d0', '__stab_d1', '__stab_d',
                    '__stab_pt0', '__stab_pt1', '__stab_ux0',
                    '__stab_uy0', '__stab_ux1', '__stab_uy1',
                    '__stab_x0', '__stab_x1', '__stab_pt',
                    '__stab_ax', '__stab_ay', '__stab_aa'):
            items += comp.S(('decl', var, L(0)), scope, None)
        slot = comp.slot(scope, '__stab_t')
        items.append(PCS(0) + op('RS') + PCS(slot) + op('SWAP') + op('WS'))
        # s = euclidean floor(t/k); r = t - s*k in [0,k)
        items += comp.S(('assign', '__stab_s', B('/', V('__stab_t'), L(k))),
                        scope, None)
        items += comp.S(('assign', '__stab_r', B('%', V('__stab_t'), L(k))),
                        scope, None)
        items += comp.S(('if', B('<', V('__stab_r'), L(0)),
                         [('assign', '__stab_s',
                           B('-', V('__stab_s'), L(1))),
                          ('assign', '__stab_r',
                           B('+', V('__stab_r'), L(k)))], None), scope, None)
        def advance(var='__stab_x'):
            # Schrage RNG step via shared helper (0 back-jumps);
            # inlining the arithmetic 32x per unrolled loop body
            # would blow up glyph bytecode past TH111.
            return comp.S(('assign', var,
                           ('hcall', 'schrage', [V(var)])), scope, None)
        def disp_assign(off, uvar, ampvar):
            # d_off = sign(amp) * (1 - 2*(u mod 2)) *
            #         ((u - 1) mod (|amp| + 1)), u in [1, 2^31 - 2].
            # |amp| >= 2^31 - 1 (or the -2^31 negation wrapping
            # negative on a 32-bit VM) makes |amp| + 1 overflow;
            # there (u - 1) mod (|amp| + 1) is just u - 1, since
            # u - 1 <= 2^31 - 3 < |amp| + 1.  The guard keeps the
            # dynamic-amplitude form (RandomSinglePoint exception
            # selection) exact where the old per-point constant
            # form special-cased it, and fixes select=All too.
            out = []
            out += comp.S(('assign', '__stab_aa', V(ampvar)), scope, None)
            out += comp.S(('if', B('<', V('__stab_aa'), L(0)),
                           [('assign', '__stab_aa',
                             ('un', '-', V('__stab_aa')))], None),
                          scope, None)
            # Logical 'or', not bitwise B('|', ...): the operands
            # are 0/1 comparisons, and '|' would call the bitop
            # helper (31-stage unrolled, ~1900 executed
            # instructions) on every point/axis/field, inflating
            # select=All executed count by ~50% against the
            # FreeType 1M cap and truncating well below the spec
            # 5.6.2(3) measured boundary (K06 round 2; same for
            # exc_cond's 'and' below).
            out += comp.S(
                ('if', ('or', B('<', V('__stab_aa'), L(0)),
                        B('>=', V('__stab_aa'), L(2147483647))),
                 [('assign', f'__stab_d{off}',
                   B('-', V(uvar), L(1)))],
                 [('assign', f'__stab_d{off}',
                   B('%', B('-', V(uvar), L(1)),
                     B('+', V('__stab_aa'), L(1))))]),
                scope, None)
            # Parity u mod 2 without signed_mod(u, 2): that call
            # takes tdiv_pos's 31-step long division for every
            # u > 33,554,431 (almost all RNG states) and was one
            # of the three long divisions per axis/field.
            # Strip bits 30..25 by comparison/subtraction
            # (__stab_aa is free here; |amp| is no longer
            # needed), leaving aa = u mod 2^25 <= 33,554,431,
            # whose parity equals u's and whose halving takes
            # tdiv_pos's DIV fast path.  Exact for every
            # u in [1, 2^31 - 2]; semantics unchanged, executed
            # instructions per axis/field drop by roughly a
            # third (compiler8, reports/compiler8-unintegrated.md).
            out += comp.S(('assign', '__stab_aa', V(uvar)),
                          scope, None)
            for _bit in range(30, 24, -1):
                out += comp.S(
                    ('if', B('>=', V('__stab_aa'), L(1 << _bit)),
                     [('assign', '__stab_aa',
                       B('-', V('__stab_aa'), L(1 << _bit)))],
                     None), scope, None)
            out += comp.S(
                ('if', B('==',
                         B('-', V('__stab_aa'),
                           B('*', L(2),
                             B('/', V('__stab_aa'), L(2)))),
                         L(1)),
                 [('assign', f'__stab_d{off}',
                   ('un', '-', V(f'__stab_d{off}')))], None),
                scope, None)
            out += comp.S(('if', B('<', V(ampvar), L(0)),
                           [('assign', f'__stab_d{off}',
                             ('un', '-', V(f'__stab_d{off}')))], None),
                          scope, None)
            return out
        def seed_items(offset, var='__stab_x'):
            n = V('__stab_s') if offset == 0 else \
                B('+', V('__stab_s'), L(1))
            seed = B('%', B('&', B('^', n, L(gid * 32749)),
                            L(2147483647)), L(2147483646))
            out = comp.S(('assign', var, B('+', seed, L(1))),
                         scope, None)
            out += advance(var)  # warmup X1
            return out
        offsets = (0, 1) if continuous else (0,)
        # Precompute RandomSinglePoint targets / U per field so the
        # per-point loop below consumes no extra randoms.
        if info.get('select') == 'RandomSinglePoint':
            for off in offsets:
                items += seed_items(off)
                items += comp.S(('assign', f'__stab_pt{off}',
                                 B('%', V('__stab_x'), L(pts_total))),
                                scope, None)
                items += advance()
                items += comp.S(('assign', f'__stab_ux{off}',
                                 V('__stab_x')), scope, None)
                items += advance()
                items += comp.S(('assign', f'__stab_uy{off}',
                                 V('__stab_x')), scope, None)
        # Exception point runs whose (amplitude, axis mask)
        # differs from the default, as [lo, hi] intervals: an
        # exception EdgeRef may cover O(P) points, so selecting
        # by per-point comparison would reintroduce O(P) code.
        # Both select modes compare the (dynamic) point against
        # these few intervals, so generation depends on the
        # exception declarations (and their point-set runs), not
        # on P.  amps already resolved first-match / TH203.
        default_amp = info.get('default', 0)
        exc = []
        for pt in range(pts_total):
            if amps[pt] == (default_amp, None):
                continue
            if exc and exc[-1][1] == pt - 1 \
                    and exc[-1][2:] == list(amps[pt]):
                exc[-1][1] = pt
            else:
                exc.append([pt, pt, amps[pt][0], amps[pt][1]])
        def exc_cond(var, lo, hi):
            if lo == hi:
                return B('==', V(var), L(lo))
            return ('and', B('>=', V(var), L(lo)),
                    B('<=', V(var), L(hi)))
        if info.get('select') != 'RandomSinglePoint':
            # select=All: 16x-unrolled loop (spec 5.6.2(3)).  Two
            # parallel RNG states reproduce D_s / D_{s+1} consumption
            # order (X then Y per point) without storing the field,
            # so code size and Storage are O(1) in P and backward
            # jumps are ceil(P/16).  Exception amplitude/mask is
            # selected per point by comparison (exceptions are few;
            # default applies otherwise).
            # TH238: executed instructions are still O(P); warn
            # (not fatal, see stab_all_estimate) when the stab
            # fragment alone is estimated past the FreeType 1M
            # total-instruction cap, i.e. select=All cannot
            # complete on FreeType at worst-case host time and
            # will silently truncate under FT_LOAD_DEFAULT.
            # TH238 is registered in spec 7.1 (7.1.0-rc1) and in
            # refparser CODE_PHASE as a warning; the phase is
            # still given explicitly here for clarity.
            _stab_est = stab_all_estimate(
                pts_total, info.get('stepping'), k, default_amp,
                [tuple(e) for e in exc])
            self._stab_ins[name] = _stab_est
            if _stab_est > STAB_ALL_INS_CAP:
                self.diags.append(Diagnostic(
                    'TH238', 0, phase='warning', glyph=gi))
            for off in offsets:
                items += seed_items(off, f'__stab_x{off}')
            if not continuous:
                items += comp.S(('assign', '__stab_x1', V('__stab_x0')),
                                scope, None)
            def point_items():
                out = []
                out += comp.S(('assign', '__stab_ax', L(default_amp)),
                              scope, None)
                out += comp.S(('assign', '__stab_ay', L(default_amp)),
                              scope, None)
                for elo, ehi, eval_, emask in exc:
                    body = []
                    if emask in (None, 'X'):
                        body.append(('assign', '__stab_ax', L(eval_)))
                    else:
                        body.append(('assign', '__stab_ax', L(0)))
                    if emask in (None, 'Y'):
                        body.append(('assign', '__stab_ay', L(eval_)))
                    else:
                        body.append(('assign', '__stab_ay', L(0)))
                    out += comp.S(
                        ('if', exc_cond('__stab_pt', elo, ehi),
                         body, None), scope, None)
                for axis, axis_op in (('X', 'SVTCA1'), ('Y', 'SVTCA0')):
                    ampvar = '__stab_ax' if axis == 'X' else '__stab_ay'
                    for off in offsets:
                        out += advance(f'__stab_x{off}')
                        out += disp_assign(off, f'__stab_x{off}', ampvar)
                    if continuous:
                        out.append(
                            comp.E(B('==', V('__stab_r'), L(0)), scope)
                            + op('IF')
                            + b''.join(comp.S(
                                ('assign', '__stab_d', V('__stab_d0')),
                                scope, None))
                            + op('ELSE')
                            + b''.join(comp.S(
                                ('assign', '__stab_d',
                                 ('hcall', 'lerp32',
                                  [V('__stab_d0'), V('__stab_d1'),
                                   V('__stab_r'), L(k)])), scope, None))
                            + op('EIF'))
                    else:
                        out += comp.S(('assign', '__stab_d',
                                       V('__stab_d0')), scope, None)
                    out.append(op(axis_op) + comp.E(V('__stab_pt'), scope)
                               + comp.E(V('__stab_d'), scope)
                               + op('SHPIX'))
                out += comp.S(('assign', '__stab_pt',
                               B('+', V('__stab_pt'), L(1))), scope, None)
                return out
            items += comp.S(('assign', '__stab_pt', L(0)), scope, None)
            ls, le = comp.newlab('stabS'), comp.newlab('stabE')
            items += [('label', ls),
                      ('jrof', le, comp.E(
                          B('<', V('__stab_pt'), L(pts_total)), scope))]
            for _j in range(16):
                # remainder guard: points past P consume no randoms
                guard = comp.E(B('<', V('__stab_pt'), L(pts_total)),
                               scope) + op('IF')
                items.append(guard)
                items += point_items()
                items.append(op('EIF'))
            items += [('jmp', ls), ('label', le)]
        else:
            # select=RandomSinglePoint (K06): SHPIX the dynamic
            # target directly instead of unrolling one conditional
            # displacement per point (which was O(P) code and hit
            # TH111 at P>=109 Discrete / P>=54 Continuous).
            # Amplitude / axis mask is selected by comparing the
            # target against the exception intervals, exactly as
            # select=All selects per point, so code size depends
            # on the exception declarations only.  Random consumption is
            # unchanged (seed, warmup, target, ux, uy per field,
            # precomputed above); t != 0, negative t (Euclidean
            # s/r above) and k == 1 (Discrete) keep their meaning.
            # No default == 0 short-circuit: both axes are always
            # displaced (by 0 when the amplitude is 0), uniformly
            # in P, default and stepping.
            for axis, axis_op in (('X', 'SVTCA1'), ('Y', 'SVTCA0')):
                ampvar = '__stab_ax' if axis == 'X' else '__stab_ay'
                for off in offsets:
                    items += comp.S(
                        ('assign', ampvar, L(default_amp)), scope, None)
                    for elo, ehi, eval_, emask in exc:
                        items += comp.S(
                            ('if',
                             exc_cond(f'__stab_pt{off}', elo, ehi),
                             [('assign', ampvar,
                               L(eval_ if emask in (None, axis)
                                 else 0))], None),
                            scope, None)
                    items += disp_assign(
                        off, f'__stab_u{axis.lower()}{off}', ampvar)
                if not continuous:
                    items += comp.S(('assign', '__stab_d',
                                     V('__stab_d0')), scope, None)
                    items.append(op(axis_op)
                                 + comp.E(V('__stab_pt0'), scope)
                                 + comp.E(V('__stab_d'), scope)
                                 + op('SHPIX'))
                    continue
                # Continuous: interpolate both fields at both
                # targets.  At the old target the new field
                # contributes only if it selected the same point
                # (__stab_aa, free after disp_assign); at the new
                # target (when distinct) the old field contributes
                # 0.  Applying both unconditionally would double-
                # displace a coincident target, hence the guard.
                # r == 0 gives d0 at the old target and
                # lerp32(0, d1, 0, k) == 0 at the new one.
                items += comp.S(('assign', '__stab_aa', L(0)),
                                scope, None)
                items += comp.S(
                    ('if', B('==', V('__stab_pt1'), V('__stab_pt0')),
                     [('assign', '__stab_aa', V('__stab_d1'))], None),
                    scope, None)
                items.append(
                    comp.E(B('==', V('__stab_r'), L(0)), scope)
                    + op('IF')
                    + b''.join(comp.S(('assign', '__stab_d',
                                       V('__stab_d0')), scope, None))
                    + op('ELSE')
                    + b''.join(comp.S(
                        ('assign', '__stab_d',
                         ('hcall', 'lerp32',
                          [V('__stab_d0'), V('__stab_aa'),
                           V('__stab_r'), L(k)])), scope, None))
                    + op('EIF'))
                items.append(op(axis_op)
                             + comp.E(V('__stab_pt0'), scope)
                             + comp.E(V('__stab_d'), scope)
                             + op('SHPIX'))
                items.append(
                    comp.E(B('!=', V('__stab_pt1'), V('__stab_pt0')),
                           scope)
                    + op('IF')
                    + b''.join(comp.S(
                        ('assign', '__stab_d',
                         ('hcall', 'lerp32',
                          [L(0), V('__stab_d1'),
                           V('__stab_r'), L(k)])), scope, None))
                    + op(axis_op)
                    + comp.E(V('__stab_pt1'), scope)
                    + comp.E(V('__stab_d'), scope)
                    + op('SHPIX')
                    + op('EIF'))
        code = comp.assemble(items)
        if info.get('inject'):
            pg = (gid * 32749) % pts_total
            delta = ((gid % 7) + 1) * (1 if gid % 2 == 0 else -1)
            code += op('SVTCA0' if gid % 2 == 0 else 'SVTCA1') + P(pg) \
                + PCS(delta) + op('SHPIX')
        return code

    def _binding_objs(self, gi, contours):
        """Geo alias bindings of glyph gi resolved to objects,
        each with its declaration position and scope end, so a
        call site resolves the binding in scope there (C05)."""
        binding_objs = []
        for b in (self.geo_bindings[gi]
                  if gi < len(getattr(self, 'geo_bindings', []))
                  else []):
            h = b['handle']
            obj = None
            if h['kind'] != 'token' and h.get('head'):
                try:
                    obj = self._geo_object(
                        contours, h['head'],
                        ''.join('.' + x for x in h['members']), {})
                except Exception:
                    obj = None
                    # Deferred pair alias (spec 3.6.1 item 7,
                    # K04 round3): whole-pair resolution failed
                    # (TH067 tie) at declaration, but a later
                    # single-member use may resolve on the used
                    # part.  Keep a placeholder carrying head /
                    # members so _geo_object re-resolves per use;
                    # whole-pair and Width uses of it generate
                    # nothing (the Checker diagnosed them).
                    if h['head'].startswith(
                            ('VerticalPair.', 'HorizontalBar.')) \
                            and not [m for m in h['members']
                                     if m not in ('Width', 'Height')]:
                        axis = 'X' if h['head'].startswith(
                            'VerticalPair.') else 'Y'
                        obj = dict(kind='pair', axis=axis, pair=None,
                                   outer={'pts': []},
                                   inner={'pts': []}, pts=[],
                                   rep=0, width=False,
                                   _deferred_pair=True)
                if obj is not None:
                    obj['axis'] = h['axis'] if h['axis'] else obj['axis']
                    obj['origin'] = h['origin']
                    obj['_head'] = h['head']
                    obj['_members'] = tuple(h['members'])
                    obj['static'] = h['static']
                    obj['concrete'] = h['concrete']
            binding_objs.append((b['name'], b['decl_pos'],
                                 b['scope_end'], obj, h))
        return binding_objs

    @staticmethod
    def _aliases_at(binding_objs, pos_abs):
        out, toks_out = {}, {}
        for aname, dpos, send, obj, h in binding_objs:
            if dpos <= pos_abs < send:
                if h['kind'] == 'token':
                    toks_out[aname] = h['token']
                    out.pop(aname, None)
                elif obj is not None:
                    out[aname] = obj
                    toks_out.pop(aname, None)
        return out, toks_out

    def _shift_obj(self, gi, contours, binding_objs, stmt):
        _tag, recv, method, _arg, pos = stmt
        m = self._GEO_RE.match(recv + '.' + method + '(0);')
        if not m:
            return None
        aliases, _toks = self._aliases_at(binding_objs, pos)
        try:
            return self._geo_object(contours, m.group('head'),
                                    m.group('members'), aliases)
        except Exception:
            return None

    @classmethod
    def _const_fold_ast(cls, node):
        """Integer value of a literal-only AST, else None.

        A constant Phase 3 displacement generates the same
        PushConst32 form however it was written (1.px + 0.5.px
        and 1.5.px are byte-identical); a dynamic argument is
        evaluated at runtime in source order."""
        if not isinstance(node, tuple) or not node:
            return None
        if node[0] == 'lit' and isinstance(node[1], int):
            return node[1]
        if node[0] == 'un' and node[1] in ('-', '+'):
            v = cls._const_fold_ast(node[2])
            return None if v is None else (-v if node[1] == '-' else v)
        if node[0] == 'bin' and node[1] in (
                '+', '-', '*', '/', '%', '<<', '>>', '&', '|', '^'):
            a = cls._const_fold_ast(node[2])
            b = cls._const_fold_ast(node[3])
            if a is None or b is None:
                return None
            try:
                return {'+': a + b, '-': a - b, '*': a * b,
                        '/': int(a / b) if b else None,
                        '%': (a - int(a / b) * b) if b else None,
                        '<<': a << b if 0 <= b < 32 else None,
                        '>>': a >> b if 0 <= b < 32 else None,
                        '&': a & b, '|': a | b, '^': a ^ b}[node[1]]
            except Exception:
                return None
        return None

    def _shift_code(self, comp, gi, name, contours, binding_objs,
                    direct_asm, stmt, scope):
        """Canonical Phase 3 Shift generation (spec 5.3(3)).

        PointRef: axis, (direct-asm SZPS/SLOOP reset), pt, dx,
        SHPIX -- or dx first + SWAP when dx may leak asm stack.
        EdgeRef: dx evaluated once into the planned scratch slot
        s_tmp, then <=254-point SLOOP batches + RS + SHPIX.
        An unresolvable receiver emits nothing here; the geometry
        stages have already diagnosed it (TH004/TH014/...)."""
        _tag, _recv, method, arg, _pos = stmt
        obj = self._shift_obj(gi, contours, binding_objs, stmt)
        if obj is None or not obj['pts']:
            return b''
        axis = {'ShiftX': 'X', 'ShiftY': 'Y'}.get(
            method, obj['axis'] or 'X')
        svtca = op('SVTCA1') if axis == 'X' else op('SVTCA0')
        reset = (pushb([1]) + op('SZPS') + pushb([1]) + op('SLOOP')
                 if direct_asm else b'')
        leak = any(node and node[0] == 'call'
                   and node[1] in comp.may_leak_fns
                   for node in self._ast_walk(arg))
        folded = self._const_fold_ast(arg)
        dx = PCS(folded) if folded is not None else comp.E(arg, scope)
        if obj['kind'] == 'point' or len(obj['pts']) == 1:
            pt = obj['pts'][0]
            if leak:
                return dx + svtca + reset + PCS(pt) + op('SWAP') \
                    + op('SHPIX')
            return svtca + reset + PCS(pt) + dx + op('SHPIX')
        base, size = comp.scratch_pools.get(scope, (0, 0)) \
            if comp.scratch_pools else (0, 0)
        if size < 1:
            comp.unplanned.append((scope, 'shift-scratch'))
            s_tmp = base
        else:
            s_tmp = base
        if leak:
            code = dx + PCS(s_tmp) + op('SWAP') + op('WS')
        else:
            code = PCS(s_tmp) + dx + op('WS')
        code += svtca + reset
        pts = obj['pts']
        for i in range(0, len(pts), 254):
            ch = pts[i:i + 254]
            code += P(len(ch)) + op('SLOOP') \
                + b''.join(PCS(pt) for pt in ch) \
                + PCS(s_tmp) + op('RS') + op('SHPIX')
        return code

    def generate(self, result):
        # Pad the cvt table with zero entries up to the asm
        # CVT requirement (compiler46, resource_stage): token
        # entries keep their indices and values, and an asm
        # RCVT/WCVTP/MIAP/... index beyond them lands on a
        # real (zero, i.e. scaled 0) entry instead of reading
        # or writing out of range.  No requirement, no pad:
        # classification-invariant forms keep their bytes.
        asm_cvt = result.resource.get('asm_cvt', 0)
        if asm_cvt > len(result.cvt):
            result.cvt.extend([0] * (asm_cvt - len(result.cvt)))
        comp, glyph_frags = self._build_scalar(result)
        # F5 aggregate estimate: CALL expansion table from the
        # generated fpgm (prep/glyph units are estimated in
        # _generated_accounting; glyph units below, per fragment
        # so the stab All fragment can use its fixed-coefficient
        # estimate instead of the 16x-unrolled static count).
        _ins_funcs = _ins.extract_functions(result.fpgm_bytecode)
        _ins_cache = {}
        _ins_fk = {_H.FID[n]: _ins.HELPER_KNOWN_COSTS[n]
                   for n in (self._plan or {}).get('helpers', [])
                   if n in _ins.HELPER_KNOWN_COSTS
                   and n in _H.FID}
        for gi, (name, body, text, _pos) in enumerate(self.glyphs):
            text = strip_comments_preserve(text)
            contours = self._contours_for(gi, name)
            if not contours and not any(
                    t.text == 'compose' for t in body):
                # Blank simple glyph: no instructions (5.3).
                # A composite has no direct contours either, but
                # its pure compute/asm is legal and must be kept
                # as WE_HAVE_INSTRUCTIONS bytecode (5.5.6);
                # geometric/when/stab content is TH032 already.
                result.bytecode[name] = b''
                result.phase_trace[name] = []
                continue
            # alias bindings from geometry typing (see
            # _binding_objs): generation resolves the binding in
            # scope at each call site.
            binding_objs = self._binding_objs(gi, contours)

            def aliases_at(pos_abs):
                return self._aliases_at(binding_objs, pos_abs)

            aliases, token_aliases = aliases_at(1 << 62)
            preserve = gi < len(self.glyph_preserve) \
                and self.glyph_preserve[gi]
            mdap_op = op('MDAP0') if preserve else op('MDAP1')
            dist_flag = 0x00 if preserve else 0x1D
            ops = []  # (phase, seq, fragment)
            anchored = set()   # (pt, axis)
            interp_ops = []    # dict(target, axis, refs, seq)
            when_spans = []
            when_seen = []     # (pt, axis, intervals, block_id)
            # ---- when blocks (first-match) ----
            for bi, m in enumerate(re.finditer(r'when\s*\(\s*ppem\s*\)\s*\{', text)):
                depth, k = 1, m.end()
                while k < len(text) and depth:
                    depth += {'{': 1, '}': -1}.get(text[k], 0); k += 1
                when_spans.append((m.start(), k))
                inner = text[m.end():k - 1]
                consumed = []
                _int = r'(0[xX][0-9a-fA-F]+|\d+)'
                arm_re = re.compile(
                    r'(?:in\s+' + _int + r'\s*\.\.\s*' + _int +
                    r'|(<|<=|>|>=|==)\s*' + _int + r')'
                    r'\s*=>\s*(\{[^}]*\}|[^;,}]+)[;,]?')
                arms = list(arm_re.finditer(inner))
                # anything not covered by an arm (negative bound,
                # non-literal bound, stray tokens) is TH001, never
                # silently dropped
                rest = inner
                for arm in reversed(arms):
                    rest = rest[:arm.start()] + ' ' + rest[arm.end():]
                rest = re.sub(r'/\*.*?\*/|//[^\n]*', ' ', rest, flags=re.S)
                if re.sub(r'[\s;,]', '', rest):
                    self.diag('TH001', _pos + m.start(), glyph=gi)
                for arm in arms:
                    # effective ppem domain is 1..65535 (3.5.1);
                    # leading-zero bounds are decimal, 0x.. hex
                    raw = self._when_raw_intervals(arm)
                    if not raw:
                        self.diags.append(Diagnostic(
                            'TH235', _pos + m.start() + arm.start(),
                            glyph=gi))
                    effective = self._intervals_subtract(raw, consumed)
                    consumed += raw
                    if not effective:
                        if raw:
                            # fully shadowed by earlier arms (5.4)
                            self.diags.append(Diagnostic(
                                'TH235', _pos + m.start() + arm.start(),
                                glyph=gi))
                        continue
                    action = arm.group(5)
                    for gm in self._GEO_RE.finditer(action + ';'):
                        if gm.group('method') not in ('Shift', 'ShiftX', 'ShiftY'):
                            continue
                        obj = self._geo_object(
                            contours, gm.group('head'),
                            gm.group('members'),
                            aliases_at(_pos + m.start()
                                       + arm.start(5)
                                       + gm.start())[0])
                        if obj is None:
                            continue
                        axis = {'ShiftX': 'X', 'ShiftY': 'Y'}.get(
                            gm.group('method'), obj['axis'] or 'X')
                        disp = self._when_disp(
                            gm.group('arg'),
                            _pos + m.start() + arm.start(), gi)
                        if disp is None:
                            continue
                        s_tmp = None
                        if self._when_shpix_needed(obj['pts'],
                                                   effective,
                                                   disp):
                            # planned glyph scratch slot, as for
                            # the Phase 3 EdgeRef Shift s_tmp
                            scope = f'glyph:{name}'
                            base, size = comp.scratch_pools.get(
                                scope, (0, 0)) \
                                if comp.scratch_pools else (0, 0)
                            if size < 1:
                                comp.unplanned.append(
                                    (scope, 'when-shift-scratch'))
                            s_tmp = base
                        frag = self._when_fragment(
                            obj['pts'], axis, effective, disp,
                            _pos + m.start() + arm.start(), gi,
                            s_tmp=s_tmp)
                        if not frag:
                            continue
                        warned203 = False
                        for pt in obj['pts']:
                            for (p2, a2, iv2, b2) in when_seen:
                                # same-block arms are disjoint after
                                # first-match; overlap here means a
                                # different block or same-arm actions
                                if p2 == pt and a2 == axis and \
                                        disp != 0 and \
                                        self._intervals_overlap(effective, iv2):
                                    if not warned203:
                                        self.diags.append(Diagnostic(
                                            'TH203', _pos + m.start(), glyph=gi))
                                        warned203 = True
                            when_seen.append((pt, axis, effective, bi))
                        ops.append((4, m.start() + arm.start(), frag,
                                    (obj['pts'], axis)))
            # ---- static / dynamic geo ops ----
            geo_matches = [m for m in self._GEO_RE.finditer(text)
                           if not any(a <= m.start() < b for a, b in when_spans)]
            # Static-op identity for idempotent emission (spec
            # 3.6.1: an exact repetition is emitted once; the
            # Leftmost/Rightmost single-stem alias likewise).
            # Identity is the resolved physical target, so direct
            # and alias forms, and Leftmost vs Rightmost on one
            # stem, dedupe.  A Touch subsumed by an AlignToGrid
            # (or by a ConstrainTo outer MDAP) on the same
            # points/axis is not emitted separately, and an
            # Outer.AlignToGrid merges only into a ConstrainTo
            # of the *same* pair (merging into any ConstrainTo
            # silently dropped the align, C11).
            def _pts_key(pts):
                return tuple(sorted(set(pts)))
            aligned_edges = set()      # (axis, pts) EdgeRef align
            pair_align_outers = set()  # (axis, outer pts)
            constrain_outers = set()   # (axis, outer pts)
            align_cover = set()        # (axis, pts) align targets
            for m in geo_matches:
                method0 = m.group('method')
                if method0 not in ('AlignToGrid', 'ConstrainTo'):
                    continue
                obj0 = self._geo_object(
                    contours, m.group('head'), m.group('members'),
                    aliases_at(_pos + m.start())[0])
                if not obj0:
                    continue
                axis0 = obj0['axis'] or 'X'
                if method0 == 'ConstrainTo':
                    if obj0['kind'] == 'pair':
                        constrain_outers.add(
                            (axis0, _pts_key(obj0['outer']['pts'])))
                elif obj0['kind'] == 'pair':
                    pair_align_outers.add(
                        (axis0, _pts_key(obj0['outer']['pts'])))
                    align_cover.add((axis0, _pts_key(obj0['pts'])))
                    align_cover.add(
                        (axis0, _pts_key(obj0['outer']['pts'])))
                elif obj0['kind'] == 'edge':
                    aligned_edges.add((axis0, _pts_key(obj0['pts'])))
                    align_cover.add((axis0, _pts_key(obj0['pts'])))
                else:
                    for a0 in ([axis0] if obj0['axis']
                               else ['Y', 'X']):
                        align_cover.add((a0, (obj0['rep'],)))
            seen_static = set()
            for m in geo_matches:
                method, arg = m.group('method'), m.group('arg').strip()
                aliases, token_aliases = aliases_at(_pos + m.start())
                obj = self._geo_object(contours, m.group('head'),
                                       m.group('members'), aliases)
                if obj is None:
                    continue
                axis = obj['axis'] or 'X'
                svtca = op('SVTCA1') if axis == 'X' else op('SVTCA0')
                if method == 'AlignToGrid':
                    if obj['kind'] == 'pair':
                        outer, inner = obj['outer'], obj['inner']
                        frag = svtca + P(min(outer['pts'])) + mdap_op \
                            + self._shp_batch(
                                [p for p in outer['pts'] if p != min(outer['pts'])], 1) \
                            + P(min(inner['pts'])) + bytes([0xC0 + dist_flag]) \
                            + self._shp_batch(
                                [p for p in inner['pts'] if p != min(inner['pts'])], 0)
                        anchored |= {(p, axis) for p in obj['pts']}
                        skey = ('align', axis, _pts_key(obj['pts']))
                    elif obj['kind'] == 'edge':
                        # Merged into the ConstrainTo of the same
                        # pair (outer MDAP[1] there), or covered
                        # by the pair AlignToGrid of the same
                        # pair; an align of a different pair is
                        # emitted normally.
                        if (axis, _pts_key(obj['pts'])) in \
                                constrain_outers or \
                                (axis, _pts_key(obj['pts'])) in \
                                pair_align_outers:
                            continue
                        frag = svtca + P(obj['rep']) + mdap_op \
                            + self._shp_batch(
                                [p for p in obj['pts'] if p != obj['rep']], 1)
                        anchored |= {(p, axis) for p in obj['pts']}
                        skey = ('align', axis, _pts_key(obj['pts']))
                    else:
                        axes = [axis] if obj['axis'] else ['Y', 'X']
                        frag = b''.join(
                            (op('SVTCA0') if a == 'Y' else op('SVTCA1'))
                            + P(obj['rep']) + mdap_op for a in axes)
                        anchored |= {(obj['rep'], a) for a in axes}
                        skey = ('align', tuple(axes), (obj['rep'],))
                    if skey in seen_static:
                        continue
                    seen_static.add(skey)
                    ops.append((2, m.start(), frag, None))
                elif method == 'Touch':
                    # A Touch already covered by an AlignToGrid
                    # on the same points/axis (MDAP[1] dominates
                    # MDAP[0]), or by a ConstrainTo outer MDAP,
                    # is not emitted separately.
                    if obj['kind'] == 'pair':
                        tkeys = [(axis, _pts_key(obj['pts']))]
                    elif obj['kind'] == 'edge':
                        tkeys = [(axis, _pts_key(obj['pts']))]
                    else:
                        tkeys = [(a, (obj['rep'],)) for a in
                                 ([axis] if obj['axis']
                                  else ['Y', 'X'])]
                    if all(k in align_cover or k in constrain_outers
                           or (len(k[1]) == 1 and any(
                               a == k[0] and k[1][0] in pts
                               for a, pts in align_cover))
                           for k in tkeys):
                        anchored |= {(p, a) for p in obj['pts']
                                     for a in ([axis] if obj['axis']
                                               else ['Y', 'X'])}
                        continue
                    if obj['kind'] == 'pair':
                        outer, inner = obj['outer'], obj['inner']
                        frag = svtca + P(min(outer['pts'])) + op('MDAP0') \
                            + self._shp_batch(
                                [p for p in outer['pts'] if p != min(outer['pts'])], 1) \
                            + P(min(inner['pts'])) + op('MDAP0') \
                            + self._shp_batch(
                                [p for p in inner['pts'] if p != min(inner['pts'])], 1)
                        skey = ('touch', axis, _pts_key(obj['pts']))
                    else:
                        axes = [axis] if obj['axis'] else ['Y', 'X']
                        frag = b''.join(
                            (op('SVTCA0') if a == 'Y' else op('SVTCA1'))
                            + P(obj['rep']) + op('MDAP0')
                            + (self._shp_batch(
                                [p for p in obj['pts'] if p != obj['rep']], 1)
                               if obj['kind'] == 'edge' else b'')
                            for a in axes)
                        skey = ('touch', tuple(axes),
                                _pts_key(obj['pts']))
                    anchored |= {(p, a) for p in obj['pts']
                                 for a in ([axis] if obj['axis']
                                           else ['Y', 'X'])}
                    if skey in seen_static:
                        continue
                    seen_static.add(skey)
                    ops.append((2, m.start(), frag, None))
                elif method == 'ConstrainTo':
                    tok_name = None
                    arg_n = re.sub(r'\s+', '', arg)
                    while arg_n.startswith('(') and arg_n.endswith(')'):
                        arg_n = arg_n[1:-1]
                    tm = re.fullmatch(r'Tokens\.(\w+)', arg_n)
                    if tm:
                        tok_name = tm.group(1)
                    elif arg_n in token_aliases:
                        tok_name = token_aliases[arg_n]
                    d = self.token_defs.get(tok_name) if tok_name else None
                    if d is None:
                        self.diag('TH005', _pos + m.start(), glyph=gi)
                        continue
                    if d['kind'] == 'const':
                        self.diag('TH036', _pos + m.start(), glyph=gi)
                        continue
                    if obj['kind'] != 'pair':
                        self.diag('TH014', _pos + m.start(), glyph=gi)
                        continue
                    outer, inner = obj['outer'], obj['inner']
                    mdap = mdap_op if (axis, _pts_key(outer['pts'])) \
                        in aligned_edges else op('MDAP0')
                    frag = svtca + P(min(outer['pts'])) + mdap \
                        + self._shp_batch(
                            [p for p in outer['pts'] if p != min(outer['pts'])], 1) \
                        + P(min(inner['pts'])) + P(d['index'] or 0) \
                        + bytes([0xE0 + dist_flag]) \
                        + self._shp_batch(
                            [p for p in inner['pts'] if p != min(inner['pts'])], 0)
                    anchored |= {(p, axis) for p in obj['pts']}
                    skey = ('constrain', axis, _pts_key(outer['pts']),
                            _pts_key(inner['pts']), d['index'] or 0)
                    if skey in seen_static:
                        continue
                    seen_static.add(skey)
                    ops.append((2, m.start(), frag, None))
                elif method == 'InterpolateBetween':
                    refs = []
                    for part in re.split(r',\s*(?![^()]*\))', arg):
                        part = re.sub(r'\s+', '', part)
                        while part.startswith('(') \
                                and part.endswith(')'):
                            part = part[1:-1]
                        rm = re.fullmatch(
                            r'(VerticalPair\.\w+|HorizontalBar\.\w+'
                            r'|Contour\[[^\]]+\]\.Extremes\.\w+|Baseline'
                            r'|CapHeight|raw_pt\([^)]*\)|[A-Za-z_]\w*)'
                            r'((?:\.(?:Outer|Inner|Left|Right|Top|Bottom))*)',
                            part)
                        if not rm:
                            refs = None; break
                        robj = self._geo_object(contours, rm.group(1),
                                                rm.group(2), aliases)
                        refs.append(robj['rep'] if robj else None)
                    if not refs or len(refs) != 2 or None in refs:
                        self.diag('TH014', _pos + m.start(), glyph=gi)
                        continue
                    # Axes are the Checker's resolved axes
                    # (3.6.1(3)): intrinsic axis, or for raw_pt
                    # every common constrained axis of the
                    # references.  Never default raw_pt to X.
                    plan = getattr(self, '_interp_plan', {}) \
                        .get(gi, [])
                    axes, planned = (), False
                    for pi, (ptarget, prefs, paxes) in enumerate(plan):
                        if ptarget == obj['rep'] \
                                and prefs == tuple(refs):
                            axes, planned = paxes, True
                            del plan[pi]
                            break
                    if not planned and obj['axis']:
                        axes = (obj['axis'],)
                    for ax in axes:
                        interp_ops.append(dict(
                            target=obj['rep'], axis=ax, refs=refs,
                            seq=m.start(), planned=planned))
                else:  # Shift / ShiftX / ShiftY (phase 3)
                    # Generated inside the Phase 3 scalar fragment
                    # in source order (dynamic argument, control
                    # flow, asm/compute interleave); here only the
                    # anchored set for Phase 5 dependency checks.
                    ax = {'ShiftX': 'X', 'ShiftY': 'Y'}.get(method, axis)
                    anchored |= {(p, ax) for p in obj['pts']}
            # ---- interpolate: topo order per axis (Phase 5a Y,
            # then 5b X; spec 5.3(5)).  TH055/TH064 are the
            # Checker's verdicts; generation only re-checks an
            # op the Checker did not plan.
            interp_targets = {(o['target'], o['axis']) for o in interp_ops}
            ordered = []
            for ax in ('Y', 'X'):
                done, pending = set(), [o for o in interp_ops
                                         if o['axis'] == ax]
                while pending:
                    ready = [o for o in pending
                             if all((r, ax) not in interp_targets
                                    or (r, ax) in done
                                    for r in o['refs'])]
                    if not ready:
                        self.diag('TH064', _pos, glyph=gi)
                        break
                    for o in ready:
                        ordered.append(o)
                        done.add((o['target'], ax))
                        pending.remove(o)
            for oi, o in enumerate(ordered):
                if not o.get('planned'):
                    for r in o['refs']:
                        if (r, o['axis']) not in anchored and \
                                (r, o['axis']) not in interp_targets:
                            self.diag('TH055', _pos + o['seq'],
                                      glyph=gi)
                frag = (op('SVTCA1') if o['axis'] == 'X' else op('SVTCA0')) \
                    + P(o['refs'][0]) + op('SRP1') + P(o['refs'][1]) \
                    + op('SRP2') + P(1) + op('SLOOP') + P(o['target']) \
                    + op('IP')
                anchored.add((o['target'], o['axis']))
                # seq is the topo index, not source position, so
                # the final (phase, seq) sort cannot undo the
                # dependency order for a reversed-source chain.
                ops.append((5, oi, frag,
                            ('interp', o['target'], o['axis'])))
            # when on interp target -> post-IP (phase 5, after its IP)
            fixed = []
            for phase, seq, frag, meta in ops:
                if phase == 4 and meta and any(
                        (pt, meta[1]) in interp_targets for pt in meta[0]):
                    fixed.append((5, seq + 10**7, frag, meta))
                else:
                    fixed.append((phase, seq, frag, meta))
            ops = fixed
            # ---- phase 3 scalar fragment ----
            frag3 = glyph_frags.get(name, b'')
            if frag3:
                ops.append((3, -1, frag3, None))
            # ---- phase 7 stab ----
            frag7 = self._stab_fragment(comp, name, gi, contours)
            if frag7:
                ops.append((7, len(text), frag7, None))
            direct_asm = bool(re.search(r'\basm\s*\{',
                                        strip_comments_preserve(text)))
            reachable_asm = any(
                any(t.text == 'asm' for t in self.fns[n].body)
                for n in result.resource.get('reachable', [])
                if n in self.fns)
            if preserve:
                # Phase 1 setup + dropout control (spec 5.3.1(2));
                # emitted even with no other ops.
                ops.append((1, -2, op('SVTCA0') + preserve_scan_seq(),
                            None))
            if self._plan and self._plan['shadow'] \
                    and gi in self._plan['restore_glyph_indices']:
                # Restore all of S (global slot ascending) at the
                # R glyph head, before Phase 1.  Non-R glyphs get
                # no restore column.
                restore = b''
                for gslot, shadow_slot in \
                        self._plan['shadow_targets']:
                    restore += PCS(gslot) + PCS(shadow_slot) \
                        + op('RS') + op('WS')
                ops.append((0, -3, restore, None))
            if direct_asm:
                # Phase 3 exit: full GS restore, then re-issue
                # preserve scan settings it would otherwise clear.
                frag = restore_default_gs()
                if preserve:
                    frag += preserve_scan_seq()
                ops.append((3, len(text) + 1, frag, None))
            elif preserve and reachable_asm:
                ops.append((3, len(text) + 1, preserve_scan_seq(), None))
            if ops and any(p != 0 for p, _s, _f, _m in ops):
                ops.append((6, len(text) - 1, op('IUP0') + op('IUP1'), None))
            ops.sort(key=lambda z: (z[0], z[1]))
            _fk = dict(_ins_fk)
            _sinfo = self.stab_info.get(name) or {}
            if _sinfo.get('stepping') == 'Continuous' \
                    and (_sinfo.get('interval') or 1) >= 2 \
                    and 'lerp32' in _H.FID:
                _fk[_H.FID['lerp32']] = _ins.lerp32_known_cost(
                    _sinfo['interval'])
            _parts = []
            for _phase, _seq, _frag, _meta in ops:
                if _phase == 7 and name in self._stab_ins:
                    _parts.append(_ins.point_estimate(
                        self._stab_ins[name],
                        unknown=('stab-coefficient-fit',),
                        risk_factor=(
                            _ins.STAB_ALL_CONTINUOUS_RISK_FACTOR
                            if _sinfo.get('stepping') == 'Continuous'
                            and (_sinfo.get('interval') or 1) >= 2
                            else 1.0)))
                elif _frag:
                    _parts.append(_ins.estimate_code(
                        _frag, _ins_funcs, _cache=_ins_cache,
                        function_known=_fk))
            _agg = _ins.combine_estimates(*_parts)
            if name in self._stab_ins:
                _agg['stab_fragment_known'] = self._stab_ins[name]
            if _sinfo.get('select') == 'RandomSinglePoint' \
                    and _sinfo.get('stepping') == 'Continuous' \
                    and (_sinfo.get('interval') or 1) >= 2:
                # Branch-average counting halves the always-run
                # lerp32 calls; risk estimate counts them fully
                # (measured ratio 0.743 at large k, compiler178).
                _agg['known_risk'] += _ins.rsp_continuous_risk_extra(
                    _sinfo['interval'])
            self._glyph_ins[name] = _agg
            # F5 (compiler179): aggregate over-cap is TH239, not
            # TH238.  TH238 keeps its registered meaning (stab
            # All fragment alone over the cap, emitted where the
            # fragment is generated); TH239 covers the aggregate
            # execution unit (align/when/compute/IUP/kept code
            # included, risk-corrected known) for any glyph.
            # Warning only; output is still generated, and a
            # glyph already warned by TH238 is not warned twice.
            if _agg['known_risk'] > STAB_ALL_INS_CAP \
                    and not any(d.code == 'TH238' and d.glyph == gi
                                for d in self.diags):
                self.diags.append(Diagnostic(
                    'TH239', 0, phase='warning', glyph=gi))
            result.bytecode[name] = b''.join(f for _p, _i, f, _m in ops)
            result.phase_trace[name] = [p for p, _i, _f, _m in ops]
            if len(result.bytecode[name]) > 65535:
                self.diag('TH111', _pos, glyph=gi)
        self._generated_accounting(result, comp)
        self._synthesize_tables(result, comp)

    def _generated_accounting(self, result, comp):
        """Generated Storage total vs canonical accounting.

        Generation consumes the canonical allocation plan, so
        generated_storage (slot count including reserved slot 0)
        must equal resource['storage']; any unplanned allocation
        pushes comp.next past the plan and is reported as a
        mismatch instead of being double-counted or hidden."""
        plan = self._plan or {}
        helper_slots = sum(_H.fns[h][0].nslots
                           for h in plan.get('helpers', []))
        generated_storage = comp.next
        _ins_funcs = _ins.extract_functions(result.fpgm_bytecode)
        _ins_cache = {}
        _ins_fk = {_H.FID[n]: _ins.HELPER_KNOWN_COSTS[n]
                   for n in (self._plan or {}).get('helpers', [])
                   if n in _ins.HELPER_KNOWN_COSTS
                   and n in _H.FID}
        _units = {
            'fpgm': _ins.estimate_code(result.fpgm_bytecode,
                                       _ins_funcs,
                                       _cache=_ins_cache,
                                       function_known=_ins_fk),
            'prep': _ins.estimate_code(result.prep_bytecode,
                                       _ins_funcs,
                                       _cache=_ins_cache,
                                       function_known=_ins_fk),
        }
        for _name in result.bytecode:
            _units[f'glyph:{_name}'] = self._glyph_ins.get(
                _name, _ins.point_estimate(0))
        result.resource['instruction_estimate'] = \
            _ins.aggregate_report(_units)
        # F5 (compiler179): prep/fpgm execution units over the
        # cap on the risk estimate warn TH239 once each (glyph
        # units warn where their aggregate is computed above).
        for _unit in ('fpgm', 'prep'):
            if _units[_unit]['known_risk'] > STAB_ALL_INS_CAP:
                self.diags.append(Diagnostic(
                    'TH239', 0, phase='warning'))
        result.resource.update(
            helper_slots=helper_slots,
            generated_storage=generated_storage,
            storage_match=(generated_storage
                           == result.resource.get('storage')
                           and not comp.unplanned),
            unplanned_slots=list(comp.unplanned or []),
            cvt_count=len(result.cvt),
            fpgm_len=len(result.fpgm_bytecode),
            prep_len=len(result.prep_bytecode),
            glyph_lens={n: len(b) for n, b in result.bytecode.items()},
            asm_effects=list(self.asm_effects))
        result.asm_effects = list(self.asm_effects)
        # TH101 was already judged once on the canonical plan total
        # in resource_stage; generated_storage equals it by
        # construction, so no second (double-counting) judgment here.
        if len(result.fpgm_bytecode) > 65535 or \
                len(result.prep_bytecode) > 65535:
            self.diag('TH111', 0)

    def _synthesize_tables(self, result, comp):
        """Standalone table synthesis via fullfont.make: glyf (with
        quadratic off-curve points preserved)/hmtx/cmap/GPOS(kern)/
        cvt/fpgm/prep/gasp/maxp into result.font_bytes, raw tables
        into result.tables."""
        try:
            import fullfont
        except Exception:
            # Never ok + empty font_bytes silently (K06): a failed
            # synthesis is a diagnostic stop unless generation
            # already produced a fatal (e.g. TH111), which stands.
            if not any(not d.is_warning for d in self.diags):
                self.diag('TH111', 0)
            return
        glyphs, advances, lsbs = [], [], []
        # Standalone synthesis is the output only without a
        # Modify input font (known_glyph_names); under Modify
        # this font_bytes is incidental and a component may exist
        # only in the input font, so the historical placeholder
        # form is kept there and the Modify route's own structure
        # preservation decides the output.
        standalone = not self.known_glyph_names
        for gi, (name, body, _text, _pos) in enumerate(self.glyphs):
            contours = self._contours_for(gi, name)
            flat = [[tuple(q[:3]) if len(q) > 2 else tuple(q[:2])
                     for q in c] for c in contours]
            if standalone:
                # cmap binding (5.2.5(3)): single character
                # (U+FFFF sentinel excluded) or AGL name, on the
                # decoded glyph name; .notdef is never mapped.
                # Formerly only a literal single character was
                # passed, so space/acute/Aacute/... and
                # escape-written names never reached cmap, and a
                # literal U+FFFF leaked into Format 12.
                decoded = _decode_glyph_name(name)
                cp = None if decoded == '.notdef' else \
                    _unicode_of_glyph(decoded)
                # compose -> Composite Glyph record (5.5.6),
                # not the placeholder/empty direct contours.
                comps = self._compose_components(body)
                if comps:
                    glyphs.append((name, cp, [], comps))
                else:
                    glyphs.append((name, cp, flat))
            else:
                cp = ord(name) if len(name) == 1 else None
                glyphs.append((name, cp, flat))
            # Completed metrics from design_stage (spec 5.2.2
            # whole-omission completion included); no synthesis-
            # side default advance.
            m = result.metrics.get(name, {})
            advances.append(m.get('advance', 0))
            lsbs.append(m.get('lsb'))
        notdef_m = result.metrics.get('.notdef', {})
        # Standalone synthesis only contains the declared glyphs
        # (+ .notdef); a kerning pair naming a glyph that exists
        # only in a Modify input font stays in result.kerning for
        # the Modify route and must not fail this synthesis.
        _synth_names = {g[0] for g in glyphs} | {'.notdef'}
        kern = {(a, b): v for a, b, v in result.kerning
                if a in _synth_names and b in _synth_names}
        fd, path = tempfile.mkstemp(suffix='.ttf')
        os.close(fd)
        try:
            fullfont.make(
                path, glyphs, advances, lsbs=lsbs, kern=kern or None,
                notdef_advance=notdef_m.get('advance', 1024),
                notdef_lsb=notdef_m.get('lsb', 100),
                hint_prog={n: b for n, b in result.bytecode.items() if b},
                prep_code=result.prep_bytecode or None,
                fpgm_code=result.fpgm_bytecode or None,
                cvt_values=result.cvt or None,
                max_storage=result.resource.get('generated_storage', 0),
                max_stack=max(32, result.resource.get('peak', 0)),
                max_twilight=result.resource.get('twilight', 0),
                # maxFunctionDefs (spec 5.2) is the reachable
                # user functions plus referenced helpers, the
                # resource_stage function_count (TH110 basis).
                # It was hard-coded 80 (compiler47), so a
                # program with 81+ emitted FDEFs shipped with
                # maxFunctionDefs=80 and the VM could reject
                # or misallocate the excess definitions -- the
                # same counted-but-not-output shape as the
                # twilight (compiler40) and CVT (compiler46)
                # requirements.  The 80 floor is kept as a
                # safe-side excess (like maxZones=2 and the
                # maxStackElements floor of 32) so forms at or
                # below 80 keep their bytes.
                max_fdefs=max(80, result.resource.get(
                    'function_count', 0)),
                gasp_value=self.gasp_value())
            with open(path, 'rb') as fh:
                result.font_bytes = fh.read()
        except Exception:
            # Synthesis failure (e.g. a program length the glyf
            # uint16 instructionLength cannot hold) must not be
            # swallowed into ok + empty font_bytes (K06).  Keep an
            # existing fatal (TH111 for >65535 already diagnosed
            # in generation); otherwise diagnose TH111 here.
            result.font_bytes = b''
            if not any(not d.is_warning for d in self.diags):
                self.diag('TH111', 0)
            return
        finally:
            try:
                os.unlink(path)
            except OSError:
                pass
        # raw table extraction from sfnt directory
        data = result.font_bytes
        if len(data) >= 12:
            num = struct.unpack('>H', data[4:6])[0]
            for i in range(num):
                off = 12 + 16 * i
                if off + 16 > len(data):
                    break
                tag = data[off:off + 4].decode('latin1')
                _cs, toff, tlen = struct.unpack('>III', data[off + 4:off + 16])
                result.tables[tag] = data[toff:toff + tlen]

    def _px_disp(self, arg):
        arg = arg.strip()
        lexed = refparser.lex(arg.encode())
        if not lexed.errors:
            v, ty, c, err = self._const_eval(lexed.tokens)
            if c and not err and ty == 'px':
                return v
            if c and not err and ty == 'int' and v == 0:
                return 0
        m = re.fullmatch(r'(-?\d+(?:\.\d+)?)\.px', arg)
        if m:
            return round(float(m.group(1)) * 64)
        return 0

    def _when_disp_check(self, arg, pos=0):
        """(raw 26.6 value | None, diagnostic code | None) for a
        when displacement, without emitting: resource accounting
        (s_tmp scratch / peak) re-derives the same value silently
        and must not duplicate the generation diagnostic."""
        lexed = refparser.lex(arg.strip().encode())
        if lexed.errors:
            return None, lexed.errors[0].code
        toks = [refparser.Token(t.kind, t.text, t.pos + pos, t.value)
                for t in lexed.tokens]
        v, ty, is_const, err = self._const_eval(toks)
        if err:
            return None, err
        if is_const and ty == 'int' and v == 0 and \
                refparser.is_zero_polymorphic(
                    ''.join(t.text for t in toks)):
            ty = 'px'  # zero-polymorphic form, as in _constexpr_check
        code = refparser.check_constexpr(
            'when.shift', is_const=is_const, expr_type=ty or 'int',
            value=v)
        if code:
            return None, code
        return v, None

    def _when_disp(self, arg, pos, gi):
        """when displacement: ConstExpr px (TH044 dynamic, TH104 type,
        TH049 overflow); returns raw 26.6 value or None on diagnostic."""
        v, code = self._when_disp_check(arg, pos)
        if code:
            self.diag(code, pos, glyph=gi)
            return None
        return v

    def _when_ops_info(self, gi, contours, binding_objs):
        """Effective when Shift operations of glyph gi for resource
        accounting: [{pts, intervals, disp}] after first-match
        interval subtraction, alias resolution at the call site,
        and silent displacement evaluation.  Dead/shadowed arms,
        zero displacements, unresolved receivers (already
        diagnosed by the geometry stages), pair/width receivers
        (Shift is TH014 there) and non-constant displacements
        contribute nothing.  A when block in an illegal placement
        (compute/control: TH056, composite: TH032) generates
        nothing, so it reserves no slot and adds no peak."""
        _name, body, text, gpos = self.glyphs[gi]
        if any(t.text == 'compose' for t in body):
            return []
        # placement validity per when block, in source order:
        # legal only at glyph level or under unsafe blocks alone
        valid_when = []
        frames = []
        for i, t in enumerate(body):
            if t.text == '{':
                k = i - 1
                if k >= 0 and body[k].text == ')':
                    depth = 0
                    while k >= 0:
                        depth += (body[k].text == ')') \
                            - (body[k].text == '(')
                        k -= 1
                        if depth == 0:
                            break
                prev = body[k].text if k >= 0 else ''
                frames.append(
                    'compute' if prev == 'compute' else
                    'control' if prev in ('if', 'else', 'while',
                                          'for') else
                    prev if prev in ('when', 'stab', 'asm',
                                     'unsafe') else
                    'when' if prev == '=>' else 'block')
            elif t.text == '}':
                if frames:
                    frames.pop()
            elif t.text == 'when':
                valid_when.append(
                    all(f in ('block', 'unsafe') for f in frames))
        text = strip_comments_preserve(text)
        ops = []
        matches = list(re.finditer(r'when\s*\(\s*ppem\s*\)\s*\{',
                                   text))
        if len(matches) != len(valid_when):
            valid_when = [True] * len(matches)
        for m, valid in zip(matches, valid_when):
            if not valid:
                continue
            depth, k = 1, m.end()
            while k < len(text) and depth:
                depth += {'{': 1, '}': -1}.get(text[k], 0); k += 1
            inner = text[m.end():k - 1]
            _int = r'(0[xX][0-9a-fA-F]+|\d+)'
            arm_re = re.compile(
                r'(?:in\s+' + _int + r'\s*\.\.\s*' + _int +
                r'|(<|<=|>|>=|==)\s*' + _int + r')'
                r'\s*=>\s*(\{[^}]*\}|[^;,}]+)[;,]?')
            consumed = []
            for arm in arm_re.finditer(inner):
                raw = self._when_raw_intervals(arm)
                effective = self._intervals_subtract(raw, consumed)
                consumed += raw
                if not effective:
                    continue
                for gm in self._GEO_RE.finditer(arm.group(5) + ';'):
                    if gm.group('method') not in ('Shift', 'ShiftX',
                                                  'ShiftY'):
                        continue
                    try:
                        obj = self._geo_object(
                            contours, gm.group('head'),
                            gm.group('members'),
                            self._aliases_at(
                                binding_objs,
                                gpos + m.start() + arm.start(5)
                                + gm.start())[0])
                    except Exception:
                        obj = None
                    if obj is None or not obj.get('pts') or \
                            obj.get('kind') == 'pair' or \
                            obj.get('width'):
                        continue
                    disp, code = self._when_disp_check(
                        gm.group('arg'))
                    if code or not disp:
                        continue
                    ops.append(dict(pts=list(obj['pts']),
                                    intervals=effective,
                                    disp=disp,
                                    pos=gpos + m.start()))
        return ops

    # ---------- pipeline ----------
    def compile(self) -> Result:
        if sys.getrecursionlimit() < 20000:
            sys.setrecursionlimit(20000)
        result = Result(ok=False)
        # 1 lexical: whole file first.  surrogatepass lets a lone
        # surrogate in the str source reach the lexer as invalid
        # UTF-8 (TH001, spec 2.1) instead of raising here.
        lexed = refparser.lex(
            self.src.encode('utf-8', 'surrogatepass'))
        result.stages_run.append('lexical')
        if lexed.errors:
            self.diags += lexed.errors
            return self._finish(result)
        toks = lexed.tokens
        # Literal range (spec 2.6.1) is a property of each numeric
        # token, in every context; record it before later stages
        # so contexts that never constant-fold the literal (call
        # argument, condition, binary operand) still diagnose it.
        # Phase ordering keeps syntax/name diagnostics ahead.
        self.diags += refparser.literal_range_errors(toks)
        self.has_asm = any(t.text == 'asm' for t in toks)
        # 2 syntax
        result.stages_run.append('syntax')
        bad, self._grammar = validate_grammar(toks)
        if bad is not None:
            self.diag('TH001', bad)
            return self._finish(result)
        # The grammar stage applied the '>>' splitting rule
        # (spec 4.3) to its token copy; later stages must see the
        # split stream, not the original '>>' operator token.
        toks = self._grammar.toks
        if not self.parse(toks):
            return self._finish(result)
        result.stages_run.append('glyph-decl')
        self._glyph_decl_stage(toks)
        result.stages_run.append('context-geo')
        self.context_geo_stage()
        # design first: token values feed ConstExpr checks in the
        # scope/geometry-type stages (Tokens.const length/index).
        self._compute_globals()
        result.stages_run.append('design'); self.design_stage(result)
        # Scoped local types before the scope stage: tape length
        # validation runs there, and an internal operator error
        # over a glyph/compute-local operand whose type is fixed
        # by its declaration (annotated, inferred, or a geometric
        # alias) outranks the constancy violation TH044 (3.4.3).
        # Without this the local type was still undetermined at
        # tape validation and e.g. tape<int, p == p> for a local
        # StemPair alias surfaced as TH044 instead of TH023
        # (compiler101 residual B).  Design-space contexts above
        # deliberately run first, so a glyph/fn local type cannot
        # leak into tokens/metrics/kerning/compose, where such a
        # name is not visible (TH010).  The prebuild is silent and
        # is repeated before geometry-type below as before.
        self._prebuild_scoped_types(toks)
        # 3 name, 4 type, 5 geometry, 6 resource: collect, then order.
        result.stages_run.append('scope'); self.scope_stage()
        result.stages_run.append('name'); self.name_stage()
        result.stages_run.append('th060'); self._th060_stage(toks)
        result.stages_run.append('geometry-type')
        self._prebuild_scoped_types(toks)
        self.geometry_type_stage(result)
        result.stages_run.append('type'); self.type_stage(toks)
        result.stages_run.append('cast'); self.cast_stage()
        result.stages_run.append('stab-asm'); self.stab_asm_stage(result)
        result.stages_run.append('raw-pt'); self.raw_pt_stage()
        result.stages_run.append('geometry'); self.geometry_stage()
        result.stages_run.append('resource')
        result.resource = self.resource_stage(toks)
        # 7 generation only if no fatal so far (warnings from when are
        # produced during generation; a fatal suppresses them in order)
        fatals = [d for d in self.diags if not d.is_warning]
        if not fatals:
            result.stages_run.append('phase-generation')
            try:
                self.generate(result)
            except Exception as e:
                code = getattr(e, 'code', 'TH004')
                self.diag(code, 0)
                result.bytecode, result.phase_trace = {}, {}
        return self._finish(result)

    def gasp_value(self):
        return ((0x0001 if self.render['GridFit'] else 0)
                | (0x0002 if self.render['Grayscale'] else 0)
                | (0x0004 if self.render['SymmetricGridFit'] else 0)
                | (0x0008 if self.render['ClearType'] else 0))

    def _finish(self, result):
        if self._ctx_spans:
            # Local priority (7.1): drop competing fatals inside a
            # context-prohibited construct; keep the context code.
            def _dropped(d):
                for span in self._ctx_spans:
                    lo, hi, code = span[:3]
                    phases = span[3] if len(span) > 3 else None
                    if lo <= d.pos <= hi and d.code != code and (
                            phases is None or d.phase in phases):
                        return True
                return False
            self.diags = [
                d for d in self.diags if d.is_warning
                or d.code == 'TH051' or not _dropped(d)]
        result.render = dict(self.render, gasp=self.gasp_value())
        result.preserve_glyphs = [g[0] for g, p in
                                  zip(self.glyphs, self.glyph_preserve)
                                  if p]
        result.asm_effects = list(self.asm_effects)
        result.all_diagnostics = list(self.diags)
        result.diagnostics = order_diagnostics(self.diags)
        result.ok = not any(not d.is_warning for d in self.diags)
        if not result.ok:
            result.bytecode, result.phase_trace = {}, {}
            result.fpgm_bytecode = result.prep_bytecode = b''
        return result


def compile_source(src: str, contours=None) -> Result:
    return Compiler(src, contours).compile()


def _load_modify_source():
    """Lazily load modify/source.py (round8 single-entry wiring).

    Top-level import would be circular (modify/source imports
    fullpath.Compiler for validation) and would make every
    Standalone compile pay for fontTools/Modify imports, so the
    Modify route is loaded only when actually requested.  The
    module is loaded under a private name; its own imports
    (generate / modify_proto / storage_plan / fullpath) resolve
    through sys.path exactly as in the existing modify/ tests.
    A missing modify/ tree is a loud ImportError, never a silent
    Standalone fallback."""
    import importlib.util
    cached = sys.modules.get('_ts_modify_source')
    if cached is not None:
        return cached
    here = os.path.dirname(os.path.abspath(__file__))
    modify_dir = os.path.normpath(os.path.join(here, '..', '..',
                                               'modify'))
    path = os.path.join(modify_dir, 'source.py')
    if not os.path.isfile(path):
        raise ImportError(
            f'Modify Profile synthesis not found at {path}; '
            'compile_entry(profile=\'modify\') requires the '
            'modify/ tree beside kit/')
    for p in (modify_dir, here):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location(
        '_ts_modify_source', path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['_ts_modify_source'] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception:
        del sys.modules['_ts_modify_source']
        raise
    return mod


def _modify_config(srcmod, config):
    """None / dict -> ModifyConfig; instance passes through."""
    if config is None or isinstance(config, dict):
        return srcmod.mp.ModifyConfig(**(config or {}))
    return config


def compile_modify_source(src: str, input_path, output_path,
                          config=None):
    """Modify Profile table synthesis via the fullpath entry.

    Delegates to modify/source.modify_source unchanged (same
    validation, generation, offset planning and atomic write);
    returns generate.Generated.  ``config`` may be None (default
    ModifyConfig), a dict of ModifyConfig keyword arguments, or
    a modify_proto.ModifyConfig instance -- the first two forms
    keep callers from having to import modify/ themselves.
    Diagnostics propagate as modify_proto.ModifyError with their
    TH code, exactly as on the existing Modify route."""
    srcmod = _load_modify_source()
    return srcmod.modify_source(input_path, output_path,
                                _modify_config(srcmod, config), src)


def compile_modify_program(program, input_path=None,
                           output_path=None, config=None, *,
                           font=None):
    """Direct generate.Program synthesis via the fullpath entry
    (compiler127; formerly this API bypassed the entry).

    File route (input_path + output_path) delegates to
    generate.modify_generated unchanged and returns
    generate.Generated, byte-identical to the direct call.
    In-memory route (font=TTFont) delegates to
    generate.generate_payload unchanged and returns
    generate.Generated without writing a file.  Exactly one
    route must be given.  ``config`` is None / dict /
    ModifyConfig as in compile_modify_source; diagnostics
    propagate as ModifyError with their TH code."""
    srcmod = _load_modify_source()
    config = _modify_config(srcmod, config)
    if font is not None:
        if input_path is not None or output_path is not None:
            raise ValueError(
                'modify program route takes either font or '
                'input_path/output_path, not both')
        return srcmod.gen.generate_payload(font, config, program)
    if input_path is None or output_path is None:
        raise ValueError(
            'modify program route requires input_path and '
            'output_path, or font=')
    return srcmod.gen.modify_generated(input_path, output_path,
                                       config, program)


def compile_modify_payload(payload, input_path=None,
                           output_path=None, config=None, *,
                           font=None):
    """Direct modify_proto.Payload synthesis via the fullpath
    entry (compiler127; formerly this API bypassed the entry).

    File route (input_path + output_path) delegates to
    modify_proto.modify_file unchanged and returns
    modify_proto.Plan, byte-identical to the direct call.
    In-memory route (font=TTFont) is make_plan + apply_modify
    on the caller's font (mutated in place, not saved) and
    returns the Plan.  Exactly one route must be given.
    ``config`` is None / dict / ModifyConfig as in
    compile_modify_source; diagnostics propagate as
    ModifyError with their TH code."""
    srcmod = _load_modify_source()
    config = _modify_config(srcmod, config)
    if font is not None:
        if input_path is not None or output_path is not None:
            raise ValueError(
                'modify payload route takes either font or '
                'input_path/output_path, not both')
        plan = srcmod.mp.make_plan(font, config, payload)
        srcmod.mp.apply_modify(font, config, payload, plan)
        return plan
    if input_path is None or output_path is None:
        raise ValueError(
            'modify payload route requires input_path and '
            'output_path, or font=')
    return srcmod.mp.modify_file(input_path, output_path,
                                 config, payload)


def compile_entry(src: str = None, *, profile: str = 'standalone',
                  contours=None, input_path=None, output_path=None,
                  config=None, program=None, payload=None,
                  font=None):
    """Single entry point dispatching on profile (round8;
    Modify inputs completed in compiler127).

    profile='standalone' (default): compile_source(src, contours)
    -> Result; input_path/output_path/config/program/payload/
    font must be omitted and src is required.
    profile='modify': exactly one synthesis input -- src text
    (compile_modify_source -> generate.Generated), program=
    direct generate.Program (compile_modify_program ->
    generate.Generated), or payload= direct modify_proto.Payload
    (compile_modify_payload -> modify_proto.Plan) -- with either
    input_path + output_path (file route, modified font written
    to output_path; the only route for src) or font=TTFont
    (in-memory route, program/payload only).  contours must be
    omitted (Modify contours come from the input font, not the
    caller).  Mismatched arguments and unknown profiles are
    ValueError, never silently ignored.  The Modify synthesis
    implementation lives in modify/ modules and is reached by
    lazy delegation, byte-identical to the direct routes; use
    compile_entry_unified for one result shape across profiles."""
    if profile == 'standalone':
        if input_path is not None or output_path is not None \
                or config is not None or program is not None \
                or payload is not None or font is not None:
            raise ValueError(
                'standalone profile takes no input_path/'
                'output_path/config/program/payload/font; use '
                "profile='modify' for Modify table synthesis")
        if src is None:
            raise ValueError('standalone profile requires src')
        return compile_source(src, contours)
    if profile == 'modify':
        if contours is not None:
            raise ValueError(
                'modify profile takes no caller contours; '
                'contours come from the input font')
        given = [name for name, value in
                 (('src', src), ('program', program),
                  ('payload', payload)) if value is not None]
        if len(given) != 1:
            raise ValueError(
                'modify profile requires exactly one synthesis '
                'input: src, program=, or payload= '
                f'(got {given or "none"})')
        if src is not None:
            if font is not None:
                raise ValueError(
                    'modify source route writes a file; it '
                    'takes input_path/output_path, not font=')
            if input_path is None or output_path is None:
                raise ValueError(
                    'modify profile requires input_path and '
                    'output_path')
            return compile_modify_source(src, input_path,
                                         output_path, config)
        if program is not None:
            return compile_modify_program(
                program, input_path, output_path, config,
                font=font)
        return compile_modify_payload(
            payload, input_path, output_path, config, font=font)
    raise ValueError(f'unknown profile {profile!r}; '
                     "expected 'standalone' or 'modify'")


@dataclass
class EntryResult:
    """Unified result of compile_entry_unified (compiler8).

    One shape for both profiles, so callers do not branch on
    Result vs generate.Generated (or modify_proto.Plan for the
    payload route) for the common questions: did it succeed,
    what warnings/diagnostics, where is the font.  ``raw``
    keeps the profile-native result (Result for standalone,
    generate.Generated for modify src/program,
    modify_proto.Plan for modify payload) for callers that
    need profile-specific detail."""
    profile: str
    ok: bool
    diagnostics: list = field(default_factory=list)
    warnings: list = field(default_factory=list)   # TH2xx codes
    font_bytes: bytes = b''      # standalone synthesized sfnt
    output_path: object = None   # modify written font path
    raw: object = None

    @property
    def codes(self):
        return [getattr(d, 'code', d) for d in self.diagnostics]


def compile_entry_unified(src: str = None, *,
                          profile: str = 'standalone',
                          contours=None, input_path=None,
                          output_path=None, config=None,
                          program=None, payload=None, font=None):
    """compile_entry with a unified EntryResult return type.

    Argument discipline and diagnostics are compile_entry's:
    standalone failures come back as ok=False with diagnostics
    (not an exception), modify failures propagate as
    ModifyError with their TH code (the modify route has no
    partial-result form), and mismatched arguments are
    ValueError.  On modify success ok is True, warnings are
    the Generated warning codes (empty for the payload route,
    whose Plan carries none), and output_path is the path
    written (None on the in-memory font route); on standalone
    success font_bytes is the synthesized font.  ``raw`` is
    the exact object compile_entry would have returned."""
    raw = compile_entry(src, profile=profile, contours=contours,
                        input_path=input_path,
                        output_path=output_path, config=config,
                        program=program, payload=payload, font=font)
    if profile == 'standalone':
        return EntryResult(
            profile=profile, ok=raw.ok,
            diagnostics=list(raw.diagnostics),
            warnings=[d.code for d in raw.diagnostics
                      if d.is_warning],
            font_bytes=raw.font_bytes, raw=raw)
    return EntryResult(
        profile=profile, ok=True, diagnostics=[],
        warnings=list(getattr(raw, 'warnings', None) or []),
        output_path=output_path, raw=raw)

if __name__ == '__main__':
    demo = ('glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
            'HorizontalBar.Middle.AlignToGrid(); }')
    r = compile_source(demo)
    print(r.ok, r.codes, r.phase_trace, len(r.bytecode.get('A', b'')))
