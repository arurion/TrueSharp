#!/usr/bin/env python3
"""compiler54: K05 残FAIL縮小 (系統A)。

保持コード資源走査 (_scan_constant_resources、compiler50/51/53)
と保持 FDEF ID 証明 (_scan_fdef_ids、compiler52) へ、生成側
asm/raw 解析 (compiler41-45) と同一規則の証明区間 [lo, hi] を
配線した。実測 (是正前): 上界だけ証明できる添字・点番号
(両枝不一致 100/99 の合流 RS、ODD 由来 RS、MIN(MPPEM,100) RS、
MIN(ROUND[0],100) RS、MAX(MIN(NROUND[0],100),0) RCVT、
非 exact MUL 商範囲 RS、両枝 SZP2=0/1・片枝のみ SZP2=0・
ODD 由来 SZP2 の GC 点100、単点 SLOOP の FLIPPT 点群、
未知 loop 消費後の FLIPPT、両枝 RP0=100/99 の MDRP 間接参照、
単点 IDEF opcode) はいずれも要求量0で、宣言不足・割当ベース
衝突・他命令列 Zone 0 計上の全面停止のまま受理・生成されて
いた。単点区間の FDEF ID (MAX(MIN(MPPEM,100),100)) も証明
できず宣言不足・keep-append の TH073 になり得た。

是正は両走査のスタック要素を証明区間とし (exact は単点区間)、
資源要求量は証明済み上界で数え、ID/opcode/個数等の確定が
要る箇所は単点区間だけを確定とすることである。ZP は明示
SZP* で証明できる可能集合、RP/loop は証明済み有限上界、
平坦丸めモード (列内 setter のみ) を追跡し、分岐合流は
区間和集合・可能集合の和集合・上界の最大とする。入口状態・
呼出/ジャンプ越し状態は仮定せず、ROUND/NROUND 自体・上界の
証明できない動的値・深さ不一致合流・非単点 FDEF ID は
数えない。宣言が実態以上の正常入力では生成バイト不変
(分類不変形ハッシュと DejaVu 要求量<=宣言で固定)。
診断追加は無い。

残FAIL: 上界の証明できない動的・負・65,535以上の保持点番号/
Storage/CVT 添字、ROUND/NROUND 自体由来、深さ不一致・呼出・
ジャンプ後に証明が切れる形、入口・呼出越し ZP/RP/loop/丸め
状態、動的 IDEF 以後の復号・再定義 opcode 越し、非単点・
動的・範囲外保持 FDEF ID、警告付き保持ピーク、CVT 規範の
本文明記、注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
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
import storage_plan as splan  # noqa: E402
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
# MIN(MPPEM, 100) / MAX(MIN(MPPEM, 100), 100) (=100 単点)
MIN_PP100 = bytes([0x4B]) + PUSHB(100) + bytes([0x8C])
CLAMP100 = MIN_PP100 + PUSHB(100) + bytes([0x8B])
BR_RS = (PUSHB(1) + bytes([0x58]) + PUSHB(100) + bytes([0x1B])
         + PUSHB(99) + bytes([0x59, 0x43, 0x21]))
GC100 = PUSHB(0) + bytes([0x15]) + PUSHB(100) + bytes([0x46, 0x21])
IDEF_ADD_CLAMP = (bytes([0x4B]) + PUSHB(0x60) + bytes([0x8C])
                  + PUSHB(0x60) + bytes([0x8B, 0x89, 0x21, 0x2D]))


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
    for label, kw in (('prep', dict(prep_bc=BR_RS)),
                      ('glyph', dict(glyph_bc=BR_RS)),
                      ('fpgm', dict(fpgm_bc=BR_RS))):
        ok, detail, f = modify_src(GLYPH_SRC, maxStorage=1, **kw)
        check(f'保持{label} 両枝不一致RS[100/99]/宣言1 -> 101',
              ok and f['maxp'].maxStorage == 101,
              f"({detail}, got={f['maxp'].maxStorage if ok else None})")
    ok, detail, f = modify_src(
        GLYPH_SRC, prep_bc=MIN_PP100 + bytes([0x43, 0x21]),
        maxStorage=1)
    check('保持prep MIN(MPPEM,100) RS/宣言1 -> maxStorage=101',
          ok and f['maxp'].maxStorage == 101, f"({detail})")
    rcvt_round = (PUSHW(6400) + bytes([0x68]) + PUSHB(100)
                  + bytes([0x8C, 0x45, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=rcvt_round, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持prep MIN(ROUND,100) RCVT/cvt1件 -> 101件へ0パディング',
          ok and len(vals) == 101 and vals[0] == 7
          and vals[1:] == [0] * 100, f"({detail}, len={len(vals)})")
    br_szp = (PUSHB(1) + bytes([0x58]) + PUSHB(0)
              + bytes([0x15, 0x1B]) + PUSHB(1)
              + bytes([0x15, 0x59]) + PUSHB(100) + bytes([0x46, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=br_szp,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep 両枝SZP2=0/1 GC点100/宣言0,1 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    loop_reset = PUSHB(0) + bytes([0x13, 0x80]) + PUSHB(100) \
        + bytes([0x80])
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=loop_reset,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep 未知loop消費後FLIPPT点100/宣言0,1 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    ok, detail, f = modify_src(
        GLYPH_SRC, fpgm_bc=CLAMP100 + bytes([0x2C, 0x2D]),
        maxFunctionDefs=1)
    check('保持fpgm 単点クランプFDEF ID100/宣言1 -> 101',
          ok and f['maxp'].maxFunctionDefs == 101,
          f"({detail}, got={f['maxp'].maxFunctionDefs if ok else None})")

    # --- 割当ベースも実態の後ろから (衝突回避) ---
    min_pp1_rs = bytes([0x4B]) + PUSHB(1) + bytes([0x8C, 0x43, 0x21])
    ok, detail, f = modify_src(PREP_VAR_SRC, prep_bc=min_pp1_rs,
                               maxStorage=1)
    check('保持MIN(MPPEM,1) RS+新規大域 -> maxStorage>=3',
          ok and f['maxp'].maxStorage >= 3,
          f"({detail}, got={f['maxp'].maxStorage if ok else None})")
    min_pp1_rcvt = bytes([0x4B]) + PUSHB(1) + bytes([0x8C, 0x45, 0x21])
    ok, detail, f = modify_src(CVT_SRC, prep_bc=min_pp1_rcvt, cvt=[7])
    vals = list(f['cvt '].values) if ok and 'cvt ' in f else []
    check('保持MIN(MPPEM,1) RCVT+新規token -> tokenは添字2 (値は240)',
          ok and vals == [7, 0, 240], f"({detail}, vals={vals})")

    # --- 単点IDEF opcode の確定 (全面停止でなく当該opcode遮断) ---
    ok, detail, f = modify_src(GLYPH_SRC, fpgm_bc=IDEF_ADD_CLAMP,
                               prep_bc=GC100,
                               maxTwilightPoints=0, maxZones=1)
    check('保持fpgm 単点IDEF(ADD)+保持prep GC点100 -> 101,2',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (101, 2), f"({detail})")
    gc_add = (PUSHB(0) + bytes([0x15]) + PUSHB(50, 50)
              + bytes([0x60, 0x46, 0x21]))
    ok, detail, f = modify_src(GLYPH_SRC, fpgm_bc=IDEF_ADD_CLAMP,
                               prep_bc=gc_add,
                               maxTwilightPoints=0, maxZones=1)
    check('保持fpgm IDEF(ADD)+保持prep ADD由来GC点 -> 数えない (残FAIL)',
          ok and f['maxp'].maxTwilightPoints == 0, f"({detail})")

    # --- 宣言が実態以上なら不変 ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=BR_RS,
                               maxStorage=200)
    check('保持両枝不一致RS/宣言200 -> maxStorage=200 不変',
          ok and f['maxp'].maxStorage == 200, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=br_szp,
                               maxTwilightPoints=200, maxZones=2)
    check('保持両枝SZP2 GC点100/宣言200,2 -> 不変',
          ok and (f['maxp'].maxTwilightPoints,
                  f['maxp'].maxZones) == (200, 2), f"({detail})")

    # --- 証明できない形は従来どおり数えない (残FAIL) ---
    unproven = [
        ('動的RS (MPPEM)', bytes([0x4B, 0x43, 0x21]), 'storage'),
        ('ROUND由来RS', PUSHW(6400) + bytes([0x68, 0x43, 0x21]),
         'storage'),
        ('NROUND由来RCVT', PUSHW(6400) + bytes([0x6C, 0x45, 0x21]),
         'cvt'),
        ('入口ZP GC点100', PUSHB(100) + bytes([0x46, 0x21]),
         'twilight'),
        ('呼出越しSZP2=0 GC点100',
         PUSHB(0) + bytes([0x15]) + PUSHB(0) + bytes([0x2B])
         + PUSHB(100) + bytes([0x46, 0x21]), 'twilight'),
        ('ジャンプ越しSZP2=0 GC点100',
         PUSHB(0) + bytes([0x15]) + PUSHB(0) + bytes([0x1C])
         + PUSHB(100) + bytes([0x46, 0x21]), 'twilight'),
        ('未知SZP2 (RS結果) GC点100',
         PUSHB(0) + bytes([0x43, 0x15]) + PUSHB(100)
         + bytes([0x46, 0x21]), 'twilight'),
        ('入口loop FLIPPT点100',
         PUSHB(0) + bytes([0x13]) + PUSHB(100) + bytes([0x80]),
         'twilight'),
        # compiler55 追随: 深さ不一致合流RS は条件 PUSHB(1) が
        # 証明済み真のため then 枝だけが残り storage_forms へ移管。
    ]
    idx = {'storage': 0, 'cvt': 1, 'twilight': 3}
    for label, bc, kind in unproven:
        got = scan(bc)[idx[kind]]
        check(f'証明不能 {kind}: {label} -> 0 (残FAIL)', got == 0,
              f"(got={got})")

    # --- 区間計上の証明範囲 (単体) ---
    storage_forms = [
        ('証明済み真IF深さ不一致RS (compiler55追随)',
         PUSHB(1) + bytes([0x58]) + PUSHB(100) + bytes([0x1B])
         + PUSHB(100, 7) + bytes([0x59, 0x43, 0x21]), 101),
        ('両枝不一致RS', BR_RS, 101),
        ('ODD RS', PUSHW(6400) + bytes([0x56, 0x43]), 2),
        ('EVEN RS', PUSHW(6400) + bytes([0x57, 0x43]), 2),
        ('MIN(MPPEM,100) RS', MIN_PP100 + bytes([0x43]), 101),
        ('MIN(ROUND,100) RS', rcvt_round[:-2] + bytes([0x43]), 101),
        ('非exact MUL RS (上界99)',
         PUSHB(100, 63) + bytes([0x63, 0x43]), 100),
        ('非exact DIV RS (上界99)',
         PUSHB(97, 63) + bytes([0x62, 0x43]), 100),
        ('ABSクランプ RS',
         bytes([0x4B]) + PUSHB(5) + bytes([0x8C, 0x64, 0x43]), 6),
        ('区間ADD RS',
         MIN_PP100 + PUSHB(5) + bytes([0x60, 0x43]), 106),
        ('比較区間 RS (MPPEM>=0)',
         bytes([0x4B]) + PUSHB(0) + bytes([0x53, 0x43]), 2),
        ('CINDEX有界k RS',
         PUSHB(100, 99) + PUSHB(1) + bytes([0x56])
         + PUSHB(1) + bytes([0x60, 0x25, 0x43]), 101),
        ('MIN(MPPEM,100) WS添字',
         MIN_PP100 + PUSHB(7) + bytes([0x42]), 101),
    ]
    for label, bc, want in storage_forms:
        got = scan(bc)[0]
        check(f'証明 storage: {label} -> {want}', got == want,
              f"(got={got})")
    cvt_forms = [
        ('両枝不一致RCVT',
         PUSHB(1) + bytes([0x58]) + PUSHB(100) + bytes([0x1B])
         + PUSHB(99) + bytes([0x59, 0x45]), 101),
        ('MIN(MPPEM,100) MIRP cvt',
         PUSHB(3) + MIN_PP100 + bytes([0xE0]), 101),
        ('単点件数DELTAC (クランプ1件)',
         PUSHB(0x10) + MIN_PP100 + bytes([0x4B]) + PUSHB(1)
         + bytes([0x8C]) + PUSHB(1) + bytes([0x8B, 0x73]), 101),
    ]
    for label, bc, want in cvt_forms:
        got = scan(bc)[1]
        check(f'証明 cvt: {label} -> {want}', got == want,
              f"(got={got})")
    twi_forms = [
        ('両枝SZP2=0/1 GC点100', br_szp, 101),
        ('片枝のみSZP2=0 GC点100',
         PUSHB(1) + bytes([0x58]) + PUSHB(0)
         + bytes([0x15, 0x59]) + PUSHB(100) + bytes([0x46]), 101),
        ('ODD由来SZP2 GC点100',
         PUSHW(6400) + bytes([0x56, 0x15]) + PUSHB(100)
         + bytes([0x46]), 101),
        ('RTG EVEN(1.0)=0 SZP2 GC点100',
         bytes([0x18]) + PUSHW(64) + bytes([0x57, 0x15])
         + PUSHB(100) + bytes([0x46]), 101),
        ('単点SLOOP FLIPPT点100,101',
         PUSHB(0) + bytes([0x13, 0x4B]) + PUSHB(2)
         + bytes([0x8C]) + PUSHB(2) + bytes([0x8B, 0x17])
         + PUSHB(100, 101) + bytes([0x80]), 102),
        ('loop上界SLOOP MIN(MPPEM,2) FLIPPT',
         PUSHB(0) + bytes([0x13, 0x4B]) + PUSHB(2)
         + bytes([0x8C, 0x17]) + PUSHB(100, 101) + bytes([0x80]),
         102),
        ('未知loop消費後FLIPPT点100', loop_reset, 101),
        ('両枝RP0=100/99 MDRP間接',
         PUSHB(0) + bytes([0x13]) + PUSHB(1) + bytes([0x58])
         + PUSHB(100) + bytes([0x1B]) + PUSHB(99)
         + bytes([0x59, 0x10]) + PUSHB(5) + bytes([0xC0]), 101),
        ('片枝のみSRP0=100 MDRP間接',
         PUSHB(0) + bytes([0x13]) + PUSHB(1) + bytes([0x58])
         + PUSHB(100) + bytes([0x10, 0x59]) + PUSHB(5)
         + bytes([0xC0]), 101),
        ('MIN(MPPEM,100) GC点',
         PUSHB(0) + bytes([0x15]) + MIN_PP100 + bytes([0x46]), 101),
        ('FLIPRG区間上端100',
         PUSHB(0) + bytes([0x13]) + PUSHB(0) + MIN_PP100
         + bytes([0x81]), 101),
        ('両枝loop上界合流FLIPPT',
         PUSHB(0) + bytes([0x13]) + PUSHB(1) + bytes([0x58])
         + PUSHB(2) + bytes([0x17, 0x1B]) + PUSHB(1)
         + bytes([0x17, 0x59]) + PUSHB(100, 101) + bytes([0x80]),
         102),
    ]
    for label, bc, want in twi_forms:
        got = scan(bc)[3]
        check(f'証明 twilight: {label} -> {want}', got == want,
              f"(got={got})")
    # RTG 下 ODD(1.0)=1 は SZP2=1 と証明でき過大計上しない。
    got = scan(bytes([0x18]) + PUSHW(64) + bytes([0x56, 0x15])
               + PUSHB(100) + bytes([0x46]))[3]
    check('証明 twilight: RTG ODD(1.0)=1 SZP2 GC点100 -> 0 (過大計上なし)',
          got == 0, f"(got={got})")
    # 呼出で丸めモードは切れる (ODD は [0,1] へ戻り計上する)。
    got = scan(bytes([0x18]) + PUSHB(0) + bytes([0x2B])
               + PUSHW(64) + bytes([0x56, 0x15])
               + PUSHB(100) + bytes([0x46]))[3]
    check('証明 twilight: RTG後CALL ODD SZP2 GC点100 -> 101',
          got == 101, f"(got={got})")

    # --- FDEF ID / IDEF opcode の単点区間確定 ---
    fdef_forms = [
        ('単点クランプID100', CLAMP100 + bytes([0x2C, 0x2D]),
         [100], True),
        ('ODDクランプ単点ID100',
         PUSHW(6400) + bytes([0x56]) + PUSHB(100) + bytes([0x8C])
         + PUSHB(100) + bytes([0x8B, 0x2C, 0x2D]), [100], True),
        ('RTG ODD(1.0) ID1',
         bytes([0x18]) + PUSHW(64) + bytes([0x56, 0x2C, 0x2D]),
         [1], True),
        # compiler55 追随: 条件 PUSHB(1) が証明済み真のため
        # then 枝 ID100 が単点として確定する (期待緩和ではない)。
        ('証明済み真IF両枝不一致ID100 (compiler55追随)',
         PUSHB(1) + bytes([0x58]) + PUSHB(100) + bytes([0x1B])
         + PUSHB(99) + bytes([0x59, 0x2C, 0x2D]), [100], True),
        ('非単点ODD ID (残FAIL)',
         PUSHW(6400) + bytes([0x56, 0x2C, 0x2D]), [], False),
        ('SROUND下ODD ID (残FAIL)',
         PUSHB(0) + bytes([0x76]) + PUSHW(64)
         + bytes([0x56, 0x2C, 0x2D]), [], False),
    ]
    for label, bc, want_ids, ok_want in fdef_forms:
        ids, error, _d, _dyn = mp._scan_fdef_ids(bc)
        check(f'FDEF ID: {label} -> {want_ids}',
              ids == want_ids and (error is None) == ok_want,
              f"(ids={ids}, error={error})")
    _s, _c, idef_count, _t, defined, dynamic = scan(IDEF_ADD_CLAMP)
    check('IDEF 単点クランプopcode -> defined={0x60}・dynamic=False',
          idef_count == 1 and defined == frozenset({0x60})
          and not dynamic, f"(defined={defined}, dynamic={dynamic})")

    # --- 区間規則の複写一致 (storage_plan と照合) ---
    ivs = [(None, None), (0, None), (None, 5), (-5, 5), (0, 1),
           (100, 100), (-100, -1), (2 ** 31 - 1, 2 ** 31 - 1),
           (-2 ** 31, -2 ** 31), (64, 127), (65, 128)]
    mismatch = []
    for opc in (0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x5A, 0x5B,
                0x60, 0x61, 0x62, 0x63, 0x8B, 0x8C):
        for x in ivs:
            for y in ivs:
                if mp._interval_fixed(opc, x, y) != \
                        splan._ml_interval_fixed(opc, x, y):
                    mismatch.append((opc, x, y))
    for opc in (0x56, 0x57, 0x5C, 0x64, 0x65, 0x66, 0x67):
        for x in ivs:
            for mode in (None, 'RTG', 'RTHG', 'RTDG', 'RUTG',
                         'RDTG', 'ROFF'):
                a = mp._interval_fixed(opc, x, round_mode=mode)
                b = splan._ml_interval_fixed(opc, x, round_mode=mode)
                # ABS/NEG の -2^31 単点だけ保持側が厳しい (未証明)。
                if opc in (0x64, 0x65) and x == (-2 ** 31, -2 ** 31):
                    if a != (None, None):
                        mismatch.append((opc, x, mode, a))
                    continue
                if a != b:
                    mismatch.append((opc, x, mode))
    check('区間規則: storage_plan 複写と一致 (ABS/NEG -2^31 除く)',
          not mismatch, f"(mismatch={mismatch[:3]})")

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
