#!/usr/bin/env python3
"""compiler51: K05 残FAIL縮小 (系統A)。

compiler50 で「保持 Zone 0 点の maxTwilightPoints 反映
(実測済み・未是正)」として残された安全側でない既存受理を
是正した。実測 (是正前): SZP2=0 + GC 点100 を含む保持
prep/glyph/fpgm に maxTwilightPoints=0・maxZones=1 でも
受理・生成され、宣言は 0/1 のまま出力された (VM が
twilight zone を確保しないまま Zone 0 点100を参照し得る)。
compiler48 maxZones・50 保持宣言整合と同形である。

是正は保持命令列内で証明できる範囲だけを数えることである:
明示 SZP* で該当 Zone レジスタが 0 と証明でき、点番号
(直接ポップ引数・定数 loop 点群・DELTAP・追跡中 RP
間接参照) が非負定数の場合だけ要求量へ算入し、出力
maxTwilightPoints を実態まで上げる (maxZones は既存連動で
2 になる)。入口 ZP/RP/loop は仮定せず未知とし、呼出・
ジャンプ・分岐合流で証明が切れる形、動的点番号、他
コンポーネント/Payload の IDEF で再定義され得る opcode は
数えない。宣言が実態以上の正常入力では生成バイト不変
(分類不変形ハッシュで固定)。診断追加は無い。

残FAIL: 入口/他コンポーネントから持ち越される ZP/RP/loop
状態下の Zone 0 参照、動的・負・65,535以上の点番号、
分岐合流・呼出・ジャンプ後に証明が切れる形、未知 loop の
点群、IDEF 再定義 opcode の使用箇所の復号、直接 Payload の
Zone 0 参照 (呼出側申告 max_twilight の範囲)、動的・負・
65,535以上の定数 Storage/CVT 添字、警告付き保持ピーク、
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

PUSHB = lambda *vs: bytes([0xB0 + len(vs) - 1]) + bytes(vs)  # noqa: E731
PUSHW = lambda v: bytes([0xB8]) + int(v).to_bytes(2, 'big', signed=True)  # noqa: E731
# SZP2=0; PUSH 100; GC[0]; POP
GC100 = PUSHB(0) + bytes([0x15]) + PUSHB(100) + bytes([0x46, 0x21])
IDEF_GC = PUSHB(0x46) + bytes([0x89, 0x21, 0x2D])  # GC を再定義
DYN_IDEF = bytes([0x4B, 0x89, 0x21, 0x2D])         # MPPEM IDEF POP ENDF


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


def modify_payload(modes, payload, **build_kw):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, **build_kw)
        try:
            mp.modify_file(base, out,
                           mp.ModifyConfig(components=modes or {}),
                           payload)
        except Exception as e:  # noqa: BLE001
            return False, f"{getattr(e, 'code', type(e).__name__)}: {e}", None
        return True, '', TTFont(out)


def twilight_of(f):
    return (f['maxp'].maxTwilightPoints, f['maxp'].maxZones)


def scan_twilight(bc):
    return mp._scan_constant_resources(bc)[3]


def main() -> int:
    # --- 保持 Zone 0 点が宣言を超える (是正前は 0/1 のまま) ---
    for label, kw in (('prep', dict(prep_bc=GC100)),
                      ('glyph', dict(glyph_bc=GC100)),
                      ('fpgm', dict(fpgm_bc=GC100))):
        ok, detail, f = modify_src(
            GLYPH_SRC, maxTwilightPoints=0, maxZones=1, **kw)
        check(f'保持{label} SZP2=0 GC点100/宣言0,1 -> 101,2',
              ok and twilight_of(f) == (101, 2),
              f"({detail}, got={twilight_of(f) if ok else None})")
    # 宣言が実態以上なら不変。
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=GC100,
                               maxTwilightPoints=200, maxZones=2)
    check('保持GC点100/宣言200,2 -> 不変',
          ok and twilight_of(f) == (200, 2), f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=GC100,
                               maxTwilightPoints=101, maxZones=2)
    check('保持GC点100/宣言101,2 -> 不変',
          ok and twilight_of(f) == (101, 2), f"({detail})")
    # 生成要求量 (Payload 申告) との大きい方。
    ok, detail, f = modify_payload(
        {}, mp.Payload(max_twilight=150), prep_bc=GC100,
        maxTwilightPoints=0, maxZones=1)
    check('保持101 + Payload申告150 -> 150,2',
          ok and twilight_of(f) == (150, 2), f"({detail})")
    ok, detail, f = modify_payload(
        {}, mp.Payload(max_twilight=50), prep_bc=GC100,
        maxTwilightPoints=0, maxZones=1)
    check('保持101 + Payload申告50 -> 101,2',
          ok and twilight_of(f) == (101, 2), f"({detail})")
    # 破棄される保持コードは数えない。
    ok, detail, f = modify_src(GLYPH_SRC, {'prep': 'replace'},
                               prep_bc=GC100,
                               maxTwilightPoints=0, maxZones=1)
    check('prep=replace で破棄されるGC点100 -> 0,1',
          ok and twilight_of(f) == (0, 1), f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, {'glyph_instr': 'replace'},
                               glyph_bc=GC100,
                               maxTwilightPoints=0, maxZones=1)
    check('glyph_instr=replace 対象の旧GC点100 -> 0,1',
          ok and twilight_of(f) == (0, 1), f"({detail})")

    # --- 証明できない形は数えない (残FAIL、過剰計上なし) ---
    no_szp = PUSHB(100) + bytes([0x46, 0x21])
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=no_szp,
                               maxTwilightPoints=0, maxZones=1)
    check('SZPなしGC点100 (入口未知) -> 0,1 (残FAIL)',
          ok and twilight_of(f) == (0, 1), f"({detail})")
    zp1 = PUSHB(1) + bytes([0x15]) + PUSHB(100) + bytes([0x46, 0x21])
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=zp1,
                               maxTwilightPoints=0, maxZones=1)
    check('SZP2=1 GC点100 -> 0,1',
          ok and twilight_of(f) == (0, 1), f"({detail})")
    overwrite = (PUSHB(0) + bytes([0x15]) + PUSHB(1) + bytes([0x15])
                 + PUSHB(100) + bytes([0x46, 0x21]))
    check('SZP2=0->1 上書き後GC点100 -> 要求0',
          scan_twilight(overwrite) == 0)
    dyn_szp = bytes([0x4B, 0x15]) + PUSHB(100) + bytes([0x46, 0x21])
    check('動的SZP2 (MPPEM) GC点100 -> 要求0 (残FAIL)',
          scan_twilight(dyn_szp) == 0)
    dyn_pt = PUSHB(0) + bytes([0x15, 0x4B, 0x46, 0x21])
    check('SZP2=0 動的点 (MPPEM) GC -> 要求0 (残FAIL)',
          scan_twilight(dyn_pt) == 0)
    neg_pt = PUSHB(0) + bytes([0x15]) + PUSHW(-5) + bytes([0x46, 0x21])
    check('SZP2=0 負点GC -> 要求0 (残FAIL)',
          scan_twilight(neg_pt) == 0)
    call_cut = (PUSHB(0) + bytes([0x15]) + PUSHB(0) + bytes([0x2B])
                + PUSHB(100) + bytes([0x46, 0x21]))
    check('SZP2=0 CALL後GC点100 -> 要求0 (証明切断)',
          scan_twilight(call_cut) == 0)
    unknown_loop = PUSHB(0) + bytes([0x15]) + PUSHB(100) + bytes([0x33])
    check('SZP2=0 未知loop SHP点100 -> 要求0 (残FAIL)',
          scan_twilight(unknown_loop) == 0)

    # --- 分岐・関数本体の状態追跡 ---
    both = (PUSHB(1) + bytes([0x58]) + PUSHB(0) + bytes([0x15, 0x1B])
            + PUSHB(0) + bytes([0x15, 0x59])
            + PUSHB(100) + bytes([0x46, 0x21]))
    check('IF両枝SZP2=0 合流後GC点100 -> 要求101',
          scan_twilight(both) == 101)
    one = (PUSHB(1) + bytes([0x58]) + PUSHB(0) + bytes([0x15, 0x59])
           + PUSHB(100) + bytes([0x46, 0x21]))
    # compiler54 追随: ZP可能集合の和集合合流で片枝のみの
    # SZP2=0 も計上されるようになった (期待緩和ではなく計上強化)。
    check('IF片枝のみSZP2=0 合流後GC点100 -> 要求101 (compiler54)',
          scan_twilight(one) == 101)
    inside = (PUSHB(1) + bytes([0x58]) + PUSHB(0) + bytes([0x15])
              + PUSHB(100) + bytes([0x46, 0x21, 0x59]))
    check('IF枝内SZP2=0 GC点100 -> 要求101',
          scan_twilight(inside) == 101)
    fdef_body = (PUSHB(0) + bytes([0x2C]) + GC100 + bytes([0x2D]))
    check('FDEF本体内SZP2=0 GC点100 -> 要求101',
          scan_twilight(fdef_body) == 101)
    fdef_restore = (PUSHB(0) + bytes([0x15]) + PUSHB(0) + bytes([0x2C])
                    + PUSHB(1) + bytes([0x15, 0x2D])
                    + PUSHB(100) + bytes([0x46, 0x21]))
    check('FDEF定義は外側ZP状態を変えない -> 要求101',
          scan_twilight(fdef_restore) == 101)

    # --- RP 間接参照・RP 更新 ---
    shc = (PUSHB(100) + bytes([0x11]) + PUSHB(0) + bytes([0x13])
           + PUSHB(0) + bytes([0x35]))  # SRP1=100 SZP0=0 SHC[1]
    check('SRP1=100 SZP0=0 SHC[1] -> 要求101',
          scan_twilight(shc) == 101)
    mdap_mdrp = (PUSHB(1) + bytes([0x13]) + PUSHB(100) + bytes([0x2E])
                 + PUSHB(0) + bytes([0x13]) + PUSHB(5) + bytes([0xC0]))
    check('MDAP点100でRP0更新後 SZP0=0 MDRP -> 要求101',
          scan_twilight(mdap_mdrp) == 101)

    # --- loop 点群・DELTAP・範囲 ---
    shp = (PUSHB(0) + bytes([0x15]) + PUSHB(2) + bytes([0x17])
           + PUSHB(100, 5) + bytes([0x33]))
    check('SZP2=0 SLOOP=2 SHP点100,5 -> 要求101',
          scan_twilight(shp) == 101)
    shpix = (PUSHB(0) + bytes([0x15]) + PUSHB(1) + bytes([0x17])
             + PUSHB(100, 64) + bytes([0x38]))
    check('SZP2=0 SLOOP=1 SHPIX点100変位64 -> 要求101',
          scan_twilight(shpix) == 101)
    deltap = (PUSHB(0) + bytes([0x13]) + PUSHB(0, 100, 1)
              + bytes([0x5D]))
    check('SZP0=0 DELTAP1点100 -> 要求101',
          scan_twilight(deltap) == 101)
    fliprg = PUSHB(0) + bytes([0x13]) + PUSHB(3, 100) + bytes([0x81])
    check('SZP0=0 FLIPRGON 3..100 -> 要求101',
          scan_twilight(fliprg) == 101)
    fliprg_rev = PUSHB(0) + bytes([0x13]) + PUSHB(100, 3) + bytes([0x81])
    check('SZP0=0 FLIPRGON 100..3 (空範囲) -> 要求0',
          scan_twilight(fliprg_rev) == 0)

    # --- 直接点参照の Zone 対応 (仕様5.2節3項) ---
    forms = [
        ('MDAP ZP0', PUSHB(0) + bytes([0x13]) + PUSHB(100)
         + bytes([0x2E])),
        ('MIAP ZP0', PUSHB(0) + bytes([0x13]) + PUSHB(100, 0)
         + bytes([0x3E])),
        ('UTP ZP0', PUSHB(0) + bytes([0x13]) + PUSHB(100)
         + bytes([0x29])),
        ('MDRP ZP1', PUSHB(0) + bytes([0x14]) + PUSHB(100)
         + bytes([0xC0])),
        ('MIRP ZP1', PUSHB(0) + bytes([0x14]) + PUSHB(100, 0)
         + bytes([0xE0])),
        ('MSIRP ZP1', PUSHB(0) + bytes([0x14]) + PUSHB(100, 0)
         + bytes([0x3A])),
        ('SCFS ZP2', PUSHB(0) + bytes([0x15]) + PUSHB(100, 0)
         + bytes([0x48])),
        ('ALIGNPTS 第1ポップZP0', PUSHB(0) + bytes([0x13])
         + PUSHB(5, 100) + bytes([0x27])),
        ('ALIGNPTS 第2ポップZP1', PUSHB(0) + bytes([0x14])
         + PUSHB(100, 5) + bytes([0x27])),
        ('MD 第2ポップZP0', PUSHB(0) + bytes([0x13])
         + PUSHB(100, 5) + bytes([0x49, 0x21])),
        ('SPVTL 第1ポップZP2', PUSHB(0) + bytes([0x15])
         + PUSHB(5, 100) + bytes([0x06])),
        ('ISECT 線分B ZP0', PUSHB(0) + bytes([0x13])
         + PUSHB(0, 0, 0, 0, 100) + bytes([0x0F])),
        ('SZPS=0 GC', PUSHB(0) + bytes([0x16]) + PUSHB(100)
         + bytes([0x46, 0x21])),
    ]
    for label, bc in forms:
        check(f'{label} 点100 -> 要求101',
              scan_twilight(bc) == 101,
              f"(got={scan_twilight(bc)})")
    cap = (PUSHB(0) + bytes([0x15]) + PUSHW(32767) + PUSHW(32767)
           + bytes([0x60, 0x46, 0x21]))
    check('SZP2=0 点65534 GC -> 要求65535',
          scan_twilight(cap) == 65535)

    # --- IDEF 再定義 opcode は数えない ---
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=IDEF_GC,
                               glyph_bc=GC100,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep IDEFでGC再定義 + 保持glyph GC点100 -> 0,1 (残FAIL)',
          ok and twilight_of(f) == (0, 1), f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=DYN_IDEF,
                               glyph_bc=GC100,
                               maxTwilightPoints=0, maxZones=1)
    check('保持prep 動的IDEF + 保持glyph GC点100 -> 0,1 (残FAIL)',
          ok and twilight_of(f) == (0, 1), f"({detail})")
    ok, detail, f = modify_payload(
        {'fpgm': 'replace'}, mp.Payload(fpgm=IDEF_GC),
        prep_bc=GC100, maxTwilightPoints=0, maxZones=1)
    check('Payload IDEFでGC再定義 + 保持prep GC点100 -> 0,1 (残FAIL)',
          ok and twilight_of(f) == (0, 1), f"({detail})")

    # --- 実フォント: 証明できる要求が宣言以下 (バイト不変側) ---
    font = TTFont(DEJAVU)
    modes = {c: 'keep-append'
             for c in ('fpgm', 'prep', 'cvt', 'glyph_instr', 'gasp')}
    req = mp._retained_resource_requirements(
        font, modes, targets=set())[4]
    check('DejaVuSans 保持Zone0要求 <= 宣言16',
          req <= font['maxp'].maxTwilightPoints,
          f"(req={req}, decl={font['maxp'].maxTwilightPoints})")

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
