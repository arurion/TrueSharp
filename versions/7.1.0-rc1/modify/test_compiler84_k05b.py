#!/usr/bin/env python3
"""compiler84: K05 残FAIL修正 (系統B)。

候補は compiler83 残FAILの「保持命令列側の輪郭番号」
だった。実測では保持 prep の SHC 輪郭 0/1/100、保持
される非対象グリフの SHC 輪郭100、保持 fpgm の FDEF 内
SHC 輪郭100 がいずれも診断なく受理・出力されており、
安全側でない既存受理であることは確認できた。しかし
保持命令列は fullpath を通らず、走査は系統Aの
modify/modify_proto.py 側にあるため、本系統の編集範囲
(fullpath/生成系、modify_proto.py 不可触) では是正
できない。そこで同じ fullpath/生成系残FAIL
「入口スタック・入口 loop/深度に依存する raw」から
DEPTH の入口深度依存を選定した。

DEPTH は物理スタック深度を読む。従来 fullpath の asm
解析は文脈によらず追跡深度を正確値としており、fn 内
では呼出側の式オペランドがフレーム下に残るのに
DEPTH=0 と証明していた。実測では式呼出
(var x = 1 + 2 + f(); 呼出時深度2) の fn 内
DEPTH; SHC[0] が受理され、1輪郭グリフへ輪郭2の参照が
出力されていた。同様に DEPTH 由来の点番号・ゾーン
番号・CVT 添字・RP・loop/デルタ個数・CINDEX/MINDEX
添字が全て入口深度0前提で受理されていた。Modify の
keep-append でも、保持 prep/グリフが残余3を残す入力
で生成側 DEPTH; SHC / DEPTH; SZP1 が受理されていた
(GS_INIT は GS を戻すがスタックは消さない)。

是正は入口深度の証明可否を文脈別に分けるものである。
Standalone prep/グリフと Modify replace prep/グリフ
(VM 初期の空スタック) では従来どおり正確値、fn 入口
と Modify keep-append prep/グリフでは区間
[追跡深度, 未証明] とする (raw 列の compiler43 下界と
同一)。下流の区間証明がそのまま効き、輪郭は既存
TH108、点は TH025、ゾーンは TH109、CVT は TH105、
個数・添字は TH115 で止まる (新規診断コードなし)。
ブロック内で全経路 CLEAR を通過すればそのブロックの
残りでは正確値に戻る。先行ブロックの CLEAR を後続
ブロックへ引き継ぐ形は compiler90 で受理へ是正され、
本テストの期待も追随した (閉じた対象そのもの)。正常入力の生成バイトは不変で、
是正前実測ハッシュで固定する。

残FAIL: 保持命令列側の輪郭番号そのもの (系統A範囲)、
呼出箇所の深度集合を証明して fn 内 DEPTH 正確値を
通す形 (文呼出のみでも現行は TH108 等になる安全側
過剰拒否)、保持部残余が実際に0の keep-append で
DEPTH 正確値を通す形、twilight 頭打ち・保持側ゾーン
番号、空・複合グリフの展開後点数など compiler83
残FAILのうち本弾で触れていないもの。失敗は FAIL
明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables.ttProgram import Program  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def fn_asm(asm: str, call: str = 'var x: int = 1 + 2 + f();'):
    """fn 内 asm を式呼出する (呼出時スタック深度2)。"""
    return fullpath.compile_source(
        f'fpgm {{ fn f() -> int {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} return 0; }} }} '
        f'glyph("A") {{ compute {{ {call} }} {ALIGN} }}')


def main() -> int:
    # --- 是正前の受理形: fn 内 DEPTH の入口深度依存 ---
    # いずれも是正前は codes=[] で出力されていた (実測)。
    # 実行時は呼出側深度2が加わり、輪郭2・点2・ゾーン2・
    # CVT 2・RP2=2・loop 個数3等になる。
    for name, asm, want in [
            ('SHC 輪郭', 'DEPTH[]; SHC[0];', ['TH108']),
            ('MDAP 点', 'DEPTH[]; MDAP[0];', ['TH025']),
            ('SZP1 ゾーン', 'DEPTH[]; SZP1[];', ['TH109']),
            ('SHZ ゾーン', 'DEPTH[]; SHZ[0];', ['TH109']),
            ('RCVT CVT添字', 'DEPTH[]; RCVT[]; POP[];',
             ['TH105']),
            ('SRP2 後 SHP RP',
             'DEPTH[]; SRP2[]; PUSHB[0] 1; SLOOP[]; '
             'PUSHB[0] 0; SHP[0];', ['TH025']),
            ('SLOOP 個数',
             'PUSHB[0] 9; DEPTH[]; SLOOP[]; PUSHB[0] 0; '
             'SHP[1]; POP[];', ['TH115']),
            ('DELTAP 個数',
             'PUSHB[0] 0; PUSHB[0] 0; DEPTH[]; PUSHB[0] 1; '
             'SUB[]; DELTAP1[];', ['TH115']),
            ('CINDEX 添字',
             'PUSHB[0] 0; DEPTH[]; CINDEX[]; SHC[0]; POP[];',
             ['TH115']),
            ('MINDEX 添字',
             'PUSHB[0] 0; DEPTH[]; MINDEX[]; SHC[0];',
             ['TH115']),
            ('MIN(DEPTH,1) 輪郭',
             'DEPTH[]; PUSHB[0] 1; MIN[]; SHC[0];',
             ['TH108']),
            ('BYTE DEPTH;SHC', 'BYTE 0x24, 0x34;', ['TH108']),
            ('IF 片枝のみ CLEAR 後 DEPTH 輪郭',
             'PUSHB[0] 1; IF[]; CLEAR[]; EIF[]; DEPTH[]; '
             'SHC[0];', ['TH108']),
    ]:
        r = fn_asm(asm)
        check(f'fn入口深度不明: DEPTH {name} は {want[0]}',
              r.codes == want and not r.font_bytes,
              f"({r.codes})")

    # 文脈・合流: 呼出箇所や構造によらず fn 入口は不明。
    for name, src, want in [
            ('文呼出のみでも DEPTH 輪郭は TH108 (過剰拒否)',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SHC[0]; } } return 0; } } '
             f'glyph("A") {{ compute {{ f(); }} {ALIGN} }}',
             ['TH108']),
            ('入れ子呼出 g->f の DEPTH 輪郭は TH108',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SHC[0]; } } return 0; } '
             'fn g() -> int { return 1 + f(); } } '
             f'glyph("A") {{ compute {{ var x: int = g(); }} '
             f'{ALIGN} }}', ['TH108']),
            ('fn 内 while の DEPTH 輪郭は TH108',
             'fpgm { fn f() -> int { var i: int = 0; '
             'while (i < 2) { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SHC[0]; } } i = i + 1; } '
             'return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', ['TH108']),
            ('fn 内 if の DEPTH 輪郭は TH108',
             'fpgm { fn f() -> int { if (true) { '
             'unsafe(AllowStackGlitch) { asm { DEPTH[]; '
             'SHC[0]; } } } return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', ['TH108']),
            ('第1ブロック DEPTH SRP2・第2ブロック SHP は TH025',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SRP2[]; } } '
             'unsafe(AllowStackGlitch) { asm { PUSHB[0] 1; '
             'SLOOP[]; PUSHB[0] 0; SHP[0]; } } return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', ['TH025']),
    ]:
        r = fullpath.compile_source(src)
        check(f'文脈: {name}', r.codes == want
              and not r.font_bytes, f"({r.codes})")

    # --- 正常形: 区間証明できる DEPTH 使用は従来どおり ---
    for name, src, prefix in [
            ('fn MIN(DEPTH,0) 輪郭0',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; PUSHB[0] 0; MIN[]; SHC[0]; } } '
             'return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', 'e410591a4d41bf3f'),
            ('fn DEPTH>=0 個数1',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; PUSHB[0] 0; GTEQ[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1]; } } return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', 'f1cc5cf8b8f7f31d'),
            ('fn CLEAR 後 DEPTH 輪郭0',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { CLEAR[]; DEPTH[]; SHC[0]; } } '
             'return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', 'b82e5249674752dc'),
            ('先行 CLEAR ブロック後 DEPTH 輪郭0 '
             '(compiler90 で引き継ぎ受理)',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { CLEAR[]; } } unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SHC[0]; } } return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', 'b82e5249674752dc'),
            ('fn CLEAR 後 PUSH・DEPTH-1 輪郭0',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { CLEAR[]; PUSHB[0] 9; DEPTH[]; '
             'PUSHB[0] 1; SUB[]; SHC[0]; POP[]; } } '
             'return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', '0b0b94879f6458ee'),
            ('fn IF 両枝 CLEAR 後 DEPTH 輪郭0',
             'fpgm { fn f() -> int { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 1; IF[]; CLEAR[]; ELSE[]; '
             'CLEAR[]; EIF[]; DEPTH[]; SHC[0]; } } '
             'return 0; } } '
             f'glyph("A") {{ compute {{ var x: int = 1 + 2 '
             f'+ f(); }} {ALIGN} }}', 'b49cfa67631a7153'),
            ('glyph DEPTH 輪郭0 (入口深度証明あり)',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ DEPTH[]; SHC[0]; }} }} {ALIGN} }}',
             '29626ad42ba2f6b6'),
            ('glyph PUSH 後 DEPTH 個数1',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 9; DEPTH[]; SLOOP[]; '
             f'PUSHB[0] 0; SHP[1]; POP[]; }} }} {ALIGN} }}',
             '54a8bcd2652e1ffd'),
            ('prep DEPTH ゾーン0',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'DEPTH[]; SZP1[]; } } } '
             f'glyph("A") {{ {ALIGN} }}', 'e65458a3390c3038'),
            ('glyph while 内 DEPTH 輪郭0',
             'glyph("A") { compute { var i: int = 0; '
             'while (i < 2) { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SHC[0]; } } i = i + 1; } } '
             f'{ALIGN} }}', '4101dde2e8cbbff0'),
            ('死関数 DEPTH 輪郭 (出力なし・無診断)',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { DEPTH[]; SHC[0]; } } } } '
             f'glyph("A") {{ {ALIGN} }}', '9d2643200f39f2b7'),
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")

    # --- Modify 実経路: keep-append 残余と replace 入口 ---
    def modify(name, src, cfg, contaminate=None, want=None,
               prefix=None):
        code = None
        got = None
        with tempfile.TemporaryDirectory() as td:
            inp = DEJAVU
            out = str(Path(td) / 'o.ttf')
            if contaminate:
                inp = str(Path(td) / 'in.ttf')
                font = TTFont(DEJAVU)
                prog = Program()
                prog.fromAssembly(
                    ['PUSHB[ ]', '1', 'PUSHB[ ]', '2',
                     'PUSHB[ ]', '3'])
                if contaminate == 'prep':
                    font['prep'].program = prog
                else:
                    font['glyf']['H'].program = prog
                font.save(inp)
            try:
                srcmod.modify_source(inp, out, cfg, src)
                got = hashlib.sha256(
                    Path(out).read_bytes()).hexdigest()
            except Exception as e:  # noqa: BLE001
                code = getattr(e, 'code', None)
        if want is not None:
            check(f'Modify実経路: {name} は {want}',
                  code == want, f"({code})")
        elif prefix is not None:
            check(f'Modify実経路: {name}・出力バイト不変',
                  code is None and got is not None
                  and got.startswith(prefix),
                  f"({code}, {(got or '')[:12]}…)")
        else:
            check(f'Modify実経路: {name} は受理',
                  code is None and got is not None,
                  f"({code})")

    gsrc = (f'glyph("H") {{ unsafe(AllowStackGlitch) '
            f'{{ asm {{ DEPTH[]; SHC[0]; }} }} {MALIGN} }}')
    psrc = ('prep { unsafe(AllowStackGlitch) { asm { '
            'DEPTH[]; SZP1[]; } } } '
            + gsrc.replace('DEPTH[]; SHC[0];',
                           'PUSHB[0] 0; POP[];'))
    # 保持部が残余3を残す入力では実行時 DEPTH=3 になる形
    # (是正前は受理・出力されていた)。
    modify('glyph keep-append 保持残余3 DEPTH 輪郭', gsrc,
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep',
                           'glyph_instr': 'keep-append'}),
           contaminate='glyph', want='TH108')
    modify('prep keep-append 保持残余3 DEPTH ゾーン', psrc,
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep-append',
                           'glyph_instr': 'replace'}),
           contaminate='prep', want='TH109')
    # 保持部残余を証明できないため、残余0の入力でも
    # keep-append の DEPTH 正確値は通らない (過剰拒否)。
    modify('glyph keep-append DEPTH 輪郭 (残余未証明)',
           gsrc,
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep',
                           'glyph_instr': 'keep-append'}),
           want='TH108')
    modify('prep keep-append DEPTH ゾーン (残余未証明)',
           psrc,
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep-append',
                           'glyph_instr': 'replace'}),
           want='TH109')
    # replace 入口は空スタックが証明でき、従来どおり受理。
    modify('glyph replace/prep replace DEPTH 輪郭0', gsrc,
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'replace',
                           'glyph_instr': 'replace'}),
           prefix='6023f57d854091c2')
    modify('prep replace DEPTH ゾーン0', psrc,
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'replace',
                           'glyph_instr': 'replace'}),
           prefix='7bd4a77ed17c77ea')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
