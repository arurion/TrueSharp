#!/usr/bin/env python3
"""K08担当A: GA数値14行のうち4行の再現ドライバ (7.1.0-rc1 kit/patched)。

対象 (GA-readiness §2/§4対応表の数値):
  1. 7.3ヘルパ     13,004ケース = 6,502ケース x 2ビルド, seed 20261217, 厳密解と比較
  2. PushConst32   21境界値 x 2ビルド, 値一致 (バイト列同一性は主張しない)
  3. DELTAP1-3     12,288実行 + 127/128/254ペアバッチ
  4. cmap          境界32,751/8,188の±1 と 2,017 probe x 4条件 = 8,068照会

生成条件は追加監査ドライバ (audit-rc64-pre6/scripts/audit_helpers.py,
audit_deltap.py, audit_tables.py) の条件を本キット部品で再構成したもの。
fuzzhelpers.py はライブラリとしてのみ使い (import時seed 20261214固定の
全体randomには依存せず、局所 random.Random(20261217) で生成する)、
固定一時ファイル名 f_tmp.ttf を使う run_cases/run_font は使わず、
一意名の一時ファイルで自前実行する (並行作業との衝突回避)。

各節で seed・件数・分母・比較対象・除外を印字する。実測件数がGA数値と
一致しない場合はそのまま実測を印字し、失敗として非0終了する。
不一致・VMエラー・空結果も非0終了。GA/完了の宣言はしない。
"""
import sys
sys.dont_write_bytecode = True
import os, random, math, tempfile, time
from contextlib import contextmanager
from fractions import Fraction

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
import fuzzhelpers as F          # E (境界値集合) と FPGM のみ利用
import model as M                # 7.3擬似コードのPythonモデル (補助照合)
import vthelpers as H            # call_expr / FID
import vtlib
from vtlib import build_font, run, op, P, PC32, NOAUTO
import tsc                       # PCS (PushConst32 正規形)
import cmapspec
from mk import mkfont

LO, HI = -2**31, 2**31 - 1
BUILDS = ('ftrun', 'ftrun2121')          # 開発版 / FreeType 2.12.1
CMAP_BUILDS = ('ftcmap', 'ftcmap2121')


@contextmanager
def unique_ttf(tag):
    fd, path = tempfile.mkstemp(prefix='k08a-%s-' % tag, suffix='.ttf')
    os.close(fd)
    try:
        yield path
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def run_glyphs(path, binname, ppem=16, interp=35, flags=NOAUTO, gids=(1,)):
    vtlib.FTRUN = os.path.join(_BASE, binname)
    res, _stderr = run(path, ppem=ppem, interp=interp, flags=flags, gids=gids)
    return res


# ---------------------------------------------------------------- helpers
def gen_helper_cases():
    """seed 20261217。生成順序・内訳は追加監査ドライバと同一。"""
    rng = random.Random(20261217)
    E = F.E

    def rnd():
        return rng.choice(E) if rng.random() < .45 else rng.randint(LO, HI)

    cases = {}
    cases['tdiv_pos'] = [(u, v) for u in
                         [0, 1, 31, 32, 33, 33554431, 33554432, 33554433, 2**30, HI]
                         for v in [1, 2, 3, 31, 32, 33, 127773, 33554432, HI]]
    cases['tdiv_pos'] += [(rng.randint(0, HI), rng.randint(1, HI)) for _ in range(160)]
    cases['signed_tdiv'] = [(a, b) for a in E
                            for b in [LO, -32768, -2, -1, 1, 2, 3, 127773, HI]]
    cases['signed_tdiv'] += [(rnd(), rnd() or 1) for _ in range(160)]
    cases['signed_mod'] = [(a, b) for a in E
                           for b in [LO, -32768, -2, -1, 1, 2, 3, 127773, HI]]
    cases['signed_mod'] += [(rnd(), rnd() or 1) for _ in range(160)]
    mmd = []
    for k in [2, 3, 31, 32, 33, 127773, 2**30, HI]:
        for a in sorted({0, 1, k - 1, k // 2}):
            for w in [0, 1, 2, 31, 32, 33, 65535, 2**30, HI]:
                mmd.append((a, w, k))
    mmd += [(rng.randrange(k), rng.randint(0, HI), k)
            for k in [rng.randint(2, HI) for _ in range(120)]]
    cases['mod_mul_div'] = mmd
    lerp = []
    for D0, D1 in [(LO, HI), (HI, LO), (LO, LO), (HI, HI),
                   (0, HI), (LO, 0), (-1, 1), (1, -1)]:
        for k in [2, 3, 10, 127773, 2**30, HI]:
            for r in sorted({1, k - 1, k // 2}):
                lerp.append((D0, D1, r, k))
    lerp += [(rnd(), rnd(), rng.randrange(1, k), k)
             for k in [rng.randint(2, HI) for _ in range(140)]]
    cases['lerp32'] = lerp
    cases['schrage'] = ([(x,) for x in
                         [1, 2, 127772, 127773, 127774, 16807, 2**30, HI - 1, HI]]
                        + [(rng.randint(1, HI - 1),) for _ in range(120)])
    cases['bitop'] = [(a, b, o) for a in E
                      for b in [LO, -1, 0, 1, HI, 0x55555555] for o in range(3)]
    cases['bitop'] += [(rnd(), rnd(), rng.randrange(3)) for _ in range(120)]
    # shl: 厳密結果が int32 に収まる定義域のみ (範囲外は未定義として除外)
    shl = []
    for a in [LO, -2**30, -3, -2, -1, 0, 1, 2, 3, 2**30, HI]:
        for n in range(32):
            if LO <= a * (1 << n) <= HI:
                shl.append((a, n))
    shl += [(a, n) for a, n in
            [(rng.randint(-1000, 1000), rng.randrange(12)) for _ in range(80)]
            if LO <= a * (1 << n) <= HI]
    cases['shl'] = shl
    cases['shl5'] = list(shl)
    cases['ashr'] = [(a, n) for a in E for n in [0, 1, 2, 30, 31]]
    cases['ashr_spec'] = list(cases['ashr'])

    def rha(fr):  # round half away from zero (厳密有理数)
        return int(math.floor(abs(fr) + Fraction(1, 2))) * (1 if fr >= 0 else -1)

    # casts: 厳密結果が int32 に収まるもののみ (飽和域は本行の分母外)
    cp = []
    for f in E:
        for ppem in [1, 2, 8, 9, 16, 31, 32, 33, 64, 255, 256, 1024, 65535]:
            if LO <= rha(Fraction(f * ppem, 32)) <= HI:
                cp.append((f, ppem))
    cp += [(rng.randint(-10**7, 10**7), rng.randint(1, 512)) for _ in range(120)]
    cases['cast_px'] = cp
    cf = []
    for px in E:
        for ppem in [1, 2, 8, 9, 16, 31, 32, 33, 64, 255, 256, 1024, 65535]:
            if LO <= rha(Fraction(px * 32, ppem)) <= HI:
                cf.append((px, ppem))
    cf += [(rng.randint(-10**7, 10**7), rng.randint(1, 512)) for _ in range(120)]
    cases['cast_funits'] = cf
    return cases


def _trunc(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) or q == 0 else -q


def _rha(fr):
    return int(math.floor(abs(fr) + Fraction(1, 2))) * (1 if fr >= 0 else -1)


HELPER_REFS = {
    'tdiv_pos': lambda a: a[0] // a[1],
    'signed_tdiv': lambda a: HI if (a[0] == LO and a[1] == -1) else _trunc(a[0], a[1]),
    'signed_mod': lambda a: 0 if a[1] in (1, -1) else a[0] - _trunc(a[0], a[1]) * a[1],
    'mod_mul_div': lambda a: divmod(a[0] * a[1], a[2]),
    'lerp32': lambda a: _rha(Fraction((a[3] - a[2]) * a[0] + a[2] * a[1], a[3])),
    'schrage': lambda a: (16807 * a[0]) % (2**31 - 1) or (2**31 - 1),
    'bitop': lambda a: (lambda z: z - (1 << 32) if z >= 1 << 31 else z)(
        [(a[0] & 0xffffffff) & (a[1] & 0xffffffff),
         (a[0] & 0xffffffff) | (a[1] & 0xffffffff),
         (a[0] & 0xffffffff) ^ (a[1] & 0xffffffff)][a[2]]),
    'shl': lambda a: a[0] * (1 << a[1]),
    'shl5': lambda a: a[0] * (1 << a[1]),
    'ashr': lambda a: a[0] >> a[1],
    'ashr_spec': lambda a: a[0] >> a[1],
    'cast_px': lambda a: _rha(Fraction(a[0] * a[1], 32)),
    'cast_funits': lambda a: _rha(Fraction(a[0] * 32, a[1])),
}


def section_helpers():
    print('== 1. 7.3ヘルパ ==')
    print('条件: seed=20261217 (局所Random), 分母=ケース数x2ビルド(ftrun/ftrun2121), '
          '比較対象=整数・有理数の厳密解, ppem=16, interp=35, 8ケース/グリフ束ね')
    print('除外: shl/shl5とcast_*は厳密結果がint32内のもののみ; signed_tdiv/modは'
          '除数0を含まない; tdiv_posはu>=0,v>=1; mod_mul_divはa<k; lerp32は0<r<k; '
          'schrageは1<=X<=HI')
    cases = gen_helper_cases()
    total = failures = glyph_errors = 0
    for name, cs in cases.items():
        outs = 2 if name == 'mod_mul_div' else 1
        per = 8
        chunks = [cs[i:i + per] for i in range(0, len(cs), per)]
        progs = []
        for ch in chunks:
            g = op('SVTCA1')
            for i, a in enumerate(ch):
                g += P(i * outs) + H.call_expr(name, *a) + op('SHPIX')
                if outs == 2:
                    g += P(i * 2 + 1) + P(H.MMD_REM) + op('RS') + op('SHPIX')
            progs.append(g)
        with unique_ttf('helpers-' + name) as path:
            build_font(path, progs[0], npts=per * outs + 8, fpgm=F.FPGM,
                       ng=len(progs), maxfdefs=16, maxstack=256, maxstorage=256,
                       gprogs={i + 1: progs[i] for i in range(1, len(progs))})
            for b in BUILDS:
                r = run_glyphs(path, b, gids=list(range(1, len(progs) + 1)))
                bad = []
                errs = 0
                if len(r) != len(chunks):
                    errs += abs(len(r) - len(chunks))
                    failures += len(cs)
                    total += len(cs)
                    print('  %-12s %s cases=%d glyph_errors=%d mismatches=%d '
                          '(結果行数不一致 %d!=%d)' % (name, b, len(cs), errs,
                                                       len(cs), len(r), len(chunks)))
                    glyph_errors += errs
                    continue
                for ch, d in zip(chunks, r):
                    if not isinstance(d, dict) or d['err'] != 0:
                        errs += 1
                        bad += [(a, 'VMerr', HELPER_REFS[name](a)) for a in ch]
                        continue
                    xs = [p[0] for p in d['pts']]
                    for i, a in enumerate(ch):
                        got = xs[i * outs] if outs == 1 else (xs[i * 2], xs[i * 2 + 1])
                        exp = HELPER_REFS[name](a)
                        if got != exp:
                            bad.append((a, got, exp))
                total += len(cs)
                failures += len(bad)
                glyph_errors += errs
                print('  %-12s %-10s cases=%d glyph_errors=%d mismatches=%d %s'
                      % (name, b, len(cs), errs, len(bad), bad[:3] if bad else ''))
    # 補助: model.py を同ケースの一部で厳密解と比較 (GA分母外)
    model_checks = model_bad = 0
    model_fns = {'signed_tdiv': M.signed_tdiv, 'signed_mod': M.signed_mod,
                 'mod_mul_div': M.mod_mul_div, 'lerp32': M.lerp32,
                 'cast_px': M.cast_px, 'cast_funits': M.cast_funits}
    for name, fn in model_fns.items():
        for a in cases[name]:
            model_checks += 1
            try:
                if fn(*a) != HELPER_REFS[name](a):
                    model_bad += 1
            except Exception:
                model_bad += 1
    print('  補助 model.py vs 厳密解: checks=%d mismatches=%d (GA分母外)'
          % (model_checks, model_bad))
    print('  実測 total=%d (GA 13,004) failures=%d glyph_errors=%d'
          % (total, failures, glyph_errors))
    return total, 13004, failures + model_bad


# ---------------------------------------------------------------- PushConst32
PC32_VALS = [LO, LO + 1, -2147450880, -65537, -65536, -32769, -32768, -1, 0, 1,
             255, 256, 32767, 32768, 65534, 65535, 65536,
             2147450879, 2147450880, HI - 1, HI]


def section_pushconst32():
    print('== 2. PushConst32 ==')
    print('条件: seedなし(決定的21境界値), 分母=21値x2ビルド, '
          '比較対象=SHPIX変位として実機が受けた値そのもの, ppem=16, interp=35')
    print('除外: vtlib.PC32とtsc.PCSのバイト列同一性は主張しない (別途印字のみ)')
    print('  値: %s' % (PC32_VALS,))
    byte_eq = sum(1 for v in PC32_VALS if PC32(v) == tsc.PCS(v))
    byte_diff = [v for v in PC32_VALS if PC32(v) != tsc.PCS(v)]
    print('  バイト列 PC32==PCS: %d/%d, 不一致値=%s (長さは全値で一致=%s)'
          % (byte_eq, len(PC32_VALS), byte_diff,
             all(len(PC32(v)) == len(tsc.PCS(v)) for v in PC32_VALS)))
    total = failures = 0
    for label, enc in (('vtlib.PC32', PC32), ('tsc.PCS(補助)', tsc.PCS)):
        progs = []
        for i in range(0, len(PC32_VALS), 8):
            g = op('SVTCA1')
            for j, v in enumerate(PC32_VALS[i:i + 8]):
                g += P(j) + enc(v) + op('SHPIX')
            progs.append(g)
        with unique_ttf('pc32') as path:
            build_font(path, progs[0], npts=16, ng=len(progs),
                       gprogs={i + 1: progs[i] for i in range(1, len(progs))})
            for b in BUILDS:
                r = run_glyphs(path, b, gids=list(range(1, len(progs) + 1)))
                got, errs = [], []
                for d in r:
                    if isinstance(d, dict):
                        errs.append(d['err'])
                        got += [p[0] for p in d['pts'][:8]]
                    else:
                        errs.append('raw')
                got = got[:len(PC32_VALS)]
                bad = [(v, g) for v, g in zip(PC32_VALS, got) if v != g]
                nfail = len(bad) + sum(1 for e in errs if e != 0) \
                    + abs(len(got) - len(PC32_VALS))
                if label == 'vtlib.PC32':
                    total += len(PC32_VALS)
                    failures += nfail
                else:
                    failures += nfail  # 補助も失敗は全体失敗 (分母には入れない)
                print('  %-12s %-10s values=%d errs=%s mismatches=%d %s'
                      % (label, b, len(PC32_VALS), errs, len(bad), bad[:3]))
    print('  実測 total=%d (GA 21x2=42) failures=%d' % (total, failures))
    return total, 42, failures


# ---------------------------------------------------------------- DELTAP
def _deltap_prog(ppem, disp, axis, touch):
    # DELTAP1=0x5D (ppem9..24), DELTAP2=0x71 (+16), DELTAP3=0x72 (+32)
    band = 0 if ppem <= 24 else 1 if ppem <= 40 else 2
    opcode = [0x5D, 0x71, 0x72][band]
    arg = ((ppem - 9 - band * 16) << 4) | ((disp // 8) + 7 if disp > 0
                                           else (disp // 8) + 8)
    g = op('SVTCA1' if axis == 0 else 'SVTCA0')  # axis0=X, axis1=Y
    if touch:
        g += P(0) + bytes([0x2F])               # MDAP[1] point0
    g += P(arg) + P(0) + P(1) + bytes([opcode]) + op('IUP0') + op('IUP1')
    return g


def section_deltap():
    print('== 3. DELTAP1-3 ==')
    print('条件: seedなし(決定的), 分母=interp{35,40}x軸{X,Y}xTouch{有,無}'
          'xppem9..56(48)x変位-64..64/8刻み0除く(16)x2ビルド, '
          '比較対象=点0座標の期待値 (v40: X常時無視/Y未Touch無視/ Touch済Y適用)')
    print('除外: ppem帯域外(9未満・57以上)は符号化不能のため分母外; 変位0は分母外')
    disps = [d for d in range(-64, 65, 8) if d != 0]
    total = failures = 0
    for interp in (35, 40):
        for axis in (1, 0):
            for touch in (False, True):
                n = bad_n = 0
                bad = []
                for ppem in range(9, 57):
                    progs = [_deltap_prog(ppem, d, axis, touch) for d in disps]
                    with unique_ttf('deltap') as path:
                        build_font(path, progs[0], npts=4, ng=len(progs),
                                   gprogs={i + 1: progs[i]
                                           for i in range(1, len(progs))})
                        for b in BUILDS:
                            r = run_glyphs(path, b, ppem=ppem, interp=interp,
                                           flags=NOAUTO | 0x80,
                                           gids=list(range(1, len(progs) + 1)))
                            if len(r) != len(disps):
                                bad_n += len(disps)
                                n += len(disps)
                                bad.append((b, ppem, 'rows', len(r)))
                                continue
                            for disp, d in zip(disps, r):
                                n += 1
                                exp = [0, 0]
                                exp[axis] = 0 if (interp == 40 and
                                                  (axis == 0 or not touch)) else disp
                                got = list(d['pts'][0]) if (isinstance(d, dict)
                                                            and d['pts']) else None
                                if not isinstance(d, dict) or d['err'] or got != exp:
                                    bad_n += 1
                                    if len(bad) < 5:
                                        bad.append((b, ppem, disp,
                                                    d.get('err') if isinstance(d, dict) else d,
                                                    got, exp))
                total += n
                failures += bad_n
                print('  interp=%d axis=%s touch=%s executions=%d bad=%d %s'
                      % (interp, 'XY'[axis], touch, n, bad_n, bad[:3]))
    # ペアバッチ 127/128/254 (127ペア単位に分割, ppem=16, +8, X軸, interp=35)
    batch_exec = batch_pts = batch_bad = 0
    for npairs in (127, 128, 254):
        pts = [[(i * 10, 0) for i in range(npairs)]]
        g = op('SVTCA1')
        rem, start = npairs, 0
        while rem:
            k = min(127, rem)
            arg = ((16 - 9) << 4) | 8     # +8 (下位ニブル8 = +1/8px)
            for i in range(start, start + k):
                g += P(arg) + P(i)
            g += P(k) + bytes([0x5D])
            start += k
            rem -= k
        g += op('IUP0') + op('IUP1')
        with unique_ttf('deltap-batch') as path:
            mkfont(path, pts, g)
            for b in BUILDS:
                r = run_glyphs(path, b, ppem=16, interp=35,
                               flags=NOAUTO | 0x80, gids=(1,))
                d = r[0] if r else None
                ok = (isinstance(d, dict) and d['err'] == 0
                      and len(d['pts']) >= npairs
                      and all(p[0] == i * 5 + 8
                              for i, p in enumerate(d['pts'][:npairs])))
                batch_exec += 1
                batch_pts += npairs
                if not ok:
                    batch_bad += 1
                print('  batch pairs=%d %-10s err=%s all+8=%s npts=%d'
                      % (npairs, b,
                         d.get('err') if isinstance(d, dict) else d, ok,
                         len(d['pts']) if isinstance(d, dict) else 0))
    print('  実測 total=%d (GA 12,288) failures=%d; '
          'ペアバッチ executions=%d point_checks=%d bad=%d (GA分母外の追加)'
          % (total, failures, batch_exec, batch_pts, batch_bad))
    return total, 12288, failures + batch_bad


# ---------------------------------------------------------------- cmap
def section_cmap():
    print('== 4. cmap ==')
    print('条件: 境界は決定的; 照会はseed=20261217(局所Random)で生成したmapping, '
          '分母=2,017 probe x 4条件{(ftcmap,ftcmap2121)x(3,1)Fmt4,(3,10)Fmt12}, '
          '比較対象=mapping期待値 (Fmt4はcp>0xFFFEと0xFFFF番兵を0とする)')
    print('除外: 原本約12.7万参照は生成条件不明のため対象外')
    failures = 0
    # 境界: 配列ラン 32,751±1 / deltaセグメント 8,188±1
    boundary = []
    for n, exp_len in ((32750, 65532), (32751, 65534), (32752, None)):
        m = {0x100 + i: (i * 2) % 65536 for i in range(n)}  # 非定数delta・1ラン
        try:
            got = len(cmapspec.fmt4(m))
            ok = exp_len is not None and got == exp_len
            boundary.append(('array-run', n, got, exp_len, ok))
        except OverflowError as e:
            boundary.append(('array-run', n, 'OverflowError(%s)' % e, exp_len,
                             exp_len is None))
    for n, exp_len in ((8187, 65520), (8188, 65528), (8189, None)):
        m = {2 * i: 2 * i for i in range(n)}                # deltaセグメント群
        try:
            got = len(cmapspec.fmt4(m))
            ok = exp_len is not None and got == exp_len
            boundary.append(('delta-segs', n, got, exp_len, ok))
        except OverflowError as e:
            boundary.append(('delta-segs', n, 'OverflowError(%s)' % e, exp_len,
                             exp_len is None))
    for kind, n, got, exp_len, ok in boundary:
        print('  boundary %-10s n=%d len=%s expected=%s ok=%s'
              % (kind, n, got, exp_len, ok))
        if not ok:
            failures += 1
    # 照会
    rng = random.Random(20261217)
    mapping = {}
    for cp in [0, 1, 0x20, 0x41, 0x7f, 0x80, 0x800, 0xFFFD, 0xFFFE, 0xFFFF,
               0x10000, 0x10437, 0x10FFFF]:
        mapping[cp] = len(mapping) + 1
    for _ in range(2000):
        cp = rng.randrange(0, 0x110000)
        if cp not in mapping:
            mapping[cp] = len(mapping) + 1
    probe = sorted(mapping) + [2, 0x42, 0xFFFC, 0x10001, 0x10FFFE]
    print('  mapping entries=%d probe=%d' % (len(mapping), len(probe)))
    total = 0
    with unique_ttf('cmap') as path:
        cmapspec.make_font(path, mapping, max(mapping.values()) + 1)
        for binname in CMAP_BUILDS:
            for pl, en in ((3, 1), (3, 10)):
                got = cmapspec.lookup(binname, path, pl, en, probe)
                total += len(probe)
                if not isinstance(got, dict):
                    failures += len(probe)
                    print('  lookup %s (%d,%d) probes=%d ERROR %r'
                          % (binname, pl, en, len(probe), got))
                    continue
                exp = {cp: (mapping.get(cp, 0) if en == 10 or cp <= 0xFFFE else 0)
                       for cp in probe}
                bad = [(cp, got.get(cp), exp[cp]) for cp in probe
                       if got.get(cp) != exp[cp]]
                failures += len(bad)
                print('  lookup %-10s (%d,%d) probes=%d bad=%d %s'
                      % (binname, pl, en, len(probe), len(bad), bad[:5]))
    print('  実測 total=%d (GA 8,068) failures=%d (境界6件の失敗を含む)'
          % (total, failures))
    return total, 8068, failures


def main():
    t0 = time.time()
    sections = []
    for fn in (section_helpers, section_pushconst32, section_deltap, section_cmap):
        ts = time.time()
        total, target, failures = fn()
        dt = time.time() - ts
        ok = (total == target and total > 0 and failures == 0)
        sections.append(ok)
        print('  -> %s: 実測%d / GA%d, failures=%d, %.2fs'
              % ('PASS' if ok else 'FAIL', total, target, failures, dt))
    print('K08-A %s (%d/4節 PASS) total_time=%.2fs'
          % ('PASS' if all(sections) else 'FAIL', sum(sections), time.time() - t0))
    return 0 if all(sections) else 1


if __name__ == '__main__':
    sys.exit(main())
