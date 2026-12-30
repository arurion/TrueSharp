#!/usr/bin/env python3
"""compiler178 C系統: F5 総命令数合算推定。

- ins_estimate の計数規則 (push一括=1、IFスキップ/FDEF本体は
  不算入、CALL=本体+ENDF、LOOPCALL=1+回数*(本体+ENDF)) は
  ftruncnt INSCNT 実測値と一致する。
- 合算は実行単位 (fpgm/prep/各グリフ) ごと。グリフ同士の
  合計 all_glyphs_once_known は参考値で上限とは比較しない。
- stab All 断片単独が上限以下でも、同一グリフ他コード /
  Modify Keep+Append 既存分との合算 known が上限を超えれば
  合算警告 (compiler179 で TH239 として登録。TH238 は断片
  単独の意味のまま)。出力は生成し受理範囲は狭めない。
- ループ・未知呼出は hi=None + unknown 理由。無警告は完走
  保証ではない (completion_guaranteed=False)。
- FreeType 前提 (検証範囲 2.12.1/2.13.2、他ラスタライザ
  同一挙動は主張しない) が文書・仕様・診断ヒントで一致する。

Exit 0 iff all pass. 版番号・完走保証・正式完成の宣言ではない。
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "kit" / "patched"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modify"))
sys.path.insert(0, str(BASE))
os.chdir(BASE)

import ins_estimate as ie  # noqa: E402
from fullpath import compile_source, stab_all_estimate  # noqa: E402
from stage2_cases import build_outline_font  # noqa: E402
from vtlib import op, P, pushb  # noqa: E402
from tsc import PCS  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import diag_catalog  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

PASS = FAIL = 0


def case(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"PASS {name} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


ALIGN = ("VerticalPair.Leftmost.AlignToGrid(); "
         "HorizontalBar.Middle.AlignToGrid();")
STAB = ("stab { interval = 10.frames; stepping = Discrete; "
        "select = All; displacement { default = 0.5.px; } }")


def subdiv(p):
    pts, per = [], p // 4
    for i in range(per):
        pts.append((100 + 400 * i // per, 0, 1))
    for i in range(per):
        pts.append((500, 700 * i // per, 1))
    for i in range(per):
        pts.append((500 - 400 * i // per, 700, 1))
    for i in range(per):
        pts.append((100, 700 - 700 * i // per, 1))
    return [pts]


def src(body, name="A"):
    return f'unsafe(AllowCorruptor) glyph("{name}") {{ {ALIGN} {body} }}'


# --- 計数規則 (INSCNT 実測値と一致) ---
case("count-straight",
     ie.estimate_code(op('SVTCA0') * 10)['known'] == 10)
case("count-push-multi-is-one",
     ie.estimate_code(pushb([1] * 8) + op('CLEAR'))['known'] == 2
     and ie.estimate_code(bytes([0x40, 8] + [1] * 8)
                          + op('CLEAR'))['known'] == 2)
_e = ie.estimate_code(P(0) + op('IF') + op('SVTCA0') * 10
                      + op('ELSE') + op('SVTCA1') * 3 + op('EIF'))
case("count-if-interval", (_e['lo'], _e['hi']) == (6, 13),
     f"lo={_e['lo']} hi={_e['hi']}")
_fpgm = P(5) + op('FDEF') + op('SVTCA0') * 10 + op('ENDF')
_funcs = ie.extract_functions(_fpgm)
case("count-fdef-skip-body",
     ie.estimate_code(_fpgm, _funcs)['known'] == 2)
case("count-call-body-plus-endf",
     ie.estimate_code(P(5) + op('CALL'), _funcs)['known'] == 13)
case("count-loopcall",
     ie.estimate_code(P(3) + P(5) + op('LOOPCALL'),
                      _funcs)['known'] == 36)
case("count-jmpr-forward-skip",
     ie.estimate_code(bytes([0xB0, 11]) + op('JMPR')
                      + op('SVTCA0') * 10
                      + op('SVTCA1'))['known'] == 3)
_e = ie.estimate_code(P(9) + op('CALL'), _funcs)
case("unknown-call-hi-none",
     _e['hi'] is None and 'unknown-call' in _e['unknown'])
# 後方ジャンプ: 本体1回分 lo、hi 不明
_loop = op('SVTCA0') + bytes([0xB8, 0xFF, 0xFC]) + op('JMPR')
_e = ie.estimate_code(_loop)
case("loop-backjump-unknown",
     _e['hi'] is None and 'loop-backjump' in _e['unknown'],
     f"{_e}")
_rep = ie.aggregate_report({
    'prep': ie.point_estimate(10),
    'glyph:A': ie.point_estimate(600_000),
    'glyph:B': ie.point_estimate(600_000)})
case("aggregate-per-unit-not-summed",
     _rep['worst_known'] == 600_000
     and _rep['over_cap_units'] == []
     and _rep['all_glyphs_once_known'] == 1_200_000
     and _rep['completion_guaranteed'] is False)
case("lerp32-cost-k-dependence",
     ie.lerp32_known_cost(10) == 1900
     and 19_000 < ie.lerp32_known_cost(1_000_000_007) < 20_000)

# --- Standalone 合算 ---
r = compile_source(src(STAB), {"A": subdiv(120)})
_ie = r.resource['instruction_estimate']
_u = _ie['units']['glyph:A']
case("standalone-aggregate-align-plus-stab",
     r.codes == [] and _u['stab_fragment_known'] == 653_600
     and _u['known'] == 653_600 + 144
     and _ie['units']['prep']['known'] == 2
     and _ie['units']['fpgm']['known'] == 10
     and _ie['worst_unit'] == 'glyph:A',
     f"known={_u['known']}")
# 断片単独は上限以下、合算で超過 -> TH238 (出力生成)
_comp = (" compute { var a: int = 1000000000; "
         + " ".join(f"a = a / 33 + {i};" for i in range(30))
         + " }")
r = compile_source(src(STAB + _comp), {"A": subdiv(180)})
_u = r.resource['instruction_estimate']['units']['glyph:A']
case("standalone-aggregate-over-warns",
     r.ok and r.codes == ['TH239']
     and _u['stab_fragment_known'] == 977_600 <= ie.INS_CAP
     and _u['known'] > ie.INS_CAP and len(r.font_bytes) > 0,
     f"known={_u['known']} codes={r.codes}")
r = compile_source(src(STAB), {"A": subdiv(180)})
case("standalone-aggregate-under-no-warn",
     r.ok and r.codes == []
     and r.resource['instruction_estimate']['units']
     ['glyph:A']['known'] == 977_804)
# RSP: 警告なし、推定は区間付き (known は実測11912より安全側)
r = compile_source(src(STAB.replace('select = All',
                                    'select = RandomSinglePoint')),
                   {"A": subdiv(120)})
_u = r.resource['instruction_estimate']['units']['glyph:A']
case("standalone-rsp-estimate-interval",
     r.codes == [] and _u['lo'] < 11_912 < _u['known'] < _u['hi'],
     f"lo={_u['lo']} known={_u['known']} hi={_u['hi']}")
# 重い定数境界ループ: compiler179 で反復回数を静的に求めて
# 合算し TH239。呼出越しスロット仮定のため hi は不明のまま
_heavy = (STAB + " compute { var i: int = 0; var s: int = 0; "
          "while (i < 200000) { s = s + i % 7; i = i + 1; } }")
r = compile_source(src(_heavy), {"A": subdiv(120)})
_u = r.resource['instruction_estimate']['units']['glyph:A']
case("standalone-heavy-loop-unknown",
     r.ok and r.codes == ['TH239'] and _u['hi'] is None
     and 'loop-call-slot-assumption' in _u['unknown']
     and _u['known'] > ie.INS_CAP
     and r.resource['instruction_estimate']
     ['completion_guaranteed'] is False,
     f"known={_u['known']} unknown={_u['unknown']}")
# 複数グリフ: 単位ごと、最悪と参考合計
r = compile_source(src(STAB) + f' glyph("B") {{ {ALIGN} }}',
                   {"A": subdiv(120), "B": subdiv(400)})
_ie = r.resource['instruction_estimate']
case("standalone-multi-glyph-units",
     _ie['units']['glyph:B']['known'] == 424
     and _ie['worst_unit'] == 'glyph:A'
     and _ie['all_glyphs_once_known'] == 653_744 + 424
     and _ie['over_cap_units'] == [])

# --- INSCNT 実測との照合 (代表2件) ---
def inscnt(r, contours, t=0):
    prep = PCS(0) + PCS(t) + op('WS')
    fd, path = tempfile.mkstemp(suffix='.ttf')
    os.close(fd)
    try:
        build_outline_font(path, contours, r.bytecode['A'],
                           prep=prep, fpgm=r.fpgm_bytecode)
        o = subprocess.run(
            [str(BASE / 'ftruncnt'), path, '16', '35', '8088', '1'],
            capture_output=True, text=True, timeout=120,
            env=dict(os.environ, INSCNT='1'))
        ins = [int(c) for rng, c in re.findall(
            r'INSCNT range=(\d) count=(\d+)', o.stderr)
            if rng == '3']
        return ins[0] if ins else None
    finally:
        os.unlink(path)


if (BASE / 'ftruncnt').exists():
    r = compile_source(src(STAB), {"A": subdiv(180)})
    _known = r.resource['instruction_estimate']['units'][
        'glyph:A']['known']
    _actual = inscnt(r, subdiv(180))
    case("inscnt-all-disc180-within-1pct",
         _actual is not None
         and abs(_known - _actual) <= 0.01 * _actual,
         f"known={_known} actual={_actual}")
    # 危険側の記録: Continuous 大 k では推定が実測を下回る
    _body = ("stab { interval = 1000000007.frames; "
             "stepping = Continuous; select = All; "
             "displacement { default = 0.5.px; } }")
    r = compile_source(src(_body), {"A": subdiv(16)})
    _known = r.resource['instruction_estimate']['units'][
        'glyph:A']['known']
    _actual = inscnt(r, subdiv(16), t=333333002)
    case("inscnt-all-cont-kbig-underestimate-recorded",
         _actual is not None and _known < _actual
         and _known >= 0.98 * _actual,
         f"known={_known} actual={_actual}")

# --- Modify: 既存分合算 (replace / keep-append) ---
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    for mode, warn, glyph_known in (
            ('replace', [], 977_607),
            ('keep-append', ['TH239'], 1_007_636)):
        inp = td / f'in-{mode}.ttf'
        build_outline_font(
            str(inp), subdiv(180), op('SVTCA0') * 30000,
            prep=op('SVTCA1') * 100,
            fpgm=bytes([0xB0, 5, 0x2C]) + op('SVTCA0') * 50
            + bytes([0x2D]))
        f = TTFont(str(inp))
        f['maxp'].maxStorage = 0
        f.save(str(inp))
        prog = gen.Program(glyphs=[gen.GlyphProgram(
            0x47, ops=[], ignore_dof=True,
            stab=dict(interval=10, select='All',
                      stepping='Discrete', default=32))])
        g = gen.modify_generated(inp, td / f'out-{mode}.ttf',
                                 mp.ModifyConfig(mode=mode), prog)
        _units = g.instruction_estimate['units']
        case(f"modify-{mode}-aggregate",
             g.warnings == warn
             and _units['glyph:G']['known'] == glyph_known
             and _units['glyph:G']['stab_fragment_known']
             == 977_600,
             f"warn={g.warnings} units="
             f"{ {k: v['known'] for k, v in _units.items()} }")
        if mode == 'keep-append':
            case("modify-keep-append-existing-prep-fpgm",
                 _units['prep']['known'] == 100
                 and _units['fpgm']['known'] == 12
                 and g.instruction_estimate['over_cap_units']
                 == ['glyph:G'])
    # 対象外グリフ (.notdef 既存30,000命令) が最悪単位になる
    inp = td / 'in-other.ttf'
    build_outline_font(str(inp), subdiv(8), b'')
    f = TTFont(str(inp))
    f['maxp'].maxStorage = 0
    _g = f['glyf']['.notdef']
    _g.program = ttProgram.Program()
    _g.program.fromBytecode(op('SVTCA0') * 30000)
    f.save(str(inp))
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x47, ops=[], ignore_dof=True)])
    g = gen.modify_generated(inp, td / 'out-other.ttf',
                             mp.ModifyConfig(mode='replace'), prog)
    case("modify-other-glyph-worst-unit",
         g.instruction_estimate['units']['glyph:.notdef']
         ['known'] == 30000
         and g.instruction_estimate['worst_unit']
         == 'glyph:.notdef'
         and g.warnings == [],
         f"worst={g.instruction_estimate['worst_unit']}")

# --- 文書・仕様・配布の一致 ---
_lim = (ROOT / 'LIMITATIONS.md').read_text()
_readme = (ROOT / 'README.md').read_text()
_spec = (ROOT / 'spec' / 'truesharp-spec-7.1.0-rc1-draft.md'
         ).read_text()
_hint = diag_catalog.ENTRIES['TH238'][1]
case("docs-aggregate-freetype-scope",
     '実行単位' in _lim and '2.12.1' in _lim and '2.13.2' in _lim
     and '完走保証はありません' in _lim
     and '合算' in _readme and '完走保証は行いません' in _readme
     and '合算推定（compiler178、警告コード確定は compiler179）' in _spec
     and '他ラスタライザの同一挙動は主張しない' in _spec
     and 'stab All断片単独' in _hint
     and 'TH239' in diag_catalog.ENTRIES)
case("packaging-ins-estimate-registered",
     '"ins_estimate"' in (ROOT / 'setup.py').read_text()
     and 'kit/patched/ins_estimate.py'
     in (ROOT / 'MANIFEST.in').read_text())
case("version-still-beta2",
     '7.1.0-beta2' in (ROOT / 'pyproject.toml').read_text()
     or '7.1.0b2' in (ROOT / 'pyproject.toml').read_text())

print(f"{PASS} PASS / {FAIL} FAIL")
sys.exit(1 if FAIL else 0)
