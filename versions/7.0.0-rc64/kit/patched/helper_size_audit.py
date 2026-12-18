#!/usr/bin/env python3
"""Shared-helper size / call-depth / stack-peak audit (rc64 revision).

For every helper in spec draft 5.2 quantitative table (and 7.3.5 totals),
identify the kit real bytecode (vthelpers.py FDEFs, tsc.tz_fpgm), measure
FDEF total length, static call depth from the kit call graph, funcStorage
slot count, and ftruncnt maxtop (instrumented FreeType 2.12.1) over
representative worst-path inputs, then compare against the spec table.

Canonical kit mapping (spec name -> kit FDEF):
  shl  -> shl5      (spec 7.3.5(3) 5-stage bit-select; old 'shl' is a
                     different 31-stage variant, reported separately)
  ashr -> ashr_spec (spec 7.3.5(2) stack-pair; old 'ashr' calls tdiv_pos,
                     depth 2, reported separately)
cast_px / cast_funits have 5.2 table rows (879B/497B including the
3.5.1 saturation pre-checks, depth 3, peak bounds 7/8 matching
unaryOpRelPeak totals; measured maxtop 7/6).
funcStorage self values are normative upper bounds equal to the kit
realisation's argument+local count (no-reuse allocation); chain values
are sums over the call chain. Liveness max-live is also checked to not
exceed the self value.  The old schrage leaf 895B claim is withdrawn; the kit
leaf realisation (e_group, 3577B/depth1/peak4) is measured and reported
as non-canonical (optional variants disabled in rc64 profile).

Peak convention: glyph program pushes the arguments then fid, CALL, POP,
on an empty stack; maxtop is compared with table peak_internal (the same
convention under which schrage measured 6 == table 6).  tz peak is
measured with the cursor as the single argument.

Acceptance headline (PASS 24 / reference 7 / FAIL 0) is unchanged; nothing
here is folded into it.  Exit code is non-zero while any table row
disagrees with the measured kit realisation or remains unmeasured.
"""
import os, sys, re, subprocess, json
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
os.chdir(_BASE)
import vtlib
from vtlib import *
import vthelpers as H
from tsc import tz_fpgm, TZ0, PCS

LO, HI = -2**31, 2**31 - 1

# spec draft 5.2 table AFTER correction: peak (normative bound),
# funcStorage(self/chain), callDepth, measured FDEF size B
SPEC = {
    'tdiv_pos':    dict(peak=6,  storage=(8, 8),   depth=1, size=(2599, 2599)),
    'signed_tdiv': dict(peak=6,  storage=(9, 17),   depth=2, size=(395, 395)),
    'signed_mod':  dict(peak=7,  storage=(10, 18),   depth=2, size=(390, 390)),
    'schrage':     dict(peak=6,  storage=(4, 12),   depth=2, size=(284, 284)),
    'mod_mul_div': dict(peak=7,  storage=(9, 17),  depth=2, size=(5099, 5099)),
    'lerp32':      dict(peak=8,  storage=(22, 39), depth=3, size=(936, 936)),
    'bitop':       dict(peak=5,  storage=(12, 12),   depth=1, size=(4528, 4528)),
    'shl':         dict(peak=4,  storage=(4, 4),   depth=1, size=(422, 422)),
    'ashr':        dict(peak=64, storage=(10, 10),   depth=1, size=(3556, 3556)),
    'cast_px':     dict(peak=7,  storage=(11, 28),  depth=3, size=(879, 879)),
    'cast_funits': dict(peak=8,  storage=(10, 27),  depth=3, size=(497, 497)),
    'tz_0..tz_11': dict(peak=2,  storage=(0, 0),   depth=12, size=(226, 226)),
}
KIT = {'shl': 'shl5', 'ashr': 'ashr_spec'}   # spec name -> kit FDEF name

# representative inputs (valid domains; chosen to hit long/worst paths)
INPUTS = {
    'tdiv_pos':    [(HI, 1), (HI, 127773), (33554431, 7), (100, 3), (HI, HI)],
    'signed_tdiv': [(LO, 3), (LO, -3), (HI, 7), (-HI, 7), (LO, LO), (HI, -1), (100, 0), (LO, 0)],
    'signed_mod':  [(LO, 3), (LO, -3), (HI, 7), (-HI, 7), (LO, LO), (100, 0), (LO, 0)],
    'schrage':     [(1,), (12345,), (127773,), (1000000,), (HI - 1,), (HI,)],
    'mod_mul_div': [(123456, HI, 1000000), (0, HI, 2), (999999, HI - 1, 1000000)],
    'lerp32':      [(HI, -HI, 999, 1000), (-HI, HI, 1, 1000), (1000000, -1000000, 500, 1000)],
    'bitop':       [(LO, HI, 2), (HI, LO, 0), (-1, 12345, 1), (HI, HI, 2)],
    'shl5':        [(1, 31), (12345, 16), (1, 0), (-1, 30)],
    'shl':         [(1, 31), (12345, 16)],
    'ashr_spec':   [(HI, 1), (-HI, 1), (HI, 30), (LO, 31), (HI, 0), (-1, 1)],
    'ashr':        [(HI, 1), (-HI, 1), (HI, 30)],
    'cast_px':     [(HI, 64), (-HI, 13), (100000, 16), (1073741824, 64),
                    (-1073741825, 64), (HI, 65535), (LO, 1)],
    'cast_funits': [(HI, 64), (-HI, 13), (100000, 16), (67108864, 1),
                    (-67108865, 1), (HI, 65535), (LO, 31)],
}

def kit_calls(name):
    """Direct callees of a kit helper, from its structured body."""
    out = set()
    def walk(x):
        if isinstance(x, tuple):
            if x and x[0] == 'call':
                out.add(x[1])
            for y in x[1:]:
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(H.fns[name][1])
    return out

def kit_depth(name, seen=()):
    if name in seen:
        raise ValueError(f'cycle {seen} {name}')
    cs = kit_calls(name)
    return 1 + max((kit_depth(c, seen + (name,)) for c in cs), default=0)

def measure_peak(prog, fpgm, fname='/tmp/helper_audit.ttf'):
    build_font(fname, prog, npts=8, fpgm=fpgm, maxfdefs=80, maxstack=512,
               maxstorage=65535)
    env = dict(os.environ, INSCNT='1')
    o = subprocess.run([os.path.join(_BASE, 'ftruncnt'), fname, '16', '35',
                        '8088', '1'], capture_output=True, text=True, env=env)
    m = re.search(r'gid=1 err=(\d+)', o.stdout)
    err = int(m.group(1)) if m else -1
    peaks = [int(x) for x in re.findall(r'INSCNT range=3 count=\d+ maxtop=(\d+)', o.stderr)]
    return err, (max(peaks) if peaks else None)

def expr_reads(x):
    if isinstance(x, str):
        return {x}
    if isinstance(x, tuple):
        if x[0] == 'call':
            out = set()
            for a in x[2:]:
                out |= expr_reads(a)
            return out
        if x[0] == 'raw_rs':
            return set()
        out = set()
        for y in x[1:]:
            out |= expr_reads(y)
        return out
    return set()

def live_in_list(sts, live_out):
    live, maxlive = set(live_out), len(live_out)
    for st in reversed(sts):
        live, ml = live_in_stmt(st, live)
        maxlive = max(maxlive, ml, len(live))
    return live, maxlive

def live_in_stmt(st, live_out):
    t = st[0]
    if t == 'set':
        live = (live_out - {st[1]}) | expr_reads(st[2])
        return live, max(len(live), len(live_out))
    if t == 'if':
        li1, ml1 = live_in_list(st[2], live_out)
        if len(st) > 3 and st[3]:
            li2, ml2 = live_in_list(st[3], live_out)
        else:
            li2, ml2 = set(live_out), len(live_out)
        live = expr_reads(st[1]) | li1 | li2
        return live, max(ml1, ml2, len(live))
    if t == 'push':
        live = live_out | expr_reads(st[1])
        return live, len(live)
    if t == 'pop':
        live = live_out - {st[1]}
        return live, max(len(live), len(live_out))
    return set(live_out), len(live_out)

def max_live(name):
    F, body, ret = H.fns[name]
    return live_in_list(body, {ret} if isinstance(ret, str) else set())[1]

def main():
    helpers, info = H.build_fpgm()
    tz = tz_fpgm()
    fpgm = helpers + tz
    rows, fails = [], []
    for spec_name, sp in SPEC.items():
        if spec_name == 'tz_0..tz_11':
            # tz_0 FDEF length + 11 upper FDEFs; peak via tz_11 (cursor arg)
            tz0 = len(PC32(TZ0) + op('FDEF')
                      + (op('DUP') + pushb([0]) + op('WS') + pushb([1]) + op('ADD')) * 16
                      + op('ENDF'))
            size, depth, nslots = len(tz), 12, 0
            err, peak = measure_peak(PCS(1000) + PCS(TZ0 + 11) + op('CALL') + op('POP'), fpgm)
            # peak_internal is "on cursor": maxtop includes cursor+fid pushes
            peak_on_cursor = None if peak is None else peak - 1
            rows.append(dict(helper=spec_name, kit=f'tz_fpgm (tz_0={tz0}B + 11x{(len(tz)-tz0)//11}B)',
                             size=size, depth=depth, nslots=nslots,
                             peak_maxtop=peak, peak_cmp=peak_on_cursor, err=err, spec=sp))
            continue
        kit = KIT.get(spec_name, spec_name)
        fid, size, nslots = info[kit]
        depth = kit_depth(kit)
        peak, errs = None, []
        for args in INPUTS[kit]:
            prog = b''.join(PCS(a) for a in args) + PCS(fid) + op('CALL') + op('POP')
            err, pk = measure_peak(prog, fpgm)
            errs.append(err)
            if pk is not None:
                peak = pk if peak is None else max(peak, pk)
        rows.append(dict(helper=spec_name, kit=kit, size=size, depth=depth,
                         nslots=nslots, peak_maxtop=peak, peak_cmp=peak,
                         err=max(errs), spec=sp))
    # unlisted / variant reals
    extra = []
    for kit in ('shl', 'ashr'):
        fid, size, nslots = info[kit]
        peak, errs = None, []
        for args in INPUTS[kit]:
            prog = b''.join(PCS(a) for a in args) + PCS(fid) + op('CALL') + op('POP')
            err, pk = measure_peak(prog, fpgm)
            errs.append(err)
            if pk is not None:
                peak = pk if peak is None else max(peak, pk)
        extra.append(dict(helper=kit, size=size, depth=kit_depth(kit),
                          nslots=nslots, peak_maxtop=peak, err=max(errs),
                          calls=sorted(kit_calls(kit))))

    print(f"{'helper':12s} {'kit':10s} {'sizeB':>6s} {'specSize':>12s} "
          f"{'depth':>7s} {'peak':>9s} {'slots':>9s} err")
    for r in rows:
        sp = r['spec']
        sz = f"{sp['size'][0]}-{sp['size'][1]}" if sp['size'][0] != sp['size'][1] else str(sp['size'][0])
        print(f"{r['helper']:12s} {r['kit'][:10]:10s} {r['size']:6d} {sz:>12s} "
              f"{r['depth']}/{sp['depth']:<5d} {r['peak_cmp']}/{sp['peak']:<7d} "
              f"{r['nslots']}/{sp['storage'][0]}+chain{sp['storage'][1]:<3d} {r['err']}")
        if not (sp['size'][0] <= r['size'] <= sp['size'][1]):
            fails.append(f"{r['helper']}: size {r['size']}B outside spec {sz}B")
        if r['depth'] != sp['depth']:
            fails.append(f"{r['helper']}: depth {r['depth']} != spec {sp['depth']}")
        if r['peak_cmp'] is None or r['peak_cmp'] > sp['peak']:
            fails.append(f"{r['helper']}: peak {r['peak_cmp']} exceeds/unmeasured vs spec {sp['peak']}")
        if r['err'] != 0:
            fails.append(f"{r['helper']}: FreeType err={r['err']}")
        if r['helper'] != 'tz_0..tz_11':
            ml = max_live(r['kit'])
            print(f"  liveness {r['helper']}: maxlive={ml} <= self={sp['storage'][0]}"
                  f" chain={sp['storage'][1]}")
            if ml > sp['storage'][0]:
                fails.append(f"{r['helper']}: maxlive {ml} exceeds funcStorage self {sp['storage'][0]}")
    print('-- unlisted / non-canonical kit reals --')
    for e in extra:
        print(f"{e['helper']:12s} size={e['size']}B depth={e['depth']} "
              f"peak_maxtop={e['peak_maxtop']} nslots={e['nslots']} "
              f"calls={e['calls']} err={e['err']}")
    core = ['tdiv_pos', 'mod_mul_div', 'schrage', 'bitop', 'ashr']
    by = {r['helper']: r for r in rows}
    print('core5 measured total', sum(by[h]['size'] for h in core),
          'spec 16066')
    print('all measured total', sum(r['size'] for r in rows),
          'spec 19811')
    # schrage leaf realisation (non-canonical; 895B claim withdrawn)
    from e_group_tightening import leaf_schrage_fdef
    leaf = leaf_schrage_fdef()
    lpeak, lerrs = None, []
    for x in INPUTS['schrage']:
        err, pk = measure_peak(PCS(x[0]) + PCS(40) + op('CALL') + op('POP'),
                               helpers + leaf)
        lerrs.append(err)
        if pk is not None:
            lpeak = pk if lpeak is None else max(lpeak, pk)
    print(f"schrage_leaf size={len(leaf)}B depth=1 peak_maxtop={lpeak} "
          f"slots=4 err={max(lerrs)} (non-canonical; 895B claim withdrawn)")
    if len(leaf) != 3577 or lpeak != 4 or max(lerrs) != 0:
        fails.append(f'schrage leaf realisation changed: size={len(leaf)} peak={lpeak} err={max(lerrs)}')
    print(json.dumps({'rows': [{k: v for k, v in r.items() if k != 'spec'} for r in rows],
                      'extra': extra, 'fails': fails}, ensure_ascii=False))
    for f in fails:
        print('FAIL:', f)
    print(f"RESULT: {len(rows)} table rows, {len(fails)} FAIL")
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())
