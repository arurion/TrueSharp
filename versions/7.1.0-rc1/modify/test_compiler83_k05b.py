#!/usr/bin/env python3
"""compiler83: K05 残FAIL修正 (系統B)。

対象は compiler82 統合報告の残FAIL候補のうち
「入口RP未知のゾーン1参照のうち過剰拒否にならない
範囲」である。候補を実測比較した: 保持命令列側の
輪郭番号・twilight 頭打ち・保持側ゾーン番号は
Modify が入力フォント既存命令列を保持する形で編集
範囲 (fullpath系) の外にあり、空・複合グリフの
展開後点数は現行でも TH069 が先に立ち安全側でない
受理はない (過剰拒否の側)。入口RP未知は入口状態の
証明可否で分かれる。入口状態を証明できる文脈
(Standalone、Modify keep-append グリフの GS_INIT、
replace グリフ上の証明済み prep 出口) では入口RPは
生成フェーズが設定した当該グリフの有効点か初期値0
であり、compiler82 のとおり診断しない (先行 prep の
SRP2=100 も prep 末尾復元で戻る)。一方、入口状態を
証明できないグリフ文脈 (保持 prep 上の replace
グリフ、生成 prep が空の keep-append prep 上の
replace グリフ) では GS_INIT も復元も介在せず、保持
prep が RP0/RP1/RP2 を任意の値に残し得る。実測では
保持 prep に SRP0/SRP1/SRP2=100 を置いた入力で、
SLOOP+SZP1 後の SHP[0]、SZP0=1 後の MDRP、SHC/SHZ
等の入口RP間接参照が全て診断なく受理・出力され、
幾何なし (IgnoreDof) グリフでは RP2=100 のまま
16点グリフ H の SHP[0] が出力されていた。

是正は入口RP成分の来歴を分けるものである。証明済み
入口の入口値は従来どおり None、証明できないグリフ
入口の入口値は entry-unknown マーカーとし、設定値
との合流 (片枝のみの SRP、条件付き復元、言語 if
片枝、while 初回) でも 'unknown' 入口枝として保持
する。ゾーンレジスタが1と証明できる間接参照
(SHP/IP/ALIGNRP の RP0/RP1/RP2、MDRP/MIRP/MSIRP の
RP0、SHC/SHZ の RP1/RP2) がその入口値を読む場合は、
プログラム内で証明可能な値へ設定し直していない
限り、既存のインデックス範囲外診断 TH025 で止める
(新規診断コードなし)。ゾーン未知・ゾーン0では
従来どおり TH109、loop 未知・漏れブロックでは
従来どおり TH115 が先に立ち、静的禁止 RS の TH116
が優先する。証明できない prep/fn 入口は対象外と
する (Modify prep keep のソース prep は出力されず
TH073、生成 fn 入口は常に復元するため)。正常入力の
生成バイトは不変で、是正前実測ハッシュで固定する。

残FAIL: 証明済み入口の入口RPの正確な値 (有効点で
あることだけに依る)、証明できない prep/fn 入口、
Phase 1/2 幾何が Phase 3 前に RP を上書きする形の
モデル化 (幾何が全 RP を戻す形でも asm 内で設定
し直さなければ TH025 になる安全側過剰拒否)、
状態追跡が未知へ落ちる遷移越しの入口値、空・複合
グリフの展開後点数、保持命令列側の輪郭番号・
twilight 頭打ち・保持側ゾーン番号など compiler82
残FAILのうち本弾で触れていないもの。ガード挿入は
行わない。失敗は FAIL 明示・非0終了。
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


def glyph_asm(asm: str, proven: bool):
    """グリフ文脈の asm。proven=False は保持 prep 上の
    replace グリフ相当 (入口状態を証明できない)。"""
    return fullpath.Compiler(
        f'glyph("A") {{ unsafe(AllowStackGlitch) '
        f'{{ asm {{ {asm} }} }} {ALIGN} }}',
        entry_states={'glyph': proven, 'prep': True,
                      'fn': True}).compile()


def glyph_src(src: str, proven: bool):
    return fullpath.Compiler(
        src, entry_states={'glyph': proven, 'prep': True,
                           'fn': True}).compile()


def main() -> int:
    # --- 是正前の受理形: 証明できないグリフ入口の入口RP ---
    # 直接点は twilight へ逃がし、RP のゾーン1参照だけを
    # 切り分ける。いずれも是正前は入口不明でも codes=[]
    # で出力されていた (実測。Modify 実経路でも保持 prep
    # SRP=100 の入力で受理されていた)。
    for name, asm in [
            ('SHP[0] RP2',
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SHP[0];'),
            ('SHP[1] RP1',
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP0[]; '
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 0; SHP[1];'),
            ('IP RP1/RP2',
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZPS[]; '
             'PUSHB[0] 0; IP[];'),
            ('ALIGNRP RP0',
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP0[]; '
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 0; ALIGNRP[];'),
            ('MDRP RP0',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 1; SZP0[]; '
             'PUSHB[0] 0; MDRP[0];'),
            ('MIRP RP0',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 1; SZP0[]; '
             'PUSHB[0] 0; PUSHB[0] 0; MIRP[0];'),
            ('MSIRP RP0',
             'PUSHB[0] 0; SZP1[]; PUSHB[0] 1; SZP0[]; '
             'PUSHB[0] 0; PUSHB[0] 0; MSIRP[0];'),
            ('SHC[0] RP2',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SHC[0];'),
            ('SHC[1] RP1',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; SZP0[]; '
             'PUSHB[0] 0; SHC[1];'),
            ('SHZ[0] RP2',
             'PUSHB[0] 1; SZP1[]; PUSHB[0] 1; SHZ[0];'),
            ('SHZ[1] RP1',
             'PUSHB[0] 1; SZP0[]; PUSHB[0] 1; SHZ[1];'),
            ('BYTE SHP[0] RP2',
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; BYTE 0x32;'),
    ]:
        r_bad = glyph_asm(asm, proven=False)
        r_ok = glyph_asm(asm, proven=True)
        check(f'入口不明: {name} は TH025・証明済み入口は受理',
              r_bad.codes == ['TH025']
              and not r_bad.font_bytes
              and r_ok.codes == [] and bool(r_ok.font_bytes),
              f"(unknown={r_bad.codes}, proven={r_ok.codes})")

    # --- 合流・文脈: 入口枝が残る形は TH025 ---
    for name, src in [
            ('asm IF片枝のみ SRP2=7 後 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; IF[]; PUSHB[0] 7; '
             f'SRP2[]; EIF[]; PUSHB[0] 1; SLOOP[]; '
             f'PUSHB[0] 1; SZP1[]; PUSHB[0] 0; SHP[0]; '
             f'}} }} {ALIGN} }}'),
            ('言語 if片枝のみ SRP2=7 後 SHP[0]',
             'glyph("A") { compute { if (true) { '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 7; SRP2[]; } } } } '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             f'{ALIGN} }}'),
            ('while 内入口 SHP[0] (初回)',
             'glyph("A") { compute { var i: int = 0; '
             'while (i < 1) { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; '
             'SZP1[]; PUSHB[0] 0; SHP[0]; } } '
             'i = i + 1; } } '
             f'{ALIGN} }}'),
            ('第2ブロックの入口 MDRP',
             'glyph("A") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 1; POP[]; } } '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; SZP0[]; PUSHB[0] 0; MDRP[0]; '
             f'}} }} {ALIGN} }}'),
            ('条件付き直接asm関数呼出後 SHP[0] (may復元)',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 1; POP[]; } } } } '
             'glyph("A") { compute { if (true) { f(); } } '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             f'{ALIGN} }}'),
            ('ShiftY 後入口 SHP[0] (RP不変)',
             f'glyph("A") {{ Baseline.ShiftY(0.5.px); '
             f'unsafe(AllowStackGlitch) {{ asm {{ '
             f'PUSHB[0] 0; SHP[0]; }} }} {ALIGN} }}'),
            ('MDRP 後 RP1=入口RP0 の SHP[1]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; SZPS[]; PUSHB[0] 7; '
             f'MDRP[16]; PUSHB[0] 1; SLOOP[]; '
             f'PUSHB[0] 0; SHP[1]; }} }} {ALIGN} }}'),
    ]:
        r_bad = glyph_src(src, proven=False)
        r_ok = glyph_src(src, proven=True)
        check(f'合流: {name} は入口不明で TH025・証明済みは受理',
              r_bad.codes == ['TH025'] and r_ok.codes == [],
              f"(unknown={r_bad.codes}, proven={r_ok.codes})")

    # --- 境界維持: TH109 / TH115 / TH116 は従来どおり ---
    for name, asm, want in [
            ('ゾーン未知 入口 MDRP は TH109 維持',
             'PUSHB[0] 0; MDRP[0];', ['TH109']),
            ('ゾーン0 入口 MDRP は TH109 維持',
             'PUSHB[0] 0; SZP0[]; PUSHB[0] 0; MDRP[0];',
             ['TH109']),
            ('loop未知 入口 SHP[0] は TH115 維持',
             'PUSHB[0] 0; SHP[0];', ['TH115']),
            ('漏れブロック入口 MDRP は TH115 維持',
             'PUSHB[0] 1; SZP0[]; PUSHB[0] 0; MDRP[0]; '
             'PUSHB[0] 1;', ['TH115']),
            ('静的禁止 RS は TH116 優先',
             'PUSHB[0] 100; RS[]; POP[]; '
             'PUSHB[0] 1; SZP0[]; PUSHB[0] 0; MDRP[0];',
             ['TH116']),
            ('輪郭不正と入口RPは TH025 (同一ブロック)',
             'PUSHB[0] 0; SZP2[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 1; SHC[0];', ['TH025']),
    ]:
        r = glyph_asm(asm, proven=False)
        check(f'境界: {name}', r.codes == want,
              f"({r.codes})")
    r = glyph_asm('PUSHB[0] 0; SZP2[]; PUSHB[0] 1; '
                  'SZP1[]; PUSHB[0] 1; SHC[0];', proven=True)
    check('境界: 証明済み入口の輪郭不正は TH108 維持',
          r.codes == ['TH108'], f"({r.codes})")

    # --- 正常形: 入口不明でも設定済み・復元済みは従来どおり ---
    for name, src in [
            ('SRP2=7 設定後 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; SRP2[]; PUSHB[0] 1; '
             f'SLOOP[]; PUSHB[0] 1; SZP1[]; PUSHB[0] 0; '
             f'SHP[0]; }} }} {ALIGN} }}'),
            ('SRP2 クランプ[0,7] 後 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ MPS[]; PUSHB[0] 0; MAX[]; '
             f'PUSHB[0] 7; MIN[]; SRP2[]; PUSHB[0] 1; '
             f'SLOOP[]; PUSHB[0] 1; SZP1[]; PUSHB[0] 0; '
             f'SHP[0]; }} }} {ALIGN} }}'),
            ('asm IF両枝 SRP2 0/7 後 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; IF[]; PUSHB[0] 0; '
             f'ELSE[]; PUSHB[0] 7; EIF[]; SRP2[]; '
             f'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             f'PUSHB[0] 0; SHP[0]; }} }} {ALIGN} }}'),
            ('言語 if両枝 SRP2 後 SHP[0]',
             'glyph("A") { compute { if (true) { '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 7; SRP2[]; } } } else { '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 0; SRP2[]; } } } } '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             f'{ALIGN} }}'),
            ('MDAP 点0 後 ALIGNRP (RP0設定済み)',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; SZPS[]; PUSHB[0] 0; '
             f'MDAP[0]; PUSHB[0] 1; SLOOP[]; PUSHB[0] 0; '
             f'ALIGNRP[]; }} }} {ALIGN} }}'),
            ('SRP0=0 MDRP 点7 後 SHP[0] (RP2設定済み)',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; SZPS[]; PUSHB[0] 0; '
             f'SRP0[]; PUSHB[0] 7; MDRP[0]; PUSHB[0] 1; '
             f'SLOOP[]; PUSHB[0] 0; SHP[0]; }} }} '
             f'{ALIGN} }}'),
            ('第1ブロック SRP2=7 第2ブロック SHP[0]',
             'glyph("A") { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 7; SRP2[]; } } '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             f'{ALIGN} }}'),
            ('while 内 SRP2=7 後 SHP[0]',
             'glyph("A") { compute { var i: int = 0; '
             'while (i < 1) { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 7; SRP2[]; PUSHB[0] 1; '
             'SLOOP[]; PUSHB[0] 1; SZP1[]; PUSHB[0] 0; '
             'SHP[0]; } } i = i + 1; } } '
             f'{ALIGN} }}'),
            ('直接asm関数呼出後 SHP[0] (復元済み)',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 1; POP[]; } } } } '
             'glyph("A") { compute { f(); } '
             'unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
             'PUSHB[0] 0; SHP[0]; } } '
             f'{ALIGN} }}'),
            ('グリフ呼出関数内入口 SHP[0] (関数入口復元)',
             'fpgm { fn f() { unsafe(AllowStackGlitch) '
             '{ asm { PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; '
             'SZP1[]; PUSHB[0] 0; SHP[0]; } } } } '
             f'glyph("A") {{ compute {{ f(); }} '
             f'{ALIGN} }}'),
    ]:
        r = glyph_src(src, proven=False)
        check(f'正常: 入口不明でも {name} は受理',
              r.codes == [] and bool(r.font_bytes),
              f"({r.codes})")

    # --- Modify 実経路: 保持 prep 汚染と証明済み入口 ---
    def modify(name, src, cfg, contaminate=False,
               want=None, prefix=None):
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
                    ['PUSHB[ ]', '100', 'SRP0[ ]',
                     'PUSHB[ ]', '100', 'SRP1[ ]',
                     'PUSHB[ ]', '100', 'SRP2[ ]'])
                font['prep'].program = prog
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

    def mglyph(asm):
        return (f'glyph("H") {{ unsafe(AllowStackGlitch) '
                f'{{ asm {{ {asm} }} }} {MALIGN} }}')

    kept_replace = mp.ModifyConfig(
        mode='keep-append',
        components={'prep': 'keep',
                    'glyph_instr': 'replace'})
    # 幾何なし: 保持 prep の SRP2=100 がそのまま SHP[0]
    # の RP2 になる形 (是正前は受理・出力されていた)。
    modify('保持prep SRP=100・幾何なし SHP[0] 入口RP2',
           'unsafe(IgnoreDof) glyph("H") { '
           'unsafe(AllowStackGlitch) { asm { '
           'PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; SZP1[]; '
           'PUSHB[0] 0; SHP[0]; } } }',
           kept_replace, contaminate=True, want='TH025')
    modify('保持prep SRP=100・SZP0=1 入口 MDRP',
           mglyph('PUSHB[0] 1; SZP0[]; PUSHB[0] 0; '
                  'MDRP[0];'),
           kept_replace, contaminate=True, want='TH025')
    modify('生成prep空 keep-append・入口 MDRP',
           mglyph('PUSHB[0] 1; SZP0[]; PUSHB[0] 0; '
                  'MDRP[0];'),
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep-append',
                           'glyph_instr': 'replace'}),
           contaminate=True, want='TH025')
    # glyph keep は出力されないが、従来 TH073 だった形が
    # TH025 で止まる (拒否自体は不変)。
    modify('glyph keep 入口 MDRP (TH073 から TH025)',
           mglyph('PUSHB[0] 1; SZP0[]; PUSHB[0] 0; '
                  'MDRP[0];'),
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep',
                           'glyph_instr': 'keep'}),
           contaminate=True, want='TH025')
    modify('生成prep非空 keep-append・入口 MDRP は受理',
           'prep { unsafe(AllowStackGlitch) { asm { '
           'PUSHB[0] 1; POP[]; } } } '
           + mglyph('PUSHB[0] 1; SZP0[]; PUSHB[0] 0; '
                    'MDRP[0];'),
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep-append',
                           'glyph_instr': 'replace'}),
           contaminate=True)
    modify('保持prep上 keep-appendグリフ入口 SHP[0]',
           mglyph('PUSHB[0] 1; SLOOP[]; PUSHB[0] 1; '
                  'SZP1[]; PUSHB[0] 0; SHP[0];'),
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'keep',
                           'glyph_instr': 'keep-append'}),
           prefix='cc088a0287086661')
    modify('prep replace/glyph replace 入口 MDRP',
           mglyph('PUSHB[0] 1; SZP0[]; PUSHB[0] 0; '
                  'MDRP[0];'),
           mp.ModifyConfig(
               mode='keep-append',
               components={'prep': 'replace',
                           'glyph_instr': 'replace'}),
           prefix='657af3c8d1a6f4dd')
    modify('保持prep上でも SRP2=15 設定後 SHP[0]',
           mglyph('PUSHB[0] 15; SRP2[]; PUSHB[0] 1; '
                  'SLOOP[]; PUSHB[0] 1; SZP1[]; '
                  'PUSHB[0] 0; SHP[0];'),
           kept_replace, prefix='6f62623166ca13b0')

    # --- 分類不変形のハッシュ一致 (是正前実測) ---
    for name, src, prefix in [
            ('Standalone 入口 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[0]; }} }} '
             f'{ALIGN} }}', '7513a9d3b71db64e'),
            ('Standalone SZP1 入口 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; SZP1[]; PUSHB[0] 0; '
             f'SHP[0]; }} }} {ALIGN} }}',
             '2c9a05a1c125a8b5'),
            ('Standalone 入口 MDRP 点7',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 7; MDRP[0]; }} }} '
             f'{ALIGN} }}', '9751f2b31290cd2a'),
            ('Standalone prep SRP2=100 後グリフ入口 SHP[0]',
             'prep { unsafe(AllowStackGlitch) { asm { '
             'PUSHB[0] 100; SRP2[]; } } } '
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[0]; }} }} '
             f'{ALIGN} }}', 'fb6de91a73df8ca9'),
            ('Standalone IF片枝のみ SRP2=7 後 SHP[0]',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 1; IF[]; PUSHB[0] 7; '
             f'SRP2[]; EIF[]; PUSHB[0] 0; SHP[0]; '
             f'}} }} {ALIGN} }}', 'acc4739f0bb86852'),
            ('Alignのみ', f'glyph("A") {{ {ALIGN} }}',
             '9d2643200f39f2b7'),
    ]:
        r = fullpath.compile_source(src)
        got = hashlib.sha256(r.font_bytes or b'').hexdigest()
        check(f'font_bytes: {name}不変',
              r.codes == [] and got.startswith(prefix),
              f"({r.codes}, {got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
