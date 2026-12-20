#!/usr/bin/env python3
"""compiler52: K05 残FAIL縮小 (系統A)。

保持 FDEF ID の証明範囲拡大。実測 (是正前): 50+50 の計算で
ID 100 を定義する保持 FDEF が、fpgm=keep・宣言1では
maxFunctionDefs=51 のまま、保持 prep では宣言1のまま受理・
生成され、keep-append では BaseFDEF=51 で新規関数が保持
関数100へ衝突し得た。SWAP 後の ID 100 も 1 と数えられた。
逆に保持 prep/グリフの計算 ID は直前 PUSH でないため証明
不能とされ、衝突しない新規関数追加でも TH073 になった。
動的 ID (PUSH 5; MPPEM; FDEF) は下に残った 5 を ID と
誤認して宣言6になっていた。

是正は定数スタック模擬で証明できる ID だけを確定とする
ことである (定数演算・スタック操作・両枝一致の分岐合流・
FDEF/IDEF 本体セグメントを含む)。入口スタックは仮定せず
未知とし、呼出・同一セグメントのジャンプ・再定義 opcode
の実行で証明が切れる形、動的・範囲外 ID は証明不能のまま
残す。他コンポーネント/Payload の IDEF 再定義は実行順序で
遮断する (prep は fpgm の IDEF、グリフは全コンポーネント
の IDEF。グリフの IDEF は prep より後なので prep を遮断
しない)。keep-append で新規関数を足す場合、既存 fpgm に
証明不能 FDEF があれば BaseFDEF の衝突を証明できないため
TH073 とする (新規関数が無い場合の証明不能分は宣言不足の
まま残FAIL)。証明済み ID は証明不能 FDEF が混ざっても
宣言修復へ使う。宣言が実態以上の正常入力では生成バイト
不変 (分類不変形ハッシュで固定)。粗い旧走査が過大に数え
ていた形 (PUSH 1,100; SWAP; FDEF の ID 1 を 100 と数える
等) では宣言/BaseFDEF が正確値へ下がる。

残FAIL: 動的・範囲外・ジャンプ後・呼出越し・再定義 opcode
越しの保持 FDEF ID、新規関数が無い場合の証明不能 FDEF の
宣言不足、動的 IDEF 以後の復号、入口・呼出越し ZP/RP/loop
状態下の保持 Zone 0 参照、動的・負・65,535以上の保持点
番号/Storage/CVT 添字、警告付き保持ピーク、CVT 規範の
本文明記、注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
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
FDEF = bytes([0x2C, 0x2D])                 # FDEF ENDF (空本体)
ADD100 = PUSHB(50, 50) + bytes([0x60]) + FDEF
IDEF_ADD = PUSHB(0x60) + bytes([0x89, 0x21, 0x2D])   # ADD 再定義
IDEF_OTHER = PUSHB(0x01) + bytes([0x89, 0x21, 0x2D])  # SVTCA[1] 再定義
DYN_FDEF = bytes([0x4B]) + FDEF            # MPPEM FDEF ENDF


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path, prep_bc=None, fpgm_bc=None, glyph_bc=None,
               decl=1):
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
    f['maxp'].maxFunctionDefs = decl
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


def decl_of(f):
    return f['maxp'].maxFunctionDefs


def scan(bc, **kw):
    ids, error, _defined, _dynamic = mp._scan_fdef_ids(bc, **kw)
    return ids, error


def main() -> int:
    # --- 是正前の安全側でない既存受理・誤拒否の是正 ---
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep'},
                               fpgm_bc=ADD100)
    check('保持fpgm 50+50 FDEF100/宣言1 keep -> 101',
          ok and decl_of(f) == 101,
          f"({detail}, got={decl_of(f) if ok else None})")
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=ADD100)
    check('保持prep 50+50 FDEF100/宣言1 -> 101',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, glyph_bc=ADD100)
    check('保持glyph 50+50 FDEF100/宣言1 -> 101',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, f = modify_src(FN_SRC, prep_bc=ADD100)
    check('保持prep FDEF100 + 新規関数1件 -> 受理・101 (旧TH073)',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, f = modify_src(FN_SRC, glyph_bc=ADD100)
    check('保持glyph FDEF100 + 新規関数1件 -> 受理・101 (旧TH073)',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, f = modify_src(FN_SRC, {'fpgm': 'keep-append'},
                               fpgm_bc=ADD100)
    check('保持fpgm FDEF100 keep-append + 新規関数 -> Base101・102',
          ok and decl_of(f) == 102, f"({detail})")
    swap100 = PUSHB(100, 1) + bytes([0x23]) + FDEF
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep'},
                               fpgm_bc=swap100)
    check('保持fpgm PUSH100,1 SWAP FDEF100/宣言1 keep -> 101',
          ok and decl_of(f) == 101, f"({detail})")
    # 宣言が実態以上なら不変。粗い旧走査の過大計上は正確値へ。
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep'},
                               fpgm_bc=ADD100, decl=200)
    check('保持fpgm FDEF100/宣言200 keep -> 不変',
          ok and decl_of(f) == 200, f"({detail})")
    swap1 = PUSHB(1, 100) + bytes([0x23]) + FDEF
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep'},
                               fpgm_bc=swap1)
    check('保持fpgm PUSH1,100 SWAP FDEF1/宣言1 keep -> 2 (旧101)',
          ok and decl_of(f) == 2, f"({detail})")
    dyn_under = PUSHB(5) + bytes([0x4B]) + FDEF
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep'},
                               fpgm_bc=dyn_under)
    check('保持fpgm PUSH5 MPPEM FDEF (動的ID) keep -> 宣言1のまま残FAIL',
          ok and decl_of(f) == 1, f"({detail})")

    # --- 衝突ガード ---
    collide = PUSHB(0, 0) + bytes([0x60]) + FDEF
    ok, detail, _f = modify_src(FN_SRC, prep_bc=collide)
    check('保持prep 計算FDEF0 + 新規関数範囲[0,1) -> TH073',
          not ok and detail.startswith('TH073'), f"({detail})")
    ok, detail, _f = modify_src(FN_SRC, {'fpgm': 'keep-append'},
                                fpgm_bc=DYN_FDEF)
    check('保持fpgm 動的FDEF keep-append + 新規関数 -> TH073',
          not ok and detail.startswith('TH073'), f"({detail})")
    ok, detail, f = modify_src(GLYPH_SRC, {'fpgm': 'keep-append'},
                               fpgm_bc=DYN_FDEF)
    check('保持fpgm 動的FDEF keep-append 新規関数なし -> 受理・残FAIL',
          ok and decl_of(f) == 1, f"({detail})")
    mixed = ADD100 + DYN_FDEF
    ok, detail, f = modify_src(GLYPH_SRC, prep_bc=mixed)
    check('保持prep FDEF100+動的FDEF 新規関数なし -> 証明済み分で101',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, _f = modify_src(FN_SRC, prep_bc=mixed)
    check('保持prep FDEF100+動的FDEF + 新規関数 -> TH073',
          not ok and detail.startswith('TH073'), f"({detail})")

    # --- 他コンポーネント IDEF の遮断 (実行順序) ---
    ok, detail, _f = modify_src(FN_SRC, fpgm_bc=IDEF_ADD,
                                prep_bc=ADD100)
    check('保持fpgm IDEF(ADD) + 保持prep計算FDEF + 新規関数 -> TH073',
          not ok and detail.startswith('TH073'), f"({detail})")
    ok, detail, f = modify_src(FN_SRC, fpgm_bc=IDEF_OTHER,
                               prep_bc=ADD100)
    check('保持fpgm IDEF(無関係) + 保持prep計算FDEF -> 受理・101',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, f = modify_src(FN_SRC, glyph_bc=IDEF_ADD,
                               prep_bc=ADD100)
    check('保持glyph IDEF(ADD) は prep より後 -> 遮断せず受理・101',
          ok and decl_of(f) == 101, f"({detail})")
    ok, detail, _f = modify_src(FN_SRC, prep_bc=IDEF_ADD,
                                glyph_bc=ADD100)
    check('保持prep IDEF(ADD) + 保持glyph計算FDEF + 新規関数 -> TH073',
          not ok and detail.startswith('TH073'), f"({detail})")

    # --- 定数スタック模擬の証明範囲 (単体) ---
    forms = [
        ('ADD', ADD100, [100]),
        ('DUP ADD', PUSHB(50) + bytes([0x20, 0x60]) + FDEF, [100]),
        ('SUB', PUSHB(150, 50) + bytes([0x61]) + FDEF, [100]),
        ('MAX', PUSHB(100, 5) + bytes([0x8B]) + FDEF, [100]),
        ('MIN', PUSHB(100, 5) + bytes([0x8C]) + FDEF, [5]),
        ('ABS', PUSHW(-100) + bytes([0x64]) + FDEF, [100]),
        ('NEG', PUSHW(-100) + bytes([0x65]) + FDEF, [100]),
        ('MUL exact', PUSHB(100, 64) + bytes([0x63]) + FDEF, [100]),
        ('DIV exact', PUSHB(100, 64) + bytes([0x62]) + FDEF, [100]),
        ('FLOOR', PUSHW(100 * 64 + 32) + bytes([0x66]) + FDEF,
         [100 * 64]),
        ('CINDEX', PUSHB(100, 7, 2) + bytes([0x25]) + FDEF, [100]),
        ('MINDEX', PUSHB(100, 7, 2) + bytes([0x26]) + FDEF, [100]),
        ('ROLL', PUSHB(100, 5, 7) + bytes([0x8A]) + FDEF, [100]),
        ('IF両枝一致', PUSHB(1) + bytes([0x58]) + PUSHB(100)
         + bytes([0x1B]) + PUSHB(100) + bytes([0x59]) + FDEF, [100]),
        ('IF枝内FDEF', PUSHB(1) + bytes([0x58]) + ADD100
         + bytes([0x59]), [100]),
        ('入れ子FDEF', PUSHB(5) + bytes([0x2C]) + ADD100
         + bytes([0x2D]), [5, 100]),
        ('IDEF本体内FDEF', PUSHB(0x01) + bytes([0x89]) + ADD100
         + bytes([0x2D]), [100]),
        ('IDEF無関係後の計算FDEF', IDEF_OTHER + ADD100, [100]),
        ('CALL後PUSH FDEF', PUSHB(0) + bytes([0x2B]) + ADD100, [100]),
        ('FDEF本体内ジャンプ', PUSHB(5) + bytes([0x2C, 0xB0, 0, 0x1C,
                                                 0x2D]), [5]),
        ('複数FDEF', PUSHB(5) + FDEF + ADD100, [5, 100]),
    ]
    for label, bc, want in forms:
        ids, error = scan(bc)
        check(f'証明: {label} -> {want}',
              ids == want and error is None,
              f"(ids={ids}, error={error})")
    unproven = [
        ('動的ID MPPEM', DYN_FDEF),
        ('MUL非exact', PUSHB(100, 63) + bytes([0x63]) + FDEF),
        ('ODD由来', PUSHW(6400) + bytes([0x56]) + FDEF),
        ('IF片枝のみPUSH', PUSHB(1) + bytes([0x58]) + PUSHB(100)
         + bytes([0x59]) + FDEF),
        ('IF両枝不一致', PUSHB(1) + bytes([0x58]) + PUSHB(100)
         + bytes([0x1B]) + PUSHB(99) + bytes([0x59]) + FDEF),
        ('ジャンプ後FDEF', PUSHB(0, 0x1C)[:1] + PUSHB(0)
         + bytes([0x1C]) + ADD100),
        ('IDEF(ADD)後のADD計算', IDEF_ADD + ADD100),
        ('IDEF(IF)後のFDEF', PUSHB(0x58) + bytes([0x89, 0x21, 0x2D])
         + ADD100),
        ('負ID', PUSHW(-1) + FDEF),
        ('ID 65535', PUSHW(32767) + PUSHW(32767)
         + bytes([0x60]) + PUSHB(1) + bytes([0x60]) + FDEF),
        ('POP後FDEF', PUSHB(100) + bytes([0x21]) + FDEF),
        ('未閉FDEF', PUSHB(5) + bytes([0x2C, 0x01])),
        ('対応なしENDF', PUSHB(5) + FDEF + bytes([0x2D])),
    ]
    for label, bc in unproven:
        ids, error = scan(bc)
        check(f'証明不能: {label} -> error (残FAIL)',
              error is not None, f"(ids={ids}, error={error})")
    ids, error = scan(ADD100 + DYN_FDEF)
    check('証明済み+動的混在 -> ids保持・errorあり',
          ids == [100] and error is not None,
          f"(ids={ids}, error={error})")
    ids, error = scan(ADD100, blocked_ops=frozenset({0x60}))
    check('遮断opcode ADD使用 -> 証明不能',
          ids == [] and error is not None, f"(ids={ids})")
    ids, error = scan(PUSHB(100) + FDEF,
                      blocked_ops=frozenset({0x2C}))
    check('FDEF自体が再定義され得る -> IDなし・ENDF対応なしで証明不能',
          ids == [] and error is not None,
          f"(ids={ids}, error={error})")

    # --- 実フォント: 既存最大ID・証明が従来と一致 ---
    font = TTFont(DEJAVU)
    ids, error = scan(font['fpgm'].program.getBytecode())
    check('DejaVuSans fpgm 全FDEF証明・最大ID7 (従来値と一致)',
          error is None and max(ids, default=-1) == 7
          and mp.existing_max_fdef(font) == 7,
          f"(ids={ids}, error={error})")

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
