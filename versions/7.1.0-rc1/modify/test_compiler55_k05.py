#!/usr/bin/env python3
"""compiler55: K05 残FAIL縮小 (系統A)。

保持コード資源走査 (_scan_constant_resources) と保持 FDEF ID
証明 (_scan_fdef_ids) へ、前方ジャンプ合流と証明済み条件分岐の
剪定を配線した。stackpeak (compiler45) はジャンプ CFG と証明済み
IF 剪定を持つ一方、保持2走査はジャンプで状態を全面未知化し
IF は両枝を常時合流していた規則乖離が根本原因である。実測
(是正前): サイズ条件で SZP2=1 復元を跳び越す保持 prep
(SZP2=0; PUSH off; MPPEM<12; JROT; SZP2=1; GC 点100) は
maxTwilightPoints=0・maxZones=1 のまま、ジャンプ前に積んだ
添字の RS[100] は maxStorage=1 のまま、条件ジャンプ後の
FDEF ID 100 は証明不能で宣言不足・keep-append の TH073 に
なり得て、証明済み真の IF の then 枝 ID 100 も両枝合流で
非単点となり証明できなかった。証明済み条件で跳ばない
JROF/JROT でも状態が未知化されていた。

是正は、単点オフセットの前方ジャンプ (オフセットはジャンプ
命令自体の pc 相対、stackpeak と同一規約) の着地で状態を
合流 (条件ジャンプ: 区間和集合・ZP 可能集合の和集合・
RP/loop 上界の最大) / 置換 (JMPR・証明済み条件で跳ぶ側だけ)
し、証明済み条件で跳ばないジャンプは状態を保ち、証明済み
条件の IF は到達不能枝を合流から外すことである。跳び越された
区間の資源計上は従来どおり線形走査分を残す (安全側の過大
計上)。構造 (FDEF/IDEF/IF 対応・defined 集合) を跨ぐ着地、
後方・非単点・範囲外オフセット、命令境界でない着地は
従来どおり数えない。入口状態・呼出越し状態は仮定せず、
診断追加は無い。宣言が実態以上の正常入力では生成バイト不変
(分類不変形ハッシュと DejaVu 要求量<=宣言で固定)。

残FAIL: 後方ジャンプ (ループ出口・2周目) 越しの状態、非単点・
動的・範囲外オフセットのジャンプ、命令境界でない着地、構造を
跨ぐ着地、呼出・再定義 opcode 越しの状態、入口・呼出越し
ZP/RP/loop/丸め状態、上界の証明できない動的添字・点番号、
ROUND/NROUND 自体由来、非単点 FDEF ID、警告付き保持ピーク、
CVT 規範の本文明記、注釈なし素通り (意図的維持)、
UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
GLYPH_SRC = f'glyph("H") {{ {MALIGN} }}'
FN_SRC = ('fpgm { fn f0() -> int { return 1; } } '
          f'glyph("H") {{ compute {{ val x = f0(); }} {MALIGN} }}')

PUSHB = lambda *vs: bytes([0xB0 + len(vs) - 1]) + bytes(vs)  # noqa: E731
PUSHW = lambda v: bytes([0xB8]) + int(v).to_bytes(2, 'big', signed=True)  # noqa: E731
SZP2_0 = PUSHB(0) + bytes([0x15])
SZP2_1 = PUSHB(1) + bytes([0x15])
GC100 = PUSHB(100) + bytes([0x46, 0x21])     # GC 点100; POP
COND = bytes([0x4B]) + PUSHB(12) + bytes([0x50])   # MPPEM < 12 (未知)
PUSH_POP = PUSHB(1) + bytes([0x21])


def jskip(pre, skip, tail, op=0x78, cond=COND):
    """pre; PUSH off; cond; JROT/JROF; skip; tail (着地は tail 先頭)。"""
    return pre + PUSHB(1 + len(skip)) + cond + bytes([op]) + skip + tail


def jmpr_skip(pre, skip, tail):
    return pre + PUSHB(1 + len(skip)) + bytes([0x1C]) + skip + tail


JROT_GC = jskip(SZP2_0, SZP2_1, GC100)
JMPR_GC = jmpr_skip(SZP2_0, SZP2_1, GC100)
JROT_RS = jskip(PUSHB(100), PUSH_POP, bytes([0x43, 0x21]))
JROT_FDEF = jskip(PUSHB(100), PUSH_POP, bytes([0x2C, 0x2D]))


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, prep_bc=None, fpgm_bc=None, glyph_bc=None,
               cvt=None, **maxp):
    fullfont.make(path, [('H', 0x48,
                          [[(100, 0), (100, 1400),
                            (900, 1400), (900, 0)]])], [1000])
    f = TTFont(path)
    for tag, bc in (('fpgm', fpgm_bc), ('prep', prep_bc)):
        if bc is not None:
            t = newTable(tag)
            pr = ttProgram.Program()
            pr.fromBytecode(bc)
            t.program = pr
            f[tag] = t
    if glyph_bc is not None:
        pr = ttProgram.Program()
        pr.fromBytecode(glyph_bc)
        f['glyf']['H'].program = pr
    if cvt is not None:
        t = newTable('cvt ')
        t.values = array('h', cvt)
        f['cvt '] = t
    for k, v in maxp.items():
        setattr(f['maxp'], k, v)
    f.save(path)


def modify_src(src, modes=None, **build_kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, **build_kw)
        try:
            srcmod.modify_source(
                base, out, mp.ModifyConfig(components=modes or {}), src)
        except Exception as e:  # noqa: BLE001
            return False, f"{getattr(e, 'code', type(e).__name__)}: {e}", None
        return True, '', TTFont(out)


def scan(bc, **kw):
    return mp._scan_constant_resources(bc, **kw)


def main() -> int:
    # --- 是正前の安全側でない既存受理の是正 (宣言修復) ---
    for label, kw in (('prep', dict(prep_bc=JROT_GC)),
                      ('glyph', dict(glyph_bc=JROT_GC)),
                      ('fpgm', dict(fpgm_bc=JROT_GC))):
        ok, detail, f = modify_src(GLYPH_SRC, maxTwilightPoints=0,
                                   maxZones=1, **kw)
        check(f'保持{label} JROT跳越SZP2復元+GC点100/宣言0,1 -> 101,2',
              ok and (f['maxp'].maxTwilightPoints,
                      f['maxp'].maxZones) == (101, 2),
              f"({detail}, got={f['maxp'].maxTwilightPoints if ok else None})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=JMPR_GC,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep JMPR跳越SZP2復元+GC点100/宣言0,1 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=JROT_RS, maxStorage=1)
    check('保持prep ジャンプ前PUSH100のRS/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101, f"({detail})")
    jrot_rcvt = jskip(PUSHB(100), PUSH_POP, bytes([0x45, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=jrot_rcvt, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep ジャンプ前PUSH100のRCVT/cvt1件 -> 101件へ0パディング',
          ok and len(vals) == 101 and vals[0] == 7
          and vals[1:] == [0] * 100, f"({detail}, len={len(vals)})")
    ok, detail, f = modify_src(GLYPH_SRC, fpgm_bc=JROT_FDEF,
                               maxFunctionDefs=1)
    check('保持fpgm 条件ジャンプ後FDEF ID100/宣言1 -> 101',
          ok and f['maxp'].maxFunctionDefs == 101,
          f"({detail}, got={f['maxp'].maxFunctionDefs if ok else None})")
    ok, detail, f = modify_src(FN_SRC, {'fpgm': 'keep-append'},
                               fpgm_bc=JROT_FDEF, maxFunctionDefs=1)
    check('保持fpgm 条件ジャンプ後FDEF100 keep-append+新規関数 -> 102',
          ok and f['maxp'].maxFunctionDefs == 102,
          f"({detail}, got={f['maxp'].maxFunctionDefs if ok else None})")
    proven_if_gc = (PUSHB(1) + bytes([0x58]) + SZP2_0 + bytes([0x1B])
                    + SZP2_1 + bytes([0x59]) + GC100)
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=proven_if_gc,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep 証明済み真IFのSZP2=0+GC点100/宣言0,1 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")

    # --- 宣言が実態以上なら不変 ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=JROT_GC,
                               maxTwilightPoints=200, maxZones=2)
    check('保持JROT GC点100/宣言200,2 -> 不変',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (200, 2), f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=JROT_RS, maxStorage=200)
    check('保持JROT RS[100]/宣言200 -> maxStorage=200 不変',
          ok and f['maxp'].maxStorage == 200, f"({detail})")

    # --- ジャンプ合流・証明済み条件の証明範囲 (単体) ---
    twi_forms = [
        ('JROT跳越SZP2=1 GC点100', JROT_GC, 101),
        ('JROF跳越SZP2=1 GC点100', jskip(SZP2_0, SZP2_1, GC100, 0x79), 101),
        ('JMPR跳越SZP2=1 GC点100', JMPR_GC, 101),
        ('証明済み跳JROF cond0', jskip(SZP2_0, SZP2_1, GC100, 0x79,
                                        PUSHB(0)), 101),
        ('証明済み跳JROT cond1', jskip(SZP2_0, SZP2_1, GC100, 0x78,
                                        PUSHB(1)), 101),
        ('証明済み不跳JROT cond0', SZP2_0 + PUSHB(5, 0) + bytes([0x78])
         + GC100, 101),
        ('証明済み不跳JROF cond1', SZP2_0 + PUSHB(5, 1) + bytes([0x79])
         + GC100, 101),
        ('区間cond[0,1] JROT', jskip(SZP2_0, SZP2_1, GC100, 0x78,
                                      PUSHW(6400) + bytes([0x56])), 101),
        ('区間cond下界1 JROT証明済み跳',
         jskip(SZP2_0, SZP2_1, GC100, 0x78,
               bytes([0x4B]) + PUSHB(1) + bytes([0x8B])), 101),
        ('区間cond単点0 JROF証明済み跳',
         jskip(SZP2_0, SZP2_1, GC100, 0x79,
               bytes([0x4B]) + PUSHB(0) + bytes([0x8C])), 101),
        ('深さ不一致合流でもZP和集合',
         jskip(SZP2_0, PUSHB(7), GC100), 101),
        ('入れ子JROT同一着地',
         SZP2_0 + PUSHB(11) + COND + bytes([0x78])
         + PUSHB(1 + 3) + COND + bytes([0x78]) + SZP2_1 + GC100, 101),
        ('FDEF本体内JROT',
         PUSHB(5) + bytes([0x2C]) + JROT_GC + bytes([0x2D]), 101),
        ('証明済み真IF SZP2=0/1', proven_if_gc, 101),
        ('証明済み偽IF SZP2=1/0',
         PUSHB(0) + bytes([0x58]) + SZP2_1 + bytes([0x1B]) + SZP2_0
         + bytes([0x59]) + GC100, 101),
        ('証明済み真IF ELSE無し',
         PUSHB(1) + bytes([0x58]) + SZP2_0 + bytes([0x59]) + GC100, 101),
        ('証明済み偽IF ELSE無し入口SZP2=0',
         SZP2_0 + PUSHB(0) + bytes([0x58]) + SZP2_1 + bytes([0x59])
         + GC100, 101),
    ]
    for label, bc, want in twi_forms:
        got = scan(bc)[3]
        check(f'証明 twilight: {label} -> {want}', got == want,
              f"(got={got})")
    # 証明済み真IFで else 側 SZP2=0 は到達不能なので数えない。
    got = scan(PUSHB(1) + bytes([0x58]) + SZP2_1 + bytes([0x1B])
               + SZP2_0 + bytes([0x59]) + GC100)[3]
    check('証明 twilight: 証明済み真IF else SZP2=0 -> 0 (過大計上なし)',
          got == 0, f"(got={got})")
    # 合流 stack は区間和集合 (跳側100・fall側99)。
    got = scan(jskip(PUSHB(100), bytes([0x21]) + PUSHB(99),
                     bytes([0x43, 0x21])))[0]
    check('証明 storage: 合流RS[100/99] -> 101', got == 101, f"(got={got})")
    # JMPR で跳び越された IDEF は定義されず defined に残らない。
    idef_add = PUSHB(0x60) + bytes([0x89, 0x21, 0x2D])
    res = scan(jmpr_skip(SZP2_0, idef_add, GC100))
    check('証明: JMPR跳越IDEF -> twilight101・defined空',
          res[3] == 101 and res[4] == frozenset(),
          f"(twilight={res[3]}, defined={res[4]})")

    # --- FDEF ID のジャンプ・証明済みIF ---
    fdef_forms = [
        ('条件ジャンプ後ID100', JROT_FDEF, [100], True),
        ('JMPR後ID100', jmpr_skip(PUSHB(100), PUSH_POP,
                                   bytes([0x2C, 0x2D])), [100], True),
        ('証明済み真IF then ID100',
         PUSHB(1) + bytes([0x58]) + PUSHB(100) + bytes([0x1B])
         + PUSHB(99) + bytes([0x59, 0x2C, 0x2D]), [100], True),
        ('証明済み偽IF else ID100',
         PUSHB(0) + bytes([0x58]) + PUSHB(99) + bytes([0x1B])
         + PUSHB(100) + bytes([0x59, 0x2C, 0x2D]), [100], True),
        ('証明済み偽IF ELSE無し入口ID100',
         PUSHB(100, 0) + bytes([0x58]) + PUSHB(99)
         + bytes([0x59, 0x2C, 0x2D]), [100], True),
        ('証明済み不跳JROF後ID100',
         PUSHB(100, 5, 1) + bytes([0x79, 0x2C, 0x2D]), [100], True),
        ('fallthrough側FDEF ID100',
         jskip(PUSHB(100), bytes([0x2C, 0x2D]), b''), [100], True),
        ('JMPR跳越FDEFは数えず後続ID101',
         jmpr_skip(b'', PUSHB(100) + bytes([0x2C, 0x2D]),
                   PUSHB(101) + bytes([0x2C, 0x2D])), [101], True),
    ]
    for label, bc, want_ids, ok_want in fdef_forms:
        ids, error, _d, _dyn = mp._scan_fdef_ids(bc)
        check(f'FDEF ID: {label} -> {want_ids}',
              ids == want_ids and (error is None) == ok_want,
              f"(ids={ids}, error={error})")

    # --- 証明できない形は従来どおり数えない (残FAIL) ---
    # 後方条件ジャンプ (ループ出口) 越しの GC。
    loop_body = PUSHB(1) + bytes([0x21])
    pc_jrot = len(SZP2_0) + len(loop_body) + 3 + len(COND)
    back = (SZP2_0 + loop_body + PUSHW(len(SZP2_0) - pc_jrot) + COND
            + bytes([0x78]) + GC100)
    # 構造 (EIF) を跨ぐ着地。
    cross_eif = (PUSHB(1) + bytes([0x58]) + SZP2_0 + PUSHB(6) + COND
                 + bytes([0x78, 0x1B]) + SZP2_1 + bytes([0x59]) + GC100)
    # 着地が PUSHW オペランド内 (境界でない)。
    mid_operand = (SZP2_0 + PUSHB(3) + COND + bytes([0x78])
                   + PUSHW(300) + SZP2_1 + GC100)
    unproven = [
        ('オフセット0 JMPR', SZP2_0 + PUSHB(0) + bytes([0x1C]) + GC100),
        ('動的オフセットJROT',
         SZP2_0 + bytes([0x4B]) + COND + bytes([0x78]) + GC100),
        ('区間オフセット[4,5] JROT',
         SZP2_0 + bytes([0x4B]) + PUSHB(5) + bytes([0x8C]) + PUSHB(4)
         + bytes([0x8B]) + COND + bytes([0x78]) + SZP2_1 + GC100),
        ('範囲外オフセットJMPR',
         SZP2_0 + PUSHB(100) + bytes([0x1C]) + GC100),
        ('後方条件ジャンプ出口GC', back),
        ('EIF跨ぎ着地GC', cross_eif),
        ('境界でない着地GC', mid_operand),
        ('呼出越しSZP2=0 GC',
         SZP2_0 + PUSHB(0) + bytes([0x2B]) + GC100),
    ]
    for label, bc in unproven:
        got = scan(bc)[3]
        check(f'証明不能 twilight: {label} -> 0 (残FAIL)', got == 0,
              f"(got={got})")
    ids, error, _d, _dyn = mp._scan_fdef_ids(
        PUSHB(100) + bytes([0x4B]) + COND + bytes([0x78, 0x2C, 0x2D]))
    check('FDEF ID: 動的オフセット後 -> 証明不能 (残FAIL)',
          ids == [] and error is not None, f"(ids={ids}, error={error})")

    # --- 実フォント: 要求量が宣言以下 (過大計上なし) ---
    font = TTFont(DEJAVU)
    modes = {c: 'keep-append'
             for c in ('fpgm', 'prep', 'cvt', 'glyph_instr', 'gasp')}
    s_req, c_req, _i, _p, t_req = \
        mp._retained_resource_requirements(font, modes)
    check('DejaVuSans 保持要求量<=宣言 (storage/cvt/twilight)',
          s_req <= font['maxp'].maxStorage
          and c_req <= len(font['cvt '].values)
          and t_req <= font['maxp'].maxTwilightPoints,
          f"(req=({s_req},{c_req},{t_req}), decl=({font['maxp'].maxStorage},"
          f"{len(font['cvt '].values)},{font['maxp'].maxTwilightPoints}))")

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone単独SHP1不変',
          r.codes == [] and got.startswith('a3b67c187929913b'),
          f"({r.codes}, {got[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got.startswith('53c105f0ba31503a'),
              f"({got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
