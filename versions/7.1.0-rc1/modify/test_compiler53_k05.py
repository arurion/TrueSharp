#!/usr/bin/env python3
"""compiler53: K05 残FAIL縮小 (系統A)。

保持コード定数資源走査 (_scan_constant_resources、compiler50/51)
の証明範囲が保持 FDEF ID 証明 (_scan_fdef_ids、compiler52) より
狭かった安全側でない既存受理の是正。実測 (是正前): exact
MUL/DIV・FLOOR/CEILING・比較/論理・NOT 由来、両枝一致・分岐前
PUSH 由来の Storage/CVT 添字・Zone 0 点番号が宣言へ反映されず、
PUSH 100,64; MUL; RS の保持 prep に maxStorage=1、両枝
PUSH 100 の RS に宣言1、MUL 由来 RCVT[100] に cvt 1件、
SZP2=0+MUL 由来 GC 点100 に maxTwilightPoints=0 のいずれも
受理・生成され宣言不足のまま出力された (ADD 由来の対照形は
101 へ上がっていた)。SZP/SLOOP/SRP 値・IDEF opcode も同じ
畳み込み不足で証明できず、計算で決まる IDEF opcode は動的
扱いで他命令列の Zone 0 計上を全面停止していた。

是正は畳み込み規則を _fold_binary/_fold_unary へ一本化して
両走査で共用し (規則乖離が根本原因)、資源走査の分岐合流で
状態に加えて stack も両枝一致分だけ保持することである。
MUL/DIV は数学的に exact な場合だけ畳み、ODD/EVEN・
ROUND/NROUND・非 exact MUL/DIV・動的値・両枝不一致・深さ
不一致合流は数えない。入口状態は仮定しない。宣言が実態
以上の正常入力では生成バイト不変 (分類不変形ハッシュと
DejaVu 要求量<=宣言で固定)。診断追加は無い。

残FAIL: 動的・負・65,535以上の保持点番号/Storage/CVT 添字、
非 exact MUL/DIV・ODD/EVEN・ROUND/NROUND 由来の添字・点番号、
両枝不一致・呼出・ジャンプ後に証明が切れる形、入口・呼出越し
ZP/RP/loop 状態下の保持 Zone 0 参照、動的 IDEF 以後の復号・
再定義 opcode 越しの添字・点番号、警告付き保持ピーク、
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
CVT_SRC = ('tokens { val W = 240.funits; } '
           'glyph("H") { VerticalPair.Leftmost.Width.'
           'ConstrainTo(Tokens.W); Baseline.AlignToGrid(); }')
PREP_VAR_SRC = ('prep { var q: int = 1; } '
                f'glyph("H") {{ compute {{ val x = q; }} {MALIGN} }}')

PUSHB = lambda *vs: bytes([0xB0 + len(vs) - 1]) + bytes(vs)  # noqa: E731
PUSHW = lambda v: bytes([0xB8]) + int(v).to_bytes(2, 'big', signed=True)  # noqa: E731
MUL100 = PUSHB(100, 64) + bytes([0x63])        # (100*64)/64 = 100
DIV100 = PUSHB(100, 64) + bytes([0x62])        # (100*64)/64 = 100
RS_MUL = MUL100 + bytes([0x43, 0x21])          # RS POP
RCVT_MUL = MUL100 + bytes([0x45, 0x21])        # RCVT POP
GC100 = PUSHB(0) + bytes([0x15]) + PUSHB(100) + bytes([0x46, 0x21])
GC_MUL = PUSHB(0) + bytes([0x15]) + MUL100 + bytes([0x46, 0x21])
IF_RS100 = (PUSHB(1) + bytes([0x58]) + PUSHB(100) + bytes([0x1B])
            + PUSHB(100) + bytes([0x59, 0x43, 0x21]))
IDEF_ADD_MUL = PUSHB(0x60, 64) + bytes([0x63, 0x89, 0x21, 0x2D])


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
    for label, kw in (('prep', dict(prep_bc=RS_MUL)),
                      ('glyph', dict(glyph_bc=RS_MUL)),
                      ('fpgm', dict(fpgm_bc=RS_MUL))):
        ok, detail, f = modify_src(GLYPH_SRC, maxStorage=1, **kw)
        check(f'保持{label} MUL由来RS[100]/宣言1 -> maxStorage=101',
              ok and f['maxp'].maxStorage == 101,
              f"({detail}, got={f['maxp'].maxStorage if ok else None})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=IF_RS100,
                               maxStorage=1)
    check('保持prep 両枝PUSH100 RS/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101, f"({detail})")
    pre_push = (PUSHB(100, 1) + bytes([0x58]) + PUSHB(7)
                + bytes([0x21, 0x1B]) + PUSHB(9)
                + bytes([0x21, 0x59, 0x43, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=pre_push,
                               maxStorage=1)
    check('保持prep 分岐前PUSH100 RS/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=RCVT_MUL, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep MUL由来RCVT[100]/cvt1件 -> 101件へ0パディング',
          ok and len(vals) == 101 and vals[0] == 7
          and vals[1:] == [0] * 100, f"({detail}, len={len(vals)})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=GC_MUL,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep SZP2=0 MUL由来GC点100/宣言0,1 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    szp_mul = (PUSHB(0, 64) + bytes([0x63, 0x15]) + PUSHB(100)
               + bytes([0x46, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=szp_mul,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep MUL由来SZP2=0 GC点100/宣言0,1 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    sloop_mul = (PUSHB(0) + bytes([0x13]) + PUSHB(2, 64)
                 + bytes([0x63, 0x17]) + PUSHB(100, 101)
                 + bytes([0x80]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=sloop_mul,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep MUL由来SLOOP=2 FLIPPT点100,101 -> 102,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (102, 2), f"({detail})")
    srp_mul = (PUSHB(0) + bytes([0x13]) + MUL100 + bytes([0x10])
               + PUSHB(5) + bytes([0xC0]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=srp_mul,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep MUL由来SRP0=100 MDRP間接参照 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")

    # --- 割当ベースも実態の後ろから (衝突回避) ---
    ok, detail, f = modify_src(PREP_VAR_SRC, prep_bc=RS_MUL,
                               maxStorage=1)
    check('保持MUL由来RS[100]+新規大域 -> maxStorage>=102',
          ok and f['maxp'].maxStorage >= 102,
          f"({detail}, got={f['maxp'].maxStorage if ok else None})")
    rcvt1_mul = PUSHB(1, 64) + bytes([0x63, 0x45, 0x21])
    ok, detail, f = modify_src(CVT_SRC, prep_bc=rcvt1_mul, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持MUL由来RCVT[1]+新規token -> tokenは添字2 (値は240)',
          ok and vals == [7, 0, 240], f"({detail}, vals={vals})")

    # --- 計算IDEF opcode の確定 (全面停止でなく当該opcode遮断) ---
    ok, detail, f = modify_src(GLYPH_SRC, fpgm_bc=IDEF_ADD_MUL,
                               prep_bc=GC100,
                               maxTwilightPoints=0, maxZones=1)
    check('保持fpgm MUL由来IDEF(ADD)+保持prep GC点100 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    gc_add = (PUSHB(0) + bytes([0x15]) + PUSHB(50, 50)
              + bytes([0x60, 0x46, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, fpgm_bc=IDEF_ADD_MUL,
                               prep_bc=gc_add,
                               maxTwilightPoints=0, maxZones=1)
    check('保持fpgm IDEF(ADD)+保持prep ADD由来GC点 -> 数えない (残FAIL)',
          ok and f['maxp'].maxTwilightPoints == 0, f"({detail})")

    # --- 宣言が実態以上なら不変 ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=RS_MUL,
                               maxStorage=200)
    check('保持MUL由来RS[100]/宣言200 -> maxStorage=200 不変',
          ok and f['maxp'].maxStorage == 200, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=GC_MUL,
                               maxTwilightPoints=200, maxZones=2)
    check('保持MUL由来GC点100/宣言200,2 -> 不変',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (200, 2), f"({detail})")

    # --- 上界だけ証明できる形 (compiler54 追随: 区間計上で
    # 宣言修復されるようになった。期待緩和ではなく計上強化) ---
    bounded = [
        ('非exact MUL RS (商範囲上界99)', PUSHB(100, 63)
         + bytes([0x63, 0x43, 0x21]), 100),
        ('ODD由来RS ([0,1])', PUSHW(6400) + bytes([0x56, 0x43, 0x21]),
         2),
        ('両枝不一致RS (合流上界100)', PUSHB(1) + bytes([0x58])
         + PUSHB(100) + bytes([0x1B]) + PUSHB(99)
         + bytes([0x59, 0x43, 0x21]), 101),
    ]
    for label, bc, want in bounded:
        ok, detail, f = modify_src(GLYPH_SRC, prep_bc=bc, maxStorage=1)
        check(f'保持prep {label}/宣言1 -> maxStorage={want} '
              f'(compiler54)',
              ok and f['maxp'].maxStorage == want, f"({detail})")
    # --- 証明できない形は従来どおり数えない (残FAIL) ---
    unproven = [
        ('動的RS (MPPEM)', bytes([0x4B, 0x43, 0x21])),
        ('ROUND由来RS', PUSHW(6400) + bytes([0x68, 0x43, 0x21])),
    ]
    for label, bc in unproven:
        ok, detail, f = modify_src(GLYPH_SRC, prep_bc=bc, maxStorage=1)
        check(f'保持prep {label}/宣言1 -> maxStorage=1 (残FAIL)',
              ok and f['maxp'].maxStorage == 1, f"({detail})")
    # compiler55 追随: 片枝のみPUSH RS は条件 PUSHB(1) が証明済み
    # 真のため then 枝が残り maxStorage=101 へ修復される。
    ok, detail, f = modify_src(
        GLYPH_SRC,
        prep_bc=PUSHB(1) + bytes([0x58]) + PUSHB(100)
        + bytes([0x59, 0x43, 0x21]), maxStorage=1)
    check('保持prep 証明済み真IF片枝PUSH RS/宣言1 -> 101 (compiler55)',
          ok and f['maxp'].maxStorage == 101, f"({detail})")

    # --- 定数畳み込み・分岐合流の証明範囲 (単体) ---
    forms = [
        ('MUL exact RS', RS_MUL, 101),
        ('DIV exact RS', DIV100 + bytes([0x43]), 101),
        ('FLOOR RS', PUSHW(100 * 64 + 32) + bytes([0x66, 0x43]), 6401),
        ('CEILING RS', PUSHW(99 * 64 + 32) + bytes([0x67, 0x43]), 6401),
        ('NOT RS', PUSHB(0) + bytes([0x5C, 0x43]), 2),
        ('LT RS', PUSHB(3, 5) + bytes([0x50, 0x43]), 2),
        ('GT RS', PUSHB(5, 3) + bytes([0x52, 0x43]), 2),
        ('EQ RS', PUSHB(100, 100) + bytes([0x54, 0x43]), 2),
        ('AND RS', PUSHB(1, 1) + bytes([0x5A, 0x43]), 2),
        ('OR RS', PUSHB(0, 1) + bytes([0x5B, 0x43]), 2),
        ('ADD RS (回帰)', PUSHB(50, 50) + bytes([0x60, 0x43]), 101),
        ('ABS RS (回帰)', PUSHW(-100) + bytes([0x64, 0x43]), 101),
        ('WS MUL添字', MUL100 + bytes([0x4B, 0x42]), 101),
        ('両枝一致RS', IF_RS100, 101),
        ('両枝計算一致RS (MUL/ADD)', PUSHB(1) + bytes([0x58]) + MUL100
         + bytes([0x1B]) + PUSHB(50, 50) + bytes([0x60, 0x59, 0x43]),
         101),
        ('分岐前PUSH RS', pre_push, 101),
        ('入れ子IF両枝一致RS', PUSHB(1) + bytes([0x58]) + PUSHB(1)
         + bytes([0x58]) + PUSHB(100) + bytes([0x1B]) + PUSHB(100)
         + bytes([0x59, 0x1B]) + PUSHB(100) + bytes([0x59, 0x43]),
         101),
        ('CALL後PUSH RS (回帰)', PUSHB(0) + bytes([0x2B])
         + PUSHB(100) + bytes([0x43]), 101),
    ]
    for label, bc, want in forms:
        got = scan(bc)[0]
        check(f'証明 storage: {label} -> {want}', got == want,
              f"(got={got})")
    cvt_forms = [
        ('RCVT MUL', RCVT_MUL, 101),
        ('WCVTP MUL添字', MUL100 + PUSHB(7) + bytes([0x44]), 101),
        ('MIAP MUL cvt', PUSHB(3) + MUL100 + bytes([0x3E]), 101),
        ('DELTAC MUL cvt', PUSHB(0x10) + MUL100 + PUSHB(1)
         + bytes([0x73]), 101),
        ('両枝一致RCVT', PUSHB(1) + bytes([0x58]) + PUSHB(100)
         + bytes([0x1B]) + PUSHB(100) + bytes([0x59, 0x45]), 101),
    ]
    for label, bc, want in cvt_forms:
        got = scan(bc)[1]
        check(f'証明 cvt: {label} -> {want}', got == want,
              f"(got={got})")
    twi_forms = [
        ('GC MUL点', GC_MUL, 101),
        ('両枝一致GC点', PUSHB(0) + bytes([0x15]) + PUSHB(1)
         + bytes([0x58]) + PUSHB(100) + bytes([0x1B]) + PUSHB(100)
         + bytes([0x59, 0x46]), 101),
        ('分岐前PUSH GC点', PUSHB(0) + bytes([0x15]) + PUSHB(100, 1)
         + bytes([0x58]) + PUSHB(7) + bytes([0x21, 0x1B]) + PUSHB(9)
         + bytes([0x21, 0x59, 0x46]), 101),
    ]
    for label, bc, want in twi_forms:
        got = scan(bc)[3]
        check(f'証明 twilight: {label} -> {want}', got == want,
              f"(got={got})")
    # compiler54 追随: 非exact MUL・ODD・両枝不一致は区間上界で
    # 数えられるようになったため zero_forms から外し、上界形は
    # test_compiler54_k05 で固定する。
    zero_forms = [
        ('DIV 0除算 RS', PUSHB(100, 0) + bytes([0x62, 0x43])),
        ('ROUND由来RS', PUSHW(6400) + bytes([0x68, 0x43])),
        # compiler55 追随: 深さ不一致合流RS は証明済み真IFのため
        # 数えられるようになり zero_forms から外した
        # (test_compiler55_k05 で固定)。
        ('片枝POP分岐前PUSH RS', PUSHB(100, 1)
         + bytes([0x58, 0x21, 0x59, 0x43])),
        ('呼出越しRS', MUL100 + PUSHB(0) + bytes([0x2B, 0x43])),
    ]
    for label, bc in zero_forms:
        got = scan(bc)[0]
        check(f'証明不能 storage: {label} -> 0 (残FAIL)', got == 0,
              f"(got={got})")
    # IDEF opcode の確定と FDEF ID 証明との規則一致 (共用ヘルパー)。
    _s, _c, idef_count, _t, defined, dynamic = scan(IDEF_ADD_MUL)
    check('IDEF MUL opcode -> defined={0x60}・dynamic=False・1件',
          idef_count == 1 and defined == frozenset({0x60})
          and not dynamic, f"(defined={defined}, dynamic={dynamic})")
    ids, error, _d, _dyn = mp._scan_fdef_ids(
        MUL100 + bytes([0x2C, 0x2D]))
    check('FDEF ID MUL由来 -> [100] (規則共用の回帰)',
          ids == [100] and error is None, f"(ids={ids}, error={error})")
    check('畳み込み: ADD int32溢れ -> None',
          mp._fold_binary(0x60, 2**31 - 1, 1) is None)
    check('畳み込み: CEILING溢れ域 -> None',
          mp._fold_unary(0x67, 2**31 - 1) is None)
    check('畳み込み: DIV 0除算 -> None',
          mp._fold_binary(0x62, 100, 0) is None)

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
