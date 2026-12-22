#!/usr/bin/env python3
"""compiler30: K05 MayLeak 過剰近似の是正 (系統A)。

compiler29 で記録のみとした残余のうち、安全性を弱めず
是正できる範囲を是正した。

- MUL/DIV 由来個数: F26Dot6 丸めは実装依存のため従来は
  畳み込まなかったが、数学的に exact な場合 (MUL は積が
  64 で割り切れる、DIV は被除数*64 が除数で割り切れる。
  中間積が符号付き32bit内) は丸め方式によらず同値なので
  畳み込む。fullpath 側は逆に floor/trunc で無条件に
  畳み込んでおり、非 exact 個数 (MUL(12,12)=2.25 を
  SLOOP 2 と確定扱い) を受理する安全側でない不整合が
  あったため、exact のみに統一した (非 exact 形は
  TH115 化する安全側変化)。単項畳み込み (NOT/NEG/ABS/
  FLOOR/CEILING) が fullpath で dict 全評価の TypeError に
  より効いていなかった点も tsc と揃えた。ADD/SUB/NEG/ABS
  の32bitラップも統一した。
- 連続 raw 文の loop 持ち越し (tsc.may_leak_fns /
  storage_plan 複写): 同一関数本体内でトップレベル raw 文が
  連続する場合、先行列の証明済み出口 loop を次列の入口へ
  持ち越す (間に生成列が入らないためレジスタ値はそのまま)。
  介在文・入れ子 raw では連鎖が切れ入口未知に戻る。関数
  入口 loop=1 は仮定しない (単体 tsc 生成には入口 GS 復元
  が無いため)。
- fullpath asm 解析のブロック間 loop/ZP 持ち越し: 従来は
  ブロックごとに loop=1・ZP=[1,1,1] から開始していたため、
  前ブロックが SLOOP 2 を残した下の SHP 1点形 (実 VM は
  2 pop) を受理し、均衡な2点形を TH115 にし、前ブロックの
  SZP2=0 を忘れて twilight 要求を見逃していた。文脈ごとに
  証明済み出口状態を持ち越し、構造進入・else 兄弟・合流・
  while/for 不動点・介在文 (scalar/幾何/非 asm 呼出は不変、
  Shift 文と asm 関数呼出は GS リセット、制御構造介在と
  合流後は未知化) を保守的に扱う。ZP 未知時の Zone 0
  参照は twilight 要求へ計上する (過剰計上は安全側)。

生成バイト: 分類が変わる形 (exact MUL/DIV・連続 raw の
均衡関数を二項右辺で呼ぶ形) では保護列が外れて payload
が変わるのが是正そのものである。分類不変形 (CLEAR、
SLOOP 無し SHPIX、均衡 PUSH/POP、SHC) は compiler29 の
payload ハッシュと一致する (実測)。

残FAIL (本テストでは固定しない): 入口 loop に依存する
単独 raw・動的個数の loop/デルタ (個数が一意確定しない
限り純増減も確定しないため原理的に保守維持)・非 exact
MUL/DIV・ODD/EVEN・ROUND/NROUND 由来個数、合流後の
loop/ZP (枝出口の合流判定は未実装で未知化)、動的点番号
の Zone 0 計上。tz_* と注釈なし素通りは現裁定どおり
FAIL 維持。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen            # noqa: E402
import modify_proto as mp         # noqa: E402
import storage_plan as splan      # noqa: E402
import tsc                        # noqa: E402
import fullpath                   # noqa: E402
import test_compiler26_k05 as t26  # noqa: E402

FONT = t26.FONT
RESULTS: list[tuple[str, bool, str]] = []
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


# exact MUL/DIV で個数確定し均衡・自己完結な列。
NON_LEAK = {
    'MUL_exact': bytes([0xB1, 2, 64, 0x63, 0x17, 0xB1, 0, 1, 0x33]),
    'MUL_exact_neg': bytes([0xB8, 0xFF, 0xFE, 0xB0, 64, 0x63,
                            0xB0, 4, 0x60, 0x17, 0xB1, 0, 1, 0x33]),
    'MUL_zero': bytes([0xB1, 0, 99, 0x63, 0xB0, 1, 0x60,
                       0x17, 0xB0, 0, 0x33]),
    'DIV_exact': bytes([0xB1, 2, 64, 0x62, 0x17, 0xB1, 0, 1, 0x33]),
    'DIV_exact_delta': bytes([0xB1, 9, 0, 0xB1, 1, 64, 0x62,
                              0x5D]),
    'bal_pushpop': bytes([0xB0, 1, 0x21]),
}

# MayLeak のままの列 (非 exact・動的・入口依存)。
LEAK = {
    'MUL_nonexact': bytes([0xB1, 12, 12, 0x63, 0x17,
                           0xB1, 0, 1, 0x33]),
    'DIV_nonexact': bytes([0xB1, 3, 128, 0x62, 0x17,
                           0xB0, 0, 0x33]),
    'DIV_zero_divisor': bytes([0xB1, 2, 0, 0x62, 0x17,
                               0xB0, 0, 0x33]),
    'SHP_no_sloop': bytes([0xB0, 0, 0x33]),
    'CLEAR': bytes([0x22]),
}

# 二項右辺で raw 関数を呼ぶ形の payload ハッシュ (是正後)。
# MUL/DIV exact・連続 raw は保護列が外れる変化形、CLEAR/
# SHPIX_nosloop/bal/SHC は compiler29 と同値 (分類不変)。
PAYLOAD = {
    'MUL_exact': ([("raw", NON_LEAK['MUL_exact'])],
                  '4098e46e9404a88307951f7d87551eef71046ee57c'
                  '3640ee2e7a2924754437d0'),
    'DIV_exact': ([("raw", NON_LEAK['DIV_exact'])],
                  'c4d9056fe90513b87bb660a8f51bb46a63c7aca6a'
                  'ed96ab887d743512b86bd05'),
    'consec_raw': ([("raw", bytes([0xB0, 2, 0x17])),
                    ("raw", bytes([0xB1, 0, 1, 0x33]))],
                   '1d96be848ab3adde091d4c57ce9fa4016afa4b35'
                   'a20dfaf27471d8fa0026b0cc'),
    'CLEAR': ([("raw", LEAK['CLEAR'])],
              '466787481957df27ae4d1007dd6e57a4c00100f1673'
              '80ddef08f8d3ffe14fb50'),
    'SHPIX_nosloop': ([("raw", bytes([0xB1, 3, 64, 0x38]))],
                      '2c68e4d53a759cafb08787ac2edf7914884ad1'
                      'c72dd2d4ea097cd80c38d78fb5'),
    'bal': ([("raw", NON_LEAK['bal_pushpop'])],
            '2428a9df59e722a4757bfc18f2d300a88f94b1c58b33a'
            'da41ad64549346ef948'),
    'SHC': ([("raw", bytes([0xB0, 0, 0x34]))],
            'ce73cccd05b4a7684218343a969641be92d4c1b3e963'
            'c7f120e656dd2478e0c3'),
}


def prog(body):
    return gen.Program(
        functions={"cf": {"params": ["a"],
                          "body": body + [("return",
                                            ("lit", 128))]}},
        glyphs=[gen.GlyphProgram(
            0x48, ops=list(OPS),
            scalar_stmts=[("decl", "y",
                           ("bin", "+", ("lit", 64),
                            ("call", "cf", [("lit", 1)])))])])


def codes(src):
    return fullpath.compile_source(src).codes


def glyph(asm):
    return codes(f'glyph("A") {{ unsafe(AllowStackGlitch) '
                 f'{{ {asm} }} {ALIGN} }}')


def main() -> int:
    # --- raw 分類 (tsc / storage_plan 両方) ---
    for name, raw in NON_LEAK.items():
        check(f"非MayLeak: {name}",
              not tsc.raw_may_leak(raw)
              and not splan._raw_may_leak(raw))
    for name, raw in LEAK.items():
        check(f"MayLeak維持: {name}",
              tsc.raw_may_leak(raw)
              and splan._raw_may_leak(raw))

    # 中間積が32bitを超える exact 形は保守的に畳まない。
    check("畳み込み: 中間積32bit超は未知",
          tsc._fold_fixed(0x63, [64, 2 ** 25]) is None
          and splan._ml_fold_fixed(0x63, [64, 2 ** 25]) is None
          and tsc._fold_fixed(0x62, [64, 2 ** 25]) is None)

    # --- 連続 raw 文の loop 持ち越し ---
    sloop2 = ("raw", bytes([0xB0, 2, 0x17]))
    shp2 = ("raw", bytes([0xB1, 0, 1, 0x33]))
    shp1 = ("raw", bytes([0xB0, 0, 0x33]))
    for name, body, want in [
            ('連続raw均衡', [sloop2, shp2], frozenset()),
            ('連続raw深度不足', [sloop2, shp1],
             frozenset({'f'})),
            # compiler31 で期待変更: loop 不変な介在スカラー文
            # (decl) は連鎖を切らなくなったため均衡形は
            # 非 MayLeak。旧期待 frozenset({'f'}) は
            # compiler30 時点の過剰近似を固定していた。
            ('介在decl均衡',
             [sloop2, ("decl", "x", ("lit", 1)), shp2],
             frozenset()),
            ('先頭raw入口未知', [shp1], frozenset({'f'})),
            ('消費後loop1持越し',
             [sloop2, shp2, shp1], frozenset())]:
        fns = {'f': {'body': body}}
        check(f"may_leak_fns: {name}",
              tsc.may_leak_fns(fns) == want
              and splan.may_leak_fns(fns) == want)

    # --- 生成バイト (変化形と不変形) ---
    for name, (body, digest) in PAYLOAD.items():
        try:
            payload = gen.generate_payload(
                FONT, mp.ModifyConfig(), prog(body)).payload
            got = hashlib.sha256(
                repr(payload).encode()).hexdigest()
            check(f"payload: {name}", got == digest,
                  f"({got[:12]}…)")
        except Exception as e:  # noqa: BLE001
            check(f"payload: {name}", False,
                  f"(例外 {type(e).__name__}: {e})")

    # --- ソース経路 asm 解析 (fullpath ブロック間状態) ---
    for name, asm, want in [
            ('持越しリーク形TH115',
             'asm { PUSHB[0] 2; SLOOP[]; } '
             'asm { PUSHB[0] 0; SHP[1]; }', ['TH115']),
            ('持越し均衡形受理',
             'asm { PUSHB[0] 2; SLOOP[]; } '
             'asm { PUSHB[1] 0, 1; SHP[1]; }', []),
            ('BYTE持越し均衡',
             'asm { BYTE 0xB0, 2, 0x17; } '
             'asm { BYTE 0xB1, 0, 1, 0x33; }', []),
            ('単独SHPIX入口1受理',
             'asm { PUSHB[1] 3, 64; SHPIX[]; }', []),
            ('MUL非exact TH115',
             'asm { PUSHB[1] 12, 12; MUL[]; SLOOP[]; '
             'PUSHB[1] 0, 1; SHP[1]; }', ['TH115']),
            ('MUL exact受理',
             'asm { PUSHB[1] 2, 64; MUL[]; SLOOP[]; '
             'PUSHB[1] 0, 1; SHP[1]; }', []),
            ('DIV非exact TH115',
             'asm { PUSHB[1] 3, 128; DIV[]; SLOOP[]; '
             'PUSHB[0] 0; SHP[1]; }', ['TH115']),
            ('DIV exact受理',
             'asm { PUSHB[1] 2, 64; DIV[]; SLOOP[]; '
             'PUSHB[1] 0, 1; SHP[1]; }', []),
            ('NEG畳み込み受理',
             'asm { PUSHW[0] -2; NEG[]; SLOOP[]; '
             'PUSHB[1] 0, 1; SHP[1]; }', [])]:
        check(f"ソースasm: {name}", glyph(asm) == want,
              f"({glyph(asm)})")

    # ZP 持ち越しと未知 ZP の twilight 計上。
    for name, asm, want_twilight in [
            ('ZP持越し計上',
             'asm { PUSHB[0] 0; SZP2[]; } '
             'asm { PUSHB[0] 5; SHP[1]; }', 6),
            ('ZP同一ブロック計上',
             'asm { PUSHB[0] 0; SZP2[]; PUSHB[0] 5; '
             'SHP[1]; }', 6),
            # compiler79: 無界 MPPEM の SZP2 はゾーン番号
            # [0,1] を証明できず TH109 になるため、未知
            # ゾーン計上の形は証明できる MIN(MPPEM,1) で
            # 確認する (計上値は不変)。
            ('ZP動的値計上',
             'asm { MPPEM[]; PUSHB[0] 1; MIN[]; SZP2[]; '
             'PUSHB[0] 5; SHP[1]; }', 6),
            ('ZP1計上なし', 'asm { PUSHB[0] 5; SHP[1]; }', 0)]:
        r = fullpath.compile_source(
            f'glyph("A") {{ unsafe(AllowStackGlitch) '
            f'{{ {asm} }} {ALIGN} }}')
        check(f"twilight: {name}",
              r.codes == []
              and r.resource.get('twilight') == want_twilight,
              f"({r.codes}, {r.resource.get('twilight')})")
    # compiler79: 旧「ZP動的値計上」の MPPEM そのままの
    # SZP2 は、計上 6 点のままゾーン番号未証明で TH109。
    r = fullpath.compile_source(
        'glyph("A") { unsafe(AllowStackGlitch) { asm { '
        'MPPEM[]; SZP2[]; PUSHB[0] 5; SHP[1]; } } '
        f'{ALIGN} }}')
    check("twilight: compiler79 無界SZP2はTH109・計上維持",
          r.codes == ['TH109']
          and r.resource.get('twilight') == 6,
          f"({r.codes}, {r.resource.get('twilight')})")

    # 制御構造・介在文の状態遷移。
    for name, src, want in [
            ('if枝内SHPIX受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 64; SHPIX[]; }} }} }} }} '
             f'{ALIGN} }}', []),
            ('if進入持越し均衡',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} '
             f'compute {{ var cnt: int = 1; if (cnt == 1) '
             f'{{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 1; SHP[1]; }} }} }} }} '
             f'{ALIGN} }}', []),
            ('合流後未知TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} }} }} '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[1]; }} }} {ALIGN} }}',
             ['TH115']),
            ('else兄弟進入時状態',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'if (cnt == 1) {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} }} '
             f'else {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[1]; }} }} }} }} '
             f'{ALIGN} }}', []),
            ('while不動点受理',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 64; SHPIX[]; }} }} '
             f'cnt = cnt + 1; }} }} {ALIGN} }}', []),
            ('while非不動点TH115',
             f'glyph("A") {{ compute {{ var cnt: int = 1; '
             f'while (cnt < 3) {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[1]; PUSHB[0] 2; '
             f'SLOOP[]; }} }} cnt = cnt + 1; }} }} {ALIGN} }}',
             ['TH115']),
            ('scalar介在不変',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} '
             f'compute {{ var y: int = 3; }} '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 1; SHP[1]; }} }} '
             f'{ALIGN} }}', []),
            ('幾何介在不変',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} {ALIGN} '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 1; SHP[1]; }} }} }}', []),
            ('Shift介在リセット',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} '
             f'Baseline.ShiftY(0.5.px); '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[1]; }} }} '
             f'{ALIGN} }}', []),
            ('asm関数呼出介在リセット',
             f'fpgm {{ fn f() -> int {{ '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SZPS[]; }} }} return 1; '
             f'}} }} glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} '
             f'compute {{ var y: int = f(); }} '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 0; SHP[1]; }} }} '
             f'{ALIGN} }}', []),
            ('非asm関数呼出介在不変',
             f'fpgm {{ fn g() -> int {{ return 1; }} }} '
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} '
             f'compute {{ var y: int = g(); }} '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 1; SHP[1]; }} }} '
             f'{ALIGN} }}', []),
            # compiler32: asm無し制御介在は枝内トークンの
            # 条件付き遷移を両枝分評価して合流するため、
            # scalarのみのif介在ではloop=2が持ち越され
            # 均衡形が受理される (旧期待TH115を追随)。
            ('制御介在scalar合流受理',
             f'glyph("A") {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} }} '
             f'compute {{ var cnt: int = 1; if (cnt == 1) '
             f'{{ cnt = 2; }} }} unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[1] 0, 1; SHP[1]; }} }} '
             f'{ALIGN} }}', []),
            ('fn文脈持越し均衡',
             f'fpgm {{ fn f() -> int {{ '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} '
             f'asm {{ PUSHB[1] 0, 1; SHP[1]; }} }} '
             f'return 1; }} }} glyph("A") {{ compute '
             f'{{ var y: int = f(); }} {ALIGN} }}', []),
            ('fn文脈持越しリークTH115',
             f'fpgm {{ fn f() -> int {{ '
             f'unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} '
             f'asm {{ PUSHB[0] 0; SHP[1]; }} }} '
             f'return 1; }} }} glyph("A") {{ compute '
             f'{{ var y: int = f(); }} {ALIGN} }}', ['TH115']),
            # compiler81/82: prep の SHP 点 (ZP2=0) と
            # RP1 (ZP0=0) は twilight。
            ('prep文脈持越し均衡',
             f'prep {{ unsafe(AllowStackGlitch) '
             f'{{ asm {{ PUSHB[0] 2; SLOOP[]; }} '
             f'asm {{ PUSHB[0] 0; SZP2[]; PUSHB[0] 0; '
             f'SZP0[]; PUSHB[1] 0, 1; '
             f'SHP[1]; }} }} }} '
             f'glyph("A") {{ {ALIGN} }}', [])]:
        check(f"状態遷移: {name}", codes(src) == want,
              f"({codes(src)})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
