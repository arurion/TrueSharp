#!/usr/bin/env python3
"""Regression: tsc.py must evaluate call arguments left-to-right (E08).

bump() increments tape[0] and returns it, so f(bump(),bump(),bump())
with f(a,b,c)=a*100+b*10+c yields 123 under L2R evaluation and 321
under the old reversed(args) evaluation.  Also checks pure multi-arg
binding and nested calls.  Runs on both FreeType builds.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
import vtlib
from vtlib import *
import vthelpers as H
from tsc import Comp, tz_fpgm

L = lambda v: ('lit', v)
V = lambda n: ('var', n)
BIN = lambda o, a, b: ('bin', o, a, b)
CALL = lambda n, *a: ('call', n, list(a))

fns = {
    'bump': {'params': [], 'body': [
        ('twrite', 't', L(0), BIN('+', ('tread', 't', L(0)), L(1))),
        ('return', ('tread', 't', L(0)))]},
    'f': {'params': ['a', 'b', 'c'], 'body': [
        ('return', BIN('+', BIN('+', BIN('*', V('a'), L(100)),
                                BIN('*', V('b'), L(10))), V('c')))]},
    'g': {'params': ['x', 'y'], 'body': [
        ('return', BIN('-', V('x'), V('y')))]},
}

def build(main):
    comp = Comp(fns)
    comp.tapes['t'] = (100, 4)          # tape[0] = slot 100
    helpers, _ = H.build_fpgm()
    fpgm = helpers + tz_fpgm() + b''.join(comp.compile_fn(n) for n in fns)
    init = [('twrite', 't', L(0), L(0))]
    return comp.compile_main(init + main, 'res'), fpgm

CASES = [
    # side-effecting args: L2R -> a=1,b=2,c=3 -> 123 (old R2L -> 321)
    ([('decl', 'res', CALL('f', CALL('bump'), CALL('bump'), CALL('bump')))], 123),
    # pure args still bind in order
    ([('decl', 'res', CALL('f', L(4), L(5), L(6)))], 456),
    # nested call in a preceding (spilled) arg + side effect in last arg:
    # g(bump(),1)=0 spilled, then bump()=2 -> f(0, 2, bump()=3) = 23
    ([('decl', 'res', CALL('f', CALL('g', CALL('bump'), L(1)),
                           CALL('bump'), CALL('bump')))], 23),
    # two-arg subtraction binding
    ([('decl', 'res', CALL('g', L(10), L(3)))], 7),
]

def main():
    progs, fpgm = [], None
    for main_stmts, _ in CASES:
        code, fpgm = build(main_stmts)
        progs.append(code)
    ng = len(progs)
    build_font('t_argorder.ttf', progs[0], npts=40, ng=ng, fpgm=fpgm,
               maxfdefs=80, maxstack=256, maxstorage=20000,
               gprogs={i + 1: progs[i] for i in range(ng)})
    ok = True
    for b in ('ftrun', 'ftrun2121'):
        vtlib.FTRUN = './' + b
        r, _ = vtlib.run('t_argorder.ttf', ppem=16, interp=35,
                         flags=(0x8000 | 0x8) | 0x80,
                         gids=list(range(1, ng + 1)))
        got = [d['pts'][0][0] for d in r]
        exp = [e for _, e in CASES]
        errs = [d['err'] for d in r]
        good = got == exp and all(e == 0 for e in errs)
        ok &= good
        print(f"{b}: got={got} exp={exp} err={errs} {'PASS' if good else 'FAIL'}")
    print(f"tsc arg order: {'PASS' if ok else 'FAIL'} ({len(CASES)} cases x 2 builds)")
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
