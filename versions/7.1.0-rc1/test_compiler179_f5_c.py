#!/usr/bin/env python3
"""compiler179 C系統: F5 合算警告コード確定と危険側対策。

- 決定: TH238 の意味は stab All 断片単独のまま変えず、実行
  単位ごとの合算 risk 推定の超過は新規 TH239
  (InstructionCapRiskAggregate) とする。凍結粒度 (診断コード
  ID の意味・終了コード・単一エラー時の発火条件) と版番号
  決定の条件「既存診断コードの意味を変えない」に照らした
  判断であり、TH075 (抽出安全上限) とは別コードである。
- risk 推定は実測で危険側の成分だけ補正する (stab All
  Continuous 断片 +1%、RandomSinglePoint Continuous の
  lerp32 呼出の残り半分)。一律安全係数は掛けない。
- 定数境界ループは反復回数を静的に求めて合算し、証明
  できないループは上限不明 (hi=None + 理由) のまま。
- CLI テキスト／JSON 要約へ推定を露出し、警告で終了コード
  は変えない。完走保証の宣言ではない。

Exit 0 iff all pass. 版番号は 7.1.0-beta2 のまま。
"""
from __future__ import annotations

import json
import os
import re
import statistics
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
from fullpath import compile_source  # noqa: E402
from stage2_cases import build_outline_font  # noqa: E402
from vtlib import op, P, pushb  # noqa: E402
from tsc import PCS  # noqa: E402
import diag_catalog  # noqa: E402
import refparser  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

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
PTS = [[(100, 0, 1), (500, 0, 1), (500, 700, 1), (100, 700, 1)]]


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


# --- 登録表: TH239 新設、TH238 の意味不変、TH075 と別 ---
_spec = (ROOT / 'spec' / 'truesharp-spec-7.1.0-rc1-draft.md'
         ).read_text()
case("registry-th239",
     diag_catalog.ENTRIES['TH239'][0]
     == 'InstructionCapRiskAggregate'
     and diag_catalog.ENTRIES['TH238'][0]
     == 'StabAllInstructionCapRisk'
     and 'TH075' in diag_catalog.ENTRIES
     and diag_catalog.ENTRIES['TH075'][0]
     != diag_catalog.ENTRIES['TH239'][0]
     and len(diag_catalog.ENTRIES) == 94
     and '| **`TH239`** | InstructionCapRiskAggregate |' in _spec
     and refparser.CODE_PHASE['TH239'] == 'warning'
     and refparser.CODE_PHASE['TH238'] == 'warning')
case("docs-count-94",
     '全94コード' in (ROOT / 'README.md').read_text()
     and '全94コード' in (ROOT / 'LIMITATIONS.md').read_text()
     and 'TH239' in (ROOT / 'LIMITATIONS.md').read_text())

# --- 多値 push の CALL/LOOPCALL と fid スタック (実フォント形) ---
_fpgm = pushb([7, 6, 5]) + op('FDEF') + op('SVTCA0') * 4 \
    + op('ENDF') + op('FDEF') + op('SVTCA0') * 2 + op('ENDF') \
    + op('FDEF') + op('SVTCA0') + op('ENDF')
_funcs = ie.extract_functions(_fpgm)
case("extract-functions-fid-stack",
     sorted(_funcs) == [5, 6, 7]
     and len(_funcs[5]) == 4 and len(_funcs[7]) == 1,
     f"{sorted(_funcs)}")
case("count-multipush-call-loopcall",
     ie.estimate_code(pushb([9, 9, 5]) + op('CALL'),
                      _funcs)['known'] == 1 + 1 + 4 + 1
     and ie.estimate_code(pushb([9, 3, 5]) + op('LOOPCALL'),
                          _funcs)['known'] == 1 + 1 + 3 * (4 + 1))

# --- 定数境界ループ: 実測と一致 / 不明は不明のまま ---
for label, body in (
        ("for10", "compute { var s: int = 0; "
                  "for (var i: int = 0; i < 10; i += 1) "
                  "{ s = s + i; } }"),
        ("for-down", "compute { var s: int = 0; "
                     "for (var i: int = 10; i > 0; i -= 1) "
                     "{ s = s + i; } }"),
        ("nested", "compute { var s: int = 0; "
                   "for (var i: int = 0; i < 10; i += 1) { "
                   "for (var j: int = 0; j < 7; j += 1) "
                   "{ s = s + i + j; } } }")):
    r = compile_source(f'glyph("A") {{ {ALIGN} {body} }}',
                       {"A": PTS})
    u = r.resource['instruction_estimate']['units']['glyph:A']
    actual = inscnt(r, PTS) if (BASE / 'ftruncnt').exists() else None
    case(f"const-loop-{label}-exact",
         r.ok and r.codes == [] and u['hi'] == u['known']
         and u['unknown'] == []
         and (actual is None or u['known'] == actual),
         f"known={u['known']} actual={actual}")
r = compile_source(
    f'glyph("A") {{ {ALIGN} compute {{ var s: int = 0; '
    'var i: int = 0; while (i < s + 10) { s = s + 1; '
    'i = i + 1; } } }', {"A": PTS})
u = r.resource['instruction_estimate']['units']['glyph:A']
case("unknown-loop-stays-unknown",
     r.ok and r.codes == [] and u['hi'] is None
     and 'loop-backjump' in u['unknown'],
     f"known={u['known']} unknown={u['unknown']}")
# 重い定数境界ループ (stab なし) は合算 TH239
r = compile_source(
    f'glyph("A") {{ {ALIGN} compute {{ var i: int = 0; '
    'var s: int = 0; while (i < 200000) { s = s + i % 7; '
    'i = i + 1; } } }', {"A": PTS})
u = r.resource['instruction_estimate']['units']['glyph:A']
case("heavy-const-loop-th239",
     r.ok and r.codes == ['TH239'] and u['known'] > ie.INS_CAP
     and u['hi'] is None
     and 'loop-call-slot-assumption' in u['unknown']
     and len(r.font_bytes) > 0,
     f"known={u['known']} codes={r.codes}")

# --- TH238 (断片単独) と TH239 (合算) の振分け ---
r = compile_source(src(STAB), {"A": subdiv(188)})
case("fragment-over-th238-only",
     r.ok and r.codes == ['TH238'], f"codes={r.codes}")
_comp = (" compute { var a: int = 1000000000; "
         + " ".join(f"a = a / 33 + {i};" for i in range(30))
         + " }")
r = compile_source(src(STAB + _comp), {"A": subdiv(180)})
u = r.resource['instruction_estimate']['units']['glyph:A']
case("aggregate-over-th239-not-th238",
     r.ok and r.codes == ['TH239']
     and u['stab_fragment_known'] <= ie.INS_CAP
     and u['known_risk'] > ie.INS_CAP,
     f"known={u['known']} risk={u['known_risk']} codes={r.codes}")
r = compile_source(src(STAB), {"A": subdiv(180)})
case("aggregate-under-no-warn",
     r.ok and r.codes == []
     and r.resource['instruction_estimate']
     ['risk_over_cap_units'] == [])

# --- 危険側補正: RSP Continuous 大 k / stab Continuous 大 k ---
if (BASE / 'ftruncnt').exists():
    body = ("stab { interval = 1000000007.frames; "
            "stepping = Continuous; "
            "select = RandomSinglePoint; "
            "displacement { default = 0.5.px; } }")
    r = compile_source(src(body), {"A": subdiv(120)})
    u = r.resource['instruction_estimate']['units']['glyph:A']
    actual = inscnt(r, subdiv(120), t=333333002)
    case("rsp-continuous-risk-covers-actual",
         actual is not None and u['known'] < actual
         and u['known_risk'] >= actual and r.codes == [],
         f"known={u['known']} risk={u['known_risk']} "
         f"actual={actual}")
    body = ("stab { interval = 1000000007.frames; "
            "stepping = Continuous; select = All; "
            "displacement { default = 0.5.px; } }")
    r = compile_source(src(body), {"A": subdiv(16)})
    u = r.resource['instruction_estimate']['units']['glyph:A']
    actual = inscnt(r, subdiv(16), t=333333002)
    case("stab-continuous-risk-covers-actual",
         actual is not None and u['known'] < actual
         and u['known_risk'] >= actual and r.codes == [],
         f"known={u['known']} risk={u['known_risk']} "
         f"actual={actual}")

# --- CLI 露出: テキスト/JSON、警告でも終了コード 0 ---
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    heavy = td / 'heavy.tsharp'
    heavy.write_text(
        f'glyph("A") {{ {ALIGN} compute {{ var i: int = 0; '
        'var s: int = 0; while (i < 200000) { s = s + i % 7; '
        'i = i + 1; } } }\n')
    out = td / 'heavy.ttf'
    p = subprocess.run(
        [sys.executable, str(ROOT / 'truesharp.py'), str(heavy),
         '-o', str(out), '--no-config'],
        capture_output=True, text=True, timeout=300, cwd=ROOT)
    case("cli-text-estimate-warning-exit0",
         p.returncode == 0 and 'TH239' in p.stderr
         and 'instruction estimate:' in p.stdout
         and 'no completion guarantee' in p.stdout
         and out.exists(),
         f"rc={p.returncode}")
    p = subprocess.run(
        [sys.executable, str(ROOT / 'truesharp.py'), str(heavy),
         '-o', str(out), '--no-config', '--format', 'json'],
        capture_output=True, text=True, timeout=300, cwd=ROOT)
    summary = json.loads(p.stdout)
    est = summary.get('instruction_estimate') or {}
    case("cli-json-estimate-warning-exit0",
         p.returncode == 0 and summary['ok'] is True
         and [d['code'] for d in summary['diagnostics']]
         == ['TH239']
         and est.get('cap') == 1_000_000
         and est.get('worst_unit') == 'glyph:A'
         and est.get('risk_over_cap_units') == ['glyph:A']
         and est.get('completion_guaranteed') is False,
         f"rc={p.returncode} est={est}")

# --- 必須3用途で誤警告なし (実例 CLI) ---
_dejavu = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
with tempfile.TemporaryDirectory() as td:
    out = str(Path(td) / 'ex.ttf')
    runs = [('turing', [str(ROOT / 'examples' / 'turing-sieve.trs')])]
    if _dejavu.exists():
        runs += [
            ('hint', [str(ROOT / 'examples' / 'hint-ppem.tsharp'),
                      '--input-font', str(_dejavu)]),
            ('modify', [str(ROOT / 'examples'
                             / 'modify-capitals.tsharp'),
                        '--input-font', str(_dejavu)]),
        ]
    for label, args in runs:
        p = subprocess.run(
            [sys.executable, str(ROOT / 'truesharp.py')] + args
            + ['-o', out, '--no-config'],
            capture_output=True, text=True, timeout=600, cwd=ROOT)
        case(f"required-use-{label}-no-cap-warning",
             p.returncode == 0 and 'TH238' not in p.stderr
             and 'TH239' not in p.stderr
             and 'instruction estimate:' in p.stdout,
             f"rc={p.returncode}")

# --- 実フォント誤差帯 (分母: 単純グリフ・命令あり標本) ---
for font_path in (
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/freefont/FreeSans.ttf',
        '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'):
    if not Path(font_path).exists() or not (BASE / 'ftruncnt').exists():
        continue
    f = TTFont(font_path)
    order = f.getGlyphOrder()
    funcs = ie.extract_functions(
        f['fpgm'].program.getBytecode()) if 'fpgm' in f else {}
    cache = {}
    simple = [i for i, n in enumerate(order)
              if f['glyf'][n].numberOfContours > 0
              and hasattr(f['glyf'][n], 'program')
              and f['glyf'][n].program.getBytecode()]
    stride = max(1, len(simple) // 60)
    sample = simple[::stride][:60]
    ests = {g: ie.estimate_code(
        f['glyf'][order[g]].program.getBytecode(), funcs,
        _cache=cache) for g in sample}
    o = subprocess.run(
        [str(BASE / 'ftruncnt'), font_path, '16', '35', '8088']
        + [str(g) for g in sample],
        capture_output=True, text=True, timeout=300,
        env=dict(os.environ, INSCNT='1'))
    actual = [int(c) for rng, c in re.findall(
        r'INSCNT range=(\d) count=(\d+)', o.stderr) if rng == '3']
    name = Path(font_path).name
    if len(actual) != len(sample):
        case(f"real-font-{name}", False,
             f"sample={len(sample)} actual_lines={len(actual)}")
        continue
    ratios = [ests[g]['known'] / a
              for g, a in zip(sample, actual) if a > 0]
    unknown_n = sum(1 for g in sample if ests[g]['hi'] is None)
    # 標本の実測は上限から桁違いに遠く、誤警告帯には入らない。
    # 過小推定の標本は上限不明として明示されるか、比が記録
    # できる範囲にあることだけを固定する (完走保証ではない)。
    case(f"real-font-{name}",
         max(actual) < ie.INS_CAP // 10
         and all(ests[g]['known_risk'] <= ie.INS_CAP
                 for g in sample),
         f"denominator simple_with_ins={len(simple)} "
         f"sample={len(sample)} ratio_min={min(ratios):.3f} "
         f"median={statistics.median(ratios):.3f} "
         f"max={max(ratios):.3f} unknown_hi={unknown_n} "
         f"actual_max={max(actual)}")

case("version-still-beta2",
     '7.1.0-beta2' in (ROOT / 'pyproject.toml').read_text()
     or '7.1.0b2' in (ROOT / 'pyproject.toml').read_text())

print(f"{PASS} PASS / {FAIL} FAIL")
sys.exit(1 if FAIL else 0)
