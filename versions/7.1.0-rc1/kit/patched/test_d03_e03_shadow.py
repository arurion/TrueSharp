#!/usr/bin/env python3
"""D03/E01/E03: shadow 保存・復元生成と asm WS[] 絶対書込み分類。

対象:
- fullpath (Standalone 単一入口 compile_source): shadow 同一性集合
  S (prep スカラー + 大域 tape 全要素 = G の部分集合) の不動点選択
  (s=|S| を |L|..|G| 昇順に試し、R(s)=L∪既知グリフ文脈 WS[] の
  G 同一性、|R|<=s・WS 禁止なし・RS 範囲内で最小の s、S は R を
  含む辞書式最小)、prep 末保存・R グリフ (G 読書き/未知 WS/未知 RS、
  有輪郭) 先頭 Phase1 前復元、言語書込み (スカラー代入/複合代入・
  tape 定数/動的添字、asm 無し含む) と未知 WS[] (S=G) の対象化、
  定数 WS[]/RS[] の TH116 分類、TH116 の資源内優先、stab Continuous
  会計一律20 (K06 round2)、致命診断時の計画総量と fallback 明示。
- Modify 生成 (modify_generated / modify_source 単一入口):
  BaseStorage オフセット付き shadow 保存・復元生成、直接 Program API
  生バイト列 WS[] の TH116 分類、ソース経路 asm WS[] の TH116。

FreeType 判別について: FreeType 両ビルドともグリフ間で Storage を
prep 完了状態へリセットするため、A 破壊 -> B 観測のグリフ跨ぎ実行
だけでは shadow 復元と FT リセットを判別できない (対照でも復元
して見えることを本テストで確認する)。判別は、生成された破壊列と
生成された B 列 (先頭復元含む) を同一グリフプログラムへ連結して
1 回の FT ロードで実行し、永続 Storage ラスタライザを模擬する。
復元列を剥がした対照では破壊が残り座標が変わらないことを両ビルド
で確認する。

E03 動的 WS 着地は生成時ガードで no-op 化され、旧残 FAIL は
PASS 化した (詳細は test_e03_guard.py)。受け入れ見出しへは算入しない。
GA・凍結宣言ではない。
"""
import io
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "modify"))

from fullpath import compile_source          # noqa: E402
from stage2_cases import RECT                # noqa: E402
import generate as gen                       # noqa: E402
import modify_proto as mp                    # noqa: E402
import source as srcmod                      # noqa: E402
import storage_plan as splan                 # noqa: E402
from fontTools.ttLib import TTFont           # noqa: E402

fails = []
residuals = []


def case(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)


def residual(name, detail=''):
    print('FAIL residual:', name, detail)
    residuals.append(name)


ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FLAGS = '8088'          # FT_LOAD_NO_AUTOHINT|NO_BITMAP|PEDANTIC


def run_ft(font_bytes, gids, ppem=16):
    """両ビルドで同一 face 内に gids を順にロードし座標列を返す。"""
    out = {}
    with tempfile.NamedTemporaryFile(suffix='.ttf', delete=False) as fh:
        fh.write(font_bytes)
        path = fh.name
    for binary in ('ftrun', 'ftrun2121'):
        r = subprocess.run(
            [str(HERE / binary), path, str(ppem), '35', FLAGS]
            + [str(g) for g in gids],
            capture_output=True, text=True, timeout=120)
        rows = []
        for line in r.stdout.strip().split('\n'):
            parts = line.split()
            pts = [tuple(int(v) for v in p.split(','))
                   for p in parts[3:]] if len(parts) > 3 else []
            rows.append((parts[1] if len(parts) > 1 else '?', pts))
        out[binary] = rows
    return out


def with_glyph_program(font_bytes, glyph_name, program):
    font = TTFont(io.BytesIO(font_bytes))
    font['glyf'][glyph_name].program.fromBytecode(program)
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


# =====================================================================
# fullpath: 定数 WS[] の TH116 分類と shadow 不動点
# 旧期待の是正理由: 旧実装は asm があれば常に prep 大域数ぶんの
# shadow を確保していた (予約0 / g=1 / shadow=2 / B ローカル x=3)。
# 新設計では s を最小有効値から選ぶため、WS[] スロット2 は s=0 で
# B ローカル x (グリフ一時) への書込みとして受理され shadow は
# 確保されない。スロット3 は s=1 (shadow=2, x=3) で初めて
# グリフ一時へ着地し、R が空でも S=[g] が辞書式最小として付く。
# =====================================================================
def fp_ws(slot_push):
    src = ('prep { var g: int = 7; } '
           'glyph("A") { unsafe(AllowStackGlitch) { '
           f'asm {{ {slot_push}; PUSHB[0] 99; WS[]; }} }} {ALIGN} }} '
           'glyph("B") { compute { var x: int = g; } ' + ALIGN + ' }')
    return compile_source(src, {'A': RECT, 'B': RECT})


for name, push, want in (
        ('fp-ws-global-allowed', 'PUSHB[0] 1', []),
        ('fp-ws-reserved-th116', 'PUSHB[0] 0', ['TH116']),
        # s=0 でグリフ一時 x=2 へ着地するため受理 (上記是正理由)
        ('fp-ws-slot2-glyph-eph-allowed', 'PUSHB[0] 2', []),
        ('fp-ws-glyph-eph-allowed', 'PUSHB[0] 3', []),
        ('fp-ws-out-of-range-th116', 'PUSHW[0] 999', ['TH116']),
        ('fp-ws-negative-th116', 'PUSHW[0] -1', ['TH116']),
        # 定数畳み込みで 2 になる場合も同じく s=0 で受理
        ('fp-ws-const-fold-glyph-eph-allowed',
         'PUSHB[1] 5, 3; SUB[]', []),
        ('fp-ws-byte-reserved-th116', None, ['TH116'])):
    if push is None:
        src = ('prep { var g: int = 7; } '
               'glyph("A") { unsafe(AllowStackGlitch) { '
               'asm { BYTE 0xB1, 0, 99, 0x42; } } ' + ALIGN + ' }')
        r = compile_source(src, {'A': RECT})
    else:
        r = fp_ws(push)
    case(name, r.codes == want,
         f'codes={r.codes} writes={r.resource.get("asm_ws_writes")}')

# 不動点の実割当: slot2 は s=0/shadow なし、slot3 は s=1/S=[g]、
# slot1 (大域 g) は R={g} のため s=1/S=[g]
r = fp_ws('PUSHB[0] 2')
case('fp-fixedpoint-slot2-s0',
     r.resource.get('shadow') == 0
     and r.resource.get('shadow_identities') == []
     and r.resource.get('storage') == 3,
     f'resource={r.resource}')
r = fp_ws('PUSHB[0] 3')
case('fp-fixedpoint-slot3-s1-lexicographic',
     r.resource.get('shadow') == 1
     and r.resource.get('shadow_identities') == [('scalar', 'g')]
     and r.resource.get('shadow_targets') == [(1, 2)]
     and r.resource.get('shadow_required') == [],
     f'resource={r.resource}')
r = fp_ws('PUSHB[0] 1')
case('fp-fixedpoint-global-s1',
     r.resource.get('shadow_identities') == [('scalar', 'g')]
     and r.resource.get('shadow_required') == [('scalar', 'g')],
     f'resource={r.resource}')

# prep 内 asm の予約書込みも TH116
r = compile_source(
    'prep { var g: int = 7; unsafe(AllowStackGlitch) { '
    'asm { PUSHB[1] 0, 99; WS[]; } } } glyph("A") { ' + ALIGN + ' }',
    {'A': RECT})
case('fp-ws-prep-reserved-th116', r.codes == ['TH116'], f'{r.codes}')

# 関数フレーム: g,h=1,2。frame base は 3+s で、slot5 は s=1
# (shadow=3, f: p=4,y=5)、slot6 は s=2 (shadow=3,4, f: p=5,y=6)
# で自フレームへ着地する不動点になる。
def fp_fn_ws(slot, fn='f'):
    src = ('fpgm { fn f(p: int) -> int { var y: int = p + 1; '
           + ('unsafe(AllowStackGlitch) { asm { PUSHB[1] %d, 99; WS[]; } }'
              % slot if fn == 'f' else '')
           + ' return y; }'
           ' fn g2(q: int) -> int { '
           + ('unsafe(AllowStackGlitch) { asm { PUSHB[1] %d, 99; WS[]; } }'
              % slot if fn == 'g2' else '')
           + ' return q; } } '
           'prep { var g: int = 7; var h: int = f(1) + g2(2); } '
           'glyph("A") { ' + ALIGN + ' }')
    return compile_source(src, {'A': RECT})


r = fp_fn_ws(5)
case('fp-ws-own-frame-allowed', r.codes == [],
     f'codes={r.codes} regions={r.resource.get("storage_regions")}')
r = fp_fn_ws(6)
case('fp-ws-own-local-allowed', r.codes == [], f'codes={r.codes}')
# g2 のフレームは f と干渉しないため同一スロットを共有し得る。
# 共有スロットへの書込みは自フレームとして受理し、フレーム領域内で
# 自フレームに属さないスロット (ここでは総量ちょうど) は TH116。
r = fp_fn_ws(7)
case('fp-ws-frame-out-th116', r.codes == ['TH116'], f'codes={r.codes}')

# Dead 関数の asm WS[] は出力されないため資源段で分類しない
r = compile_source(
    'fpgm { fn dead(p: int) -> int { unsafe(AllowStackGlitch) { '
    'asm { PUSHB[1] 0, 99; WS[]; } } return p; } } '
    'prep { var g: int = 7; } glyph("A") { ' + ALIGN + ' }',
    {'A': RECT})
case('fp-ws-dead-fn-excluded', r.codes == [], f'codes={r.codes}')

# 動的スロット: MPPEM 由来は TH116 にならず全大域バックアップ対象。
# (MPPEM を含む asm で抽象解釈が落ちていた既存バグの回帰確認を含む)
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { unsafe(AllowStackGlitch) { '
    'asm { MPPEM[]; PUSHB[0] 15; SUB[]; PUSHB[0] 99; WS[]; } } '
    + ALIGN + ' }', {'A': RECT})
case('fp-ws-dynamic-allowed', r.codes == []
     and r.resource.get('asm_ws_dynamic') == 1
     and r.resource.get('shadow') == 1,
     f'codes={r.codes} writes={r.resource.get("asm_ws_writes")}')

# =====================================================================
# fullpath: 破壊/復元判別 (両ビルド、永続 Storage 模擬連結)
# =====================================================================
OBSERVE = ('compute { if (g == 7) { unsafe(AllowStackGlitch) { '
           'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } ')


def fp_corrupt_font(corrupt_asm):
    src = ('prep { var g: int = 7; } '
           'glyph("A") { unsafe(AllowStackGlitch) { asm { '
           + corrupt_asm + ' } } ' + ALIGN + ' } '
           'glyph("B") { ' + OBSERVE + ALIGN + ' }')
    return compile_source(src, {'A': RECT, 'B': RECT})


RESTORE_FP = bytes([0xB0, 1, 0xB0, 2, 0x43, 0x42])   # g <- shadow
SAVE_FP = bytes([0xB0, 2, 0xB0, 1, 0x43, 0x42])      # shadow <- g

for name, asm in (('const', 'PUSHB[1] 1, 99; WS[];'),
                  ('dynamic', 'MPPEM[]; PUSHB[0] 15; SUB[]; '
                              'PUSHB[0] 99; WS[];')):
    r = fp_corrupt_font(asm)
    case(f'fp-{name}-compile', r.codes == []
         and SAVE_FP in r.prep_bytecode
         and r.bytecode['B'].startswith(RESTORE_FP),
         f'codes={r.codes} prep={r.prep_bytecode.hex()}')
    # グリフ跨ぎ A->B: FT リセットでも復元して見える (判別不能の確認)
    cross = run_ft(r.font_bytes, (1, 2), ppem=16)
    # 連結模擬: 破壊列 A + B 列を 1 ロードで実行
    sim = with_glyph_program(r.font_bytes, 'B',
                             r.bytecode['A'] + r.bytecode['B'])
    ctrl = with_glyph_program(
        r.font_bytes, 'B',
        r.bytecode['A'] + r.bytecode['B'][len(RESTORE_FP):])
    sim_pts = run_ft(sim, (2,), ppem=16)
    ctrl_pts = run_ft(ctrl, (2,), ppem=16)
    for binary in ('ftrun', 'ftrun2121'):
        dx_sim = sim_pts[binary][0][1][3][0]
        dx_ctrl = ctrl_pts[binary][0][1][3][0]
        case(f'fp-{name}-restore-discriminates-{binary}',
             sim_pts[binary][0][0] == 'err=0'
             and dx_sim - dx_ctrl == 64,
             f'pt3x restore={dx_sim} control={dx_ctrl} '
             f'cross-glyph-pt3x={cross[binary][1][1][3][0]}')

# 動的スロットが shadow 自身へ着地する場合 (E03 生成時ガード):
# ppem=17 では MPPEM-15=2=shadow への書込みが no-op となり、
# shadow も g も破壊されず B 観測 (g==7) でシフトする。
# ガードなし対照列では shadow 破壊 -> 復元で g=99 -> 無シフト。
r = fp_corrupt_font('MPPEM[]; PUSHB[0] 15; SUB[]; PUSHB[0] 99; WS[];')
sim = with_glyph_program(r.font_bytes, 'B',
                         r.bytecode['A'] + r.bytecode['B'])
ctrl = with_glyph_program(
    r.font_bytes, 'B',
    bytes([0x4B, 0xB0, 15, 0x61, 0xB0, 99, 0x42]) + r.bytecode['B'])
sim_pts = run_ft(sim, (2,), ppem=17)
ctrl_pts = run_ft(ctrl, (2,), ppem=17)
for binary in ('ftrun', 'ftrun2121'):
    case(f'fp-dynamic-ws-lands-on-shadow-noop-{binary}',
         sim_pts[binary][0][0] == 'err=0'
         and sim_pts[binary][0][1][3][0]
         > ctrl_pts[binary][0][1][3][0],
         f'ppem17 pt3x guarded={sim_pts[binary][0][1][3][0]} '
         f'unguarded={ctrl_pts[binary][0][1][3][0]}')

# =====================================================================
# fullpath: 言語書込み shadow (大域 tape 定数/動的、asm 無し、
# 複合代入、グリフ到達可能 fn / prep のみ到達 fn / Dead fn)
# =====================================================================
def save_bytes(targets):
    return b''.join(bytes([0xB0, sh, 0xB0, g, 0x43, 0x42])
                    for g, sh in targets)


def restore_bytes(targets):
    return b''.join(bytes([0xB0, g, 0xB0, sh, 0x43, 0x42])
                    for g, sh in targets)


def ft_discriminates(name, r, restore_len):
    """A 破壊列 + B 列連結 (永続 Storage 模擬) と、B 復元列を
    剥がした対照の座標差が両ビルドで 64 になること。"""
    sim = with_glyph_program(r.font_bytes, 'B',
                             r.bytecode['A'] + r.bytecode['B'])
    ctrl = with_glyph_program(
        r.font_bytes, 'B',
        r.bytecode['A'] + r.bytecode['B'][restore_len:])
    sim_pts = run_ft(sim, (2,), ppem=16)
    ctrl_pts = run_ft(ctrl, (2,), ppem=16)
    for binary in ('ftrun', 'ftrun2121'):
        dx = sim_pts[binary][0][1][3][0] - ctrl_pts[binary][0][1][3][0]
        case(f'{name}-{binary}',
             sim_pts[binary][0][0] == 'err=0' and dx == 64,
             f'pt3x restore={sim_pts[binary][0][1][3][0]} '
             f'control={ctrl_pts[binary][0][1][3][0]}')


OBSERVE_T2 = ('compute { if (t[2] == 0) { unsafe(AllowStackGlitch) { '
              'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } ')

# 大域 tape 定数添字書込み: S=[t[2]] のみ (g は対象外)。
# g=1, shadow=2, tape=3..6, t[2]=5。
r = compile_source(
    'prep { var g: int = 7; tape<int, 4> t; } '
    'glyph("A") { compute { t[2] = 99; } ' + ALIGN + ' } '
    'glyph("B") { ' + OBSERVE_T2 + ALIGN + ' } '
    'glyph("C") { ' + ALIGN + ' }',
    {'A': RECT, 'B': RECT, 'C': RECT})
case('fp-global-tape-const-write-shadowed',
     r.codes == []
     and r.resource.get('shadow_identities') == [('tape', 't', 2)]
     and r.resource.get('shadow_targets') == [(5, 2)]
     and save_bytes([(5, 2)]) in r.prep_bytecode
     and r.bytecode['A'].startswith(restore_bytes([(5, 2)]))
     and r.bytecode['B'].startswith(restore_bytes([(5, 2)]))
     and r.resource.get('restore_glyphs') == ['A', 'B']
     and not r.bytecode['C'].startswith(restore_bytes([(5, 2)])),
     f'codes={r.codes} resource={r.resource}')
ft_discriminates('fp-global-tape-const-restore-discriminates', r, 6)

# 大域 tape 動的添字書込み: tape 全要素が S (g は対象外)。
# g=1, shadow=2..5, tape=6..9。
r = compile_source(
    'prep { var g: int = 7; tape<int, 4> t; } '
    'glyph("A") { compute { var i: int = 2; t[i] = 99; } '
    + ALIGN + ' } '
    'glyph("B") { ' + OBSERVE_T2 + ALIGN + ' }',
    {'A': RECT, 'B': RECT})
targets = [(6, 2), (7, 3), (8, 4), (9, 5)]
case('fp-global-tape-dynamic-write-shadowed',
     r.codes == []
     and r.resource.get('shadow_identities')
     == [('tape', 't', i) for i in range(4)]
     and r.resource.get('shadow_targets') == targets
     and save_bytes(targets) in r.prep_bytecode
     and r.bytecode['B'].startswith(restore_bytes(targets)),
     f'codes={r.codes} resource={r.resource}')
ft_discriminates('fp-global-tape-dynamic-restore-discriminates',
                 r, len(restore_bytes(targets)))

# asm 無し大域書込みも対象: S=[g]、保存・復元生成 + FT 判別
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { compute { g = 99; } ' + ALIGN + ' } '
    'glyph("B") { ' + OBSERVE + ALIGN + ' }',
    {'A': RECT, 'B': RECT})
case('fp-no-asm-global-write-shadowed',
     r.codes == []
     and r.resource.get('shadow_identities') == [('scalar', 'g')]
     and r.resource.get('shadow_targets') == [(1, 2)]
     and SAVE_FP in r.prep_bytecode
     and r.bytecode['A'].startswith(RESTORE_FP)
     and r.bytecode['B'].startswith(RESTORE_FP),
     f'codes={r.codes} resource={r.resource}')
ft_discriminates('fp-no-asm-restore-discriminates', r, len(RESTORE_FP))

# 複合代入 (スカラー/tape) も書込みとして対象化し、R にも入る
r = compile_source(
    'prep { var g: int = 7; tape<int, 4> t; } '
    'glyph("A") { compute { g += 92; t[1] += 5; } ' + ALIGN + ' }',
    {'A': RECT})
case('fp-compound-assign-shadowed',
     r.codes == []
     and r.resource.get('shadow_identities')
     == [('scalar', 'g'), ('tape', 't', 1)]
     and r.resource.get('restore_glyphs') == ['A'],
     f'codes={r.codes} resource={r.resource}')

# グリフ到達可能 fn の書込みは対象、prep のみ到達 fn と Dead fn の
# 書込みは S を拡大しない (h は対象外)
r = compile_source(
    'fpgm { fn fg() -> int { g = 99; return 0; } '
    'fn fp() -> int { h = 99; return 0; } '
    'fn fd() -> int { h = 55; return 0; } } '
    'prep { var g: int = 7; var h: int = 8; fp(); } '
    'glyph("A") { compute { var y: int = fg(); } ' + ALIGN + ' } '
    'glyph("B") { compute { var x: int = g; } ' + ALIGN + ' }',
    {'A': RECT, 'B': RECT})
case('fp-fn-context-shadow-scope',
     r.codes == []
     and r.resource.get('shadow_identities') == [('scalar', 'g')]
     and r.resource.get('restore_glyphs') == ['A', 'B'],
     f'codes={r.codes} resource={r.resource}')

# 既知 WS[] が大域 tape へ着地する不動点例: scalar1 + tape10、
# WS スロット6。s=0 では tape=2..11 で slot6=t[4] となり
# |R|=1>s、s=1 では shadow=2, tape=3..12 で slot6=t[3]、
# R={t[3]}, S=[t[3]] が最小有効解 (実割当で検証)。
r = compile_source(
    'prep { var g: int = 7; tape<int, 10> t; } '
    'glyph("A") { unsafe(AllowStackGlitch) { '
    'asm { PUSHB[0] 6; PUSHB[0] 99; WS[]; } } ' + ALIGN + ' } '
    'glyph("B") { compute { if (t[3] == 0) { '
    'unsafe(AllowStackGlitch) { '
    'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } '
    + ALIGN + ' }',
    {'A': RECT, 'B': RECT})
case('fp-known-ws-tape-fixedpoint-k6',
     r.codes == []
     and r.resource.get('shadow') == 1
     and r.resource.get('shadow_identities') == [('tape', 't', 3)]
     and r.resource.get('shadow_targets') == [(6, 2)]
     and save_bytes([(6, 2)]) in r.prep_bytecode
     and r.bytecode['B'].startswith(restore_bytes([(6, 2)])),
     f'codes={r.codes} resource={r.resource}')
ft_discriminates('fp-known-ws-tape-k6-restore-discriminates', r, 6)

# 未知 WS[] は G 全体 (スカラー + tape 全要素) を S にする
r = compile_source(
    'prep { var g: int = 7; tape<int, 3> t; } '
    'glyph("A") { unsafe(AllowStackGlitch) { '
    'asm { MPPEM[]; PUSHB[0] 99; WS[]; } } ' + ALIGN + ' }',
    {'A': RECT})
case('fp-unknown-ws-shadows-all-g',
     r.codes == []
     and r.resource.get('shadow_identities')
     == [('scalar', 'g')] + [('tape', 't', i) for i in range(3)],
     f'codes={r.codes} resource={r.resource}')

# R 外グリフには復元列を出さない (整列のみ / ローカル計算のみ)
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { compute { g = 99; } ' + ALIGN + ' } '
    'glyph("B") { compute { var x: int = g; } ' + ALIGN + ' } '
    'glyph("C") { ' + ALIGN + ' } '
    'glyph("D") { compute { var y: int = 1; } ' + ALIGN + ' }',
    {'A': RECT, 'B': RECT, 'C': RECT, 'D': RECT})
case('fp-restore-only-r-glyphs',
     r.codes == []
     and r.resource.get('restore_glyphs') == ['A', 'B']
     and r.bytecode['A'].startswith(RESTORE_FP)
     and r.bytecode['B'].startswith(RESTORE_FP)
     and not r.bytecode['C'].startswith(RESTORE_FP)
     and not r.bytecode['D'].startswith(RESTORE_FP),
     f'codes={r.codes} R={r.resource.get("restore_glyphs")}')

# =====================================================================
# fullpath: asm RS[] 記録・分類 (範囲外 TH116 / 範囲内受理 /
# 未知 RS は R 判定材料だが S は拡大しない)
# =====================================================================
def fp_rs(asm, extra_glyph=''):
    return compile_source(
        'prep { var g: int = 7; } '
        'glyph("A") { unsafe(AllowStackGlitch) { asm { ' + asm
        + ' } } ' + ALIGN + ' }' + extra_glyph,
        {'A': RECT, 'B': RECT})


r = fp_rs('PUSHB[0] 1; RS[]; POP[];')
case('fp-rs-in-range-allowed',
     r.codes == [] and r.resource.get('shadow') == 0
     and r.resource.get('asm_rs_reads') == [('glyph', None, 1)]
     and r.resource.get('restore_glyphs') == ['A'],
     f'codes={r.codes} resource={r.resource}')
# 予約スロット0 の RS も範囲内として受理
r = fp_rs('PUSHB[0] 0; RS[]; POP[];')
case('fp-rs-reserved-in-range-allowed', r.codes == [],
     f'codes={r.codes} reads={r.resource.get("asm_rs_reads")}')
r = fp_rs('PUSHW[0] 999; RS[]; POP[];')
case('fp-rs-out-of-range-th116', r.codes == ['TH116'],
     f'codes={r.codes} reads={r.resource.get("asm_rs_reads")}')
r = fp_rs('PUSHW[0] -1; RS[]; POP[];')
case('fp-rs-negative-th116', r.codes == ['TH116'], f'codes={r.codes}')
# RS スロット3 は s=0 では総量3の範囲外、s=1 (shadow=2, x=3) で
# 範囲内に入るため受理され S=[g] が付く (R は空)
r = fp_rs('PUSHB[0] 3; RS[]; POP[];',
          ' glyph("B") { compute { var x: int = 1; } '
          + ALIGN + ' }')
case('fp-rs-fixedpoint-s-grow-allowed',
     r.codes == [] and r.resource.get('shadow') == 1
     and r.resource.get('shadow_identities') == [('scalar', 'g')]
     and r.resource.get('restore_glyphs') == [],
     f'codes={r.codes} resource={r.resource}')
# prep 内 RS 範囲外も TH116、Dead fn 内 RS は分類しない
r = compile_source(
    'prep { var g: int = 7; unsafe(AllowStackGlitch) { '
    'asm { PUSHW[0] 999; RS[]; POP[]; } } } '
    'glyph("A") { ' + ALIGN + ' }', {'A': RECT})
case('fp-rs-prep-out-of-range-th116', r.codes == ['TH116'],
     f'codes={r.codes}')
r = compile_source(
    'fpgm { fn dead(p: int) -> int { unsafe(AllowStackGlitch) { '
    'asm { PUSHW[0] 999; RS[]; POP[]; } } return p; } } '
    'prep { var g: int = 7; } glyph("A") { ' + ALIGN + ' }',
    {'A': RECT})
case('fp-rs-dead-fn-excluded', r.codes == [], f'codes={r.codes}')
# 未知 RS 単独では S は拡大しないが、書込みグリフがある場合は
# 未知 RS グリフが R に入り復元列を受ける
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { unsafe(AllowStackGlitch) { '
    'asm { MPPEM[]; RS[]; POP[]; } } ' + ALIGN + ' }', {'A': RECT})
case('fp-rs-unknown-no-shadow-expansion',
     r.codes == [] and r.resource.get('shadow') == 0
     and r.resource.get('asm_rs_dynamic') == 1
     and r.resource.get('restore_glyphs') == ['A'],
     f'codes={r.codes} resource={r.resource}')
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { compute { g = 99; } ' + ALIGN + ' } '
    'glyph("B") { unsafe(AllowStackGlitch) { '
    'asm { MPPEM[]; RS[]; POP[]; } } ' + ALIGN + ' } '
    'glyph("C") { ' + ALIGN + ' }',
    {'A': RECT, 'B': RECT, 'C': RECT})
case('fp-rs-unknown-restore-target',
     r.codes == []
     and r.resource.get('restore_glyphs') == ['A', 'B']
     and r.bytecode['B'].startswith(RESTORE_FP)
     and not r.bytecode['C'].startswith(RESTORE_FP),
     f'codes={r.codes} R={r.resource.get("restore_glyphs")}')

# =====================================================================
# TH116 の資源フェーズ内優先 (TH101 と同時でも TH116、TH116 同士
# は pos 順)
# =====================================================================
import refparser as _rp  # noqa: E402
ordered = _rp.order_diagnostics([
    _rp.Diagnostic('TH101', 0), _rp.Diagnostic('TH116', 10),
    _rp.Diagnostic('TH116', 5), _rp.Diagnostic('TH102', 1)])
case('th116-resource-priority-unit',
     [(d.code, d.pos) for d in ordered] == [('TH116', 5)],
     f'{[(d.code, d.pos) for d in ordered]}')
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { compute { tape<int, 65534> t; t[0] = 1; } '
    'unsafe(AllowStackGlitch) { asm { PUSHB[1] 0, 99; WS[]; } } '
    + ALIGN + ' }', {'A': RECT})
case('fp-th116-beats-th101',
     r.codes == ['TH116']
     and {d.code for d in r.all_diagnostics} == {'TH116', 'TH101'}
     and r.resource.get('storage') == 65536,
     f'codes={r.codes} all={[(d.code, d.pos) for d in r.all_diagnostics]}')

# =====================================================================
# stab 会計: 一律20 (期待値変更 K06 round2 統合: 旧 Continuous
# max(20,16+4P) はダミー水増し。並行RNG生成で仕様5.6.2(8)改訂)
# =====================================================================
def stab_src(stepping):
    return ('unsafe(AllowCorruptor) glyph("A") { ' + ALIGN +
            ' stab { interval = 2.frames; stepping = ' + stepping +
            '; displacement { default = 0.5.px; } } }')


def subdiv_rect(p):
    per = p // 4
    pts = []
    for i in range(per):
        pts.append((100 + 400 * i // per, 0))
    for i in range(per):
        pts.append((500, 700 * i // per))
    for i in range(per):
        pts.append((500 - 400 * i // per, 700))
    for i in range(per):
        pts.append((100, 700 - 700 * i // per))
    return [pts]


r = compile_source(stab_src('Continuous'), {'A': RECT})   # P=4
case('fp-stab-continuous-accounting-p4',
     r.codes == []
     and r.resource.get('stab_slots') == {'A': 20}
     and r.resource['storage_regions']['glyph_ephemeral'] == 20
     and r.resource.get('storage_match') is True
     and r.resource.get('generated_storage')
     == r.resource.get('storage'),
     f'codes={r.codes} resource={r.resource}')
r = compile_source(stab_src('Discrete'), {'A': RECT})     # P=4
case('fp-stab-discrete-accounting-p4',
     r.codes == []
     and r.resource.get('stab_slots') == {'A': 20}
     and r.resource['storage_regions']['glyph_ephemeral'] == 20
     and r.resource.get('storage_match') is True,
     f'codes={r.codes} resource={r.resource}')
r = compile_source(stab_src('Continuous'), {'A': subdiv_rect(8)})
case('fp-stab-continuous-accounting-p8',
     r.codes == []
     and r.resource.get('stab_slots') == {'A': 20}
     and r.resource['storage_regions']['glyph_ephemeral'] == 20
     and r.resource.get('storage_match') is True,
     f'codes={r.codes} resource={r.resource}')

# =====================================================================
# 致命診断済みでも計画総量を表示し、計画不能時は fallback 明示
# =====================================================================
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { compute { var x: int = nosuch; } ' + ALIGN + ' }',
    {'A': RECT})
case('fp-fatal-plan-total',
     r.codes == ['TH010']
     and r.resource.get('storage_fallback') is False
     and r.resource.get('storage_source') == 'plan'
     and r.resource.get('storage')
     == sum(r.resource['storage_regions'].values()),
     f'codes={r.codes} resource={r.resource}')
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { compute { g.x = 1; } ' + ALIGN + ' }',
    {'A': RECT})
case('fp-fatal-fallback-explicit',
     bool(r.codes)
     and r.resource.get('storage_fallback') is True
     and r.resource.get('storage_source') == 'fallback'
     and r.resource.get('storage_regions') is None,
     f'codes={r.codes} resource={r.resource}')

# =====================================================================
# Modify: 直接 Program API (DejaVu BaseStorage=153, g=153, shadow=154)
# =====================================================================
ALIGN_OPS = [("align", ("stem", "Leftmost")),
             ("align", ("stem", "Rightmost")),
             ("align", ("edge", "Baseline"))]
RESTORE_MD = bytes([0xB0, 153, 0xB0, 154, 0x43, 0x42])
SAVE_MD = bytes([0xB0, 154, 0xB0, 153, 0x43, 0x42])
SHPIX3 = bytes([0x01, 0xB1, 3, 64, 0x38])


def md_program(raw, functions=None, prep=None):
    return gen.Program(
        glyphs=[
            gen.GlyphProgram(0x48, ops=list(ALIGN_OPS),
                             scalar_stmts=[('raw', raw)]),
            gen.GlyphProgram(
                0x41, ops=[("align", ("edge", "Baseline"))],
                ignore_dof=True,
                scalar_stmts=[('if', ('bin', '==', ('var', 'g'),
                                       ('lit', 7)),
                               [('raw', SHPIX3)], None)])],
        functions=functions or {},
        prep_stmts=prep if prep is not None
        else [('decl', 'g', ('lit', 7))])


def md_generate(program, config=None):
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        generated = gen.modify_generated(
            DEJAVU, out, config or mp.ModifyConfig(mode="keep-append"),
            program)
        return generated, Path(out).read_bytes()


def md_expect(name, program, want_code):
    try:
        md_generate(program)
    except mp.ModifyError as e:
        case(name, e.code == want_code, f'({e.code}: {e.message})')
    else:
        case(name, False, '(エラーにならなかった)')


# 定数 WS[] 大域: 保存・復元生成 + 判別
generated, font_bytes = md_generate(
    md_program(bytes([0xB8, 0, 153, 0xB0, 99, 0x42])))
plan = generated.storage_plan
gid_a = generated.glyph_gids[0x41]
code_a = generated.payload.glyph_instr[gid_a]
case('md-shadow-plan-targets',
     plan.shadow_targets == [(153, 154)] and plan.has_asm
     and plan.regions['shadow'] == (154, 1),
     f'targets={plan.shadow_targets} regions={plan.regions}')
case('md-shadow-save-in-prep', SAVE_MD in generated.payload.prep,
     generated.payload.prep.hex())
case('md-shadow-restore-glyph-head',
     code_a.startswith(RESTORE_MD)
     and all(c.startswith(RESTORE_MD)
             for c in generated.payload.glyph_instr.values()),
     code_a[:12].hex())
case('md-shadow-used-slots', {153, 154} <= set(generated.used_slots),
     f'used={sorted(generated.used_slots)}')

# 永続 Storage 模擬: 破壊列 (WS g=99) + 生成 A 列を 1 ロードで実行。
# 対照は復元列を剥がした生成 A 列。
corrupt = bytes([0xB8, 0, 153, 0xB0, 99, 0x42])
sim = with_glyph_program(font_bytes, 'A', corrupt + code_a)
ctrl = with_glyph_program(font_bytes, 'A',
                          corrupt + code_a[len(RESTORE_MD):])
sim_pts = run_ft(sim, (gid_a,), ppem=32)
ctrl_pts = run_ft(ctrl, (gid_a,), ppem=32)
for binary in ('ftrun', 'ftrun2121'):
    dx = sim_pts[binary][0][1][3][0] - ctrl_pts[binary][0][1][3][0]
    case(f'md-restore-discriminates-{binary}',
         sim_pts[binary][0][0] == 'err=0' and dx == 64,
         f'pt3x restore={sim_pts[binary][0][1][3][0]} '
         f'control={ctrl_pts[binary][0][1][3][0]}')

# 動的 WS[]: ppem=32 で MPPEM+121=153 (g) を破壊。TH116 にならない。
dyn_raw = bytes([0x4B, 0xB0, 121, 0x60, 0xB0, 99, 0x42])
generated, font_bytes = md_generate(md_program(dyn_raw))
code_a = generated.payload.glyph_instr[generated.glyph_gids[0x41]]
case('md-ws-dynamic-allowed',
     generated.storage_plan.shadow_targets == [(153, 154)]
     and code_a.startswith(RESTORE_MD),
     f'targets={generated.storage_plan.shadow_targets}')
sim = with_glyph_program(font_bytes, 'A', dyn_raw + code_a)
ctrl = with_glyph_program(font_bytes, 'A',
                          dyn_raw + code_a[len(RESTORE_MD):])
sim_pts = run_ft(sim, (generated.glyph_gids[0x41],), ppem=32)
ctrl_pts = run_ft(ctrl, (generated.glyph_gids[0x41],), ppem=32)
for binary in ('ftrun', 'ftrun2121'):
    dx = sim_pts[binary][0][1][3][0] - ctrl_pts[binary][0][1][3][0]
    case(f'md-dynamic-restore-discriminates-{binary}', dx == 64,
         f'pt3x restore={sim_pts[binary][0][1][3][0]} '
         f'control={ctrl_pts[binary][0][1][3][0]}')

# TH116 / TH073 分類
md_expect('md-ws-shadow-th116',
          md_program(bytes([0xB8, 0, 154, 0xB0, 99, 0x42])), 'TH116')
md_expect('md-ws-reserved-th116',
          md_program(bytes([0xB1, 0, 99, 0x42])), 'TH116')
md_expect('md-ws-out-of-range-th116',
          md_program(bytes([0xB8, 0x27, 0x0F, 0xB0, 99, 0x42])),
          'TH116')
# 旧期待 TH073 の是正理由: Modify 側も同設計へ追随し、既存
# スロットへの既知 WS[] は TH116 になった。
md_expect('md-ws-existing-th116',
          md_program(bytes([0xB1, 5, 99, 0x42])), 'TH116')

# フレーム: g,h=153,154 shadow=155,156 frame=157 (f の p)
frame_prep = [('decl', 'g', ('lit', 7)),
              ('decl', 'h', ('call', 'f', [('lit', 1)]))]
md_expect('md-ws-other-frame-th116',
          md_program(bytes([0xB8, 0, 157, 0xB0, 99, 0x42]),
                     functions={'f': {'params': ['p'], 'body': [
                         ('return', ('var', 'p'))]}},
                     prep=frame_prep),
          'TH116')
generated, _ = md_generate(md_program(
    SHPIX3,
    functions={'f': {'params': ['p'], 'body': [
        ('raw', bytes([0xB8, 0, 157, 0xB0, 99, 0x42])),
        ('return', ('var', 'p'))]}},
    prep=frame_prep))
case('md-ws-own-frame-allowed',
     generated.storage_plan.frame_base == 157
     and generated.storage_plan.shadow_targets
     == [(153, 155), (154, 156)],
     f'frame_base={generated.storage_plan.frame_base} '
     f'targets={generated.storage_plan.shadow_targets}')

# prep=keep では shadow 保存が書出されないため止める
try:
    md_generate(md_program(bytes([0xB8, 0, 153, 0xB0, 99, 0x42])),
                mp.ModifyConfig(components={'prep': 'keep'}))
    case('md-shadow-prep-keep-th073', False, '(エラーにならなかった)')
except mp.ModifyError as e:
    case('md-shadow-prep-keep-th073', e.code == 'TH073',
         f'({e.code}: {e.message})')

# raw WS 解析単体 (定数畳み込み・IF/ELSE 両枝・動的)
case('md-analyze-raw-ws',
     splan.analyze_raw_ws(bytes([0xB8, 0, 200, 0xB0, 47, 0x61,
                                 0xB0, 99, 0x42])) == [153]
     and splan.analyze_raw_ws(bytes([0x4B, 0xB0, 15, 0x61,
                                     0xB0, 99, 0x42])) == [None]
     and splan.analyze_raw_ws(bytes([0xB0, 1, 0x58, 0xB1, 10, 99,
                                     0x42, 0x1B, 0xB1, 11, 99, 0x42,
                                     0x59])) == [10, 11]
     and splan.analyze_raw_ws(SHPIX3) == [])

# =====================================================================
# Modify ソース経路: 既存スロットへの asm WS[] は TH116、asm あり
# + グリフ大域書込みでは shadow 保存・復元が生成される
# =====================================================================
SRC = ('prep { var g: int = 7; } '
       'glyph("I") { VerticalPair.Leftmost.AlignToGrid(); '
       'HorizontalBar.Middle.AlignToGrid(); '
       'compute { g = 99; if (g == 99) { '
       'unsafe(AllowStackGlitch) { asm { PUSHB[1] 3, 64; SHPIX[]; } } '
       '} } } '
       'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
       'HorizontalBar.Middle.AlignToGrid(); '
       'compute { if (g == 7) { unsafe(AllowStackGlitch) { '
       'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } }')
with tempfile.TemporaryDirectory() as td:
    out = str(Path(td) / 'src-out.ttf')
    generated = srcmod.modify_source(DEJAVU, out, mp.ModifyConfig(), SRC)
    font_bytes = Path(out).read_bytes()
plan = generated.storage_plan
code_a = generated.payload.glyph_instr[generated.glyph_gids[0x48]]
case('md-source-shadow-generated',
     plan.shadow_targets == [(153, 154)]
     and SAVE_MD in generated.payload.prep
     and code_a.startswith(RESTORE_MD),
     f'targets={plan.shadow_targets} prep={generated.payload.prep.hex()}')
sim = with_glyph_program(font_bytes, 'H', corrupt + code_a)
ctrl = with_glyph_program(font_bytes, 'H',
                          corrupt + code_a[len(RESTORE_MD):])
sim_pts = run_ft(sim, (generated.glyph_gids[0x48],), ppem=32)
ctrl_pts = run_ft(ctrl, (generated.glyph_gids[0x48],), ppem=32)
for binary in ('ftrun', 'ftrun2121'):
    dx = sim_pts[binary][0][1][3][0] - ctrl_pts[binary][0][1][3][0]
    # pt3 は内側ステムで IUP 補間が加わるため dx=83 (64+19)
    case(f'md-source-restore-discriminates-{binary}', dx == 83,
         f'pt3x restore={sim_pts[binary][0][1][3][0]} '
         f'control={ctrl_pts[binary][0][1][3][0]}')

try:
    with tempfile.TemporaryDirectory() as td:
        srcmod.modify_source(
            DEJAVU, str(Path(td) / 'x.ttf'), mp.ModifyConfig(),
            'prep { var g: int = 7; } glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); '
            'HorizontalBar.Middle.AlignToGrid(); '
            'unsafe(AllowStackGlitch) { asm { PUSHB[1] 1, 99; WS[]; } } }')
    case('md-source-asm-ws-th116', False, '(エラーにならなかった)')
except mp.ModifyError as e:
    # slot1 は Keep+Append では既存スロット範囲のため TH116
    # (旧期待 TH073 は Modify 側の同設計追随で是正)
    case('md-source-asm-ws-th116', e.code == 'TH116',
         f'({e.code}: {e.message})')

# ソース asm WS[] スロット0: TH116 が TH073 に潰されず先行する
# (旧期待 TH073 先行は Modify 側の同設計追随で是正)
try:
    with tempfile.TemporaryDirectory() as td:
        srcmod.modify_source(
            DEJAVU, str(Path(td) / 'x.ttf'), mp.ModifyConfig(),
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
            'Baseline.AlignToGrid(); unsafe(AllowStackGlitch) '
            '{ asm { PUSHB[1] 0, 1; WS[]; } } }')
    case('md-source-asm-ws0-th116-precedence', False,
         '(エラーにならなかった)')
except mp.ModifyError as e:
    case('md-source-asm-ws0-th116-precedence', e.code == 'TH116',
         f'({e.code}: {e.message})')

print(f"{'FAIL' if fails else 'PASS'} d03-e03-shadow "
      f"({len(fails)} failures: {fails}; "
      f"{len(residuals)} residual FAIL: {residuals})")
sys.exit(1 if fails else 0)
