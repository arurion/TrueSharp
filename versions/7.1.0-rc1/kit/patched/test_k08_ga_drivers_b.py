#!/usr/bin/env python3
"""K08担当B: GA数値14行のうち残り9行の棚卸し・再現ドライバ。

対象行 (GA報告 §2/§4 の「ドライバ欠落／GA数値なし」14行のうち):
  B1 スタック・呼出深度          GA数値なし -> 7.1で新規に条件を固定して実測
  B2 tape ゼロ初期化             GA数値なし -> 同上
  B3 呼出深度32/33               GA数値なし -> 同上 (仕様5.2/5.5.3(9)の上限32)
  B4 Storage復帰                 GA数値なし -> 同上
  B5 stab Discrete               GA数値なし -> 同上
  B6 コード断片85/221            GA原数値あり -> 抽出手順を実装して現行仕様で再計数
  B7 診断優先順位19連鎖          GA原数値あり -> 同上
  B8 スタック静的解析 vs 実測    GA数値なし -> 同上
  B9 整合チェック                GA数値なし -> 同上

合否の分離 (分母明示):
  - ドライバ検査 PASS/FAIL: 本ファイルが新規に固定した条件・抽出手順の
    完結性 (全件分類、循環なし、整合等式など) に対する判定。
    失敗または空 (検査0件) は非0終了。
  - GA原数値再現 PASS/FAIL: B6 (221件中85件) と B7 (太字＞連鎖19件)
    の原数値が現行仕様・本抽出手順で再現するかの判定。期待値を
    書き換えて合わせない。再現しなければ明示FAIL行として印字するが、
    ドライバ自体の終了コードとは分ける (GA数値の不一致は、抽出が
    完結して不一致を正直に報告できたこと自体とは別問題のため)。

既存資産の活用: fullpath.compile_source (単一入口)、
test_d03_e03_shadow.py の連結模擬手法、test_k06_stab.py の
Discrete参照モデル、tsdrive.py + ftruncnt、refparser.py、
spec/truesharp-spec-7.1.0-rc1-draft.md。
一時ファイルは NamedTemporaryFile / vtlib.temp_ttf (mkstemp) のみ。
tsdrive が作る t_fz_<pid>.ttf は実行後に削除する。
GA・完了・凍結の宣言ではない。
"""
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SPEC = ROOT / "spec" / "truesharp-spec-7.1.0-rc1-draft.md"
sys.path.insert(0, str(HERE))
os.chdir(HERE)

from fullpath import compile_source            # noqa: E402
from stage2_cases import RECT, run_outline     # noqa: E402
from vtlib import op, pushb                    # noqa: E402
from tsc import PCS                            # noqa: E402
import refparser                               # noqa: E402
from fontTools.ttLib import TTFont             # noqa: E402

ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
FLAGS = '8088'          # FT_LOAD_NO_AUTOHINT|NO_BITMAP|PEDANTIC

DRIVER_PASS = DRIVER_FAIL = 0
GA_PASS = GA_FAIL = 0
ROWS = []


def case(name, ok, detail=''):
    """ドライバ検査 (新規固定条件・抽出完結性)。"""
    global DRIVER_PASS, DRIVER_FAIL
    if ok:
        DRIVER_PASS += 1
        print(f'PASS {name} {detail}')
    else:
        DRIVER_FAIL += 1
        print(f'FAIL {name} {detail}')


def ga_case(name, ok, detail=''):
    """GA原数値の再現判定。ドライバ合否・終了コードとは分ける。"""
    global GA_PASS, GA_FAIL
    if ok:
        GA_PASS += 1
        print(f'GA-PASS {name} {detail}')
    else:
        GA_FAIL += 1
        print(f'GA-FAIL {name} {detail} '
              f'(GA原数値は現行仕様・本抽出手順では未再現。'
              f'期待値は書き換えていない)')


def row(rid, name, klass, denom):
    ROWS.append(rid)
    print(f'ROW {rid} {name} | 分類={klass} | 分母={denom}')


def run_ftruncnt(font_bytes, gid=1, ppem=16):
    """ftruncnt 1回実行: (err, {range: [(count, maxtop), ...]})。"""
    fd, path = tempfile.mkstemp(prefix='k08b-', suffix='.ttf')
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(font_bytes)
        o = subprocess.run(
            [str(HERE / 'ftruncnt'), path, str(ppem), '35', FLAGS,
             str(gid)], capture_output=True, text=True, timeout=300,
            env=dict(os.environ, INSCNT='1'))
    finally:
        os.unlink(path)
    m = re.search(r'gid=%d err=(\d+)' % gid, o.stdout)
    ranges = {}
    for rng, cnt, top in re.findall(
            r'INSCNT range=(\d) count=(\d+) maxtop=(\d+)', o.stderr):
        ranges.setdefault(int(rng), []).append((int(cnt), int(top)))
    return (int(m.group(1)) if m else -1), ranges


def run_ft(font_bytes, gids, ppem=16):
    """両FreeTypeビルドで gids を順にロードし (err文字列, 座標列) を返す。
    test_d03_e03_shadow.py の run_ft と同じ判別手法。"""
    out = {}
    fd, path = tempfile.mkstemp(prefix='k08b-', suffix='.ttf')
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(font_bytes)
        for binary in ('ftrun', 'ftrun2121'):
            r = subprocess.run(
                [str(HERE / binary), path, str(ppem), '35', FLAGS]
                + [str(g) for g in gids],
                capture_output=True, text=True, timeout=300)
            rows = []
            for line in r.stdout.strip().split('\n'):
                parts = line.split()
                pts = [tuple(int(v) for v in p.split(','))
                       for p in parts[3:]] if len(parts) > 3 else []
                rows.append((parts[1] if len(parts) > 1 else '?', pts))
            out[binary] = rows
    finally:
        os.unlink(path)
    return out


def with_glyph_program(font_bytes, glyph_name, program):
    font = TTFont(io.BytesIO(font_bytes))
    font['glyf'][glyph_name].program.fromBytecode(program)
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


spec_lines = SPEC.read_text(encoding='utf-8').splitlines()
# 本文 = 7.4 変更履歴より前 (履歴中の主張文自体を数えない)
body_end = next(i for i, l in enumerate(spec_lines)
                if l.startswith('### 7.4'))
body_lines = spec_lines[:body_end]
body = '\n'.join(body_lines)
print(f'spec={SPEC} lines={len(spec_lines)} body_lines={body_end} '
      f'(7.4変更履歴より前)')

# =====================================================================
# B1 スタック・呼出深度 (GA数値なし -> 新規固定)
# 条件: ヘルパ使用プログラム7種を単一入口でコンパイルし、静的
# peak/depth と ftruncnt 実測 maxtop (glyph range=3) を並記する。
# 判定は codes空・err=0・depth<=32・maxtop<=256 のみ。resource['peak']
# は幾何Phase分やヘルパ内部ピークの算入範囲が一様でないため
# maxtop との大小は判定に使わず、値の並記に留める (B8が静的vs実測の
# 判定行)。加えて入れ子式の静的ピーク境界 256受理/257 TH102。
# =====================================================================
b1_cases = {
    'divmod': 'var a: int = ppem; var x: int = 100 / a + 100 % a;',
    'bitop': 'var a: int = ppem; var x: int = (a & 12) | (a ^ 5);',
    'ashr': 'var a: int = ppem * 1000; var x: int = a >> 3;',
    'shl': 'var a: int = ppem; var x: int = a << 3;',
    'tape17': 'tape<int, 17> t; t[16] = ppem; var x: int = t[16] + t[0];',
    'cast-px': 'var a: funits = 100.funits; var x: px = cast<px>(a);',
    'mul': 'var a: int = ppem * 12345; var x: int = a * a;',
}
row('B1', 'スタック・呼出深度', 'GA数値なし→7.1新規固定実測',
    f'ヘルパ使用プログラム{len(b1_cases)}種+ftruncnt各1回'
    f'+ピーク境界2件')
for name, body_src in b1_cases.items():
    r = compile_source(
        f'glyph("A") {{ compute {{ {body_src} }} {ALIGN} }}',
        {'A': RECT})
    err, ranges = (-1, {})
    if r.font_bytes:
        err, ranges = run_ftruncnt(r.font_bytes)
    tops = [t for _, t in ranges.get(3, [])]
    maxtop = max(tops) if tops else None
    case(f'B1-{name}',
         r.codes == [] and err == 0
         and (r.resource.get('depth') or 0) <= 32
         and maxtop is not None and maxtop <= 256,
         f'codes={r.codes} static_peak={r.resource.get("peak")} '
         f'depth={r.resource.get("depth")} '
         f'helpers={r.resource.get("helpers")} '
         f'measured_maxtop={maxtop} err={err}')
for nest, want in ((255, []), (256, ['TH102'])):
    expr = '1'
    for _ in range(nest):
        expr = f'(1 + {expr})'
    r = compile_source(f'prep {{ var x: int = {expr}; }}')
    case(f'B1-peak-boundary-nest{nest}', r.codes == want,
         f'codes={r.codes} peak={r.resource.get("peak")} want={want}')

# =====================================================================
# B2 tape ゼロ初期化 (GA数値なし -> 新規固定)
# 条件: prep大域 tape N=1/16/17/100 は全要素合計を観測
# (res=合計を pt0 の SHPIX 変位として両ビルドで読む。対照として
# t[0]=5 を先に書いた版で変位5になることを確認し、観測経路自体を
# 判別する)。N=255/65534 は合計ループが後方ジャンプ上限を超える
# ため、コンパイル・深度・ftruncnt命令数/ピークと端点スポット確認
# (65534は t[0]+t[32767]+t[65533]) で判定する。
# 仕様3.3: N<=16インライン、N>16は tz_0..tz_k、N=65534で深度12・
# ピーク3・総命令数約352,207 (<1,000,000)。
# =====================================================================
row('B2', 'tape ゼロ初期化', 'GA数値なし→7.1新規固定実測',
    'N=1/16/17/100 全要素合計×両ビルド+対照、N=255/65534 命令数・深度')
OBS_RES = op('SVTCA1') + pushb([0]) + PCS(1) + op('RS') + op('SHPIX')
for n in (1, 16, 17, 100):
    for ctrl in (False, True):
        write = 't[0] = 5; ' if ctrl else ''
        src = (f'prep {{ var res: int = 0; tape<int, {n}> t; }} '
               f'glyph("A") {{ compute {{ {write}var s: int = 0; '
               f'for (var i: int = 0; i < {n}; i += 1) '
               f'{{ s += t[i]; }} res = s; }} {ALIGN} }}')
        r = compile_source(src, {'A': RECT})
        delta = {}
        if r.ok:
            pts = run_outline(RECT, r.bytecode['A'] + OBS_RES, ppem=16,
                              prep=r.prep_bytecode,
                              fpgm=r.fpgm_bytecode)
            delta = {b: pts[b][0][0] - 64 for b in pts}
        want = 5 if ctrl else 0
        case(f'B2-sum-N{n}-{"control-t0=5" if ctrl else "zero"}',
             r.codes == [] and delta == {'ftrun': want,
                                         'ftrun2121': want},
             f'codes={r.codes} delta={delta} want={want}両ビルド')
for n, want_depth in ((255, 4), (65534, 12)):
    r = compile_source(
        f'prep {{ tape<int, {n}> t; }} glyph("A") {{ {ALIGN} }}',
        {'A': RECT})
    err, ranges = (-1, {})
    if r.font_bytes:
        err, ranges = run_ftruncnt(r.font_bytes)
    prep_counts = [c for c, _ in ranges.get(2, [])]
    prep_tops = [t for _, t in ranges.get(2, [])]
    ok = (r.codes == [] and err == 0
          and r.resource.get('depth') == want_depth
          and r.resource.get('peak') == 3
          and prep_counts and max(prep_tops) == 3)
    if n == 65534:
        ok = ok and 352207 <= max(prep_counts) < 1000000
    case(f'B2-large-N{n}', ok,
         f'codes={r.codes} depth={r.resource.get("depth")} '
         f'peak={r.resource.get("peak")} tz={r.resource.get("tz_helpers")} '
         f'prep_inscnt={prep_counts} prep_maxtop={prep_tops} err={err} '
         f'(仕様3.3の352,207はprep列のみの数。実測はINSTCTRL等を含む)')
# 65534 端点スポット確認 (合計ループは上限超過のため3点のみ)
# res大域を足すと 1(予約)+1+65534=65536 で TH101 になるため、
# 非ゼロなら pt3 を64ずらす条件観測で読む (変位0がゼロの証拠。
# 観測経路の判別は上の N<=100 対照で済んでいる)。
r = compile_source(
    'prep { tape<int, 65534> t; } '
    'glyph("A") { compute { if (t[0] + t[32767] + t[65533] != 0) { '
    'unsafe(AllowStackGlitch) { '
    'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } '
    + ALIGN + ' }', {'A': RECT})
delta = {}
if r.ok and r.font_bytes:
    # run_outline の組立フォントは maxStorage=20000 固定で
    # 65534スロットに足りないため、計画値で合成された font_bytes を使う
    pts = run_ft(r.font_bytes, (1,))
    delta = {b: pts[b][0][1][3][0] - 64 for b in pts
             if pts[b][0][0] == 'err=0'}
case('B2-N65534-spot-zero',
     r.codes == [] and delta == {'ftrun': 0, 'ftrun2121': 0},
     f'codes={r.codes} delta={delta} (t[0]+t[32767]+t[65533]!=0なら64)')

# =====================================================================
# B3 呼出深度32/33 (GA数値なし -> 新規固定、仕様5.2/5.5.3(9))
# 条件: ユーザー関数チェーン深度32受理/33 TH112、Dead40受理、
# 共有ヘルパ深度算入の境界 (葉で除算=signed_tdiv深度2を使う場合、
# ユーザー30段+2=32受理、31段+2=33はTH112のはず。仕様5.5.3(9)
# 「mod_mul_div[深度2]を呼び出す場合のユーザー関数ネスト上限は30段」
# と同型)。tz深度はB2のN=65534で12を確認済み。
# =====================================================================
row('B3', '呼出深度32/33', 'GA数値なし→7.1新規固定実測',
    'チェーン32/33、Dead40、ヘルパ算入境界30/31段+深度2')


def chain(n, leaf='p', entry=True):
    src = ('fpgm { ' + ' '.join(
        f'fn f{i}(p: int) -> int {{ return f{i + 1}(p); }}'
        for i in range(n))
        + f' fn f{n}(p: int) -> int {{ return {leaf}; }} }}')
    if entry:
        src += ' prep { var x: int = f0(7); }'
    return src


r = compile_source(chain(31))          # f0..f31 = 32段
case('B3-depth32-accepted',
     r.codes == [] and r.resource.get('depth') == 32,
     f'codes={r.codes} depth={r.resource.get("depth")}')
r = compile_source(chain(32))          # 33段
case('B3-depth33-TH112',
     r.codes == ['TH112'] and r.resource.get('depth') == 33,
     f'codes={r.codes} depth={r.resource.get("depth")}')
r = compile_source(chain(40, entry=False)
                   + f' glyph("A") {{ {ALIGN} }}', {'A': RECT})
case('B3-dead40-accepted', r.codes == [], f'codes={r.codes}')
r = compile_source(chain(29, leaf='100 / p'))   # 30段+ヘルパ深度2=32
case('B3-helper-depth-30+2-accepted',
     r.codes == [] and 'signed_tdiv' in r.resource.get('helpers', []),
     f'codes={r.codes} depth={r.resource.get("depth")} '
     f'helpers={r.resource.get("helpers")}')
r = compile_source(chain(30, leaf='100 / p'))   # 31段+2=33 -> TH112のはず
case('B3-helper-depth-31+2-TH112', r.codes == ['TH112'],
     f'codes={r.codes} depth={r.resource.get("depth")} '
     f'helpers={r.resource.get("helpers")} '
     f'(仕様5.5.3(9): ヘルパ深度を含む総深度<=32。'
     f'31段+ signed_tdiv深度2 = 33)')

# =====================================================================
# B4 Storage復帰 (GA数値なし -> 新規固定)
# 条件: test_d03_e03_shadow.py の連結模擬 (破壊列A+B列を1ロードで
# 実行し永続Storageラスタライザを模擬。復元列を剥がした対照との
# 座標差64で判別。FreeType自体のグリフ間リセットでは判別できない
# ことは同テストで確認済みのため、ここでは連結判別のみ判定に使う)。
# ケース: (a) asm定数WS[]で大域スカラー破壊、(b) 言語書込みで
# 大域tape要素破壊。各両ビルド。
# =====================================================================
row('B4', 'Storage復帰', 'GA数値なし→7.1新規固定実測',
    '破壊2種×両ビルド、連結模擬vs復元剥がし対照の座標差')
OBSERVE_G = ('compute { if (g == 7) { unsafe(AllowStackGlitch) { '
             'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } ')
OBSERVE_T2 = ('compute { if (t[2] == 0) { unsafe(AllowStackGlitch) { '
              'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } ')


def restore_discriminates(name, r, restore_len):
    if not r.font_bytes:
        case(name, False, f'codes={r.codes} font_bytes空')
        return
    sim = with_glyph_program(r.font_bytes, 'B',
                             r.bytecode['A'] + r.bytecode['B'])
    ctrl = with_glyph_program(r.font_bytes, 'B',
                              r.bytecode['A']
                              + r.bytecode['B'][restore_len:])
    sim_pts = run_ft(sim, (2,))
    ctrl_pts = run_ft(ctrl, (2,))
    for binary in ('ftrun', 'ftrun2121'):
        dx = sim_pts[binary][0][1][3][0] - ctrl_pts[binary][0][1][3][0]
        case(f'{name}-{binary}',
             sim_pts[binary][0][0] == 'err=0' and dx == 64,
             f'pt3x restore={sim_pts[binary][0][1][3][0]} '
             f'control={ctrl_pts[binary][0][1][3][0]} dx={dx} want=64')


r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { unsafe(AllowStackGlitch) { '
    'asm { PUSHB[1] 1, 99; WS[]; } } ' + ALIGN + ' } '
    'glyph("B") { ' + OBSERVE_G + ALIGN + ' }',
    {'A': RECT, 'B': RECT})
case('B4-asm-ws-shadow-plan',
     r.codes == [] and r.resource.get('shadow_targets') == [(1, 2)]
     and r.resource.get('restore_glyphs') == ['A', 'B'],
     f'codes={r.codes} targets={r.resource.get("shadow_targets")} '
     f'R={r.resource.get("restore_glyphs")}')
restore_discriminates('B4-asm-ws-restore', r, 6)

r = compile_source(
    'prep { var g: int = 7; tape<int, 4> t; } '
    'glyph("A") { compute { t[2] = 99; } ' + ALIGN + ' } '
    'glyph("B") { ' + OBSERVE_T2 + ALIGN + ' }',
    {'A': RECT, 'B': RECT})
case('B4-tape-write-shadow-plan',
     r.codes == []
     and r.resource.get('shadow_identities') == [('tape', 't', 2)]
     and r.resource.get('restore_glyphs') == ['A', 'B'],
     f'codes={r.codes} identities={r.resource.get("shadow_identities")} '
     f'targets={r.resource.get("shadow_targets")} '
     f'R={r.resource.get("restore_glyphs")}')
restore_discriminates('B4-tape-write-restore', r, 6)

# =====================================================================
# B5 stab Discrete (GA数値なし -> 新規固定)
# 条件: RandomSinglePoint/Discrete、RECT 4頂点、k=1 (t=0..3,-1,-2,-7,
# 5,100) と k=5・default=-0.5px (t=0,1,4,5,6,-1,-5,-6,23) を
# test_k06_stab.py の参照モデル (seed/warmup/target/ux/uy消費順) と
# 両ビルドで照合。時刻は Storage[0] へ prep で注入。加えて生成
# サイズのP非依存 (P=10 vs 1000 のバイトコード長差<=2)。
# select=All の完走上限は条件に含めない (UNINTEGRATED残)。
# =====================================================================
row('B5', 'stab Discrete', 'GA数値なし→7.1新規固定実測',
    'k=1/k=5 各9時刻×両ビルド=36実行、サイズP=10/1000')


def _adv(x):
    y = 16807 * (x % 127773) - 2836 * (x // 127773)
    return y + 2147483647 if y < 0 else y


def stab_field(s, p, amp, gid=1):
    x = ((s ^ (gid * 32749)) & 0x7fffffff) % 2147483646 + 1
    x = _adv(x)
    pt = x % p
    x = _adv(x)
    ux = x
    x = _adv(x)
    uy = x

    def d(u, a):
        return ((1 if u % 2 == 0 else -1)
                * (1 if a >= 0 else -1) * ((u - 1) % (abs(a) + 1)))
    return pt, d(ux, amp), d(uy, amp)


def stab_expected(base, t, k, amp):
    s = t // k
    pt, dx, dy = stab_field(s, len(base), amp)
    out = list(base)
    out[pt] = (out[pt][0] + dx, out[pt][1] + dy)
    return out


def stab_src(k, disp):
    return (f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} '
            f'stab {{ interval = {k}.frames; stepping = Discrete; '
            f'select = RandomSinglePoint; '
            f'displacement {{ default = {disp}; }} }} }}')


base_r = compile_source(f'glyph("A") {{ {ALIGN} }}')
base_rect = run_outline(RECT, base_r.bytecode['A'], ppem=16)['ftrun']
case('B5-base-rect',
     base_rect == [(64, 0), (448, 0), (448, 704), (64, 704)],
     f'{base_rect}')
for name, k, disp, amp, ts in (
        ('k1', 1, '0.5.px', 32, (0, 1, 2, 3, -1, -2, -7, 5, 100)),
        ('k5-neg', 5, '-0.5.px', -32, (0, 1, 4, 5, 6, -1, -5, -6, 23))):
    r = compile_source(stab_src(k, disp), {'A': RECT})
    bad = []
    if r.codes:
        bad.append(('compile', r.codes))
    else:
        for t in ts:
            prep = PCS(0) + PCS(t) + op('WS')
            pts = run_outline(RECT, r.bytecode['A'], ppem=16,
                              prep=prep, fpgm=r.fpgm_bytecode)
            exp = stab_expected(base_rect, t, k, amp)
            if not all(pts[b] == exp for b in pts):
                bad.append((t, exp, pts))
    case(f'B5-discrete-{name}-model', not bad,
         f'ts={list(ts)} 実行={len(ts) * 2} (両ビルド) '
         f'bad={bad[:1]}')


def contour(p):
    return [[(100, 0, 1)]
            + [(900, 1400 * i // (p - 2), 1) for i in range(p - 2)]
            + [(100, 1400, 1)]]


# Phase2整列列自体がP依存のため、整列のみ版との差分で比べる
# (test_k06_stab.py の delta 方式)。
sizes = {}
for p in (10, 1000):
    base = compile_source(f'glyph("A") {{ {ALIGN} }}',
                          {'A': contour(p)})
    r = compile_source(stab_src(1, '0.5.px'), {'A': contour(p)})
    sizes[p] = (len(r.bytecode.get('A', b''))
                - len(base.bytecode.get('A', b'')))
    case(f'B5-size-P{p}', r.codes == [] and r.ok and sizes[p] > 0,
         f'codes={r.codes} bc={len(r.bytecode.get("A", b""))} '
         f'base_bc={len(base.bytecode.get("A", b""))} delta={sizes[p]}')
case('B5-size-P-independent', abs(sizes[1000] - sizes[10]) <= 2,
     f'delta P10={sizes[10]} P1000={sizes[1000]} '
     f'差={abs(sizes[1000] - sizes[10])} (pts_totalリテラル幅のみ)')

# =====================================================================
# B6 コード断片85/221 (GA原数値あり -> 抽出手順を実装して再計数)
# 抽出手順 (本ドライバで新規に定義。原本手順は未確認):
#   対象: 仕様本文 (7.4変更履歴より前) のインラインコードスパン
#         `...` のうち ';' または '{' を含むもの。重複は一意化。
#   分類: 文・式として受理 = 次の4ラッパのいずれかで単一入口
#         compile_source を通し、構文診断 TH001 が出ないもの。
#         (1) そのまま (2) prep { ... } (3) glyph compute { ... }
#         (4) prep { var _k08: int = (...); } (';'除去)
#         名前・型・幾何等の診断 (TH057等) は文法受理として数える。
#         どれでも TH001 なら型式・メタ記法側に分類する。
# ドライバ判定は分類の完結性 (受理+非受理=総数、総数>0) のみ。
# GA原数値 221件中85件との一致は GA-FAIL/PASS として分離印字する。
# =====================================================================
spans = sorted({x.strip() for x in re.findall(r'`([^`\n]+)`', body)
                if ';' in x or '{' in x})
accepted = []
for s in spans:
    ok = False
    for src in (s,
                f'prep {{ {s} }}',
                f'glyph("A") {{ compute {{ {s} }} {ALIGN} }}',
                f'prep {{ var _k08: int = ({s.rstrip(";")}); }}'):
        try:
            r = compile_source(src, {'A': RECT})
        except Exception:
            continue
        if 'TH001' not in r.codes:
            ok = True
            break
    if ok:
        accepted.append(s)
row('B6', 'コード断片85/221', '抽出手順を実装して現行仕様で再計数',
    f'一意断片{len(spans)}件 (本文インラインスパン、;または{{含む)')
case('B6-extraction-complete',
     len(spans) > 0 and len(accepted) <= len(spans),
     f'総数={len(spans)} 受理(文・式)={len(accepted)} '
     f'非受理(型式・メタ)={len(spans) - len(accepted)} '
     f'合計={len(accepted) + (len(spans) - len(accepted))}')
ga_case('B6-fragments-85/221',
        len(spans) == 221 and len(accepted) == 85,
        f'GA原数値=221件中85件受理/136件メタ、本抽出='
        f'{len(spans)}件中{len(accepted)}件受理/'
        f'{len(spans) - len(accepted)}件メタ')

# =====================================================================
# B7 診断優先順位19連鎖 (GA原数値あり -> 抽出手順を実装して再計数)
# 抽出手順 (GA文面「太字 ＞ 連鎖」に合わせ新規に定義):
#   対象: 本文各行の太字スパン **...** のうち '＞' を含むもの1件=1連鎖。
#   辺: スパン内で連続する THコード対のうち、間に '＞' がちょうど
#       1個あり '。' を含まないもの (注釈内の別コードは辺を切る)。
# ドライバ判定は辺グラフに循環・逆転対が無いこと。
# GA原数値19件との一致は GA-FAIL/PASS として分離印字する。
# 「〜に優先して」型の記述は本抽出に含めない (分母外として明記)。
# =====================================================================
chains = []
edges = []
for i, line in enumerate(body_lines):
    for m in re.finditer(r'\*\*(.+?)\*\*', line):
        seg = m.group(1)
        if '＞' not in seg:
            continue
        codes = [(mm.group(0), mm.start(), mm.end())
                 for mm in re.finditer(r'TH\d{3}', seg)]
        chain_codes = [c for c, _, _ in codes]
        chains.append((i + 1, chain_codes))
        for (a, _, ae), (b, bs, _) in zip(codes, codes[1:]):
            between = seg[ae:bs]
            if between.count('＞') == 1 and '。' not in between:
                edges.append((a, b))
row('B7', '診断優先順位19連鎖', '抽出手順を実装して現行仕様で再計数',
    f'太字＞スパン{len(chains)}件、辺{len(edges)}本'
    f'(一意{len(set(edges))}本)。「〜に優先して」型は分母外')
for lineno, chain_codes in chains:
    print(f'  chain L{lineno}: {" ＞ ".join(chain_codes)}')
graph = {}
for a, b in edges:
    graph.setdefault(a, set()).add(b)


def reachable(start):
    seen, stack = set(), [start]
    while stack:
        x = stack.pop()
        for y in graph.get(x, ()):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return seen


nodes = {x for e in edges for x in e}
cyclic = sorted(n for n in nodes if n in reachable(n))
reverse = sorted({(a, b) for a, b in edges if (b, a) in set(edges)})
case('B7-no-cycle-no-reverse',
     len(chains) > 0 and not cyclic and not reverse,
     f'連鎖={len(chains)} 辺={len(edges)} 一意辺={len(set(edges))} '
     f'循環ノード={cyclic} 逆転対={reverse}')
ga_case('B7-chains-19', len(chains) == 19,
        f'GA原数値=太字＞連鎖19件、本抽出={len(chains)}件')

# =====================================================================
# B8 スタック静的解析 vs 実測 (GA数値なし -> 新規固定)
# 条件: tsdrive.run_all seed 0..4 × 60ではなく30プログラム/seed
# (分母=150プログラム)。静的上限 pk_main と ftruncnt 実測 maxtop の
# 比較 (実測>静的が0件)、値不一致・VMエラー0件、slack分布を印字。
# 実行数は利用可能ランナー数に依存する (ftruncnt32欠落時は
# ftrun/ftrun2121 の2ビルド=300実行。その旨を分母に明記)。
# =====================================================================
row('B8', 'スタック静的解析 vs 実測', 'GA数値なし→7.1新規固定実測',
    'seed0..4×30=150プログラム、実行=150×利用可能ビルド数')
import tsdrive  # noqa: E402

tot = badv = errs = badp = 0
slack = []
builds = set()
try:
    for seed in range(5):
        progs, peaks, res, mt, _flen = tsdrive.run_all(seed, 30)
        builds.update(res.keys())
        for _b, rows_ in res.items():
            for (_main, v), d in zip(progs, rows_):
                tot += 1
                if d['err'] != 0:
                    errs += 1
                elif d['pts'][0][0] != v:
                    badv += 1
        for (_main, _v), p, m in zip(progs, peaks, mt):
            slack.append(p - m)
            if m > p:
                badp += 1
finally:
    # tsdrive が _BASE 直下に作る t_fz_<pid>.ttf の後始末
    leftover = HERE / f't_fz_{os.getpid()}.ttf'
    if leftover.exists():
        leftover.unlink()
case('B8-static-vs-measured',
     tot > 0 and len(slack) == 150 and badv == 0 and errs == 0
     and badp == 0,
     f'プログラム=150 実行={tot} ビルド={sorted(builds)} '
     f'値不一致={badv} VMエラー={errs} 実測>静的={badp} '
     f'slack(静的-実測) min={min(slack) if slack else None} '
     f'max={max(slack) if slack else None} '
     f'avg={(sum(slack) / len(slack)) if slack else 0:.1f} '
     f'slack=0(タイト)={sum(1 for s in slack if s == 0)}件')

# =====================================================================
# B9 整合チェック (GA数値なし -> 新規固定)
# 条件: (1) 2.5.1予約語ブロック=45語・重複なし、refparser.KEYWORDS
# と一致、EBNF引用語の小文字集合と一致 (大文字引用は文脈キーワード
# として別掲)。(2) 7.1.1-7.1.3登録表コードが重複なし、フェーズ表
# の集合と一致、本文 (7.1節と7.4履歴を除く) の使用コード集合と一致
# (将来用未登録として明記された TH114/TH238 の言及は除外し明記)。
# 登録件数そのものは印字のみ (GA行に数値なし。履歴の80件はrc63時点)。
# =====================================================================
row('B9', '整合チェック', 'GA数値なし→7.1新規固定実測',
    '予約語45・EBNF引用・登録表・フェーズ表・本文使用の集合等式')
i = next(i for i, l in enumerate(spec_lines)
         if l.startswith('#### 2.5.1'))
j = next(k for k in range(i, len(spec_lines))
         if spec_lines[k].startswith('```'))
k = next(k for k in range(j + 1, len(spec_lines))
         if spec_lines[k].startswith('```'))
reserved = ' '.join(spec_lines[j + 1:k]).split()
case('B9-reserved-45', len(reserved) == 45
     and len(set(reserved)) == 45,
     f'予約語={len(reserved)} 一意={len(set(reserved))}')
case('B9-reserved-eq-refparser',
     set(reserved) == refparser.KEYWORDS,
     f'差分={sorted(set(reserved) ^ refparser.KEYWORDS)}')
quoted = set()
for block in re.findall(r'```[^\n]*\n(.*?)```', body, re.S):
    if '::=' in block:
        quoted.update(re.findall(r'"([A-Za-z_][A-Za-z0-9_]*)"', block))
case('B9-reserved-eq-ebnf-lowercase',
     {q for q in quoted if q.islower()} == set(reserved),
     f'EBNF引用小文字={len([q for q in quoted if q.islower()])} '
     f'差分={sorted({q for q in quoted if q.islower()} ^ set(reserved))} '
     f'大文字引用(文脈KW)={sorted(q for q in quoted if not q.islower())}')
reg_start = next(i for i, l in enumerate(spec_lines)
                 if l.startswith('#### 7.1.1'))
reg_end = next(i for i, l in enumerate(spec_lines)
               if l.startswith('### 7.2'))
registry = re.findall(r'^\| \*\*`(TH\d{3})`\*\*',
                      '\n'.join(spec_lines[reg_start:reg_end]), re.M)
case('B9-registry-unique', len(registry) == len(set(registry)) > 0,
     f'登録表={len(registry)}件 一意={len(set(registry))} '
     f'(履歴の80件はrc63時点の数。現行仕様の件数をそのまま印字)')
phase_start = next(i for i, l in enumerate(spec_lines)
                   if l.startswith('| フェーズ |'))
phase_lines = []
for l in spec_lines[phase_start + 2:]:
    if not l.startswith('|'):
        break
    phase_lines.append(l)
phase_codes = re.findall(r'TH\d{3}', '\n'.join(phase_lines))
case('B9-phase-eq-registry',
     set(phase_codes) == set(registry),
     f'フェーズ表延べ={len(phase_codes)} 一意={len(set(phase_codes))} '
     f'(TH001は字句/構文で2回) 差分='
     f'{sorted(set(phase_codes) ^ set(registry))}')
sec71_start = next(i for i, l in enumerate(spec_lines)
                   if l.startswith('### 7.1 '))
outside = '\n'.join(spec_lines[:sec71_start]
                    + spec_lines[reg_end:body_end])
used = set(re.findall(r'TH\d{3}', outside))
# 将来用未登録コードの言及 (7.1節の明記) は使用集合から除外する
unregistered = set()
for l in spec_lines[sec71_start:reg_end]:
    if '将来用に予約された未登録コード' in l:
        # 同行後半の範囲表記端点 (TH001〜TH099等) は含めない
        unregistered.update(re.findall(
            r'TH\d{3}', l.split('は将来用')[0]))
case('B9-used-eq-registry',
     used - unregistered == set(registry),
     f'本文使用={len(used)} 除外(未登録言及)={sorted(unregistered)} '
     f'使用-登録={sorted(used - unregistered - set(registry))} '
     f'登録-使用={sorted(set(registry) - used)}')

# =====================================================================
print(f'ROWS {len(ROWS)}/9 {ROWS}')
print(f'DRIVER PASS={DRIVER_PASS} FAIL={DRIVER_FAIL} '
      f'分母={DRIVER_PASS + DRIVER_FAIL}検査')
print(f'GA原数値再現 PASS={GA_PASS} FAIL={GA_FAIL} '
      f'分母={GA_PASS + GA_FAIL}件 (B6 85/221, B7 19連鎖。'
      f'ドライバ終了コードとは分離)')
if DRIVER_PASS + DRIVER_FAIL == 0 or len(ROWS) != 9:
    print('FAIL 空または行不足')
    sys.exit(1)
sys.exit(1 if DRIVER_FAIL else 0)
