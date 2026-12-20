#!/usr/bin/env python3
"""E03: generation-time guard for dynamic asm WS[]/RS[] (spec 5.5.1).

A WS[] whose slot is not statically known is rewritten, at
generation time, into a canonical guard sequence:

  stack in:  [..., slot, value]
  if slot is in one of the context's allowed intervals
  (G plus context-owned non-scratch slots, as maximal contiguous
  runs in ascending order): the write executes exactly as written;
  otherwise both operands are popped and nothing is written
  (defined no-op).  Net stack effect is -2 on both paths, exactly
  like the bare WS[] it replaces.  The guard uses only stack
  manipulation (SWAP/CINDEX/comparisons/IF-ELSE-EIF), allocates no
  Storage slot, and therefore cannot perturb the canonical
  allocation plan or the shadow fixed point.  Canonical peak
  accounting is depth_before + 5 (the +5 covers a PushConst32
  bound >= 32768; with small bounds the actual peak is +4).

A dynamic RS[] is rewritten likewise: in-range [0, total) reads
execute as written; out-of-range reads pop the slot and push 0
(defined), instead of undefined behaviour.  Canonical peak
accounting is depth_before + 3.

Known-slot WS[]/RS[] are left byte-identical: known forbidden
writes are TH116 at classification time, known allowed writes
need no guard.  "Known" is decided by the same constant-stack
abstract interpretation the classifiers use, with the same
proven-interval stack beside it for loop/delta counts and
CINDEX/MINDEX indices (compiler45; an interval-singleton
slot itself stays dynamic and guarded, as classified);
when tracking is lost (dynamic loop/delta counts, dynamic
CINDEX/MINDEX, branch merge disagreement) later accesses are
treated as unknown and guarded, which is semantically
transparent for allowed slots.

Control flow that could bypass or enter the guard, or whose
storage effect is not in the literal opcode stream, is rejected
(GuardError): CALL/LOOPCALL (callee may write anywhere),
FDEF/IDEF/ENDF (body context is not the containing context;
IDEF redefines opcode semantics), JMPR/JROT/JROF (relative
offsets would also be invalidated by splicing), DEBUG and
GETVARIATION, reserved/unknown opcodes, and truncated push
operands.  In the language path these are already TH115 (E09);
in the Modify direct Program API they become TH073.
"""
from vtlib import PC32, pushb

_OPC = {'POP': 0x21, 'SWAP': 0x23, 'CINDEX': 0x25, 'LTEQ': 0x51,
        'LT': 0x50, 'AND': 0x5A, 'OR': 0x5B, 'IF': 0x58,
        'ELSE': 0x1B, 'EIF': 0x59, 'WS': 0x42, 'RS': 0x43,
        'DUP': 0x20, 'NOT': 0x5C, 'ROLL': 0x8A}


def op(name):
    return bytes([_OPC[name]])

WS = 0x42
RS = 0x43

_REJECT = {
    0x2A: 'LOOPCALL', 0x2B: 'CALL', 0x2C: 'FDEF', 0x2D: 'ENDF',
    0x89: 'IDEF', 0x1C: 'JMPR', 0x78: 'JROT', 0x79: 'JROF',
    0x4F: 'DEBUG', 0x91: 'GETVARIATION',
}

# opcode -> (pops, pushes) for fixed-effect instructions.
# Pushes, IF/ELSE/EIF, SLOOP, loop/delta instructions, DUP/SWAP/
# ROLL/CINDEX/MINDEX/DEPTH/CLEAR and WS/RS are handled separately.
_EFFECT = {}
for _op in (0x60, 0x61, 0x62, 0x63, 0x54, 0x55, 0x50, 0x51, 0x52,
            0x53, 0x5A, 0x5B, 0x8B, 0x8C, 0x49, 0x4A):  # binary, MD
    _EFFECT[_op] = (2, 1)
# SHPIX (0x38) is loop+1 pops and handled separately below;
# it is not a fixed (2, 0) entry (compiler28).
for _op in (0x27, 0x3A, 0x3B, 0x44, 0x70, 0x48, 0x06, 0x07, 0x08,
            0x09, 0x0A, 0x0B, 0x3E, 0x3F, 0x81, 0x82, 0x86, 0x87,
            0x8E):  # ALIGNPTS/MSIRP/WCVTP/WCVTF/SCFS/SPVTL/SFVTL/
    _EFFECT[_op] = (2, 0)          # SPVFS/SFVFS/MIAP/FLIPRG/SDPVTL
for _op in (0x0C, 0x0D):           # GPV/GFV push a vector
    _EFFECT[_op] = (0, 2)
for _op in (0x4B, 0x4C):           # MPPEM/MPS
    _EFFECT[_op] = (0, 1)
# GETINFO (0x88) pops its selector and pushes the result: (1, 1),
# not (0, 1) (compiler27; matches storage_plan._RAW_EFFECT).
for _op in (0x45, 0x46, 0x47, 0x88, 0x56, 0x57, 0x5C, 0x64, 0x65, 0x66,
            0x67, 0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E, 0x6F):
    _EFFECT[_op] = (1, 1)          # RCVT/GC/GETINFO/ODD/EVEN/NOT/...
# SHC/SHZ (0x34-0x37) pop only the contour/zone number: fixed
# (1, 0), independent of loop (compiler28; they were wrongly in
# _LOOP_OPS). Reserved 0x7B is not listed and is rejected.
for _op in (0x21, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x1A,
            0x1D, 0x1E, 0x1F, 0x2E, 0x2F, 0x29, 0x34, 0x35, 0x36,
            0x37, 0x5E, 0x5F, 0x76, 0x77, 0x7E, 0x7F, 0x85, 0x8D):
    _EFFECT[_op] = (1, 0)          # POP/SRP/SZP/SMD/.../UTP/SHC/SHZ
# ROFF (0x7A) touches no stack operand: (0, 0), not (1, 0)
# (compiler28; matches storage_plan._RAW_EFFECT).
for _op in (0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x18, 0x19, 0x30,
            0x31, 0x3D, 0x4D, 0x4E, 0x7A, 0x7C, 0x7D, 0x0E):
    _EFFECT[_op] = (0, 0)          # SVTCA/.../IUP/FLIPON/OFF/ROFF
_EFFECT[0x0F] = (5, 0)             # ISECT
for _op in range(0xC0, 0xE0):      # MDRP[flag]
    _EFFECT[_op] = (1, 0)
for _op in range(0xE0, 0x100):     # MIRP[flag]
    _EFFECT[_op] = (2, 0)

_LOOP_OPS = {0x32, 0x33, 0x39, 0x3C, 0x80}
_DELTA_OPS = {0x5D, 0x71, 0x72, 0x73, 0x74, 0x75}


class GuardError(ValueError):
    """Raw/asm byte stream cannot be guarded safely."""


def merge_runs(slots):
    """Sorted slot iterable -> maximal contiguous [lo, hi) runs."""
    runs = []
    for s in sorted(set(slots)):
        if runs and s == runs[-1][1]:
            runs[-1] = (runs[-1][0], s + 1)
        else:
            runs.append((s, s + 1))
    return runs


def merge_intervals(intervals):
    """Interval list -> maximal contiguous ascending runs."""
    out = []
    for lo, hi in sorted(intervals):
        if hi <= lo:
            continue
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def _copy_slot(depth_from_top):
    """CINDEX copy of the element depth_from_top below the top
    (1 = top itself), after the index itself is pushed/popped."""
    return pushb([depth_from_top]) + op('CINDEX')


def ws_guard_bytes(intervals):
    """Canonical guard replacing one unknown-slot WS[] opcode.

    Input stack [..., slot, value]; net -2 on both paths.
    Empty allowed set: defined no-op (POP POP).
    """
    runs = merge_intervals(intervals)
    if not runs:
        return op('POP') + op('POP')
    # [..., slot, value] -> SWAP -> [..., value, slot]; acc = 0
    code = op('SWAP') + pushb([0])
    for lo, hi in runs:
        # stack: value, slot, acc
        # lo <= slot: push lo, copy slot (depth 3), LTEQ
        code += PC32(lo) + _copy_slot(3) + op('LTEQ')
        # stack: value, slot, acc, flag_lo
        # slot < hi: copy slot (depth 3), push hi, LT
        code += _copy_slot(3) + PC32(hi) + op('LT')
        # stack: value, slot, acc, flag_lo, flag_hi
        code += op('AND') + op('OR')
        # stack: value, slot, acc'
    # IF consumes acc; allowed: SWAP back to slot,value and WS;
    # forbidden: drop both (defined no-op).
    code += op('IF') + op('SWAP') + op('WS') \
        + op('ELSE') + op('POP') + op('POP') + op('EIF')
    return code


def rs_guard_bytes(total):
    """Canonical guard replacing one unknown-slot RS[] opcode.

    Input stack [..., slot]; net 0.  In-range [0, total) reads as
    written; out-of-range pops the slot and pushes 0.
    """
    if total <= 0:
        return op('POP') + pushb([0])
    # slot -> DUP, push total, LT        : slot, hi_flag
    # SWAP, DUP, push 0, LT, NOT         : hi_flag, slot, nonneg
    # ROLL -> slot, nonneg, hi_flag; AND : slot, allowed
    code = (op('DUP') + PC32(total) + op('LT')
            + op('SWAP') + op('DUP') + pushb([0]) + op('LT')
            + op('NOT') + op('ROLL') + op('AND')
            + op('IF') + op('RS')
            + op('ELSE') + op('POP') + pushb([0]) + op('EIF'))
    return code


def _wrap32(v):
    return ((v + 2 ** 31) % 2 ** 32) - 2 ** 31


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
    compiler45: this copy carries the same rules
    for the auxiliary analyses (ws_guard /
    stackpeak); fullpath._asm_interval, tsc and
    the storage_plan copy carry them for asm /
    raw columns.  The copies are checked for
    equality on random intervals in
    test_compiler45_k05."""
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


def _fold(opc, vals, round_mode=None):
    """Exact constant fold; vals[0] is top of stack.

    compiler45: this auxiliary fold was the one copy the
    compiler30/31 exact-fold unification missed -- it folded
    non-exact MUL/DIV by truncation and ADD/SUB/NEG/ABS
    without int32 wrap, so a WS[]/RS[] slot computed by
    MUL(12, 12) (2.25 in F26Dot6, 2 or 3 depending on the
    VM rounding) was classified as the known slot 2 and
    left unguarded, escaping the E03 guard.  Only exact
    results fold now, as in tsc._fold_fixed: MUL/DIV only
    when the mathematical result is exact and the
    intermediate product fits in int32, ODD/EVEN only
    under a proven in-column round mode at a non-tie
    operand, CEILING not in the int32 overflow domain.
    ROUND/NROUND never fold (engine compensation)."""
    if not vals or not all(isinstance(v, int) for v in vals):
        return None
    a = vals[0]
    b = vals[1] if len(vals) > 1 else None
    if len(vals) == 2:
        if opc == 0x63:                    # MUL: (b * a) / 64
            p = b * a
            return p // 64 if p % 64 == 0 \
                and abs(p) <= 2 ** 31 - 1 else None
        if opc == 0x62:                    # DIV: (b * 64) / a
            return (b * 64) // a if a and (b * 64) % a == 0 \
                and abs(b * 64) <= 2 ** 31 - 1 else None
        return {0x60: _wrap32(b + a), 0x61: _wrap32(b - a),
                0x54: int(b == a), 0x55: int(b != a),
                0x50: int(b < a), 0x51: int(b <= a),
                0x52: int(b > a), 0x53: int(b >= a),
                0x5A: int(bool(b) and bool(a)),
                0x5B: int(bool(b) or bool(a)),
                0x8B: max(b, a), 0x8C: min(b, a)}.get(opc)
    if opc in (0x56, 0x57):                # ODD / EVEN
        r = _round_value(round_mode, a)
        if r is None:
            return None
        odd = (r >> 6) & 1
        return int(odd if opc == 0x56 else not odd)
    return {0x5C: int(not a), 0x65: _wrap32(-a),
            0x64: _wrap32(abs(a)), 0x66: (a >> 6) << 6,
            0x67: -((-a >> 6) << 6)
            if -((-a >> 6) << 6) <= 2 ** 31 - 1
            else None}.get(opc)


def rewrite_raw(code, ws_intervals, rs_total):
    """Guard every unknown-slot WS[]/RS[] in a raw byte stream.

    Returns (new_code, n_ws_guarded, n_rs_guarded).  Known-slot
    accesses are byte-identical.  Raises GuardError for control
    flow / opcodes that cannot be guarded safely (see module
    docstring); callers map that to their profile diagnostic.

    compiler45: a proven interval stack runs beside the
    constant stack (same rules as the asm/raw analyses), so
    a loop/delta count or CINDEX/MINDEX index whose interval
    collapses to one point (MAX(MIN(MPPEM, 2), 2) and the
    like) resolves the pop count / copied element exactly
    as the classifiers resolve it; formerly the count was
    unknown here, tracking was lost, and a constant slot
    below the consumer was guarded even though the
    classifier had already classified it known (guard-peak
    accounting and the emitted guard disagreed).  The slot
    itself stays known only through the constant stack: an
    interval-singleton slot (a clamp to one point) remains
    dynamic and guarded, exactly as compiler42 classified
    it.  A count that stays unknown loses the tracked stack
    (depth included) instead of keeping its length with
    unknown values, so a later CINDEX/DEPTH cannot copy or
    measure an element the consumer may have popped.  The
    entry loop (= 1) and entry depth (= tracked length)
    premises are unchanged; entry-dependent raw columns
    remain a residual FAIL.
    """
    code = bytes(code)
    out = bytearray()
    stack = []          # int constants or None (unknown)
    ivals = []          # proven interval per element
    loop_const = 1
    round_mode = None
    depth_unknown = False
    # (entry stack, entry ivals, entry loop, entry round,
    #  entry depth_unknown, then-end state|None)
    branches = []
    n_ws = n_rs = 0
    i = 0
    unknown_iv = (None, None)

    def pop(n=1):
        vals = []
        for _ in range(n):
            vals.append(stack.pop() if stack else None)
            if ivals:
                ivals.pop()
        return vals

    def pop_iv(n=1):
        vals, ivs = [], []
        for _ in range(n):
            vals.append(stack.pop() if stack else None)
            ivs.append(ivals.pop() if ivals else unknown_iv)
        return vals, ivs

    def effval(v, iv):
        if isinstance(v, int):
            return v
        return iv[0] if iv[0] is not None and iv[0] == iv[1] \
            else None

    def lose_tracking():
        nonlocal stack, ivals, depth_unknown
        stack = []
        ivals = []
        depth_unknown = True

    while i < len(code):
        start = i
        opc = code[i]
        i += 1
        if opc in _REJECT:
            raise GuardError(
                f'asm {_REJECT[opc]}[] cannot be guarded safely')
        if 0xB0 <= opc <= 0xB7:                    # PUSHB[n]
            n = opc - 0xAF
            if i + n > len(code):
                raise GuardError('truncated PUSHB')
            stack.extend(code[i:i + n])
            ivals.extend((v, v) for v in code[i:i + n])
            i += n
        elif 0xB8 <= opc <= 0xBF:                  # PUSHW[n]
            n = opc - 0xB7
            if i + 2 * n > len(code):
                raise GuardError('truncated PUSHW')
            for k in range(n):
                v = int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big',
                    signed=True)
                stack.append(v)
                ivals.append((v, v))
            i += 2 * n
        elif opc in (0x40, 0x41):                  # NPUSHB/NPUSHW
            if i >= len(code):
                raise GuardError('truncated NPUSH')
            n = code[i]
            i += 1
            w = 1 if opc == 0x40 else 2
            if i + w * n > len(code):
                raise GuardError('truncated NPUSH')
            for k in range(n):
                v = code[i + k] if w == 1 else int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big',
                    signed=True)
                stack.append(v)
                ivals.append((v, v))
            i += w * n
        elif opc == 0x58:                          # IF
            pop(1)
            branches.append((list(stack), list(ivals),
                             loop_const, round_mode,
                             depth_unknown, None))
        elif opc == 0x1B:                          # ELSE
            if branches:
                entry = branches[-1]
                branches[-1] = entry[:5] + (
                    (list(stack), list(ivals), loop_const,
                     round_mode, depth_unknown),)
                stack, ivals = list(entry[0]), list(entry[1])
                loop_const, round_mode = entry[2], entry[3]
                depth_unknown = entry[4]
            else:
                lose_tracking()
        elif opc == 0x59:                          # EIF
            if branches:
                entry = branches.pop()
                other = entry[5] if entry[5] is not None \
                    else entry[:5]
                o_stack, o_ivals, o_loop, o_round, o_depth = other
                if len(o_stack) != len(stack):
                    depth_unknown = True
                    stack = [None] * max(len(o_stack), len(stack))
                    ivals = [unknown_iv] * len(stack)
                else:
                    stack = [a if a == b else None
                             for a, b in zip(o_stack, stack)]
                    ivals = [(min(a[0], c[0])
                              if a[0] is not None
                              and c[0] is not None else None,
                              max(a[1], c[1])
                              if a[1] is not None
                              and c[1] is not None else None)
                             for a, c in zip(o_ivals, ivals)]
                loop_const = o_loop if o_loop == loop_const \
                    else None
                round_mode = o_round if o_round == round_mode \
                    else None
                depth_unknown = depth_unknown or o_depth
            else:
                lose_tracking()
        elif opc == 0x20:                          # DUP
            stack.append(stack[-1] if stack else None)
            ivals.append(ivals[-1] if ivals else unknown_iv)
        elif opc == 0x22:                          # CLEAR
            stack = []
            ivals = []
            depth_unknown = False
        elif opc == 0x23:                          # SWAP
            if len(stack) >= 2:
                stack[-1], stack[-2] = stack[-2], stack[-1]
                ivals[-1], ivals[-2] = ivals[-2], ivals[-1]
            else:
                stack = [None] * 2
                ivals = [unknown_iv] * 2
                depth_unknown = True
        elif opc == 0x24:                          # DEPTH
            if depth_unknown:
                stack.append(None)
                ivals.append((0, None))
            else:
                stack.append(len(stack))
                ivals.append((len(stack), len(stack)))
        elif opc == 0x25:                          # CINDEX
            vals, ivs = pop_iv(1)
            idx = effval(vals[0], ivs[0])
            if isinstance(idx, int) and 1 <= idx <= len(stack):
                stack.append(stack[-idx])
                ivals.append(ivals[-idx])
            else:
                stack.append(None)
                ivals.append(unknown_iv)
        elif opc == 0x26:                          # MINDEX
            vals, ivs = pop_iv(1)
            idx = effval(vals[0], ivs[0])
            if isinstance(idx, int) and 1 <= idx <= len(stack):
                stack.append(stack.pop(-idx))
                ivals.append(ivals.pop(-idx))
            else:
                # MINDEX net effect is -1 (the index is
                # popped, an element moves to the top);
                # values are unknown but the depth is not.
                stack = [None] * len(stack)
                ivals = [unknown_iv] * len(stack)
        elif opc == 0x8A:                          # ROLL
            vals, ivs = pop_iv(3)
            a, b, c = vals
            stack.extend([b, a, c])
            ivals.extend([ivs[1], ivs[0], ivs[2]])
        elif opc == 0x17:                          # SLOOP
            vals, ivs = pop_iv(1)
            v = effval(vals[0], ivs[0])
            loop_const = v if isinstance(v, int) and v >= 1 \
                else None
        elif opc in _LOOP_OPS:                     # SHP/IP/ALIGNRP/...
            if loop_const is None:
                lose_tracking()
            else:
                pop(loop_const)
            loop_const = 1
        elif opc == 0x38:                          # SHPIX (loop+1)
            if loop_const is None:
                lose_tracking()
            else:
                pop(loop_const + 1)
            loop_const = 1
        elif opc in _DELTA_OPS:                    # DELTAP/DELTAC
            vals, ivs = pop_iv(1)
            v = effval(vals[0], ivs[0])
            if isinstance(v, int) and v >= 0:
                pop(2 * v)
            else:
                lose_tracking()
        elif opc == WS:
            _value, slot = pop(2)
            if slot is None:
                out += ws_guard_bytes(ws_intervals)
                n_ws += 1
                continue
        elif opc == RS:
            slot = pop(1)[0]
            if slot is None:
                out += rs_guard_bytes(rs_total)
                n_rs += 1
                stack.append(None)
                ivals.append(unknown_iv)
                continue
            stack.append(None)
            ivals.append(unknown_iv)
        else:
            eff = _EFFECT.get(opc)
            if eff is None:
                raise GuardError(
                    f'unknown/reserved opcode 0x{opc:02X} '
                    'cannot be guarded safely')
            pops, pushes = eff
            vals, ivs = pop_iv(pops)
            result = _fold(opc, vals, round_mode) \
                if pushes == 1 else None
            if pushes == 1 and isinstance(result, int):
                result_iv = (result, result)
            elif pushes == 1 and pops == 1:
                result_iv = _interval_fixed(
                    opc, ivs[0], round_mode=round_mode)
            elif pushes == 1 and pops == 2:
                result_iv = _interval_fixed(
                    opc, ivs[1], ivs[0], round_mode=round_mode)
            elif pushes == 1 and opc == 0x4B:      # MPPEM >= 0
                result_iv = (0, None)
            else:
                result_iv = unknown_iv
            if opc in _ROUND_MODES:
                round_mode = _ROUND_MODES[opc]
            elif opc in (0x76, 0x77):              # SROUND/S45ROUND
                round_mode = None
            stack.extend([result] * pushes)
            ivals.extend([result_iv] * pushes)
        out += code[start:i]
    if branches:
        raise GuardError('unmatched IF in asm/raw byte stream')
    return bytes(out), n_ws, n_rs


def guard_stmts(stmts, ws_intervals, rs_total):
    """Copy a scalar-AST statement list, guarding ('raw', bytes)
    nodes in place (context intervals supplied by the caller).
    Returns (new_stmts, n_ws_guarded, n_rs_guarded)."""
    counts = [0, 0]

    def walk(node):
        if isinstance(node, tuple):
            if len(node) >= 2 and node[0] == 'raw' \
                    and isinstance(node[1], (bytes, bytearray)):
                new, n_ws, n_rs = rewrite_raw(
                    bytes(node[1]), ws_intervals, rs_total)
                counts[0] += n_ws
                counts[1] += n_rs
                return ('raw', new) + tuple(node[2:])
            return tuple(walk(x) for x in node)
        if isinstance(node, list):
            return [walk(x) for x in node]
        return node

    return walk(list(stmts or [])), counts[0], counts[1]
