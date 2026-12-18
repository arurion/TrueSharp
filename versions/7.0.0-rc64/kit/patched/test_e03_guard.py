#!/usr/bin/env python3
"""E03: 動的 WS[]/RS[] 生成時ガード (仕様ドラフト 5.5.1)。

対象:
- ws_guard 単体: 許可区間 (空/単一/複数/境界>=32768/hi=65535) の
  WS ガード (許可着地は書込み、禁止着地は no-op、純効果 -2、
  周囲スタック保存)、RS ガード (範囲内は現在値、範囲外/負値は 0、
  純効果 0)、rewrite_raw (既知スロットはバイト同一、動的のみ
  ガード、IF 合流で定数が割れたスロットもガード、迂回命令拒否)。
- fullpath 単一入口 compile_source: グリフ動的 WS の G 着地
  (許可・shadow 復元判別)、shadow/予約/範囲外/負値着地 (no-op)、
  BYTE 内動的 WS、IF 両枝動的 WS、prep 動的 WS (許可着地は
  prep 確定値、禁止着地は no-op)、未知 RS 範囲外 0・範囲内
  shadow 読取り、ガード peak 会計 (+5) の TH102 境界、
  許可区間と _classify_asm_access の全スロット一致。
- Modify 直接 Program API: 動的 WS の G 着地 (許可)、
  shadow/既存/予約/範囲外/負値着地 (no-op)、未知 RS 範囲外 0、
  raw CALL/FDEF/ジャンプ TH073、静的禁止 WS との併存では
  TH116 優先、許可区間の期待値一致。

FreeType 判別は test_d03_e03_shadow.py と同じく、破壊列と観測列を
同一グリフへ連結して永続 Storage を模擬し、両ビルドで確認する。
受け入れ見出し (31 件) へは算入しない。GA・凍結宣言ではない。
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

import ws_guard                              # noqa: E402
from fullpath import Compiler, compile_source  # noqa: E402
from stage2_cases import RECT                # noqa: E402
import generate as gen                       # noqa: E402
import modify_proto as mp                    # noqa: E402
from fontTools.ttLib import TTFont           # noqa: E402

fails = []


def case(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok:
        fails.append(name)


ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FLAGS = '8088'


def run_ft(font_bytes, gids, ppem=16):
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
# ws_guard 単体 (厳密スタックモデル)
# =====================================================================
def sim(code, stack, storage):
    """ガード列に現れる opcode のみの厳密モデル。peak も返す。"""
    stack = list(stack)
    peak = len(stack)
    i = 0
    while i < len(code):
        opc = code[i]
        i += 1
        if 0xB0 <= opc <= 0xB7:
            n = opc - 0xAF
            stack.extend(code[i:i + n])
            i += n
        elif 0xB8 <= opc <= 0xBF:
            n = opc - 0xB7
            for k in range(n):
                stack.append(int.from_bytes(
                    code[i + 2 * k:i + 2 * k + 2], 'big', signed=True))
            i += 2 * n
        elif opc == 0x23:
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif opc == 0x25:                      # CINDEX
            idx = stack.pop()
            stack.append(stack[-idx])
        elif opc in (0x50, 0x51, 0x5A, 0x5B, 0x60):
            a, b = stack.pop(), stack.pop()
            stack.append({0x50: int(b < a), 0x51: int(b <= a),
                          0x5A: int(bool(b) and bool(a)),
                          0x5B: int(bool(b) or bool(a)),
                          0x60: b + a}[opc])
        elif opc == 0x5C:
            stack.append(int(not stack.pop()))
        elif opc == 0x20:
            stack.append(stack[-1])
        elif opc == 0x8A:                      # ROLL
            a, b, c = stack.pop(), stack.pop(), stack.pop()
            stack.extend([b, a, c])
        elif opc == 0x58:                      # IF (入れ子なし前提)
            if not stack.pop():
                depth = 1
                while i < len(code):
                    o = code[i]
                    i += 1
                    if 0xB0 <= o <= 0xB7:
                        i += o - 0xAF
                    elif 0xB8 <= o <= 0xBF:
                        i += 2 * (o - 0xB7)
                    elif o == 0x58:
                        depth += 1
                    elif o == 0x1B and depth == 1:
                        break
                    elif o == 0x59:
                        depth -= 1
                        if depth == 0:
                            break
        elif opc == 0x1B:                      # ELSE: EIF まで飛ばす
            depth = 1
            while i < len(code):
                o = code[i]
                i += 1
                if 0xB0 <= o <= 0xB7:
                    i += o - 0xAF
                elif 0xB8 <= o <= 0xBF:
                    i += 2 * (o - 0xB7)
                elif o == 0x58:
                    depth += 1
                elif o == 0x59:
                    depth -= 1
                    if depth == 0:
                        break
        elif opc == 0x59:
            pass
        elif opc == 0x21:
            stack.pop()
        elif opc == 0x42:
            v, s = stack.pop(), stack.pop()
            storage[s] = v
        elif opc == 0x43:
            stack.append(storage.get(stack.pop(), 0))
        else:
            raise AssertionError(f'sim: opcode 0x{opc:02X}')
        peak = max(peak, len(stack))
    return stack, peak


for name, intervals in (
        ('empty', []),
        ('single', [(1, 2)]),
        ('multi', [(1, 3), (10, 12), (40000, 40002)]),
        ('hi65535', [(65534, 65535)]),
        ('adjacent-merged', [(1, 3), (3, 5)])):
    guard = ws_guard.ws_guard_bytes(intervals)
    ok = True
    for slot in (-10**9, -1, 0, 1, 2, 3, 4, 5, 9, 10, 11, 12,
                 39999, 40000, 40001, 40002, 65533, 65534, 65535,
                 10**9):
        storage = {}
        stack, peak = sim(guard, [777, slot, 99], storage)
        allowed = any(lo <= slot < hi for lo, hi in intervals)
        ok &= stack == [777] and storage == (
            {slot: 99} if allowed else {}) and peak <= 3 + 5
    case(f'unit-ws-guard-{name}', ok, f'len={len(guard)}')

for total in (0, 1, 10, 40002, 65535):
    guard = ws_guard.rs_guard_bytes(total)
    ok = True
    for slot in (-1, 0, 5, 9, 10, 40001, 40002, 65534, 65535, 99999):
        stack, peak = sim(guard, [777, slot],
                          {0: 7, 5: 42, 40001: 9, 65534: 3})
        want = {0: 7, 5: 42, 40001: 9, 65534: 3}.get(slot, 0) \
            if 0 <= slot < total else 0
        ok &= stack == [777, want] and peak <= 2 + 3
    case(f'unit-rs-guard-total{total}', ok, f'len={len(guard)}')

# rewrite_raw: 既知は同一、動的のみガード、合流定数割れもガード
known = bytes([0xB1, 1, 99, 0x42, 0xB0, 1, 0x43, 0x21])
new, a, b = ws_guard.rewrite_raw(known, [(1, 2)], 10)
case('unit-rewrite-known-identical', new == known and (a, b) == (0, 0))
dyn = bytes([0x4B, 0xB0, 99, 0x42, 0x4B, 0x43, 0x21])
new, a, b = ws_guard.rewrite_raw(dyn, [(1, 2)], 10)
case('unit-rewrite-dynamic-guarded', (a, b) == (1, 1)
     and ws_guard.ws_guard_bytes([(1, 2)]) in new
     and ws_guard.rs_guard_bytes(10) in new)
# IF 両枝で定数が割れるスロット -> 合流後 Unknown -> ガード
merge = bytes([0xB0, 1, 0x58, 0xB0, 1, 0x1B, 0xB0, 2, 0x59,
               0xB0, 99, 0x42])
new, a, b = ws_guard.rewrite_raw(merge, [(1, 3)], 10)
case('unit-rewrite-merge-unknown-guarded', a == 1)
for name, bad in (
        ('call', bytes([0xB0, 0, 0x2B])),
        ('loopcall', bytes([0xB1, 1, 0, 0x2A])),
        ('fdef', bytes([0xB0, 0, 0x2C, 0x2D])),
        ('idef', bytes([0xB0, 0, 0x89, 0x2D])),
        ('jump', bytes([0xB0, 1, 0x1C])),
        ('debug', bytes([0x4F])),
        ('getvariation', bytes([0x91])),
        ('reserved', bytes([0x28])),
        ('truncated-push', bytes([0xB1, 1])),
        ('unmatched-if', bytes([0x58, 0xB0, 1]))):
    try:
        ws_guard.rewrite_raw(bad, [(1, 2)], 10)
        case(f'unit-rewrite-reject-{name}', False, '(拒否されなかった)')
    except ws_guard.GuardError:
        case(f'unit-rewrite-reject-{name}', True)

# =====================================================================
# fullpath: 許可区間と分類の全スロット一致
# =====================================================================
src = ('prep { var g: int = 7; tape<int, 3> t; } '
       'fpgm { fn f(p: int) -> int { var x: int = p; '
       'unsafe(AllowStackGlitch) { asm { MPPEM[]; PUSHB[0] 1; WS[]; } } '
       'return x; } } '
       'glyph("A") { compute { var y: int = f(g); } '
       'unsafe(AllowStackGlitch) { asm { MPPEM[]; PUSHB[0] 1; WS[]; } } '
       + ALIGN + ' } '
       'glyph("B") { compute { var z: int = g; } ' + ALIGN + ' }')
comp = Compiler(src, {'A': RECT, 'B': RECT})
r = comp.compile()
plan = comp._plan
guard = plan['ws_guard_intervals']
ok = r.codes == []
for ctx, fn_name, gi, intervals in (
        ('prep', None, None, guard['prep']),
        ('glyph', None, 0, guard['glyph'][0]),
        ('glyph', None, 1, guard['glyph'][1]),
        ('fn', 'f', None, guard['fn']['f'])):
    for slot in range(-1, plan['total'] + 2):
        forbidden, _ident, _cat = comp._classify_asm_access(
            plan, 'WS', ctx, fn_name, gi, slot)
        member = any(lo <= slot < hi for lo, hi in intervals)
        ok &= member == (not forbidden)
case('fp-intervals-match-classify', ok,
     f'codes={r.codes} guard={guard} total={plan["total"]}')

# =====================================================================
# fullpath FreeType 判別: 動的 WS 着地
# =====================================================================
OBSERVE = ('compute { if (g == 7) { unsafe(AllowStackGlitch) { '
           'asm { SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; } } } } ')
RESTORE_FP = bytes([0xB0, 1, 0xB0, 2, 0x43, 0x42])


def fp_font(corrupt_asm):
    src = ('prep { var g: int = 7; } '
           'glyph("A") { unsafe(AllowStackGlitch) { asm { '
           + corrupt_asm + ' } } ' + ALIGN + ' } '
           'glyph("B") { ' + OBSERVE + ALIGN + ' }')
    return compile_source(src, {'A': RECT, 'B': RECT})


def fp_shifted(name, r, ppem, unguarded=None):
    """A 破壊列 + B 観測列連結で pt3 が +64 側 (g==7) かを両ビルド確認。
    unguarded を渡すと、ガードなし対照では +64 にならないことも確認。"""
    sim = with_glyph_program(r.font_bytes, 'B',
                             r.bytecode['A'] + r.bytecode['B'])
    pts = run_ft(sim, (2,), ppem=ppem)
    base = None
    if unguarded is not None:
        ctrl = with_glyph_program(
            r.font_bytes, 'B', unguarded + r.bytecode['B'])
        cpts = run_ft(ctrl, (2,), ppem=ppem)
        base = cpts['ftrun'][0][1][3][0]
    for binary in ('ftrun', 'ftrun2121'):
        err, rows = pts[binary][0]
        dx = rows[3][0]
        ok = err == 'err=0' and (base is None or dx > base)
        case(f'{name}-{binary}', ok,
             f'pt3x={dx} unguarded={base}')


# G 着地 (ppem16: MPPEM-15=1=g): 許可書込み + shadow 復元で g==7。
# ガードなし対照は復元列があるため同じく g==7 になるので、
# ここではガード列の存在と復元判別 (復元剥がし) で確認する。
r = fp_font('MPPEM[]; PUSHB[0] 15; SUB[]; PUSHB[0] 99; WS[];')
case('fp-dyn-g-compile-guard-present', r.codes == []
     and ws_guard.ws_guard_bytes([(1, 2)]) in r.bytecode['A'],
     f'codes={r.codes} A={r.bytecode.get("A", b"").hex()}')
fp_shifted('fp-dyn-g-landing-restored', r, 16)
# shadow 着地 (ppem17: MPPEM-15=2=shadow): no-op で g==7 のまま。
# ガードなし対照では shadow 破壊 -> 復元で g=99 -> シフトなし。
fp_shifted('fp-dyn-shadow-landing-noop', r, 17,
           unguarded=bytes([0x4B, 0xB0, 15, 0x61, 0xB0, 99, 0x42]))
# 予約0 着地 (ppem16: MPPEM-16=0)
r = fp_font('MPPEM[]; PUSHB[0] 16; SUB[]; PUSHB[0] 99; WS[];')
fp_shifted('fp-dyn-reserved-landing-noop', r, 16)
# 範囲外着地 (MPPEM+1000)
r = fp_font('MPPEM[]; PUSHW[0] 1000; ADD[]; PUSHB[0] 99; WS[];')
fp_shifted('fp-dyn-out-of-range-noop', r, 16)
# 負値着地 (ppem16: MPPEM-17=-1)
r = fp_font('MPPEM[]; PUSHB[0] 17; SUB[]; PUSHB[0] 99; WS[];')
fp_shifted('fp-dyn-negative-noop', r, 16)
# BYTE 内動的 WS (ppem17 shadow 着地)
r = fp_font('BYTE 0x4B, 0xB0, 15, 0x61, 0xB0, 99, 0x42;')
case('fp-byte-dyn-compile', r.codes == [], f'codes={r.codes}')
fp_shifted('fp-byte-dyn-shadow-noop', r, 17,
           unguarded=bytes([0x4B, 0xB0, 15, 0x61, 0xB0, 99, 0x42]))
# IF 両枝動的 WS (ppem17 shadow 着地、両枝ともガード)
r = fp_font('PUSHB[0] 1; IF[]; MPPEM[]; PUSHB[0] 15; SUB[]; '
            'PUSHB[0] 99; WS[]; ELSE[]; MPPEM[]; PUSHB[0] 15; SUB[]; '
            'PUSHB[0] 99; WS[]; EIF[];')
case('fp-if-dyn-compile', r.codes == []
     and r.bytecode['A'].count(
         ws_guard.ws_guard_bytes([(1, 2)])) == 2,
     f'codes={r.codes}')
fp_shifted('fp-if-dyn-shadow-noop', r, 17)

# 未知 RS: 範囲外は 0、範囲内 shadow は現在値 7 を読む
r = compile_source(
    'prep { var g: int = 7; } '
    'glyph("A") { unsafe(AllowStackGlitch) { asm { '
    'MPPEM[]; PUSHW[0] 1000; ADD[]; RS[]; PUSHB[0] 0; EQ[]; IF[]; '
    'SVTCA[1]; PUSHB[1] 3, 64; SHPIX[]; EIF[]; } } ' + ALIGN + ' }',
    {'A': RECT})
case('fp-rs-oob-compile', r.codes == [], f'codes={r.codes}')
pts = run_ft(r.font_bytes, (1,), ppem=16)
ctrl = with_glyph_program(
    r.font_bytes, 'A',
    bytes([0x01, 0xB1, 3, 64, 0x38]) + r.bytecode['A'])
# 対照: 先に +64 してから本体。RS=0 ならさらに +64 で差 64。
cpts = run_ft(ctrl, (1,), ppem=16)
for binary in ('ftrun', 'ftrun2121'):
    dx = cpts[binary][0][1][3][0] - pts[binary][0][1][3][0]
    case(f'fp-rs-oob-zero-{binary}',
         pts[binary][0][0] == 'err=0' and dx == 64,
         f'pt3x={pts[binary][0][1][3][0]} shifted={cpts[binary][0][1][3][0]}')

# prep 動的 WS: 許可着地 (ppem17: MPPEM-16=1=g) は prep 確定値 99、
# 禁止着地 (MPPEM-17=0) は no-op で g==7 のまま。
for name, sub, want in (('allowed', 16, 99), ('forbidden', 17, 7)):
    src = (f'prep {{ var g: int = 7; unsafe(AllowStackGlitch) '
           f'{{ asm {{ MPPEM[]; PUSHB[0] {sub}; SUB[]; '
           f'PUSHB[0] 99; WS[]; }} }} }} '
           'glyph("A") { compute { if (g == ' + str(want) + ') { '
           'unsafe(AllowStackGlitch) { asm { SVTCA[1]; '
           'PUSHB[1] 3, 64; SHPIX[]; } } } } ' + ALIGN + ' }')
    r = compile_source(src, {'A': RECT})
    case(f'fp-prep-dyn-{name}-compile', r.codes == [],
         f'codes={r.codes}')
    pts = run_ft(r.font_bytes, (1,), ppem=17)
    ctrl = with_glyph_program(
        r.font_bytes, 'A',
        bytes([0x01, 0xB1, 3, 64, 0x38]) + r.bytecode['A'])
    cpts = run_ft(ctrl, (1,), ppem=17)
    for binary in ('ftrun', 'ftrun2121'):
        dx = cpts[binary][0][1][3][0] - pts[binary][0][1][3][0]
        case(f'fp-prep-dyn-{name}-{binary}',
             pts[binary][0][0] == 'err=0' and dx == 64,
             f'pt3x={pts[binary][0][1][3][0]}')

# ガード peak 会計: 入口深度 d の未知 WS は d+5 で TH102 判定。
# NPUSHB N 個 + MPPEM + PUSHB99 + WS (d=N+2) + CLEAR で純効果 0。
for n, want in ((249, []), (252, ['TH102'])):
    byte_list = ', '.join(['0x40', str(n)] + ['1'] * n
                          + ['0x4B', '0xB0', '99', '0x42', '0x22'])
    src = ('prep { var g: int = 7; } '
           'glyph("A") { unsafe(AllowStackGlitch) { asm { BYTE '
           + byte_list + '; } } ' + ALIGN + ' }')
    r = compile_source(src, {'A': RECT})
    case(f'fp-guard-peak-th102-n{n}', r.codes == want,
         f'codes={r.codes} peak={r.resource.get("peak")} '
         f'asm_peak={r.resource.get("asm_peak")}')

# 既知 WS はガードされずバイト同一 (従来列がそのまま現れる)
r = fp_font('PUSHB[1] 1, 99; WS[];')
case('fp-known-ws-unguarded', r.codes == []
     and bytes([0xB1, 1, 99, 0x42]) in r.bytecode['A']
     and ws_guard.ws_guard_bytes([(1, 2)])
     not in r.bytecode['A'], f'codes={r.codes}')
# 既知禁止は従来どおり TH116 (ガードで回避しない)
r = fp_font('PUSHB[1] 0, 99; WS[];')
case('fp-known-forbidden-th116', r.codes == ['TH116'],
     f'codes={r.codes}')

# =====================================================================
# Modify 直接 Program API
# =====================================================================
ALIGN_OPS = [("align", ("stem", "Leftmost")),
             ("align", ("stem", "Rightmost")),
             ("align", ("edge", "Baseline"))]
RESTORE_MD = bytes([0xB0, 153, 0xB0, 154, 0x43, 0x42])
SHPIX3 = bytes([0x01, 0xB1, 3, 64, 0x38])


def md_program(raw, functions=None, prep=None, observe=7):
    return gen.Program(
        glyphs=[
            gen.GlyphProgram(0x48, ops=list(ALIGN_OPS),
                             scalar_stmts=[('raw', raw)]),
            gen.GlyphProgram(
                0x41, ops=[("align", ("edge", "Baseline"))],
                ignore_dof=True,
                scalar_stmts=[('if', ('bin', '==', ('var', 'g'),
                                       ('lit', observe)),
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


def md_dyn(addend):
    """ppem32 で MPPEM+addend をスロットとする動的 WS raw。"""
    if addend >= 0:
        return bytes([0x4B, 0xB0, addend, 0x60, 0xB0, 99, 0x42])
    return bytes([0x4B, 0xB0, -addend, 0x61, 0xB0, 99, 0x42])


def md_shifted(name, raw, unguarded=None):
    generated, font_bytes = md_generate(md_program(raw))
    gid_h = generated.glyph_gids[0x48]
    gid_a = generated.glyph_gids[0x41]
    code_h = generated.payload.glyph_instr[gid_h]
    code_a = generated.payload.glyph_instr[gid_a]
    sim = with_glyph_program(font_bytes, 'A', code_h + code_a)
    pts = run_ft(sim, (gid_a,), ppem=32)
    base = None
    if unguarded is not None:
        ctrl = with_glyph_program(font_bytes, 'A',
                                  unguarded + code_a)
        base = run_ft(ctrl, (gid_a,), ppem=32)['ftrun'][0][1][3][0]
    for binary in ('ftrun', 'ftrun2121'):
        err, rows = pts[binary][0]
        dx = rows[3][0]
        ok = err == 'err=0' and (base is None or dx > base)
        case(f'{name}-{binary}', ok, f'pt3x={dx} unguarded={base}')
    return generated


# 許可区間: g=153 のみ (エフェメラルなし)。prep/glyph とも [(153,154)]
generated = md_shifted('md-dyn-g-landing', md_dyn(121))
case('md-guard-intervals',
     generated.storage_plan.ws_guard_intervals['prep'] == [(153, 154)]
     and generated.storage_plan.ws_guard_intervals['glyph']
     == [[(153, 154)], [(153, 154)]],
     f"{generated.storage_plan.ws_guard_intervals}")
# shadow 154 着地: no-op。ガードなし対照は復元で g=99 となり無シフト。
md_shifted('md-dyn-shadow-noop', md_dyn(122), unguarded=md_dyn(122))
# 既存スロット5 / 予約0 / 負値 / 範囲外着地: no-op で g==7 のまま
md_shifted('md-dyn-existing-noop', md_dyn(-27))
md_shifted('md-dyn-reserved-noop', md_dyn(-32))
md_shifted('md-dyn-negative-noop', md_dyn(-33))
md_shifted('md-dyn-out-of-range-noop',
           bytes([0x4B, 0xB8, 0x26, 0xF8, 0x60, 0xB0, 99, 0x42]))

# 未知 RS 範囲外 -> 0 を g へ書き、A で g==0 を観測する
rs_raw = bytes([0x4B, 0xB8, 0x26, 0xF8, 0x60, 0x43,
                0xB8, 0, 153, 0x23, 0x42])
generated, font_bytes = md_generate(md_program(rs_raw, observe=0))
gid_h = generated.glyph_gids[0x48]
gid_a = generated.glyph_gids[0x41]
code_h = generated.payload.glyph_instr[gid_h]
code_a = generated.payload.glyph_instr[gid_a]
# A 先頭復元で g は 7 に戻るため、復元を剥がして連結観測する
sim = with_glyph_program(font_bytes, 'A',
                         code_h + code_a[len(RESTORE_MD):])
pts = run_ft(sim, (gid_a,), ppem=32)
# 対照: g==7 観測版 (g=0 のためシフトしない) との差が 64
gen7, font7 = md_generate(md_program(rs_raw, observe=7))
code_h7 = gen7.payload.glyph_instr[gen7.glyph_gids[0x48]]
code_a7 = gen7.payload.glyph_instr[gen7.glyph_gids[0x41]]
ctrl = with_glyph_program(font7, 'A',
                          code_h7 + code_a7[len(RESTORE_MD):])
cpts = run_ft(ctrl, (gid_a,), ppem=32)
for binary in ('ftrun', 'ftrun2121'):
    dx = pts[binary][0][1][3][0] - cpts[binary][0][1][3][0]
    case(f'md-rs-oob-zero-{binary}',
         pts[binary][0][0] == 'err=0' and dx == 64,
         f'pt3x={pts[binary][0][1][3][0]}')

# 迂回 raw の拒否と TH116 優先
md_expect('md-raw-call-th073',
          md_program(bytes([0xB0, 0, 0x2B, 0x21])), 'TH073')
md_expect('md-raw-fdef-th073',
          md_program(bytes([0xB0, 0, 0x2C, 0x2D])), 'TH073')
md_expect('md-raw-jump-th073',
          md_program(bytes([0xB0, 1, 0x1C])), 'TH073')
md_expect('md-raw-call-plus-static-forbidden-th116',
          md_program(bytes([0xB1, 0, 99, 0x42, 0xB0, 0, 0x2B, 0x21])),
          'TH116')
# 既知禁止は従来どおり TH116、既知許可はガードなし
md_expect('md-known-forbidden-th116',
          md_program(bytes([0xB8, 0, 154, 0xB0, 99, 0x42])), 'TH116')
generated, _ = md_generate(
    md_program(bytes([0xB8, 0, 153, 0xB0, 99, 0x42])))
code_h = generated.payload.glyph_instr[generated.glyph_gids[0x48]]
case('md-known-ws-unguarded',
     bytes([0xB8, 0, 153, 0xB0, 99, 0x42]) in code_h
     and ws_guard.ws_guard_bytes([(153, 154)]) not in code_h)


# 関数文脈: 自フレーム着地は許可、フレーム外着地は no-op。
# Modify: g,h=153,154 shadowなし frame=155 (f の p)。
# ppem32 で MPPEM+123=155 (自フレーム) / MPPEM+124=156 (範囲外)。
for name, addend, want in (('own-frame', 123, 99), ('outside', 124, 1)):
    raw = bytes([0x4B, 0xB0, addend, 0x60, 0xB0, 99, 0x42])
    program = md_program(
        SHPIX3,
        functions={'f': {'params': ['p'], 'body': [
            ('raw', raw), ('return', ('var', 'p'))]}},
        prep=[('decl', 'g', ('lit', 7)),
              ('decl', 'h', ('call', 'f', [('lit', 1)]))],
        observe=7)
    # A 観測は g==7 のまま。h の値は prep 確定値として
    # shadow 対象外のため、別途 g へ写す経路がない。代わりに
    # 生成列中のガード区間に自フレームが含まれることを確認する。
    generated, _ = md_generate(program)
    intervals = generated.storage_plan.ws_guard_intervals['fn']['f']
    member = lambda slot: any(lo <= slot < hi
                              for lo, hi in intervals)
    case(f'md-fn-dyn-{name}-intervals',
         member(153) and member(154) and member(155)
         and not member(156) and not member(0),
         f'intervals={intervals}')

print(f'== e03-guard ({len(fails)} failures: {fails})')
sys.exit(1 if fails else 0)
