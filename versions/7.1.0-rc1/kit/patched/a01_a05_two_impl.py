#!/usr/bin/env python3
"""A01/A05 two-implementation comparison representative cases.

A01 (spec draft 1.1.1): same outline input, same profile, same source
must agree on (1) accept/reject, (2) first fatal diagnostic,
(3) generated-code semantics, (4) resource-limit diagnostics.
A05 (spec draft 5.2 / 7.2(11)): physical layout choices (table order,
padding, checksum placement, constant-push encoding) must not change
acceptance, resource diagnostics, or generated semantics; byte identity
is NOT guaranteed and is not asserted here.

Implementation A = existing kit stack (refparser.py, stage4_cases.py,
model.py, tsc.py, modify/modify_proto.py).
Implementation B = the independent code paths in this file (own scanner,
own glyph/resource checkers, Fraction-based semantics, own TT stack
interpreter, and for C02 an independent selector-extraction /
scanline-material-identity implementation with certified coverage
bounds). B shares no kit code. A and B were however written in the
same project by the same author line: this is code-path independence,
not independent-team implementation. That limit is a FAIL item in
reports/a01-a05-two-impl.md and these cases must not be counted as
acceptance PASS; they are reference-model-range evidence only.

Run: python3 a01_a05_two_impl.py   (exit 0 = all compared cases agree,
1 = any disagreement / FAIL). Does not change the acceptance headline.
"""
from __future__ import annotations

import os
import re
import struct
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
sys.path.insert(0, os.path.join(_BASE, "..", "..", "modify"))

RESULTS = []  # (name, ok, detail)


def record(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))


def compare(name, a, b, expected):
    """a/b: (accepted: bool, first_diag: str|None, semantics)."""
    ok = a == b == expected
    record(name, ok, f"A={a} B={b} expected={expected}")


# =====================================================================
# Implementation B: independent code paths (stdlib only, no kit imports)
# =====================================================================

_B_PHASE = {"TH001": 0, "TH034": 0, "TH019": 3, "TH023": 3, "TH031": 3,
            "TH038": 3, "TH049": 3, "TH002": 4, "TH004": 4, "TH032": 4,
            "TH067": 4, "TH068": 4, "TH070": 6, "TH101": 5, "TH102": 5,
            "TH111": 5, "TH112": 5}


def b_first(diags):
    """diags: list of (code, pos, glyph). First fatal per draft 7.1/5.3:
    phase, then glyph order, TH068 suppresses TH002 in same glyph."""
    if not diags:
        return None
    glyphs68 = {g for c, _p, g in diags if c == "TH068" and g is not None}
    diags = [d for d in diags
             if not (d[0] == "TH002" and d[2] in glyphs68)]
    def key(d):
        c, p, g = d
        return (_B_PHASE.get(c, 3), g if g is not None else 0,
                0 if c == "TH068" else 1, p, c)
    return min(diags, key=key)[0]


def b_lex_first(data: bytes):
    """Own lexical scan for the representative boundary cases."""
    pos = 0
    if data.startswith(b"\xef\xbb\xbf"):
        pos = 3
        if data[pos:pos + 3] == b"\xef\xbb\xbf":
            return "TH001"
    body = data[pos:]
    if b"\xef\xbb\xbf" in body:
        return "TH001"
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return "TH001"
    # strip comments/strings for the remaining checks, tracking ends
    out, i = [], 0
    while i < len(text):
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = len(text) if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            if j < 0:
                return "TH034"
            i = j + 2
        elif text[i] == '"':
            j = i + 1
            while j < len(text) and text[j] != '"':
                if text[j] == "\n":
                    return "TH001"
                j += 2 if text[j] == "\\" else 1
            if j >= len(text):
                return "TH001"
            out.append('""')
            i = j + 1
        else:
            out.append(text[i])
            i += 1
    s = "".join(out)
    if re.search(r"(?<!\r)\r(?!\n)", s) or "\x0b" in s or "\x0c" in s \
            or "\u00a0" in s:
        return "TH001"
    if re.search(r"\b0X[0-9A-Fa-f]", s) or re.search(r"\b[0-9]+[A-Za-z_]", s) \
            or re.search(r"\b[0-9]+_[0-9]", s):
        return "TH001"
    return None


def b_zero_poly(expr: str) -> bool:
    s = re.sub(r"/\*.*?\*/", "", expr, flags=re.S)
    s = re.sub(r"\s+", "", s)
    core = r"(?:0+|0x0+)"
    return bool(re.fullmatch(
        rf"(?:[+-]?{core}|[+-]?\({core}\)|\(\({core}\)\))", s))


def b_unit_compare(unit, expr, other_type="int"):
    if other_type in ("funits", "px", "frames"):
        return None if other_type == unit else "TH023"
    return None if b_zero_poly(expr) else "TH038"


def b_literal_range(expr: str):
    s = re.sub(r"\s+", "", expr)
    m = re.fullmatch(r"(-)?(0x[0-9a-fA-F]+|[0-9]+)(\.(?:funits|frames))?", s)
    if not m:
        m2 = re.fullmatch(r"[+-]?\((0x[0-9a-fA-F]+|[0-9]+)\)", s)
        if not m2:
            return None
        v = int(m2.group(1), 0)
        return "TH049" if v > 2147483647 else None
    v = int(m.group(2), 0)
    limit = 2147483648 if m.group(1) == "-" else 2147483647
    return "TH049" if v > limit else None


def _b_stem_centers(contours):
    """Own stem extraction: near-vertical edges paired by x order."""
    edges = []
    for c in contours:
        for k in range(len(c)):
            x1, y1 = c[k][0], c[k][1]
            x2, y2 = c[(k + 1) % len(c)][0], c[(k + 1) % len(c)][1]
            if y1 != y2 and abs(x2 - x1) <= 0.25 * abs(y2 - y1):
                edges.append(((x1 + x2) / 2, min(y1, y2), max(y1, y2)))
    centers = []
    for a in edges:
        for b in edges:
            if b[0] <= a[0]:
                continue
            ov = min(a[2], b[2]) - max(a[1], b[1])
            if ov >= 0.5 * min(a[2] - a[1], b[2] - b[1]):
                # keep pair identity: two distinct pairs may share a
                # centre, which is exactly the TH067 tie case
                centers.append(((a[0] + b[0]) / 2, a, b))
    # dedupe only the identical pair seen from both directions
    uniq = {(c, a, b) for c, a, b in centers}
    return sorted(uniq)


def b_glyph_first(src: str, contours):
    """Own glyph-body checker for the representative selector cases."""
    s = re.sub(r"//[^\n]*", "", src)
    s = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s)
    compose = bool(re.search(r"\bcompose\s*\(", s))
    diags = []
    anchored = set()
    ops = []  # (head, op, pos)
    for m in re.finditer(
            r"(VerticalPair|HorizontalBar|Baseline|CapHeight|Contour)"
            r"(?:\s*\.\s*[A-Za-z]+|\s*\[[^\]]*\])*"
            r"\s*\.\s*(AlignToGrid|ConstrainTo|ShiftX|ShiftY|Shift|Touch)"
            r"\s*\(", s):
        head, op = m.group(1), m.group(2)
        ops.append((head, op, m.start()))
        if compose:
            diags.append(("TH032", m.start(), 0))
            continue
        if head == "VerticalPair":
            centers = _b_stem_centers(contours)
            if not centers:
                diags.append(("TH004", m.start(), 0))
                continue
            if len(centers) > 1 and centers[0][0] == centers[1][0]:
                diags.append(("TH067", m.start(), 0))
                continue
            anchored.add("X")
        elif head in ("Baseline", "CapHeight", "HorizontalBar"):
            anchored.add("Y")
    if not compose and ops and not diags:
        # constraint conflict: same head, AlignToGrid vs ConstrainTo
        seen = {}
        for head, op, pos in ops:
            if head in seen and seen[head] != op:
                diags.append(("TH068", pos, 0))
            seen.setdefault(head, op)
        if not diags:
            for axis in ("X", "Y"):
                if axis not in anchored:
                    diags.append(("TH002", len(s), 0))
    return b_first(diags)


def b_resource_first(src: str):
    """Own resource checker: recursion/depth/tape/storage (subset)."""
    fns = {}
    for m in re.finditer(r"fn\s+([A-Za-z_]\w*)\s*\([^)]*\)"
                         r"(?:\s*->\s*[A-Za-z]+)?\s*\{([^{}]*)\}", src):
        fns[m.group(1)] = re.findall(r"\b([A-Za-z_]\w*)\s*\(", m.group(2))
    tapes = [int(n) for n in re.findall(r"tape\s*<[^,]+,\s*([0-9]+)\s*>", src)]
    for n in tapes:
        if n <= 0 or n > 65534:
            return "TH031"
    # iterative DFS for recursion + depth
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {f: WHITE for f in fns}
    depth = {}

    def visit(root):
        stack = [(root, iter(fns.get(root, [])))]
        color[root] = GRAY
        path = [root]
        best = {root: 1}
        while stack:
            node, it = stack[-1]
            advanced = False
            for callee in it:
                if callee not in fns:
                    continue
                if color[callee] == GRAY:
                    return "TH019"
                if color[callee] == WHITE:
                    color[callee] = GRAY
                    path.append(callee)
                    stack.append((callee, iter(fns.get(callee, []))))
                    advanced = True
                    break
                best[node] = max(best.get(node, 1),
                                 1 + depth.get(callee, 1))
            if not advanced:
                color[node] = BLACK
                depth[node] = best.get(node, 1)
                stack.pop()
                path.pop()
                if stack:
                    parent = stack[-1][0]
                    best[parent] = max(best.get(parent, 1),
                                       1 + depth[node])
        return None

    for f in fns:
        if color[f] == WHITE:
            r = visit(f)
            if r:
                return r
    if depth and max(depth.values()) > 32:
        return "TH112"
    if 1 + sum(tapes) > 65535:
        return "TH101"
    return None


def _round_half_away(fr: Fraction) -> int:
    q = abs(fr) + Fraction(1, 2)
    v = q.numerator // q.denominator
    return v if fr >= 0 else -v


def b_semantics():
    """Fraction-based generated-code semantics (independent of model.py)."""
    out = {}
    for a, b in [(7, 2), (-7, 2), (7, -2), (-2147483648, -1),
                 (-2147483648, 3), (2147483647, 65535), (0, 5)]:
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        if q > 2147483647:
            q = 2147483647  # saturate, draft 7.3.2
        out[f"tdiv({a},{b})"] = q
        out[f"mod({a},{b})"] = a - (abs(a) // abs(b)) * b * (
            1 if (a < 0) == (b < 0) else -1) if b not in (1, -1) else 0
    for f, ppem in [(2048, 16), (100, 13), (-100, 13), (1, 8), (2047, 64)]:
        out[f"cast_px({f},{ppem})"] = _round_half_away(
            Fraction(f * ppem, 32))
    for px, ppem in [(1024, 16), (100, 13), (-100, 13), (64, 8)]:
        out[f"cast_funits({px},{ppem})"] = _round_half_away(
            Fraction(px * 32, ppem))
    return out


def b_tt_stack(code: bytes):
    """Own TT bytecode stack interpreter for PUSHB/PUSHW/ADD/MUL subset."""
    stack, i = [], 0
    while i < len(code):
        op = code[i]
        i += 1
        if 0xB0 <= op <= 0xB7:
            n = op - 0xB0 + 1
            stack.extend(code[i:i + n])
            i += n
        elif 0xB8 <= op <= 0xBF:
            n = op - 0xB8 + 1
            for k in range(n):
                stack.append(struct.unpack(">h", code[i + 2 * k:i + 2 * k + 2])[0])
            i += 2 * n
        elif op == 0x60:  # ADD
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif op == 0x63:  # MUL (26.6)
            b, a = stack.pop(), stack.pop()
            p = a * b
            stack.append((abs(p) + 32) // 64 * (1 if p >= 0 else -1))
        else:
            raise ValueError(f"unsupported opcode {op:#x}")
    return stack


def b_push_const(v: int) -> bytes:
    """Alternative constant encoding (different split than tsc.PCS)."""
    def pushw(x):
        return bytes([0xB8]) + struct.pack(">h", x)
    if -32768 <= v <= 32767:
        return pushw(v)
    # split as q*65536 + r (r split again), unlike A's 32767-based
    # split; MUL is 26.6 so push 16384 multiplies by exactly 256.
    q, r = divmod(v, 65536)
    code = pushw(q) + pushw(16384) + bytes([0x63]) \
        + pushw(16384) + bytes([0x63])
    while r:
        chunk = min(r, 16000)
        code += pushw(chunk) + bytes([0x60])
        r -= chunk
    return code


# ---- C02: B-side scanline material identity (spec draft 3.6.1) ----
# Independent implementation of the selector extraction / pairing
# rules: section decomposition with implied on-curve joints, secant
# direction threshold, collinear chord-run integration, nearest-coord
# pairing (all ties kept), same-section exclusion, and scanline
# material identity on the true quadratic outline.  Material
# coverage is decided with certified bounds: the projection overlap
# is split at every critical u where the scanline classification can
# change (piece endpoints/extrema, piece-piece intersections incl.
# self-intersections, secant-line intersections, branch switches of
# the edge boundary value), each gap is classified exactly at a
# rational sample u (crossing ordinates are P+Q*sqrt(D) forms compared
# exactly), and critical roots are isolated with exact Sturm
# bisection.  The decision threshold is coverage >= overlap/2 -
# overlap*10^-9 (spec 3.6.1 item 5 tolerance); bounds are refined
# until they decide it, with a straddle at the refinement limit
# treated as equality.  No kit code is used.

def _b_poly_trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p

def _b_poly_add(a, b, sign=1):
    n = max(len(a), len(b))
    return _b_poly_trim([(a[i] if i < len(a) else Fraction(0))
                         + sign * (b[i] if i < len(b) else Fraction(0))
                         for i in range(n)])

def _b_poly_mul(a, b):
    if a == [Fraction(0)] or b == [Fraction(0)]:
        return [Fraction(0)]
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return _b_poly_trim(out)

def _b_poly_scale(a, s):
    return _b_poly_trim([x * s for x in a])

def _b_poly_divmod(a, b):
    a = _b_poly_trim(a[:])
    b = _b_poly_trim(b)
    if b == [Fraction(0)]:
        raise ZeroDivisionError
    q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a != [Fraction(0)]:
        k = len(a) - len(b)
        f = a[-1] / b[-1]
        q[k] = f
        for i in range(len(b)):
            a[k + i] -= f * b[i]
        a = _b_poly_trim(a)
    return _b_poly_trim(q), a

def _b_poly_gcd(a, b):
    a, b = _b_poly_trim(a), _b_poly_trim(b)
    while b != [Fraction(0)]:
        _, r = _b_poly_divmod(a, b)
        a, b = b, r
    return a

def _b_poly_deriv(a):
    if len(a) <= 1:
        return [Fraction(0)]
    return _b_poly_trim([a[i] * i for i in range(1, len(a))])

def _b_poly_sign_at(a, x):
    """Sign of polynomial a (Fraction coeffs) at Fraction x, exact."""
    v = Fraction(0)
    for c in reversed(a):
        v = v * x + c
    return (v > 0) - (v < 0)

def _b_sturm(p):
    """Sturm sequence of the squarefree part of p."""
    p = _b_poly_trim(p)
    if len(p) <= 1:
        return [p]
    g = _b_poly_gcd(p, _b_poly_deriv(p))
    if len(g) > 1:
        p, _ = _b_poly_divmod(p, g)
    seq = [p, _b_poly_deriv(p)]
    while True:
        _, r = _b_poly_divmod(seq[-2], seq[-1])
        r = _b_poly_scale(r, Fraction(-1))
        if r == [Fraction(0)]:
            break
        seq.append(r)
        if len(r) == 1:
            break
    return seq

def _b_root_count(seq, a, b):
    """Distinct roots in (a, b] by Sturm sign variations."""
    def variations(x):
        signs = []
        for p in seq:
            s = _b_poly_sign_at(p, x)
            if s:
                signs.append(s)
        return sum(1 for i in range(len(signs) - 1)
                   if signs[i] != signs[i + 1])
    return variations(a) - variations(b)

class _BCrit:
    """Critical u value with a refinable isolating interval."""
    __slots__ = ('lo', 'hi', '_refine')
    def __init__(self, lo, hi, refine=None):
        self.lo, self.hi, self._refine = lo, hi, refine
    def refine(self, eps):
        if self.hi - self.lo > eps and self._refine is not None:
            self.lo, self.hi = self._refine(eps)
        return self.lo, self.hi

def _b_quad_range(a, b, c, tlo, thi):
    """Exact range of a t^2+b t+c over [tlo, thi]."""
    vals = [a * tlo * tlo + b * tlo + c, a * thi * thi + b * thi + c]
    if a != 0:
        tv = -b / (2 * a)
        if tlo < tv < thi:
            vals.append(a * tv * tv + b * tv + c)
    return min(vals), max(vals)

def _b_isolate_roots(poly, u_of_t):
    """Crit intervals for u_of_t(t) at roots t in [0,1] of poly.
    u_of_t = (a,b,c) quadratic.  Spurious roots are harmless (they
    only split intervals); missing roots would not be."""
    poly = _b_poly_trim(poly)
    if len(poly) <= 1:
        return []
    seq = _b_sturm(poly)
    out = []
    # roots exactly at the ends
    for t0 in (Fraction(0), Fraction(1)):
        if _b_poly_sign_at(poly, t0) == 0:
            u = u_of_t[0] * t0 * t0 + u_of_t[1] * t0 + u_of_t[2]
            out.append(_BCrit(u, u))
    total = _b_root_count(seq, Fraction(0), Fraction(1))
    # count in (0,1] includes t=1; interior roots are the rest
    interior = total - (1 if _b_poly_sign_at(poly, Fraction(1)) == 0 else 0)
    if interior <= 0:
        return out
    eps_t = Fraction(1, 2 ** 42)
    stack = [(Fraction(0), Fraction(1), interior)]
    while stack:
        lo, hi, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1 and hi - lo <= eps_t:
            out.append(_b_crit_from_t(seq, u_of_t, lo, hi))
            continue
        mid = (lo + hi) / 2
        if _b_poly_sign_at(poly, mid) == 0:
            u = u_of_t[0] * mid * mid + u_of_t[1] * mid + u_of_t[2]
            out.append(_BCrit(u, u))
            left = _b_root_count(seq, lo, mid) - 1  # exclude mid itself
            right = cnt - 1 - left
            stack.append((lo, mid, left))
            stack.append((mid, hi, right))
            continue
        left = _b_root_count(seq, lo, mid)
        stack.append((lo, mid, left))
        stack.append((mid, hi, cnt - left))
    return out

def _b_crit_from_t(seq, u_of_t, tlo, thi):
    state = [tlo, thi]
    def refine(eps):
        lo, hi = state
        while hi - lo > Fraction(1, 2 ** 160):
            ulo, uhi = _b_quad_range(u_of_t[0], u_of_t[1], u_of_t[2], lo, hi)
            if uhi - ulo <= eps:
                break
            mid = (lo + hi) / 2
            if _b_root_count(seq, lo, mid) >= 1:
                hi = mid
            else:
                lo = mid
        state[0], state[1] = lo, hi
        return _b_quad_range(u_of_t[0], u_of_t[1], u_of_t[2], lo, hi)
    lo, hi = _b_quad_range(u_of_t[0], u_of_t[1], u_of_t[2], tlo, thi)
    return _BCrit(lo, hi, refine)

def _b_resultant_crits(eq1, eq2, u_of_t):
    """Crit u for intersections of two quadratics in s whose constant
    terms are polynomials in t: eq = (A, B, Cpoly) for A s^2+B s+C(t).
    Resultant in s, roots t in [0,1] (spurious roots harmless)."""
    A1, B1, C1 = eq1
    A2, B2, C2 = eq2
    if A1 == 0 and A2 == 0:
        if B1 == 0 and B2 == 0:
            return []
        res = _b_poly_add(_b_poly_scale(C2, B1), _b_poly_scale(C1, B2), -1)
    else:
        d1 = _b_poly_add(_b_poly_scale(C2, A1), _b_poly_scale(C1, A2), -1)
        d2 = _b_poly_add(_b_poly_scale(C2, B1), _b_poly_scale(C1, B2), -1)
        # (A1C2-A2C1)^2 - (A1B2-A2B1)(B1C2-B2C1)
        res = _b_poly_add(_b_poly_mul(d1, d1),
                          _b_poly_scale(d2, A1 * B2 - A2 * B1), -1)
    if _b_poly_trim(res) == [Fraction(0)]:
        return []   # shared component: endpoints/extrema already crit
    return _b_isolate_roots(res, u_of_t)

# exact algebraic ordinate forms P + Q*sqrt(D)
def _b_form_sign(p, q, d):
    if q == 0 or d == 0:
        return (p > 0) - (p < 0)
    if p == 0:
        return (q > 0) - (q < 0)
    if (p > 0) == (q > 0):
        return 1 if p > 0 else -1
    cmp_ = p * p - q * q * d
    if cmp_ == 0:
        return 0
    # |p| vs |q|sqrt(d): larger magnitude wins
    if cmp_ > 0:
        return 1 if p > 0 else -1
    return 1 if q > 0 else -1

def _b_form_cmp(x, y):
    """Compare (P,Q,D) forms exactly; return -1/0/1."""
    p = x[0] - y[0]
    # sign of p + xQ sqrt(xD) - yQ sqrt(yD)
    if y[1] == 0 or y[2] == 0:
        return _b_form_sign(p, x[1], x[2])
    # L = p + xQ sqrt(xD), R = yQ sqrt(yD); compare L vs R
    sl = _b_form_sign(p, x[1], x[2])
    sr = (y[1] > 0) - (y[1] < 0)
    if sl == 0:
        return -sr
    if sr == 0 or sl != sr:
        return sl
    # same sign: compare squares; L^2 = (p^2+xQ^2 xD) + 2p xQ sqrt(xD)
    l2p = p * p + x[1] * x[1] * x[2]
    l2q = 2 * p * x[1]
    r2 = y[1] * y[1] * y[2]
    c = _b_form_sign(l2p - r2, l2q, x[2])
    return c if sl > 0 else -c

def _b_form_abs_cmp(x, y):
    def sq(f):
        return (f[0] * f[0] + f[1] * f[1] * f[2], 2 * f[0] * f[1], f[2])
    return _b_form_cmp(sq(x), sq(y))

class _BOutline:
    def __init__(self, contours):
        self.contours = [[tuple(q) for q in c] for c in contours]
        self.sections = []
        base = 0
        for ci, c in enumerate(self.contours):
            n = len(c)
            if n == 0:
                continue
            def xy(k, c=c, n=n):
                return (Fraction(c[k % n][0]), Fraction(c[k % n][1]))
            def on(k, c=c, n=n):
                q = c[k % n]
                return q[2] if len(q) > 2 else 1
            ons = [k for k in range(n) if on(k)]
            if not ons:
                pieces = []
                for k in range(n):
                    a, b, d = xy(k - 1), xy(k), xy(k + 1)
                    pieces.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b,
                                   ((b[0] + d[0]) / 2, (b[1] + d[1]) / 2)))
                self.sections.append(dict(
                    contour=ci, pieces=pieces,
                    pts=[base + k for k in range(n)],
                    start=pieces[0][0], end=pieces[-1][2],
                    chord_keys={(ci, k) for k in range(n)}, off_count=n))
            else:
                order = [(ons[0] + i) % n for i in range(n)]
                i = 0
                while i < n:
                    s = order[i]
                    offs = []
                    j = i + 1
                    while j < n and not on(order[j]):
                        offs.append(order[j]); j += 1
                    e = order[j % n]
                    nodes = [xy(s)]
                    for m, k in enumerate(offs):
                        if m:
                            pv, cu = xy(offs[m - 1]), xy(k)
                            nodes.append(((pv[0] + cu[0]) / 2,
                                          (pv[1] + cu[1]) / 2))
                        nodes.append(xy(k))
                    nodes.append(xy(e))
                    if offs:
                        pieces = [(nodes[2 * m], nodes[2 * m + 1],
                                   nodes[2 * m + 2])
                                  for m in range(len(offs))]
                    else:
                        a, b = xy(s), xy(e)
                        pieces = [(a, ((a[0] + b[0]) / 2,
                                       (a[1] + b[1]) / 2), b)]
                    pts = [base + s] + [base + k for k in offs]
                    if e != s:
                        pts.append(base + e)
                    self.sections.append(dict(
                        contour=ci, pieces=pieces, pts=pts,
                        start=xy(s), end=xy(e),
                        chord_keys={(ci, order[i + m])
                                    for m in range(len(offs) + 1)},
                        off_count=len(offs)))
                    i = j
            base += n
        # degenerate = all vertices collinear (material-free); signed
        # area 0 from cancelling self-intersection lobes is not
        self.degenerate = []
        for c in self.contours:
            pts = [(q[0], q[1]) for q in c]
            distinct = [q for q in pts if q != pts[0]] if pts else []
            self.degenerate.append(not distinct or all(
                (distinct[0][0] - pts[0][0]) * (q[1] - pts[0][1])
                == (distinct[0][1] - pts[0][1]) * (q[0] - pts[0][0])
                for q in pts))
        self.has_curve = any(sec['off_count'] for sec in self.sections)
        self._axis_cache = {}
        self._edge_crit_cache = {}
        self._cand_cache = {}
        self._pair_cache = {}

    def pieces_uv(self, axis_y):
        ui = 0 if axis_y else 1
        vi = 1 - ui
        return [tuple((p[ui], p[vi]) for p in piece)
                for sec in self.sections for piece in sec['pieces']]

    def axis_crits(self, axis_y):
        """All piece endpoints/extrema + piece-piece intersections."""
        if axis_y in self._axis_cache:
            return self._axis_cache[axis_y]
        pieces = self.pieces_uv(axis_y)
        crits = []
        polys = []
        for (u0, v0), (u1, v1), (u2, v2) in pieces:
            crits.append(_BCrit(u0, u0)); crits.append(_BCrit(u2, u2))
            a = u0 - 2 * u1 + u2; b = 2 * (u1 - u0)
            if a != 0:
                t = -b / (2 * a)
                if 0 < t < 1:
                    ue = (1 - t) ** 2 * u0 + 2 * (1 - t) * t * u1 \
                        + t ** 2 * u2
                    crits.append(_BCrit(ue, ue))
            polys.append(((a, b, u0),
                          (v0 - 2 * v1 + v2, 2 * (v1 - v0), v0)))
        if not self.has_curve:
            # polygonal: segment intersections are rational
            segs = [((p[0][0], p[0][1]), (p[2][0], p[2][1]))
                    for p in pieces]
            for i in range(len(segs)):
                (u1, v1), (u2, v2) = segs[i]
                for j in range(i + 1, len(segs)):
                    (u3, v3), (u4, v4) = segs[j]
                    den = (u2 - u1) * (v4 - v3) - (v2 - v1) * (u4 - u3)
                    if den == 0:
                        continue
                    t = ((u3 - u1) * (v4 - v3)
                         - (v3 - v1) * (u4 - u3)) / den
                    s_ = ((u3 - u1) * (v2 - v1)
                          - (v3 - v1) * (u2 - u1)) / den
                    if 0 <= t <= 1 and 0 <= s_ <= 1:
                        uc = u1 + t * (u2 - u1)
                        crits.append(_BCrit(uc, uc))
            self._axis_cache[axis_y] = crits
            return crits
        for i in range(len(pieces)):
            (au, bu, cu), (av, bv, cv) = polys[i]
            for j in range(i + 1, len(pieces)):
                (du, eu, fu), (dv, ev, fv) = polys[j]
                # Uj(s)-Ui(t)=0 ; Vj(s)-Vi(t)=0 as quadratics in s
                eq1 = (du, eu, [fu - cu, -bu, -au])
                eq2 = (dv, ev, [fv - cv, -bv, -av])
                crits.extend(_b_resultant_crits(eq1, eq2, (au, bu, cu)))
        self._axis_cache[axis_y] = crits
        return crits

    def edge_crits(self, axis_y, edge):
        """Secant-line intersections + branch switches for one edge."""
        key = (axis_y, edge['pieces_key'], edge['alpha'], edge['beta'])
        if key in self._edge_crit_cache:
            return self._edge_crit_cache[key]
        alpha, beta = edge['alpha'], edge['beta']
        ui = 0 if axis_y else 1
        vi = 1 - ui
        epieces = [tuple((p[ui], p[vi]) for p in piece)
                   for piece in edge['pieces_xy']]
        crits = []
        if not self.has_curve:
            # polygonal: secant/segment and branch-switch u are rational
            def seg_line(p):
                (u0, v0), (u2, v2) = p[0], p[2]
                if u2 == u0:
                    return None
                m = (v2 - v0) / (u2 - u0)
                return m, v0 - m * u0
            for p in self.pieces_uv(axis_y):
                line = seg_line(p)
                if line is not None and line[0] != alpha:
                    uc = (beta - line[1]) / (line[0] - alpha)
                    crits.append(_BCrit(uc, uc))
            lines = [seg_line(p) for p in epieces]
            for i in range(len(lines)):
                for j in range(i, len(lines)):
                    if lines[i] is None or lines[j] is None:
                        continue
                    den = lines[i][0] + lines[j][0] - 2 * alpha
                    if den != 0:
                        uc = (2 * beta - lines[i][1] - lines[j][1]) / den
                        crits.append(_BCrit(uc, uc))
            self._edge_crit_cache[key] = crits
            return crits
        # secant of this edge against every outline piece
        for (u0, v0), (u1, v1), (u2, v2) in self.pieces_uv(axis_y):
            au = u0 - 2 * u1 + u2; bu = 2 * (u1 - u0)
            av = v0 - 2 * v1 + v2; bv = 2 * (v1 - v0)
            poly = [v0 - alpha * u0 - beta, bv - alpha * bu,
                    av - alpha * au]
            crits.extend(_b_isolate_roots(poly, (au, bu, u0)))
        # branch switches among this edge's own pieces:
        # Ui(t)=Uj(s) and Vi(t)+Vj(s)=2(alpha u+beta)
        epolys = []
        for (u0, v0), (u1, v1), (u2, v2) in epieces:
            epolys.append(((u0 - 2 * u1 + u2, 2 * (u1 - u0), u0),
                           (v0 - 2 * v1 + v2, 2 * (v1 - v0), v0)))
        for i in range(len(epieces)):
            (au, bu, cu), (av, bv, cv) = epolys[i]
            # Round9 fix (same as extraction.py): equidistant
            # opposite-side branches satisfy
            # (Vi-aUi-b) + (Vj-aUj-b) = 0, i.e. Vi+Vj = 2(a u+b)
            # on Ui=Uj=u.  The old 2a form gave Vi+Vj-4a u-2b=0.
            wi = (av - alpha * au, bv - alpha * bu,
                  cv - alpha * cu - 2 * beta)  # Vi-aUi-2b poly in t
            for j in range(i, len(epieces)):
                (du, eu, fu), (dv, ev, fv) = epolys[j]
                eq1 = (du, eu, [fu - cu, -bu, -au])
                # [Vj(s)-a Uj(s)] + [Vi(t)-a Ui(t)-2b] = 0
                eq2 = (dv - alpha * du, ev - alpha * eu,
                       [fv - alpha * fu + wi[2], wi[1], wi[0]])
                crits.extend(_b_resultant_crits(eq1, eq2, (au, bu, cu)))
        self._edge_crit_cache[key] = crits
        return crits

    def candidates(self, axis_y):
        if axis_y in self._cand_cache:
            return self._cand_cache[axis_y]
        ui = 0 if axis_y else 1
        vi = 1 - ui
        edges, suppressed = [], set()
        chord_section = {}
        for si, sec in enumerate(self.sections):
            for k in sec['chord_keys']:
                chord_section[k] = si
        def make(pts, p, q, contour, sections, pieces_xy):
            du = q[ui] - p[ui]; dv = q[vi] - p[vi]
            alpha = dv / du
            return dict(pts=tuple(sorted(set(pts))),
                        coord=(p[vi] + q[vi]) / 2,
                        lo=min(p[ui], q[ui]), hi=max(p[ui], q[ui]),
                        contour=contour, sections=frozenset(sections),
                        pieces_xy=pieces_xy,
                        pieces_key=tuple(pieces_xy),
                        alpha=alpha, beta=p[vi] - alpha * p[ui],
                        degenerate=self.degenerate[contour])
        for si, sec in enumerate(self.sections):
            if not sec['off_count']:
                continue
            du = sec['end'][ui] - sec['start'][ui]
            dv = sec['end'][vi] - sec['start'][vi]
            if du == 0 or abs(dv) > abs(du) / 4:
                continue
            e = make(sec['pts'], sec['start'], sec['end'],
                     sec['contour'], {si}, list(sec['pieces']))
            us = [sec['start'][ui], sec['end'][ui]]
            for piece in sec['pieces']:
                a = piece[0][ui] - 2 * piece[1][ui] + piece[2][ui]
                b = 2 * (piece[1][ui] - piece[0][ui])
                if a != 0:
                    t = -b / (2 * a)
                    if 0 < t < 1:
                        us.append((1 - t) ** 2 * piece[0][ui]
                                  + 2 * (1 - t) * t * piece[1][ui]
                                  + t ** 2 * piece[2][ui])
            e['lo'], e['hi'] = min(us), max(us)
            edges.append(e)
            suppressed |= sec['chord_keys']
        # chord candidates, then collinear same-direction run merging
        chords = []   # (order, contour, k, p, q, pts, section)
        base = 0
        order = 0
        for ci, c in enumerate(self.contours):
            n = len(c)
            for k in range(n):
                if (ci, k) not in suppressed:
                    a, b = c[k], c[(k + 1) % n]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    ok = (dx != 0 and abs(dy) * 4 <= abs(dx)) if axis_y \
                        else (dy != 0 and abs(dx) * 4 <= abs(dy))
                    if ok:
                        chords.append((order, ci, k,
                                       (Fraction(a[0]), Fraction(a[1])),
                                       (Fraction(b[0]), Fraction(b[1])),
                                       (base + k, base + (k + 1) % n),
                                       chord_section[(ci, k)]))
                order += 1
            base += n
        by_key = {(ci, k): ch for ch in chords
                  for ci, k in [(ch[1], ch[2])]}
        def continues(prev, cur):
            vx = prev[4][0] - prev[3][0]; vy = prev[4][1] - prev[3][1]
            wx = cur[4][0] - cur[3][0]; wy = cur[4][1] - cur[3][1]
            return vx * wy - vy * wx == 0 and vx * wx + vy * wy > 0
        runs = []
        used = set()
        for ch in chords:
            ci, k = ch[1], ch[2]
            n = len(self.contours[ci])
            prev = by_key.get((ci, (k - 1) % n))
            if prev is not None and continues(prev, ch):
                continue    # not a run start
            run = [ch]
            used.add((ci, k))
            cur = ch
            while True:
                nxt = by_key.get((ci, (cur[2] + 1) % n))
                if nxt is None or (ci, nxt[2]) in used \
                        or not continues(cur, nxt):
                    break
                run.append(nxt); used.add((ci, nxt[2])); cur = nxt
            runs.append(run)
        for ch in chords:   # full-cycle continuing runs (degenerate)
            if (ch[1], ch[2]) not in used:
                runs.append([ch]); used.add((ch[1], ch[2]))
        chord_edges = []
        for run in runs:
            sections = []
            pieces_xy = []
            for ch in run:
                if ch[6] not in sections:
                    sections.append(ch[6])
                    pieces_xy.extend(self.sections[ch[6]]['pieces'])
            e = make([p for ch in run for p in ch[5]],
                     run[0][3], run[-1][4], run[0][1], sections, pieces_xy)
            chord_edges.append((run[0][0], e))
        chord_edges.sort(key=lambda x: x[0])
        seen = set()
        out = []
        for e in edges + [e for _, e in chord_edges]:
            key = (e['contour'], e['pts'], e['coord'], e['lo'], e['hi'])
            if key not in seen:
                seen.add(key); out.append(e)
        self._cand_cache[axis_y] = out
        return out

    def _crossings(self, axis_y, u):
        """[(vform, sign)] outline crossings of scanline u (rational)."""
        out = []
        for (u0, v0), (u1, v1), (u2, v2) in self.pieces_uv(axis_y):
            a = u0 - 2 * u1 + u2; b = 2 * (u1 - u0); c = u0 - u
            av = v0 - 2 * v1 + v2; bv = 2 * (v1 - v0)
            if a == 0:
                if b == 0:
                    continue
                t = -c / b
                if 0 <= t < 1:
                    out.append(((av * t * t + bv * t + v0,
                                 Fraction(0), Fraction(0)),
                                1 if b > 0 else -1))
                continue
            disc = b * b - 4 * a * c
            if disc < 0:
                continue
            for sgn in (1, -1):
                # t = (-b + sgn*sqrt(disc)) / (2a); du/dt = sgn*sqrt(disc)
                # v = t*(bv - av*b/a) + (v0 - av*c/a)
                m = bv - av * b / a
                const = v0 - av * c / a
                vform = (const - m * b / (2 * a),
                         sgn * m / (2 * a), disc)
                tform = (-b / (2 * a), Fraction(sgn, 1) / (2 * a), disc)
                if _b_form_cmp(tform, (Fraction(0),) * 3) >= 0 and \
                        _b_form_cmp(tform, (Fraction(1), Fraction(0),
                                            Fraction(0))) < 0:
                    out.append((vform, sgn if disc > 0 else 0))
        return out

    def _edge_value(self, axis_y, edge, u):
        """True boundary v(u): branch nearest the secant line, tie to
        the smaller v; secant value where the section has no point."""
        ui = 0 if axis_y else 1
        vi = 1 - ui
        secant = (edge['alpha'] * u + edge['beta'], Fraction(0),
                  Fraction(0))
        best = None
        for piece in edge['pieces_xy']:
            (u0, v0), (u1, v1), (u2, v2) = \
                [(p[ui], p[vi]) for p in piece]
            a = u0 - 2 * u1 + u2; b = 2 * (u1 - u0); c = u0 - u
            av = v0 - 2 * v1 + v2; bv = 2 * (v1 - v0)
            cand = []
            if a == 0:
                if b != 0:
                    t = -c / b
                    if 0 <= t <= 1:
                        cand.append((av * t * t + bv * t + v0,
                                     Fraction(0), Fraction(0)))
            else:
                disc = b * b - 4 * a * c
                if disc >= 0:
                    for sgn in (1, -1):
                        m = bv - av * b / a
                        const = v0 - av * c / a
                        tform = (-b / (2 * a),
                                 Fraction(sgn, 1) / (2 * a), disc)
                        if _b_form_cmp(tform, (Fraction(0),) * 3) >= 0 \
                                and _b_form_cmp(
                                    tform, (Fraction(1), Fraction(0),
                                            Fraction(0))) <= 0:
                            cand.append((const - m * b / (2 * a),
                                         sgn * m / (2 * a), disc))
            for vform in cand:
                if best is None:
                    best = vform
                    continue
                d_new = (vform[0] - secant[0], vform[1], vform[2])
                d_best = (best[0] - secant[0], best[1], best[2])
                c = _b_form_abs_cmp(d_new, d_best)
                if c < 0 or (c == 0 and _b_form_cmp(vform, best) < 0):
                    best = vform
        return secant if best is None else best

    def _covered_at(self, axis_y, a, b, u):
        va = self._edge_value(axis_y, a, u)
        vb = self._edge_value(axis_y, b, u)
        if _b_form_cmp(vb, va) <= 0:
            return False
        crossings = self._crossings(axis_y, u)
        def wn_below(x):
            return sum(s for v, s in crossings if _b_form_cmp(v, x) < 0)
        def wn_above(x):
            return sum(s for v, s in crossings if _b_form_cmp(v, x) <= 0)
        if not (abs(wn_above(va)) > abs(wn_below(va))
                and abs(wn_below(vb)) > abs(wn_above(vb))):
            return False
        levels = []
        for v, _s in crossings:
            if all(_b_form_cmp(v, lv) != 0 for lv in levels):
                levels.append(v)
        levels.sort(key=lambda v: _BFormKey(v))
        bounds = [None] + levels + [None]
        for i in range(len(bounds) - 1):
            lo_lv, hi_lv = bounds[i], bounds[i + 1]
            # open interval (lo_lv, hi_lv); winding inside it:
            wn = 0 if lo_lv is None else wn_above(lo_lv)
            # overlap with (va, vb) of positive length?
            left = va if lo_lv is None or _b_form_cmp(va, lo_lv) > 0 \
                else lo_lv
            right = vb if hi_lv is None or _b_form_cmp(vb, hi_lv) < 0 \
                else hi_lv
            if _b_form_cmp(left, right) < 0 and wn == 0:
                return False
        return True

    def material(self, axis_y, a, b):
        """(ok, lower, upper): certified covered-measure bounds over
        the projection overlap; ok is the spec decision (coverage
        >= overlap/2 - overlap*10^-9).  Both-degenerate pairs are
        exempt: ok=True, bounds None."""
        if a['degenerate'] and b['degenerate']:
            return True, None, None
        lo = max(a['lo'], b['lo']); hi = min(a['hi'], b['hi'])
        if hi <= lo:
            return False, Fraction(0), Fraction(0)
        overlap = hi - lo
        crits = list(self.axis_crits(axis_y)) \
            + self.edge_crits(axis_y, a) + self.edge_crits(axis_y, b)
        # secant-secant crossing
        if a['alpha'] != b['alpha']:
            uc = (b['beta'] - a['beta']) / (a['alpha'] - b['alpha'])
            crits.append(_BCrit(uc, uc))
        threshold = overlap / 2 - overlap / 10 ** 9
        eps = overlap / 2 ** 40
        while True:
            ivs = []
            for cr in crits:
                clo, chi = cr.refine(eps)
                if chi < lo or clo > hi:
                    continue
                ivs.append((max(clo, lo), min(chi, hi)))
            ivs.sort()
            clusters = []
            for clo, chi in ivs:
                if clusters and clo <= clusters[-1][1]:
                    if chi > clusters[-1][1]:
                        clusters[-1][1] = chi
                else:
                    clusters.append([clo, chi])
            lower = Fraction(0)
            upper_extra = sum(chi - clo for clo, chi in clusters)
            gaps = []
            prev = lo
            for clo, chi in clusters:
                if clo > prev:
                    gaps.append((prev, clo))
                prev = max(prev, chi)
            if prev < hi:
                gaps.append((prev, hi))
            for glo, ghi in gaps:
                if self._covered_at(axis_y, a, b, (glo + ghi) / 2):
                    lower += ghi - glo
            upper = lower + upper_extra
            if lower >= threshold:
                return True, lower, upper
            if upper < threshold:
                return False, lower, upper
            if eps <= overlap / 2 ** 140:
                return True, lower, upper   # straddle = equality
            eps /= 2 ** 20

    def pairs(self, axis_y):
        if axis_y in self._pair_cache:
            return self._pair_cache[axis_y]
        edges = self.candidates(axis_y)
        found = {}
        for a in edges:
            eligible = []
            for b in edges:
                if b['coord'] <= a['coord']:
                    continue
                if a['sections'] & b['sections']:
                    continue
                # Spec 3.6.1 item 5 (K04 round2): a pair whose two
                # boundaries share a constituent vertex is not a
                # candidate pair (SHP following would conflict and
                # the stem width degenerates at that vertex).
                if set(a['pts']) & set(b['pts']):
                    continue
                ov = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
                if ov * 2 < min(a['hi'] - a['lo'], b['hi'] - b['lo']):
                    continue
                eligible.append(b)
            eligible.sort(key=lambda b: b['coord'])
            i = 0
            while i < len(eligible):
                j = i
                while j < len(eligible) \
                        and eligible[j]['coord'] == eligible[i]['coord']:
                    j += 1
                partners = [b for b in eligible[i:j]
                            if self.material(axis_y, a, b)[0]]
                if partners:
                    for b in partners:
                        found[(a['pts'], b['pts'])] = (a, b)
                    break
                i = j
        # merge pairs sharing both boundary coords and contours
        groups = {}
        for a, b in found.values():
            k = (a['coord'], b['coord'], a['contour'], b['contour'])
            ov = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
            if k not in groups:
                groups[k] = [dict(a, pts=list(a['pts'])),
                             dict(b, pts=list(b['pts'])), ov]
            else:
                ga, gb, gov = groups[k]
                ga['pts'] = sorted(set(ga['pts']) | set(a['pts']))
                gb['pts'] = sorted(set(gb['pts']) | set(b['pts']))
                ga['lo'] = min(ga['lo'], a['lo'])
                ga['hi'] = max(ga['hi'], a['hi'])
                gb['lo'] = min(gb['lo'], b['lo'])
                gb['hi'] = max(gb['hi'], b['hi'])
                groups[k][2] = gov + ov
        out = []
        for a, b, ov in groups.values():
            a = dict(a, pts=tuple(a['pts']), ov=ov)
            b = dict(b, pts=tuple(b['pts']), ov=ov)
            out.append((a, b))
        self._pair_cache[axis_y] = out
        return out

    def select(self, which):
        if which in ('Leftmost', 'Rightmost'):
            stems = self.pairs(False)
            if not stems:
                return ('TH004',)
            key = lambda s: (s[0]['coord'] + s[1]['coord']) / 2
            stems = sorted(stems, key=key, reverse=(which == 'Rightmost'))
            if len(stems) > 1 and key(stems[0]) == key(stems[1]):
                return ('TH067',)
            a, b = stems[0]
            return ('ok', a['pts'], a['coord'], b['pts'], b['coord'],
                    a['ov'])
        ys = [q[1] for c in self.contours for q in c]
        lo_y, hi_y = min(ys), max(ys)
        centre = Fraction(lo_y + hi_y, 2)
        band = (lo_y + Fraction(15, 100) * (hi_y - lo_y),
                lo_y + Fraction(85, 100) * (hi_y - lo_y))
        bars = [b for b in self.pairs(True)
                if band[0] <= (b[0]['coord'] + b[1]['coord']) / 2 <= band[1]]
        if not bars:
            return ('TH004',)
        key = lambda b: (-b[0]['ov'],
                         abs((b[0]['coord'] + b[1]['coord']) / 2 - centre))
        bars = sorted(bars, key=key)
        if len(bars) > 1 and key(bars[0]) == key(bars[1]) \
                and bars[0] != bars[1]:
            return ('TH067',)
        a, b = bars[0]
        return ('ok', a['pts'], a['coord'], b['pts'], b['coord'], a['ov'])

class _BFormKey:
    """Sort key wrapper for exact form comparison."""
    __slots__ = ('v',)
    def __init__(self, v):
        self.v = v
    def __lt__(self, other):
        return _b_form_cmp(self.v, other.v) < 0

_B_OUTLINE_CACHE = {}

def _b_outline(contours):
    key = tuple(tuple(tuple(q) for q in c) for c in contours)
    hit = _B_OUTLINE_CACHE.get(key)
    if hit is None:
        if len(_B_OUTLINE_CACHE) >= 512:
            _B_OUTLINE_CACHE.clear()
        hit = _B_OUTLINE_CACHE[key] = _BOutline(contours)
    return hit

def b_pairs_norm(contours, axis_y):
    """Normalized B pair set: sorted (low pts, low coord, high pts,
    high coord, overlap) with exact Fraction coords."""
    return sorted((a['pts'], a['coord'], b['pts'], b['coord'], a['ov'])
                  for a, b in _b_outline(contours).pairs(axis_y))

def b_select(contours, which):
    return _b_outline(contours).select(which)

def b_coverage_bounds(contours, axis_y, low_pts, high_pts):
    """Certified coverage bounds (fractions of the overlap) for the
    candidate pair identified by constituent pts, or None if either
    edge is not a candidate / the pair is degenerate-exempt."""
    ol = _b_outline(contours)
    cands = ol.candidates(axis_y)
    a = next((e for e in cands if e['pts'] == tuple(low_pts)), None)
    b = next((e for e in cands if e['pts'] == tuple(high_pts)), None)
    if a is None or b is None:
        return None
    ok, lower, upper = ol.material(axis_y, a, b)
    if lower is None:
        return (ok, None, None)
    overlap = min(a['hi'], b['hi']) - max(a['lo'], b['lo'])
    return (ok, lower / overlap, upper / overlap)


# =====================================================================
# Implementation A adapters (existing kit stack)
# =====================================================================

def a_lex_first(data: bytes):
    import refparser
    d = refparser.first_diagnostic(data)
    return d.code if d else None


def a_glyph_first(src, contours):
    import stage4_cases
    d = stage4_cases.check_source(src, contours)
    if not d:
        return None
    # stage4 sorts by (line, col); first fatal in that order for these
    # single-glyph representative cases, TH068 suppressing TH002 (5.3).
    codes = [x[0] for x in d]
    if "TH068" in codes:
        codes = [c for c in codes if c != "TH002"]
    return codes[0] if codes else None


def a_resource_first(src):
    import stage4_cases
    from stage2_cases import Diag
    try:
        stage4_cases.resource_check(src)
        return None
    except Diag as e:
        return e.code


def a_semantics():
    import model
    out = {}
    for a, b in [(7, 2), (-7, 2), (7, -2), (-2147483648, -1),
                 (-2147483648, 3), (2147483647, 65535), (0, 5)]:
        out[f"tdiv({a},{b})"] = model.signed_tdiv(a, b)
        out[f"mod({a},{b})"] = model.signed_mod(a, b)
    for f, ppem in [(2048, 16), (100, 13), (-100, 13), (1, 8), (2047, 64)]:
        out[f"cast_px({f},{ppem})"] = model.cast_px(f, ppem)
    for px, ppem in [(1024, 16), (100, 13), (-100, 13), (64, 8)]:
        out[f"cast_funits({px},{ppem})"] = model.cast_funits(px, ppem)
    return out


RECT = [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)]]
STEEP = [[(600, 0, 1), (100, 1400, 1), (400, 1400, 1), (900, 0, 1)]]
AMB = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
       [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]


def chain_src(n):
    fns = []
    for i in range(n):
        body = f"return f{i + 1}(p);" if i + 1 < n else "return p;"
        fns.append(f"fn f{i}(p: int) -> int {{ {body} }}")
    return "fpgm { " + " ".join(fns) + " }"


def a_pairs_norm(contours, axis_y):
    import stage4_cases
    fn = stage4_cases.extract_bars if axis_y else stage4_cases.extract_stems
    return sorted((tuple(a['pts']), a['coord'], tuple(b['pts']),
                   b['coord'], a.get('ov')) for a, b in fn(contours))


def a_select(contours, which):
    import stage4_cases
    try:
        if which == 'Middle':
            r = stage4_cases.sel_bar(contours, 'Middle', (1, 1))
            a, b = r['bottom'], r['top']
        else:
            r = stage4_cases.sel_pair(contours, which, (1, 1))
            a, b = r['left'], r['right']
        return ('ok', tuple(a['pts']), a['coord'], tuple(b['pts']),
                b['coord'], a.get('ov'))
    except stage4_cases.Diag as d:
        return (d.code,)


def _norm_close(x, y):
    """Pair-set / selector agreement: pts and diagnostics exact,
    coords/overlaps within float tolerance of B's exact Fractions."""
    if isinstance(x, list) and isinstance(y, list):
        return len(x) == len(y) and all(_norm_close(i, j)
                                        for i, j in zip(x, y))
    if isinstance(x, tuple) and isinstance(y, tuple):
        return len(x) == len(y) and all(_norm_close(i, j)
                                        for i, j in zip(x, y))
    if isinstance(x, (int, float, Fraction)) \
            and isinstance(y, (int, float, Fraction)):
        return abs(float(x) - float(y)) <= 1e-6
    return x == y


def run_c02_cases():
    """C02: scanline material identity A/B agreement on pair sets
    (both axes) and all three selectors.  B is the independent
    certified-bounds implementation above; A is stage4_cases."""
    bar = [(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)]
    def lens(w):
        x0 = (1000 - w) // 2
        return [bar, [(x0, 500, 1), (500, 650, 0), (x0 + w, 500, 1),
                      (500, 350, 0)]]
    def slit(x0):
        return [bar, [(x0, 450, 1), (x0, 550, 1), (900, 550, 1),
                      (900, 450, 1)]]
    cases = [
        ("hole O", [[(100, 0, 1), (900, 0, 1), (900, 1400, 1),
                     (100, 1400, 1)],
                    [(300, 500, 1), (300, 900, 1), (700, 900, 1),
                     (700, 500, 1)]]),
        ("overlap same winding",
         [[(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)],
          [(100, 500, 1), (900, 500, 1), (900, 700, 1), (100, 700, 1)]]),
        ("reverse winding slit",
         [[(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)],
          [(200, 600, 1), (200, 800, 1), (800, 800, 1), (800, 600, 1)]]),
        ("coverage half straight", slit(500)),
        ("coverage below half straight", slit(499)),
        ("coverage lens curve 399", lens(399)),
        ("coverage lens curve 400", lens(400)),
        ("coverage lens curve 401", lens(401)),
        ("collinear top split",
         [[(100, 400, 1), (900, 400, 1), (900, 600, 1), (500, 600, 1),
           (100, 600, 1)]]),
        ("collinear bottom split",
         [[(100, 400, 1), (500, 400, 1), (900, 400, 1), (900, 600, 1),
           (100, 600, 1)]]),
        ("collinear slanted split",
         [[(100, 400, 1), (500, 450, 1), (900, 500, 1), (900, 700, 1),
           (500, 650, 1), (100, 600, 1)]]),
        ("collinear right split",
         [[(100, 0, 1), (300, 0, 1), (300, 700, 1), (300, 1400, 1),
           (100, 1400, 1)]]),
        ("collinear wrap split",
         [[(500, 600, 1), (100, 600, 1), (100, 400, 1), (900, 400, 1),
           (900, 600, 1)]]),
        ("duplicate contour tie", [bar, list(bar)]),
        ("self-intersect straight bowtie",
         [[(100, 0, 1), (900, 1400, 1), (900, 0, 1), (100, 1400, 1)]]),
        ("self-intersect straight crossbar",
         [[(100, 400, 1), (900, 600, 1), (900, 400, 1), (100, 600, 1)]]),
        ("self-intersect curve",
         [[(100, 400, 1), (900, 1000, 0), (900, 400, 1),
           (100, 1000, 0)]]),
        ("self-touch curve lobes",
         [[(500, 700, 1), (700, 1100, 0), (900, 700, 1), (700, 300, 0),
           (500, 700, 1), (300, 1100, 0), (100, 700, 1),
           (300, 300, 0)]]),
        ("hollow curve counter",
         [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
           (300, 600, 1), (800, 600, 1), (800, 800, 1), (300, 800, 1),
           (300, 1200, 1), (900, 1200, 1), (900, 1400, 1),
           (100, 1400, 1)],
          [(400, 650, 1), (700, 700, 0), (400, 750, 1), (700, 750, 1),
           (700, 650, 1)]]),
        ("all off-curve oval",
         [[(500, 0, 0), (900, 700, 0), (500, 1400, 0), (100, 700, 0)]]),
        ("symmetric bars frame",
         [[(100, 400, 1), (900, 400, 1), (900, 600, 1), (100, 600, 1)],
          [(100, 800, 1), (900, 800, 1), (900, 1000, 1), (100, 1000, 1)],
          [(100, 0, 1), (900, 0, 1), (900, 1400, 1), (100, 1400, 1)]]),
        ("degenerate open contours",
         [[(100, 0, 1), (100, 1400, 1)], [(400, 700, 1),
                                           (400, 2100, 1)]]),
        ("folded curve section",
         [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
           (300, 600, 1), (800, 600, 1), (800, 800, 1), (100, 900, 0),
           (300, 800, 1), (300, 1200, 1), (900, 1200, 1),
           (100, 1400, 1)]]),
        ("curve bar sagging bulging",
         [[(100, 0, 1), (900, 0, 1), (900, 200, 1), (300, 200, 1),
           (300, 600, 1), (550, 540, 0), (800, 600, 1), (800, 800, 1),
           (550, 860, 0), (300, 800, 1), (300, 1200, 1),
           (900, 1200, 1), (900, 1400, 1), (100, 1400, 1)]]),
    ]
    for name, contours in cases:
        a_bars, b_bars = a_pairs_norm(contours, True), \
            b_pairs_norm(contours, True)
        a_stems, b_stems = a_pairs_norm(contours, False), \
            b_pairs_norm(contours, False)
        a_sel = [a_select(contours, w)
                 for w in ('Leftmost', 'Rightmost', 'Middle')]
        b_sel = [b_select(contours, w)
                 for w in ('Leftmost', 'Rightmost', 'Middle')]
        ok = _norm_close(a_bars, b_bars) and _norm_close(a_stems, b_stems) \
            and _norm_close(a_sel, b_sel)
        record(f"C02 {name}", ok,
               f"bars={len(b_bars)} stems={len(b_stems)} "
               f"sel={[s[0] for s in b_sel]}"
               + ("" if ok else f" A_bars={a_bars} B_bars={b_bars} "
                                 f"A_stems={a_stems} B_stems={b_stems} "
                                 f"A_sel={a_sel} B_sel={b_sel}"))


def run_cases():
    # --- A01: accept/reject + first fatal diagnostic, glyph cases ---
    glyph_cases = [
        ("accept both axes",
         'glyph("G") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }', RECT, (True, None, None)),
        ("TH002 X only",
         'glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }',
         RECT, (False, "TH002", None)),
        ("TH068 conflict",
         'glyph("G") { VerticalPair.Leftmost.AlignToGrid(); '
         'VerticalPair.Leftmost.Width.ConstrainTo(stem_w); '
         'Baseline.AlignToGrid(); }', RECT, (False, "TH068", None)),
        ("TH068 suppresses TH002 same glyph",
         'glyph("G") { VerticalPair.Leftmost.AlignToGrid(); '
         'VerticalPair.Leftmost.Width.ConstrainTo(stem_w); }',
         RECT, (False, "TH068", None)),
        ("TH032 composite selector",
         'glyph("X") { compose("A" @(0, 0)); '
         'HorizontalBar.Middle.AlignToGrid(); }',
         RECT, (False, "TH032", None)),
        ("TH004 steep outline",
         'glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }',
         STEEP, (False, "TH004", None)),
        ("TH067 ambiguous extraction",
         'glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }',
         AMB, (False, "TH067", None)),
    ]
    for name, src, contours, exp in glyph_cases:
        a_code = a_glyph_first(src, contours)
        b_code = b_glyph_first(src, contours)
        compare(f"glyph {name}",
                (a_code is None, a_code, None),
                (b_code is None, b_code, None), exp)

    # --- A01: lexical phase / first diagnostic ordering ---
    lex_cases = [
        ("accept BOM+CRLF", b"\xef\xbb\xbfvar x;\r\nvar y;", None),
        ("TH001 0X", b"var x = 0X10;", "TH001"),
        ("TH001 lone CR", b"var x;\rvar y;", "TH001"),
        ("TH001 invalid utf8", b"var \xff;", "TH001"),
        ("TH034 unterminated comment", b"var x; /* hi", "TH034"),
    ]
    for name, data, exp_code in lex_cases:
        a_code, b_code = a_lex_first(data), b_lex_first(data)
        compare(f"lex {name}", (a_code is None, a_code, None),
                (b_code is None, b_code, None),
                (exp_code is None, exp_code, None))

    # multi-error: lexical error later in file beats geometry error
    # earlier (phase order, draft 7.1) in both implementations.
    import refparser
    a_multi = refparser.first_diagnostic(
        b"glyph 0X10", extra=[refparser.Diagnostic("TH068", 0, glyph=0)])
    b_multi = b_first([("TH068", 0, 0), ("TH001", 6, None)])
    compare("ordering lexical>geometry",
            (False, a_multi.code if a_multi else None, None),
            (False, b_multi, None), (False, "TH001", None))

    # --- A01: zero-polymorphism / literal range ---
    import refparser as rp
    for expr, exp in [("0", None), ("-(0)", None), ("--0", "TH038"),
                      ("1", "TH038")]:
        a_code = rp.check_unit_comparison("funits", expr)
        b_code = b_unit_compare("funits", expr)
        compare(f"unit-compare {expr}", (a_code is None, a_code, None),
                (b_code is None, b_code, None), (exp is None, exp, None))
    for expr, exp in [("-2147483648", None), ("2147483648", "TH049"),
                      ("-(2147483648)", "TH049")]:
        a_code = rp.check_literal_range(expr)
        b_code = b_literal_range(expr)
        compare(f"literal {expr}", (a_code is None, a_code, None),
                (b_code is None, b_code, None), (exp is None, exp, None))

    # --- A01: resource-limit diagnostics ---
    res_cases = [
        ("accept depth32", chain_src(32), None),
        ("TH112 depth33", chain_src(33), "TH112"),
        ("TH019 direct recursion",
         "fpgm { fn f(p: int) -> int { return f(p); } }", "TH019"),
        ("TH019 indirect recursion",
         "fpgm { fn f(p: int) -> int { return g(p); } "
         "fn g(p: int) -> int { return f(p); } }", "TH019"),
        ("TH031 tape too long", "tape<int, 65535> t;", "TH031"),
        ("accept tape max", "tape<int, 65534> t;", None),
        ("TH101 storage total",
         "tape<int, 40000> a; tape<int, 40000> b;", "TH101"),
    ]
    for name, src, exp in res_cases:
        a_code, b_code = a_resource_first(src), b_resource_first(src)
        compare(f"resource {name}", (a_code is None, a_code, None),
                (b_code is None, b_code, None), (exp is None, exp, None))

    # --- A01/A05: generated-code semantics ---
    a_sem, b_sem = a_semantics(), b_semantics()
    record("semantics tdiv/mod/cast table", a_sem == b_sem,
           f"keys={len(a_sem)} mismatches="
           f"{[k for k in a_sem if a_sem[k] != b_sem.get(k)]}")

    # constant-push: A encoding (tsc.PCS) vs B alternative encoding;
    # byte identity is not required, decoded stack semantics must match.
    import tsc
    for v in [0, 1, -1, 32767, -32768, 32768, 65535, -65536,
              100000, -100000, 2147483647, -2147483648]:
        a_val = b_tt_stack(tsc.PCS(v))
        b_val = b_tt_stack(b_push_const(v))
        record(f"push-const semantics {v}",
               a_val == b_val == [v],
               f"A->{a_val} B->{b_val} bytes_equal="
               f"{tsc.PCS(v) == b_push_const(v)}")

    run_c02_cases()
    run_layout_cases()


def run_layout_cases():
    """A05: table order / re-save layout must not change acceptance,
    plan/resource accounting, or semantic table contents."""
    try:
        import modify_proto as mp
        from fontTools.ttLib import TTFont
    except Exception as e:  # environment gap = FAIL, not silent skip
        record("A05 layout variants", False, f"import FAIL: {e}")
        return
    src = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if not src.exists():
        record("A05 layout variants", False, "DejaVuSans.ttf missing (FAIL)")
        return
    payload = mp.Payload(
        glyph_instr={36: bytes([0xB0, 0, 0x2F])},  # PUSHB 0; MDAP[1]-ish
    )
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        out1, out2 = td / "a.ttf", td / "b.ttf"
        try:
            plan1 = mp.modify_file(src, out1, mp.ModifyConfig(), payload)
            # variant 2: same modify, then re-save with table reordering
            plan2 = mp.modify_file(src, out2, mp.ModifyConfig(), payload)
            f = TTFont(str(out2))
            f.save(str(td / "b2.ttf"), reorderTables=True)
            out2 = td / "b2.ttf"
        except Exception as e:
            record("A05 layout variants", False, f"modify FAIL: {e}")
            return

        def semantics(path):
            font = mp.open_input(path)  # acceptance under Modify profile
            tags = {}
            for tag in font.keys():
                if tag in ("GlyphOrder", "head"):
                    continue
                tags[tag] = mp.table_bytes(path, tag)
            return {
                "upem": font["head"].unitsPerEm,
                "numGlyphs": font["maxp"].numGlyphs,
                "maxStorage": font["maxp"].maxStorage,
                "maxFunctionDefs": font["maxp"].maxFunctionDefs,
                "tags": tags,
            }

        try:
            s1, s2 = semantics(out1), semantics(out2)
        except Exception as e:
            record("A05 layout variants", False, f"reopen FAIL: {e}")
            return
        same_plan = (plan1.base_fdef, plan1.base_cvt, plan1.base_storage) \
            == (plan2.base_fdef, plan2.base_cvt, plan2.base_storage)
        record("A05 layout: acceptance+semantics invariant",
               s1 == s2 and same_plan,
               f"plan=({plan1.base_fdef},{plan1.base_cvt},"
               f"{plan1.base_storage}) bytes_equal="
               f"{out1.read_bytes() == out2.read_bytes()} "
               f"tags={len(s1['tags'])}")
        # unsupported input rejected identically regardless of layout
        bad = td / "bad.ttf"
        bad.write_bytes(b"OTTO" + b"\x00" * 64)
        codes = []
        for _ in range(2):
            try:
                mp.open_input(bad)
                codes.append(None)
            except mp.ModifyError as e:
                codes.append(e.code)
        record("A05 unsupported TH070 both settings",
               codes == ["TH070", "TH070"], f"codes={codes}")


def main():
    run_cases()
    fails = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'}: {name}  {detail}")
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} agree, "
          f"{len(fails)} FAIL (reference-model range only; "
          f"acceptance headline unchanged)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
