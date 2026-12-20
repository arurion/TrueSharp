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
abstract interpretation the classifiers use; when tracking is
lost (dynamic loop/delta counts, dynamic CINDEX/MINDEX, branch
merge disagreement) later accesses are treated as unknown and
guarded, which is semantically transparent for allowed slots.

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


def _fold(opc, vals):
    """Constant folding for binary/unary ops; vals[0] is top."""
    if not vals or not all(isinstance(v, int) for v in vals):
        return None
    a = vals[0]
    b = vals[1] if len(vals) > 1 else None
    try:
        return {
            0x60: b + a, 0x61: b - a, 0x63: (b * a) >> 6,
            0x62: int((b << 6) / a) if a else None,
            0x54: int(b == a), 0x55: int(b != a),
            0x50: int(b < a), 0x51: int(b <= a),
            0x52: int(b > a), 0x53: int(b >= a),
            0x5A: int(bool(b) and bool(a)),
            0x5B: int(bool(b) or bool(a)),
            0x8B: max(b, a), 0x8C: min(b, a),
            0x5C: int(not a), 0x65: -a, 0x64: abs(a),
            0x66: (a >> 6) << 6,
            # compiler43: CEILING near int32 max is 2**31
            # (outside the stack range), so no fold there.
            0x67: -((-a >> 6) << 6)
            if -((-a >> 6) << 6) <= 2 ** 31 - 1 else None,
        }.get(opc)
    except Exception:
        return None


def rewrite_raw(code, ws_intervals, rs_total):
    """Guard every unknown-slot WS[]/RS[] in a raw byte stream.

    Returns (new_code, n_ws_guarded, n_rs_guarded).  Known-slot
    accesses are byte-identical.  Raises GuardError for control
    flow / opcodes that cannot be guarded safely (see module
    docstring); callers map that to their profile diagnostic.
    """
    code = bytes(code)
    out = bytearray()
    stack = []          # int constants or None (unknown)
    loop_const = 1
    branches = []       # (entry stack, then-end stack|None)
    n_ws = n_rs = 0
    i = 0

    def pop(n=1):
        vals = []
        for _ in range(n):
            vals.append(stack.pop() if stack else None)
        return vals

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
            i += n
        elif 0xB8 <= opc <= 0xBF:                  # PUSHW[n]
            n = opc - 0xB7
            if i + 2 * n > len(code):
                raise GuardError('truncated PUSHW')
            for k in range(n):
                stack.append(int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big', signed=True))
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
                stack.append(code[i + k] if w == 1 else int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big', signed=True))
            i += w * n
        elif opc == 0x58:                          # IF
            pop(1)
            branches.append((list(stack), None))
        elif opc == 0x1B:                          # ELSE
            if branches:
                entry, _then = branches[-1]
                branches[-1] = (entry, list(stack))
                stack = list(entry)
            else:
                stack = [None] * len(stack)
        elif opc == 0x59:                          # EIF
            if branches:
                entry, then = branches.pop()
                other = then if then is not None else entry
                if len(other) != len(stack):
                    stack = [None] * max(len(other), len(stack))
                else:
                    stack = [a if a == b else None
                             for a, b in zip(other, stack)]
            else:
                stack = [None] * len(stack)
        elif opc == 0x20:                          # DUP
            stack.append(stack[-1] if stack else None)
        elif opc == 0x22:                          # CLEAR
            stack = []
        elif opc == 0x23:                          # SWAP
            if len(stack) >= 2:
                stack[-1], stack[-2] = stack[-2], stack[-1]
            else:
                stack = [None] * 2
        elif opc == 0x24:                          # DEPTH
            stack.append(len(stack))
        elif opc == 0x25:                          # CINDEX
            idx = pop(1)[0]
            stack.append(stack[-idx] if isinstance(idx, int)
                         and 1 <= idx <= len(stack) else None)
        elif opc == 0x26:                          # MINDEX
            idx = pop(1)[0]
            if isinstance(idx, int) and 1 <= idx <= len(stack):
                stack.append(stack.pop(-idx))
            else:
                stack = [None] * len(stack)
                stack.append(None)
        elif opc == 0x8A:                          # ROLL
            a, b, c = pop(3)
            stack.extend([b, a, c])
        elif opc == 0x17:                          # SLOOP
            v = pop(1)[0]
            loop_const = v if isinstance(v, int) and v >= 0 else None
        elif opc in _LOOP_OPS:                     # SHP/IP/ALIGNRP/...
            if loop_const is None:
                stack = [None] * len(stack)
            else:
                pop(loop_const)
            loop_const = 1
        elif opc == 0x38:                          # SHPIX (loop+1)
            if loop_const is None:
                stack = [None] * len(stack)
            else:
                pop(loop_const + 1)
            loop_const = 1
        elif opc in _DELTA_OPS:                    # DELTAP/DELTAC
            v = pop(1)[0]
            if isinstance(v, int) and v >= 0:
                pop(2 * v)
            else:
                stack = [None] * len(stack)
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
                continue
            stack.append(None)
        else:
            eff = _EFFECT.get(opc)
            if eff is None:
                raise GuardError(
                    f'unknown/reserved opcode 0x{opc:02X} '
                    'cannot be guarded safely')
            pops, pushes = eff
            vals = pop(pops)
            result = _fold(opc, vals) if pushes == 1 else None
            stack.extend([result] * pushes)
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
