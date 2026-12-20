import os
# Mini TrueSharp compiler for the scalar-int subset, following spec 5.5 / 7.3 code generation rules.
import sys
from contextlib import contextmanager
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from vtlib import *
import vthelpers as H
LO,HI=-2**31,2**31-1
def w_const(v):
    if -32768<=v<=32767: return 1
    if v==65535: return 3
    return 2
def PCS(v):   # spec 5.5.3(6) PushConst32 exact (incl. (iii) w=3 form)
    if v==65535: return pushw([32767])+pushw([32767])+pushb([1])+op('ADD')+op('ADD')
    return PC32(v)
USER_FID0=20
TZ0=60

# ---- MayLeakAsm (spec 5.2 / 5.5.1; K06 round10) ----
# A user function is MayLeakAsm when its body (transitively, via
# user-function calls) contains a raw asm block that may leak
# stack elements under its return value (d_leak > 0) or reset the
# caller stack (HasAsmReset: CLEAR, unknown/reset control, or a
# dynamic-pop loop/delta column whose net effect is not fixed).
# Statement-level asm with a nonzero/unknown effect is TH115 in
# Standalone (5.1 E09), so in an accepted program the reachable
# case is a CLEAR-containing callee destroying an operand stacked
# under the call; the protection columns of 5.5.1/5.5.2 (spill
# the preceding operand to a scratch slot, or evaluate the
# MayLeakAsm operand first and SWAP the following operand over
# it) are nevertheless generated for every MayLeakAsm operand so
# generation, scratch accounting and the peak model agree.
# A provably balanced asm block (fixed pops/pushes, IF/ELSE/EIF
# branches depth-matched, final net 0, never underflowing its own
# pushes) is NOT MayLeakAsm and gets no extra column (5.5.1).
_RAW_FIXED = {}
def _fx(codes, pops, pushes):
    for c in codes: _RAW_FIXED[c] = (pops, pushes)
_fx(range(0x00, 0x06), 0, 0)          # SVTCA/SPVTCA/SFVTCA
_fx(range(0x06, 0x0C), 2, 0)          # SPVTL/SFVTL/SPVFS/SFVFS
_fx((0x0C, 0x0D), 0, 2)               # GPV/GFV
_fx((0x0E,), 0, 0)                    # SFVTPV
_fx((0x0F,), 5, 0)                    # ISECT
_fx(range(0x10, 0x18), 1, 0)          # SRP0-2/SZP0-2/SZPS/SLOOP
_fx((0x18, 0x19), 0, 0)               # RTG/RTHG
_fx((0x1A,), 1, 0)                    # SMD
_fx(range(0x1D, 0x20), 1, 0)          # SCVTCI/SSWCI/SSW
_fx((0x20,), 1, 2)                    # DUP
_fx((0x21,), 1, 0)                    # POP
_fx((0x23,), 2, 2)                    # SWAP
_fx((0x24,), 0, 1)                    # DEPTH
_fx((0x25,), 1, 1)                    # CINDEX
_fx((0x26,), 2, 1)                    # MINDEX
_fx((0x27,), 2, 0)                    # ALIGNPTS
_fx((0x29,), 1, 0)                    # UTP
_fx((0x2E, 0x2F), 1, 0)               # MDAP
_fx((0x30, 0x31), 0, 0)               # IUP
_fx(range(0x34, 0x38), 1, 0)          # SHC/SHZ (fixed, not loop)
_fx((0x3A, 0x3B), 2, 0)               # MSIRP
_fx((0x3D,), 0, 0)                    # RTDG
_fx((0x3E, 0x3F), 2, 0)               # MIAP
_fx((0x42,), 2, 0)                    # WS
_fx((0x43,), 1, 1)                    # RS
_fx((0x44,), 2, 0)                    # WCVTP
_fx((0x45,), 1, 1)                    # RCVT
_fx((0x46, 0x47), 1, 1)               # GC
_fx((0x48,), 2, 0)                    # SCFS
_fx((0x49, 0x4A), 2, 1)               # MD
_fx((0x4B, 0x4C), 0, 1)               # MPPEM/MPS
_fx((0x4D, 0x4E), 0, 0)               # FLIPON/FLIPOFF
_fx(range(0x50, 0x58), 2, 1)          # LT..EVEN (ODD/EVEN 1,1 below)
_RAW_FIXED[0x56] = _RAW_FIXED[0x57] = (1, 1)
_fx((0x5A, 0x5B), 2, 1)               # AND/OR
_fx((0x5C,), 1, 1)                    # NOT
_fx((0x5E, 0x5F), 1, 0)               # SDB/SDS
_fx(range(0x60, 0x64), 2, 1)          # ADD/SUB/DIV/MUL
_fx(range(0x64, 0x68), 1, 1)          # ABS/NEG/FLOOR/CEILING
_fx(range(0x68, 0x70), 1, 1)          # ROUND/NROUND
_fx((0x70,), 2, 0)                    # WCVTF
_fx((0x76, 0x77), 1, 0)               # SROUND/S45ROUND
_fx((0x7A, 0x7C, 0x7D), 0, 0)         # ROFF/RUTG/RDTG
_fx((0x7E, 0x7F), 1, 0)               # SANGW/AA
_fx((0x81, 0x82), 2, 0)               # FLIPRGON/FLIPRGOFF
_fx((0x85,), 1, 0)                    # SCANCTRL
_fx((0x86, 0x87), 2, 0)               # SDPVTL
_fx((0x88,), 1, 1)                    # GETINFO
_fx((0x8A,), 3, 3)                    # ROLL
_fx((0x8B, 0x8C), 2, 1)               # MAX/MIN
_fx((0x8D,), 1, 0)                    # SCANTYPE
_fx((0x8E,), 2, 0)                    # INSTCTRL
_fx(range(0xC0, 0xE0), 1, 0)          # MDRP
_fx(range(0xE0, 0x100), 2, 0)         # MIRP
# CLEAR, CALL/LOOPCALL, FDEF/ENDF/IDEF, JMPR/JROT/JROF,
# DEBUG/GETVARIATION and every reserved/unknown opcode are
# absent from _RAW_FIXED and therefore MayLeakAsm (conservative:
# such asm is TH115/TH073-diagnosed in the profiles anyway,
# except CLEAR, which is the accepted reset case).  The
# dynamic-pop loop/delta opcodes (SHP/SHPIX/IP/ALIGNRP/FLIPPT,
# DELTAP/DELTAC) are also absent from the fixed table but are
# resolved by raw_may_leak itself when the pop count is a
# constant established inside the same raw column (compiler29;
# spec 5.1 E09 constant loop/delta resolution).  SHC/SHZ pop
# one contour/zone number and are fixed effects, not loop
# consumers (compiler28/29).

_LOOP_POPS = {0x32: 0, 0x33: 0, 0x38: 1, 0x39: 0, 0x3C: 0,
              0x80: 0}   # opcode -> extra pops beyond loop
_DELTA_OPS = {0x5D, 0x71, 0x72, 0x73, 0x74, 0x75}


def _wrap32(v):
    return ((v + 2 ** 31) % 2 ** 32) - 2 ** 31


# Round-state setters whose mode is a plain grid rounding
# (compiler31).  SROUND/S45ROUND (0x76/0x77) set a super-
# rounding mode whose period/phase/threshold this analysis
# does not track, so they reset the known mode to unknown.
_ROUND_MODES = {0x18: 'RTG', 0x19: 'RTHG', 0x3D: 'RTDG',
                0x7C: 'RUTG', 0x7D: 'RDTG', 0x7A: 'ROFF'}


def _round_value(mode, v):
    """Round F26Dot6 v under a plain round mode, or None.

    None when the mode is unknown (entry state, SROUND /
    S45ROUND) or v is an exact tie between two grid values
    (RTG: v mod 64 == 32, RTHG: v mod 64 == 0, RTDG:
    v mod 32 == 16): the tie direction is not fixed by the
    instruction-set prose, so a tie count stays unknown
    rather than assuming one VM's convention.  Non-tie
    nearest-grid results and the directed modes (RUTG
    ceiling, RDTG floor, ROFF identity) are mathematically
    unique.  The result wraps to signed 32 bits like every
    stack value.
    """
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
    return _wrap32(r)


def _fold_fixed(b, vals, round_mode=None):
    """Exact constant fold for count determination, or None.

    vals are popped top-first.  Only operations whose VM result
    is exact integer arithmetic are folded.  MUL/DIV are
    F26Dot6 operations whose rounding is implementation-defined
    (spec 7.3.2), so they fold only when the mathematical
    result is exact -- (c*a) divisible by 64 for MUL, (c*64)
    divisible by a for DIV -- and the intermediate product
    fits in signed 32 bits, so no rounding or intermediate
    overflow convention can change the value (compiler30).
    A non-exact MUL/DIV count stays unknown (MayLeakAsm).
    ODD/EVEN round their operand under the round_state
    before testing parity (compiler31): they fold only when
    the caller proves the mode from an in-column setter
    (RTG/RTHG/RTDG/RUTG/RDTG/ROFF) and the value is not a
    rounding tie (see _round_value); the entry mode is never
    assumed.  ROUND/NROUND stay unknown even under a proven
    mode: both add an engine-characteristic compensation
    (distance type gray/black/white) whose amount the
    instruction-set prose does not fix, so no flag value is
    proven compensation-free here.
    """
    if any(v is None for v in vals):
        return None
    if len(vals) == 2:
        a, c = vals          # a = top, c = below it
        if b == 0x63:                    # MUL: (c * a) / 64
            p = c * a
            if p % 64 == 0 and abs(p) <= 2 ** 31 - 1:
                return p // 64
            return None
        if b == 0x62:                    # DIV: (c * 64) / a
            if a and (c * 64) % a == 0 \
                    and abs(c * 64) <= 2 ** 31 - 1:
                return (c * 64) // a
            return None
        r = {0x50: int(c < a), 0x51: int(c <= a),
             0x52: int(c > a), 0x53: int(c >= a),
             0x54: int(c == a), 0x55: int(c != a),
             0x5A: int(bool(c) and bool(a)),
             0x5B: int(bool(c) or bool(a)),
             0x60: _wrap32(c + a), 0x61: _wrap32(c - a),
             0x8B: max(c, a), 0x8C: min(c, a)}.get(b)
        return r
    if len(vals) == 1:
        a = vals[0]
        if b in (0x56, 0x57):            # ODD / EVEN
            r = _round_value(round_mode, a)
            if r is None:
                return None
            odd = (r >> 6) & 1
            return int(odd if b == 0x56 else not odd)
        # compiler43: CEILING near int32 max would be
        # 2**31 (outside the stack range; wrap vs
        # saturate is not fixed), so it does not fold.
        return {0x5C: int(not a), 0x64: _wrap32(abs(a)),
                0x65: _wrap32(-a), 0x66: (a >> 6) << 6,
                0x67: -((-a >> 6) << 6)
                if -((-a >> 6) << 6) <= 2 ** 31 - 1
                else None}.get(b)
    return None


def _interval_fixed(b, x, y=None, round_mode=None):
    """Proven interval (lo, hi) of one raw result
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
    compensation is not fixed); the one proven
    measurement bound, MPPEM >= 0 (spec 7.3.4 item 1),
    is supplied by the caller for the 0-pop MPPEM
    result, and raw DEPTH carries the lower bound of
    the net stack length (compiler43).  MPS/GETINFO/
    GC/MD/RS/RCVT stay unproven.
    fullpath._asm_interval carries the same
    rules for asm blocks; the storage_plan copy
    carries them for raw columns."""
    name = {0x50: 'LT', 0x51: 'LTEQ', 0x52: 'GT',
            0x53: 'GTEQ', 0x54: 'EQ', 0x55: 'NEQ',
            0x56: 'ODD', 0x57: 'EVEN', 0x5A: 'AND',
            0x5B: 'OR', 0x5C: 'NOT', 0x60: 'ADD',
            0x61: 'SUB', 0x62: 'DIV', 0x63: 'MUL',
            0x64: 'ABS', 0x65: 'NEG', 0x66: 'FLOOR',
            0x67: 'CEILING', 0x8B: 'MAX',
            0x8C: 'MIN'}.get(b)
    if name is None:
        return (None, None)
    xlo, xhi = x
    wrap = _wrap32
    single = lambda iv: iv[0] is not None and iv[0] == iv[1]
    nonzero = lambda iv: (iv[0] is not None and iv[0] > 0) \
        or (iv[1] is not None and iv[1] < 0)
    if y is None:
        if name in ('ODD', 'EVEN'):
            if single(x):
                rv = _round_value(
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
            # compiler43: upper end floor64(xhi), so
            # FLOOR of [64, 127] is the single point 64.
            return ((xlo >> 6) << 6
                    if xlo is not None else None,
                    (xhi >> 6) << 6
                    if xhi is not None else None)
        if name == 'CEILING':
            # compiler43: ceil64 of both ends (CEILING
            # of [65, 128] is 128), only when no input
            # can overflow int32 (ceil64(2**31 - 1) is
            # 2**31; wrap vs saturate is not fixed, so
            # a possibly-overflowing interval proves
            # neither end).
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


def _raw_may_leak_state(code, entry_loop=None,
                        entry_round=None):
    """(may_leak, exit_loop, exit_round) for a raw column.

    Abstract interpretation over a constant stack (int or None
    for unknown) plus the loop register.  The entry loop value
    is unknown unless the caller proves it (compiler30:
    may_leak_fns passes the exit loop of an immediately
    preceding raw statement in the same fn body, with no
    intervening statement; a preceding raw block separated by
    generated code, or a call, may have left any value, and
    only the fn entry/exit GS restore pins it, so the fn-entry
    value is not assumed here -- standalone tsc generation has
    no entry restore).  A loop consumer is resolved only when
    the count is a proven constant >= 1 on every path --
    including an interval collapsed to one point
    (compiler42, _interval_fixed); after
    consumption loop is 1.  A delta count must be an in-column
    constant n >= 0 (a collapsed interval counts).
    CINDEX/MINDEX are self-contained only
    with a constant in-range index (spec E09 dynamic-index
    rule); a dynamic or out-of-range index can read/move
    caller stack elements and is MayLeakAsm.  Anything not
    provably balanced and self-contained (final depth 0, never
    popping below the column's own pushes, branch depths
    matched) is MayLeakAsm.  exit_loop is the proven loop
    value at column exit (int >= 1) or None and exit_round
    the proven plain round mode at column exit or None
    (compiler32: may_leak_fns carries both across raw
    statements; the entry round mode is unknown unless the
    caller proves it from a preceding column, exactly like
    the entry loop); both are meaningful only when
    may_leak is False.
    """
    if not isinstance(code, (bytes, bytearray)):
        return True, None, None
    stack = []       # int constants or None, bottom..top
    # Proven interval per stack element (compiler42):
    # a two-sided clamp keeps its interval and an
    # interval collapsed to one point proves the exact
    # loop/delta count or CINDEX/MINDEX index even
    # for a dynamic operand (MAX(MIN(v, 2), 2), MUL
    # by 0, AND with 0, a comparison the intervals
    # decide, a ROUND/SROUND-ODD result clamped to
    # one point).  The constant stack itself is
    # unchanged.
    ivals = []
    def effval(v, iv):
        if isinstance(v, int):
            return v
        return iv[0] if iv[0] is not None \
            and iv[0] == iv[1] else None
    loop = entry_loop if isinstance(entry_loop, int) \
        and entry_loop >= 1 else None
    # Round mode proven by an in-column setter or by the
    # caller's preceding column, else None (compiler31/32;
    # the fn-entry mode is not assumed, for the same reason
    # the entry loop is not).
    round_mode = entry_round \
        if entry_round in _ROUND_MODES.values() else None
    # frames: [entry_stack, entry_loop, entry_round,
    #          then_stack|None, then_loop, then_round,
    #          entry_ivals, then_ivals|None]
    frames = []
    i, n = 0, len(code)
    while i < n:
        b = code[i]; i += 1
        if 0xB0 <= b <= 0xB7:
            k = b - 0xB0 + 1
            if i + k > n: return True, None, None
            stack.extend(code[i:i + k])
            ivals.extend((v, v) for v in code[i:i + k])
            i += k
        elif 0xB8 <= b <= 0xBF:
            k = b - 0xB8 + 1
            if i + 2 * k > n: return True, None, None
            for j in range(k):
                v = int.from_bytes(
                    code[i + 2 * j:i + 2 * j + 2], 'big',
                    signed=True)
                stack.append(v); ivals.append((v, v))
            i += 2 * k
        elif b in (0x40, 0x41):
            if i >= n: return True, None, None
            k = code[i]; i += 1
            w = 1 if b == 0x40 else 2
            if i + w * k > n: return True, None, None
            for j in range(k):
                v = code[i + j] if w == 1 else \
                    int.from_bytes(
                        code[i + 2 * j:i + 2 * j + 2],
                        'big', signed=True)
                stack.append(v); ivals.append((v, v))
            i += w * k
        elif b == 0x58:                    # IF
            if not stack: return True, None, None
            stack.pop(); ivals.pop()
            frames.append([list(stack), loop, round_mode,
                           None, None, None,
                           list(ivals), None])
        elif b == 0x1B:                    # ELSE
            if not frames or frames[-1][3] is not None: return True, None, None
            frames[-1][3] = list(stack); frames[-1][4] = loop
            frames[-1][5] = round_mode
            frames[-1][7] = list(ivals)
            stack = list(frames[-1][0]); loop = frames[-1][1]
            round_mode = frames[-1][2]
            ivals = list(frames[-1][6])
        elif b == 0x59:                    # EIF
            if not frames: return True, None, None
            entry, entry_loop, entry_round, then, then_loop, \
                then_round, entry_iv, then_iv = frames.pop()
            other = then if then is not None else entry
            other_loop = then_loop if then is not None \
                else entry_loop
            other_round = then_round if then is not None \
                else entry_round
            other_iv = then_iv if then is not None \
                else entry_iv
            if len(other) != len(stack): return True, None, None
            stack = [x if x == y else None
                     for x, y in zip(other, stack)]
            ivals = [(min(a[0], c[0])
                      if a[0] is not None and c[0] is not None
                      else None,
                      max(a[1], c[1])
                      if a[1] is not None and c[1] is not None
                      else None)
                     for a, c in zip(other_iv, ivals)]
            loop = other_loop if other_loop == loop else None
            round_mode = other_round \
                if other_round == round_mode else None
        elif b == 0x17:                    # SLOOP
            if not stack: return True, None, None
            v = effval(stack.pop(), ivals.pop())
            loop = v if isinstance(v, int) and v >= 1 else None
        elif b in _LOOP_POPS:
            if loop is None: return True, None, None
            pops = loop + _LOOP_POPS[b]
            if len(stack) < pops: return True, None, None
            del stack[len(stack) - pops:]
            del ivals[len(ivals) - pops:]
            loop = 1
        elif b in _DELTA_OPS:
            if not stack: return True, None, None
            v = effval(stack.pop(), ivals.pop())
            if not isinstance(v, int) or v < 0 \
                    or len(stack) < 2 * v:
                return True, None, None
            del stack[len(stack) - 2 * v:]
            del ivals[len(ivals) - 2 * v:]
        elif b == 0x20:                    # DUP
            if not stack: return True, None, None
            stack.append(stack[-1]); ivals.append(ivals[-1])
        elif b == 0x23:                    # SWAP
            if len(stack) < 2: return True, None, None
            stack[-1], stack[-2] = stack[-2], stack[-1]
            ivals[-1], ivals[-2] = ivals[-2], ivals[-1]
        elif b == 0x24:                    # DEPTH (caller depth)
            # compiler43: the caller depth is unknown but
            # non-negative, so DEPTH >= net stack length
            # before this push; upper end unproven.
            ivals.append((len(stack), None))
            stack.append(None)
        elif b in (0x25, 0x26):            # CINDEX / MINDEX
            if not stack: return True, None, None
            idx = effval(stack.pop(), ivals.pop())
            if not isinstance(idx, int) \
                    or not 1 <= idx <= len(stack):
                return True, None, None
            if b == 0x25:
                stack.append(stack[-idx])
                ivals.append(ivals[-idx])
            else:
                stack.append(stack.pop(-idx))
                ivals.append(ivals.pop(-idx))
        elif b == 0x8A:                    # ROLL
            if len(stack) < 3: return True, None, None
            a, c, d = stack.pop(), stack.pop(), stack.pop()
            ia, ic, idd = ivals.pop(), ivals.pop(), ivals.pop()
            stack.extend([c, a, d])
            ivals.extend([ic, ia, idd])
        elif b in _RAW_FIXED:
            pops, pushes = _RAW_FIXED[b]
            if len(stack) < pops: return True, None, None
            vals = [stack.pop() for _ in range(pops)]
            op_ivals = [ivals.pop() for _ in range(pops)]
            result = _fold_fixed(b, vals, round_mode) \
                if pushes == 1 else None
            if pushes == 1 and isinstance(result, int):
                result_iv = (result, result)
            elif pushes == 1 and pops == 1:
                result_iv = _interval_fixed(
                    b, op_ivals[0], round_mode=round_mode)
            elif pushes == 1 and pops == 2:
                result_iv = _interval_fixed(
                    b, op_ivals[1], op_ivals[0],
                    round_mode=round_mode)
            elif pushes == 1 and b == 0x4B:   # MPPEM
                # compiler43: spec 7.3.4 item 1 states
                # ppem = MPPEM[] >= 0.  MPS (0x4C) has
                # no stated bound and stays unproven.
                result_iv = (0, None)
            else:
                result_iv = (None, None)
            if b in _ROUND_MODES:
                round_mode = _ROUND_MODES[b]
            elif b in (0x76, 0x77):        # SROUND / S45ROUND
                round_mode = None
            stack.extend([result] * pushes)
            ivals.extend([result_iv] * pushes)
        else:
            return True, None, None
    return bool(frames) or bool(stack), loop, \
        round_mode

def raw_may_leak(code):
    """True if a raw asm byte column may leak or reset the stack,
    with unknown entry loop (see _raw_may_leak_state)."""
    return _raw_may_leak_state(code)[0]

def _ast_nodes(node):
    if isinstance(node, tuple):
        yield node
        for x in node[1:]:
            yield from _ast_nodes(x)
    elif isinstance(node, list):
        for x in node:
            yield from _ast_nodes(x)

# Statement / node kinds whose generated scalar code never
# writes the loop register (compiler31).  Scalar codegen
# (tsc.Comp, generate._GenComp, fullpath._FullComp) emits no
# SLOOP/SZP/loop-consumer for these; the only calls it can
# emit are the shared scalar helpers (binop / cast lowering
# and 'hcall' to a known helper), whose bodies are built
# from scalar arithmetic only (vthelpers: no raw, no loop
# consumer/setter; tz_* likewise).  A user-function 'call'
# is excluded: the callee may contain raw that leaves any
# loop value, and standalone/modify generation has no fn
# exit GS restore to pin it back (only fullpath direct-asm
# fns restore, and this derivation is shared).  'raw',
# geometry 'shift'/'dyn_shift' (SLOOP batches), 'tape'
# declarations (init placement is context-level) and every
# unknown kind are excluded, so an unrecognised statement
# breaks the carry chain instead of being assumed inert.
_LOOP_PRESERVING_STMTS = frozenset(
    ('decl', 'assign', 'twrite', 'tcompound', 'exprpop',
     'if', 'while', 'for'))
_LOOP_PRESERVING_NODES = frozenset(
    ('decl', 'assign', 'twrite', 'tcompound', 'exprpop',
     'if', 'while', 'for', 'break', 'continue', 'return',
     'returnvoid', 'lit', 'var', 'un', 'bin', 'and', 'or',
     'tread', 'cast', 'cast2', 'ppem', 'rcvt', 'hcall'))


def _stmt_preserves_loop(st):
    """True if st is a scalar statement that provably leaves
    the loop register unchanged on every path that reaches
    the following statement (compiler31).  Control structure
    is allowed: scalar branch/loop code does not write the
    register, so the value is the same whichever path runs,
    and a nested 'return' only means the following statement
    is reached on the non-returning paths.  A top-level
    'return'/'returnvoid' is not in the statement whitelist
    and breaks the chain (reachability of what follows is
    not analysed here)."""
    if not isinstance(st, tuple) or not st \
            or st[0] not in _LOOP_PRESERVING_STMTS:
        return False
    for node in _ast_nodes(st):
        if not node or node[0] not in _LOOP_PRESERVING_NODES:
            return False
        if node[0] == 'hcall':
            name = node[1] if len(node) >= 2 else None
            if name not in H.fns and not (
                    isinstance(name, str)
                    and name.startswith('tz_')
                    and name[3:].isdigit()):
                return False
    return True


def may_leak_fns(functions):
    """Names of user functions that are MayLeakAsm (transitive).

    functions: name -> dict with 'body' (scalar AST) or the body
    list itself.  A function qualifies when its body contains a
    raw_may_leak asm column or calls a qualifying function.

    Compiler30: consecutive top-level raw statements carry the
    proven exit loop of one into the entry of the next (no
    generated code intervenes between adjacent raw statements,
    so the register value is exactly the preceding column's
    exit value).  Compiler31: the carry also crosses an
    intervening top-level scalar statement that provably
    leaves the loop register unchanged (_stmt_preserves_loop:
    decl/assign/tape-write/expr-pop and control structure
    over scalar expressions, with no user call, raw, geometry
    shift or unknown node inside).  Any other intervening
    statement, and any nested raw (inside if/while/...),
    breaks the chain: its entry loop is unknown again.  The
    fn-entry loop is not assumed to be 1 (standalone
    generation has no entry GS restore).  Compiler32: the
    proven exit round mode carries on the same chain (the
    loop-preserving scalar statements and shared helpers
    issue no round setter either, and a geometry shift or
    user call breaks the chain for both components), so an
    ODD/EVEN count in a later raw column folds under a
    setter proven in an earlier column.  SROUND/S45ROUND
    still unknown the mode; ROUND/NROUND still never fold.
    """
    direct, calls = set(), {}
    for name, fn in (functions or {}).items():
        body = fn.get('body') if isinstance(fn, dict) else fn
        calls[name] = set()
        judged = set()
        if isinstance(body, list):
            entry_loop = None
            entry_round = None
            for st in body:
                if isinstance(st, tuple) and len(st) >= 2 \
                        and st[0] == 'raw':
                    leak, exit_loop, exit_round = \
                        _raw_may_leak_state(
                            st[1], entry_loop, entry_round)
                    judged.add(id(st))
                    if leak:
                        direct.add(name)
                        entry_loop = None
                        entry_round = None
                    else:
                        entry_loop = exit_loop
                        entry_round = exit_round
                elif not _stmt_preserves_loop(st):
                    entry_loop = None
                    entry_round = None
        for node in _ast_nodes(body or []):
            if not node or id(node) in judged:
                continue
            if node[0] == 'raw' and len(node) >= 2 \
                    and raw_may_leak(node[1]):
                direct.add(name)
            elif node[0] == 'call' and len(node) >= 2:
                calls[name].add(node[1])
    out = set(direct)
    changed = True
    while changed:
        changed = False
        for name, callees in calls.items():
            if name not in out and callees & out:
                out.add(name); changed = True
    return frozenset(out)

def expr_may_leak(node, may_fns):
    """MayLeakAsm(node): contains a call to a MayLeakAsm fn.

    may_fns=None means the MayLeakAsm set is unknown (standalone
    call without function definitions, round12): every user call
    is then conservatively MayLeakAsm, so scratch accounting
    over-counts rather than under-counts.  An explicit set
    (including the empty set) is the caller's assertion and is
    used as-is."""
    if may_fns is None:
        return any(n and n[0] == 'call' and len(n) >= 2
                   for n in _ast_nodes(node))
    if not may_fns:
        return False
    return any(n and n[0] == 'call' and len(n) >= 2
               and n[1] in may_fns for n in _ast_nodes(node))

def scratch_demand(node, may_fns=None, functions=None):
    """Max simultaneously-live scratch spill slots in an AST.

    Call-arg spills (arg i evaluated with i preceding spills live,
    last arg with len-1 live) plus MayLeakAsm operand spills
    (spec 5.2 need(): binary s_lhs live during B, tape-write
    s_addr live during RHS, tape-compound s_addr+s_old live
    during a MayLeakAsm RHS and s_addr live during RHS when only
    idx is MayLeakAsm).  A hand-built hcall whose argument after
    the first is MayLeakAsm spills every argument (arg i evaluated
    with i preceding spills live, all len slots held for the
    in-order reload; round11).  Assign/while protection is
    SWAP-only and needs no slot.  Generation (Comp._spill)
    consumes the pool with exactly this stack discipline.

    may_fns omitted (None, round12): with functions= the set is
    derived exactly from the definitions (unioned with an
    explicit may_fns if both are given, so a wrong explicit set
    cannot under-count); without functions every user call is
    conservatively MayLeakAsm (an upper bound, not exact).
    An explicit set without functions is used as-is.
    """
    if functions is not None:
        derived = may_leak_fns(functions)
        may_fns = derived if may_fns is None \
            else derived | frozenset(may_fns)
    if isinstance(node, list):
        return max([scratch_demand(x, may_fns) for x in node] + [0])
    if not isinstance(node, tuple) or not node:
        return 0
    k = node[0]
    if k == 'call' and len(node) >= 3:
        args = node[2]
        return max([min(i, len(args) - 1)
                    + scratch_demand(a, may_fns)
                    for i, a in enumerate(args)] + [0])
    if k == 'hcall' and len(node) >= 3 and isinstance(node[2], list):
        args = node[2]
        if len(args) >= 2 and any(expr_may_leak(a, may_fns)
                                  for a in args[1:]):
            return max([len(args)] + [i + scratch_demand(a, may_fns)
                                      for i, a in enumerate(args)])
        return max([scratch_demand(a, may_fns) for a in args] + [0])
    if k == 'bin' and len(node) >= 4:
        return max(scratch_demand(node[2], may_fns),
                   (1 if expr_may_leak(node[3], may_fns) else 0)
                   + scratch_demand(node[3], may_fns))
    if k == 'twrite' and len(node) >= 4:
        return max(scratch_demand(node[2], may_fns),
                   (1 if expr_may_leak(node[3], may_fns) else 0)
                   + scratch_demand(node[3], may_fns))
    if k == 'tcompound' and len(node) >= 5:
        live = 2 if expr_may_leak(node[4], may_fns) else \
            1 if expr_may_leak(node[2], may_fns) else 0
        return max(scratch_demand(node[2], may_fns),
                   live + scratch_demand(node[4], may_fns))
    return max([scratch_demand(x, may_fns) for x in node[1:]] + [0])
class Fn_:
    pass
class Comp:
    def __init__(s,fns):
        s.fns=fns            # name -> dict(params, body)
        s.slots={}           # (scope,name)->slot
        s.next=H.Fn.nextslot
        s.helperfids=dict(H.FID)
        s.fid={n:USER_FID0+i for i,n in enumerate(fns)}
        s.fnslots={}
        s.tapes={}
        # MayLeakAsm function set for operand-protection lowering
        # (5.5.1/5.5.2).  Profile compilers whose fn bodies are
        # guard-transformed override this with the set computed
        # from the unguarded bodies.
        s.may_leak_fns=may_leak_fns(fns)
    def _may_leak(s,node):
        return expr_may_leak(node,s.may_leak_fns)
    def _scratch_pool(s,sc):
        """Planned scratch pool (base,size) for a scope, or None
        for fresh sequential allocation (mini compiler)."""
        return None
    def _scratch_overflow(s,sc):
        """Pool exhausted: profile hook (record / diagnose)."""
    def _note_spill(s,slot):
        """Profile hook: record a planned spill slot as used."""
    @contextmanager
    def _spill(s,sc):
        """One live scratch spill slot, stack discipline.

        Nested spills (and the multi-arg call spill in the
        profile subclasses, which shares _scratch_depth) take
        deeper pool slots and release them in LIFO order, so
        simultaneously-live spills never share a slot (5.5.1
        scratch liveness) and the pool size scratch_demand()
        plans is exactly the maximum depth reached.
        """
        pool=s._scratch_pool(sc)
        if pool is None:
            slot=s.next; s.next+=1; yield slot; return
        base,size=pool
        depth=getattr(s,'_scratch_depth',None)
        if depth is None: depth=s._scratch_depth={}
        d=depth.get(sc,0)
        if d+1>size: s._scratch_overflow(sc)
        slot=base+d; s._note_spill(slot)
        depth[sc]=d+1
        try: yield slot
        finally: depth[sc]=d
    def _bin_tail(s,o):
        """Operator column with [A_val, B_val] already stacked."""
        if o in ('+','-'): return op('ADD' if o=='+' else 'SUB')
        cmp={'<':'LT','<=':'LTEQ','>':'GT','>=':'GTEQ','==':'EQ','!=':'NEQ'}
        if o in cmp: return op(cmp[o])
        if o=='*': return s.mul_stack()
        if o in ('/','%'):
            fn='signed_tdiv' if o=='/' else 'signed_mod'
            return PCS(H.FID[fn])+op('CALL')
        if o in ('&','|','^'):
            return PCS({'&':0,'|':1,'^':2}[o])+PCS(H.FID['bitop'])+op('CALL')
        if o=='<<':
            return op('DUP')+pushb([0])+op('LTEQ')+op('IF')+op('POP')+op('ELSE')+op('DUP')+pushb([32])+op('GTEQ')+op('IF')+op('POP')+op('POP')+pushb([0])+op('ELSE')+PCS(H.FID['shl5'])+op('CALL')+op('EIF')+op('EIF')
        if o=='>>':
            return op('DUP')+pushb([0])+op('LTEQ')+op('IF')+op('POP')+op('ELSE')+op('DUP')+pushb([32])+op('GTEQ')+op('IF')+op('POP')+pushb([0])+op('LT')+op('NEG')+op('ELSE')+PCS(H.FID['ashr_spec'])+op('CALL')+op('EIF')+op('EIF')
        raise ValueError(o)
    def _tape_addr(s,idx,sc,base,clamp):
        # [clamped_idx]; PUSH base; ADD -- base is pushed after
        # idx, so a MayLeakAsm idx cannot bury it (5.5.1(2)).
        return s.E(idx,sc)+clamp+PCS(base)+op('ADD')
    def _tape_write(s,st,sc,base,clamp):
        addr=s._tape_addr(st[2],sc,base,clamp)
        if s._may_leak(st[3]):
            # 5.5.1(2): spill address to s_addr before the
            # MayLeakAsm RHS; reload over its result to store.
            with s._spill(sc) as s_addr:
                rhs=s.E(st[3],sc)
            return (addr+PCS(s_addr)+op('SWAP')+op('WS')+rhs
                    +PCS(s_addr)+op('RS')+op('SWAP')+op('WS'))
        return addr+s.E(st[3],sc)+op('WS')
    def _tape_compound(s,st,sc,base,clamp):
        # Evaluation order (3.8): idx once -> old value -> RHS ->
        # combine -> store.  MayLeakAsm columns (5.5.1(2)):
        # RHS MayLeakAsm: spill s_addr and s_old (old read before
        # RHS), reload old over RHS, combine, reload s_addr over
        # the result to store.  Only idx MayLeakAsm: spill s_addr,
        # reload address + old value, then RHS/combine/store.
        # Neither: address kept on stack (E07), DUP/RS old read.
        addr=s._tape_addr(st[2],sc,base,clamp)
        tail=s._bin_tail(st[3])
        if s._may_leak(st[4]):
            with s._spill(sc) as s_addr:
                with s._spill(sc) as s_old:
                    rhs=s.E(st[4],sc)
            return (addr+PCS(s_addr)+op('SWAP')+op('WS')
                    +PCS(s_old)+PCS(s_addr)+op('RS')+op('RS')
                    +op('WS')+rhs
                    +PCS(s_old)+op('RS')+op('SWAP')+tail
                    +PCS(s_addr)+op('RS')+op('SWAP')+op('WS'))
        if s._may_leak(st[2]):
            with s._spill(sc) as s_addr:
                rhs=s.E(st[4],sc)
            return (addr+PCS(s_addr)+op('SWAP')+op('WS')
                    +PCS(s_addr)+op('RS')
                    +PCS(s_addr)+op('RS')+op('RS')
                    +rhs+tail+op('WS'))
        return addr+op('DUP')+op('RS')+s.E(st[4],sc)+tail+op('WS')
    def _hcall_code(s,fid,args,sc):
        """Shared-helper call column (args stacked in order).

        Internal hcalls (cast/binop lowering, lerp32/schrage with
        var/lit args) never carry a MayLeakAsm argument and keep
        the plain in-order column byte-identical.  A hand-built
        direct-API hcall with a MayLeakAsm argument after the
        first would let that argument's leak/CLEAR destroy or
        bury the preceding arguments (round11 residual), so every
        argument is spilled to the planned scratch pool as it is
        evaluated (left-to-right, stack discipline matching
        scratch_demand) and re-pushed in order over any leak
        residue before the helper CALL."""
        if len(args)<=1 or not any(s._may_leak(a) for a in args[1:]):
            return b''.join(s.E(a,sc) for a in args)+PCS(fid)+op('CALL')
        from contextlib import ExitStack
        slots=[]; code=b''
        with ExitStack() as stack:
            for a in args:
                code+=s.E(a,sc)
                slot=stack.enter_context(s._spill(sc)); slots.append(slot)
                code+=PCS(slot)+op('SWAP')+op('WS')
            code+=b''.join(PCS(slot)+op('RS') for slot in slots)
            code+=PCS(fid)+op('CALL')
        return code
    def slot(s,scope,name):
        k=(scope,name)
        if k not in s.slots: s.slots[k]=s.next; s.next+=1
        return s.slots[k]
    # ----- expressions -> bytes
    def E(s,e,sc):
        t=e[0]
        if t=='lit': return PCS(e[1])
        if t=='var': return PCS(s.slot(sc,e[1]))+op('RS')
        if t=='un':
            return s.E(e[2],sc)+(op('NEG') if e[1]=='-' else op('NOT'))
        if t=='bin':
            o=e[1]; A=s.E(e[2],sc)
            if s._may_leak(e[3]):
                # 5.5.1(3): spill A to s_lhs before evaluating a
                # MayLeakAsm B (its leak/CLEAR would otherwise
                # bury or destroy A), then reload over B's result:
                # [A]; PUSH s_lhs; SWAP; WS; [B]; PUSH s_lhs; RS;
                # SWAP; <op>  ->  [..., leak..., A_val, B_val].
                with s._spill(sc) as slot:
                    B=s.E(e[3],sc)
                return (A+PCS(slot)+op('SWAP')+op('WS')+B
                        +PCS(slot)+op('RS')+op('SWAP')+s._bin_tail(o))
            return A+s.E(e[3],sc)+s._bin_tail(o)
        if t=='tread':
            base,N=s.tapes[e[1]]
            # e[3] (optional) = lexical unsafe: clamp omitted (3.3)
            clamp=b'' if len(e)>3 and e[3] else pushb([0])+op('MAX')+PCS(N-1)+op('MIN')
            return s.E(e[2],sc)+clamp+PCS(base)+op('ADD')+op('RS')
        if t=='cast':
            k=e[1]; A=s.E(e[2],sc)
            if k=='cpxi':  # cast<px>(int): E*64, dynamic overflow saturates
                return (A+op('DUP')+PCS(33554431)+op('GT')+op('IF')
                        +op('POP')+PCS(HI)+op('ELSE')
                        +op('DUP')+PCS(-33554432)+op('LT')+op('IF')
                        +op('POP')+PCS(LO)+op('ELSE')
                        +PCS(4096)+op('MUL')+op('EIF')+op('EIF'))
            if k=='cinp': return A+PCS(64)+PCS(H.FID['signed_tdiv'])+op('CALL')   # cast<int>(px)=trunc(E/64)
            if k=='cpx':  return A+op('MPPEM')+PCS(H.FID['cast_px'])+op('CALL')
            if k=='cfu':  return A+op('MPPEM')+PCS(H.FID['cast_funits'])+op('CALL')
        if t=='and':   # A && B
            return s.E(e[1],sc)+op('DUP')+op('IF')+op('POP')+s.E(e[2],sc)+op('ELSE')+op('EIF')
        if t=='or':    # A || B
            return s.E(e[1],sc)+op('DUP')+op('NOT')+op('IF')+op('POP')+s.E(e[2],sc)+op('ELSE')+op('EIF')
        if t=='call':
            # Spec 5.5.3(6) / E08: evaluate arguments strictly left-to-right.
            # Preceding args are spilled to fresh scratch slots (unique per
            # call site, so nested calls cannot clobber them), the last arg
            # is evaluated, then spilled args are re-pushed in reverse so
            # the stack top is Arg_1 for the callee prologue.
            name,args=e[1],e[2]
            if len(args)<=1:
                code=b''.join(s.E(a,sc) for a in args)
                return code+PCS(s.fid[name])+op('CALL')
            scratch=[]
            code=b''
            for a in args[:-1]:
                slot=s.next; s.next+=1; scratch.append(slot)
                code+=s.E(a,sc)+PCS(slot)+op('SWAP')+op('WS')
            code+=s.E(args[-1],sc)
            for slot in reversed(scratch):
                code+=PCS(slot)+op('RS')
            return code+PCS(s.fid[name])+op('CALL')
        raise ValueError(t)
    def mul_stack(s):
        sh6=(op('DUP')+op('ADD'))*6
        c=pushb([2])+op('CINDEX')+PCS(-33554432)+op('GTEQ')+op('IF')
        c+=pushb([2])+op('CINDEX')+PCS(33554431)+op('LTEQ')+op('IF')
        c+=op('SWAP')+sh6+op('SWAP')+op('MUL')+op('ELSE')+sh6+op('MUL')+op('EIF')
        c+=op('ELSE')+sh6+op('MUL')+op('EIF')
        return c
    # ----- statements -> items; jumps resolved by fixpoint
    # item forms: bytes | ('label',name) | ('jmp',label,kind) kind in 'JMPR'
    #             ('jrof_push',label)  : push offset-to-label (relative to the JROF that follows later) -> handled with ('jrof',label,condbytes)
    def S(s,st,sc,loop):
        t=st[0]
        if t in ('decl','assign'):
            if s._may_leak(st[2]):
                # 5.5.1(1): RHS first, then slot over its result.
                return [s.E(st[2],sc)+PCS(s.slot(sc,st[1]))
                        +op('SWAP')+op('WS')]
            return [PCS(s.slot(sc,st[1]))+s.E(st[2],sc)+op('WS')]
        if t=='twrite':
            base,N=s.tapes[st[1]]
            clamp=b'' if len(st)>4 and st[4] else pushb([0])+op('MAX')+PCS(N-1)+op('MIN')
            return [s._tape_write(st,sc,base,clamp)]
        if t=='tcompound':
            base,N=s.tapes[st[1]]
            clamp=b'' if len(st)>5 and st[5] else pushb([0])+op('MAX')+PCS(N-1)+op('MIN')
            return [s._tape_compound(st,sc,base,clamp)]
        if t=='if':
            it=[s.E(st[1],sc)+op('IF')]+s.B(st[2],sc,loop)
            if st[3]: it+= [op('ELSE')]+s.B(st[3],sc,loop)
            return it+[op('EIF')]
        if t=='while': return s.loop(None,st[1],None,st[2],sc)
        if t=='for':
            return s.S(st[1],sc,loop)+s.loop(None,st[2],st[3],st[4],sc)
        if t=='break': return [('jmp',loop[0],)]
        if t=='continue': return [('jmp',loop[1],)]
        if t=='return': return [s.E(st[1],sc),('jmp','__ret__')]
        raise ValueError(t)
    def B(s,sts,sc,loop):
        it=[]
        for x in sts: it+=s.S(x,sc,loop)
        return it
    _lab=0
    def newlab(s,p): Comp._lab+=1; return f'{p}{Comp._lab}'
    def loop(s,_,cond,update,body,sc):
        ls,lc,le=s.newlab('S'),s.newlab('C'),s.newlab('E')
        # 5.5.2 case B: a MayLeakAsm condition is evaluated first
        # and the JROF offset pushed over its result + SWAP, so a
        # leak/CLEAR inside cond cannot bury/destroy the offset.
        kind='jrof_prot' if s._may_leak(cond) else 'jrof'
        it=[('label',ls),(kind,le,s.E(cond,sc))]
        it+=s.B(body,sc,(le,lc))
        it+=[('label',lc)]
        if update: it+=s.S(update,sc,(le,lc))
        it+=[('jmp',ls),('label',le)]
        return it
    # assemble with fixpoint on offset widths
    def assemble(s,items):
        widths={}
        for _ in range(60):
            # layout
            addr=0;labels={};pos=[]
            for k,x in enumerate(items):
                if isinstance(x,bytes): pos.append(addr); addr+=len(x)
                elif x[0]=='label': pos.append(addr); labels[x[1]]=addr
                elif x[0]=='jmp': pos.append(addr); addr+=widths.get(k,1)+1   # push (len) + JMPR(1)
                elif x[0]=='jrof': pos.append(addr); addr+=widths.get(k,1)+len(x[2])+1
                elif x[0]=='jrof_prot': pos.append(addr); addr+=len(x[2])+widths.get(k,1)+2  # cond + push + SWAP + JROF
            out=bytearray(); changed=False
            for k,x in enumerate(items):
                if isinstance(x,bytes): out+=x
                elif x[0]=='label': pass
                elif x[0]=='jmp':
                    jaddr=pos[k]+widths.get(k,1)   # address of JMPR opcode
                    off=labels[x[1]]-jaddr
                    push=PCS(off); 
                    if len(push)!=widths.get(k,1): widths[k]=len(push); changed=True
                    out+=push+op('JMPR')
                elif x[0]=='jrof':
                    jaddr=pos[k]+widths.get(k,1)+len(x[2])
                    off=labels[x[1]]-jaddr
                    push=PCS(off)
                    if len(push)!=widths.get(k,1): widths[k]=len(push); changed=True
                    out+=push+x[2]+op('JROF')
                elif x[0]=='jrof_prot':
                    jaddr=pos[k]+len(x[2])+widths.get(k,1)+1
                    off=labels[x[1]]-jaddr
                    push=PCS(off)
                    if len(push)!=widths.get(k,1): widths[k]=len(push); changed=True
                    out+=x[2]+push+op('SWAP')+op('JROF')
            if not changed: return bytes(out)
        raise RuntimeError('no fixpoint')
    def compile_fn(s,name):
        f=s.fns[name]; sc=name
        code=b''
        for p in f['params']:   # top = first arg (spill/re-push call convention)
            code+=PCS(s.slot(sc,p))+op('SWAP')+op('WS')
        items=s.B(f['body'],sc,None)+[('label','__ret__')]
        # 'return' jumps to label __ret__ ; label name shared per function: rename per fn
        items=[('label',f'__ret__') if x==('label','__ret__') else x for x in items]
        body=s.assemble(items)
        return PCS(s.fid[name])+op('FDEF')+code+body+op('ENDF')
    def tape_init(s,name,N):
        base=s.next; s.next+=N; s.tapes[name]=(base,N)
        c=b''
        if N<=16:
            for i in range(N): c+=PCS(base+i)+pushb([0])+op('WS')
        else:
            c+=PCS(base); q=N//16
            for j in range(12):
                if (q>>j)&1: c+=PCS(TZ0+j)+op('CALL')
            c+=(op('DUP')+pushb([0])+op('WS')+pushb([1])+op('ADD'))*(N%16)+op('POP')
        return c
    def compile_main(s,main,result):
        pre=b''
        rest=[]
        for st in main:
            if st[0]=='tape': pre+=s.tape_init(st[1],st[2])
            else: rest.append(st)
        main=rest
        items=s.B(main,'main',None)
        if pre: items=[pre]+items
        code=s.assemble(items)
        return op('SVTCA1')+code+PCS(0)+s.E(('var',result),'main')+op('SHPIX')

def tz_fpgm(kmax=11, base=TZ0):
    # Only the stages a tape actually needs (spec 3.3: tz_0..tz_k,
    # k = floor(log2(N/16))); default keeps the full 226B set.
    # base is the FID of tz_0 (Modify Profile: BaseFDEF offset).
    code=PC32(base)+op('FDEF')+((op('DUP')+pushb([0])+op('WS')+pushb([1])+op('ADD'))*16)+op('ENDF')
    for j in range(1,kmax+1):
        code+=PC32(base+j)+op('FDEF')+PC32(base+j-1)+op('CALL')+PC32(base+j-1)+op('CALL')+op('ENDF')
    return code

def tz_k_for(n):
    # Highest tz stage a tape of length n needs, or None (n<=16).
    return (n//16).bit_length()-1 if n>16 else None
