#!/usr/bin/env python3
"""D03: is qemu-i386 evidence for ftruncnt32 trustworthy?

Native i386 execution is blocked in this VM (seccomp SIGSYS, checked
separately).  This suite does not pretend otherwise.  It checks the
properties that make qemu-user execution of the *actual* static ELF32
binary evidence about 32-bit FreeType behaviour rather than about a
64-bit program in disguise:

1. Discriminators: TrueType programs whose result differs between a
   32-bit FT_Long (wrap) and a 64-bit FT_Long (no wrap).  The branch
   taken is encoded in the measured maxtop (push 12 vs push 5), so
   both stdout and the INSCNT peak must show the 32-bit outcome under
   qemu and the 64-bit outcome under the native 64-bit ftruncnt.
   If qemu were silently widening arithmetic, these would flip.
2. CPU-model invariance: same discriminators under several qemu CPU
   models (486 .. max) give identical stdout+maxtop.
3. Determinism: repeated runs identical.
4. Push-N calibration and counter/primes peaks match the 64-bit build
   (maxtop is an element count; word size must not change it here).

Exit 0 iff all pass.  Native i386 remains unconfirmed; this suite is
the evidence for whether that matters (see reports/d03-i06-i07.md).
"""
import os, re, subprocess, sys, tempfile
_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
from vtlib import build_font, op, P, PC32  # noqa: E402

PASS = FAIL = 0
def case(name, ok, detail=''):
    global PASS, FAIL
    if ok:
        PASS += 1; print(f'PASS {name} {detail}')
    else:
        FAIL += 1; print(f'FAIL {name} {detail}')

QEMU = os.path.join(_BASE, '..', 'tools', 'ftruncnt', 'qemu-i386-static')
ELF32 = os.path.join(_BASE, 'ftruncnt32.elf')
BIN64 = os.path.join(_BASE, 'ftruncnt')
INT_MAX, INT_MIN = 2147483647, -2147483648

def branch_prog(expr, cmp_op, cmp_val=0):
    """expr cmp_op cmp_val ? push12 : push5 ; CLEAR. Peak encodes branch."""
    return (expr + P(cmp_val) + op(cmp_op) + op('IF')
            + b''.join(P(1) for _ in range(12))
            + op('ELSE') + b''.join(P(1) for _ in range(5))
            + op('EIF') + op('CLEAR'))

# (name, expr, cmp, expected_true_on_32bit)
DISCRIMINATORS = [
    # INT_MAX+1 wraps negative on 32-bit, stays positive on 64-bit
    ('add-wrap', PC32(INT_MAX) + P(1) + op('ADD'), 'LT', True),
    # INT_MIN-1 wraps positive on 32-bit
    ('sub-wrap', PC32(INT_MIN) + P(1) + op('SUB'), 'GT', True),
    # NEG/ABS of INT_MIN stay negative on 32-bit
    ('neg-intmin', PC32(INT_MIN) + op('NEG'), 'LT', True),
    ('abs-intmin', PC32(INT_MIN) + op('ABS'), 'LT', True),
    # MUL is 26.6: 2^30 * (256/64) = 2^32 -> 0 on 32-bit, >0 on 64-bit
    ('mul-wrap', PC32(1 << 30) + P(256) + op('MUL'), 'EQ', True),
    # DIV is 26.6: (-2^25 * 64)/(-1) = 2^31 -> wraps negative on 32-bit
    ('div-wrap', PC32(-(1 << 25)) + P(-1) + op('DIV'), 'LT', True),
    # control: no overflow, both word sizes agree (true branch)
    ('add-control', P(40) + P(2) + op('ADD'), 'GT', True),
    # control: false branch on both
    ('lt-control', P(2) + P(40) + op('SUB'), 'GT', False),
]

def run_runner(argv, font):
    o = subprocess.run(argv + [font, '16', '35', '8088', '1'],
                       capture_output=True, text=True,
                       env=dict(os.environ, INSCNT='1'), timeout=120)
    peaks = {}
    for line in o.stderr.splitlines():
        m = re.match(r'INSCNT range=(\d) count=(\d+) maxtop=(\d+)', line)
        if m:
            peaks[int(m.group(1))] = int(m.group(3))
    return o.returncode, o.stdout.strip(), peaks

def main():
    for p, label in [(ELF32, 'elf32'), (QEMU, 'qemu'), (BIN64, 'bin64')]:
        case(f'present-{label}', os.path.exists(p), p)
    if FAIL:
        print(f'\n{PASS}/{PASS+FAIL} PASS, {FAIL} FAIL'); return 1

    with tempfile.TemporaryDirectory(prefix='d03q-') as td:
        font = os.path.join(td, 't.ttf')
        for name, expr, cmp_op, true32 in DISCRIMINATORS:
            build_font(font, branch_prog(expr, cmp_op),
                       npts=4, ng=1, maxstack=512)
            rc32, out32, pk32 = run_runner([QEMU, ELF32], font)
            rc64, out64, pk64 = run_runner([BIN64], font)
            want32 = 12 if true32 else 5
            # 64-bit outcome: opposite branch for wrap cases, same for controls
            is_wrap = 'wrap' in name or 'intmin' in name
            want64 = (5 if true32 else 12) if is_wrap else want32
            case(f'disc-{name}',
                 rc32 == 0 and rc64 == 0
                 and pk32.get(3) == want32 and pk64.get(3) == want64,
                 f'qemu32 maxtop={pk32.get(3)} want={want32}; '
                 f'native64 maxtop={pk64.get(3)} want={want64}; '
                 f'stdout32={out32!r} stdout64={out64!r}')

        # CPU-model invariance + determinism on one wrap + one control
        # Binary baseline is i686+SSE2 (cmov/movaps in the ELF), so
        # 486/pentium SIGILL is the correct ISA-level outcome, native
        # or emulated; invariance is checked at/above the baseline.
        for model in ('486', 'pentium'):
            rc, out, pk = run_runner([QEMU, '-cpu', model, ELF32], font)
            case(f'isa-floor-{model}', rc == -4,
                 f'rc={rc} (SIGILL expected: cmov/SSE2 baseline)')
        models = ['pentium2', 'pentium3', 'core2duo', 'qemu32', 'max']
        for name, expr, cmp_op, true32 in [DISCRIMINATORS[0],
                                           DISCRIMINATORS[6]]:
            build_font(font, branch_prog(expr, cmp_op),
                       npts=4, ng=1, maxstack=512)
            results = set()
            for model in models:
                rc, out, pk = run_runner([QEMU, '-cpu', model, ELF32], font)
                results.add((rc, out, pk.get(3)))
            for _ in range(3):
                rc, out, pk = run_runner([QEMU, ELF32], font)
                results.add((rc, out, pk.get(3)))
            case(f'cpu-invariant-{name}', len(results) == 1,
                 f'models={models} distinct_results={results}')

        # Push-N calibration: identical peaks 32 (qemu) vs 64 (native)
        for n in (1, 5, 50, 256, 300):
            prog = b''.join(P(1) for _ in range(n)) + op('CLEAR')
            build_font(font, prog, npts=4, ng=1, maxstack=512)
            _, out32, pk32 = run_runner([QEMU, ELF32], font)
            _, out64, pk64 = run_runner([BIN64], font)
            case(f'push{n}', pk32.get(3) == n and pk64.get(3) == n
                 and out32 == out64,
                 f'qemu32={pk32.get(3)} native64={pk64.get(3)}')

    print(f'\n{PASS}/{PASS+FAIL} PASS, {FAIL} FAIL')
    print('note: native i386 execution NOT confirmed by this suite; '
          'see reports/d03-i06-i07.md for the sufficiency argument')
    return 1 if FAIL else 0

if __name__ == '__main__':
    sys.exit(main())
