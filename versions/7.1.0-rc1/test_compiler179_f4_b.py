#!/usr/bin/env python3
"""compiler179 Track B (F4): extraction work-limit diagnostic code.

Decision pinned here (reports/compiler179-b.md): the safety cap
of compiler178 reports the dedicated code TH075
ExtractionWorkLimitExceeded, not the provisional TH070
UnsupportedFontProfile.  TH070 means unsupported font format /
outline schema violation; a supported font with a complex glyph
is not that, and widening TH070 would break the formal 7.1.0
condition that existing code meanings do not change.  TH075 was
unused and is next after TH074 in the TH001-TH099 fatal range.
Registry total goes 92 -> 94 everywhere living (TH075 + TH239 in compiler179) (spec 7.1 table,
diag_catalog, test_cli pin, README/LIMITATIONS/cli-reference/
faq/tutorial counts).  Historical/frozen records (STATUS.md
compiler132 snapshot, ga-lean) keep their then-current 92.

Also pinned: spec 3.6.1 item 11 / LIMITATIONS wording (80M work
units + 16384 vertices per public extraction call, deterministic,
not a performance guarantee), the total-time decision (no
whole-font aggregate cap; per-call budget resets, so many normal
glyphs whose aggregate charge exceeds one budget all pass), and
critical-set completeness staying explicitly unproven.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration, and not a performance
guarantee.
"""
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'kit' / 'patched'))
import diag_catalog  # noqa: E402
import extraction as ex  # noqa: E402

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


H = [[(0, 0, 1), (0, 700, 1), (100, 700, 1), (100, 400, 1),
      (400, 400, 1), (400, 700, 1), (500, 700, 1), (500, 0, 1),
      (400, 0, 1), (400, 300, 1), (100, 300, 1), (100, 0, 1)]]
BIG = [[(i, 0, 1) for i in range(10002)]
       + [(10001 - i, 500, 1) for i in range(10002)]]


def star(n, curve=False):
    k = n // 2 - 1 if n % 2 == 0 else (n - 1) // 2
    return [[(round(1000 + 900 * math.cos(2 * math.pi * ((i * k) % n) / n)),
              round(1000 + 900 * math.sin(2 * math.pi * ((i * k) % n) / n)),
              0 if curve and i % 2 else 1) for i in range(n)]]


def clear():
    for n in ('_EXTRACT_CACHE', '_CAND_CACHE', '_CURVE_CTX_CACHE',
              '_MAT_CACHE', '_SEGS_FLOAT_CACHE', '_CRIT_FLOAT_CACHE',
              '_SECTIONS_CACHE', '_ISOLATE_TEMPLATE_CACHE',
              '_RESULTANT_TEMPLATE_CACHE'):
        c = getattr(ex, n, None)
        if c is not None:
            c.clear()


# --- limit values are the decided ones ------------------------------
check('work limit 80M', ex.WORK_LIMIT == 80000000, str(ex.WORK_LIMIT))
check('vertex limit 16384', ex.VERTEX_LIMIT == 16384,
      str(ex.VERTEX_LIMIT))

# --- work-limit excess is TH075, schema violation stays TH070 -------
clear()
saved = ex.WORK_LIMIT
ex.WORK_LIMIT = 200000
try:
    try:
        ex.extract_stems(star(200))
        tripped = None
    except ex.ExtractionWorkLimit as e:
        tripped = e
finally:
    ex.WORK_LIMIT = saved
check('work excess trips', tripped is not None)
if tripped is not None:
    check('work excess code TH075', tripped.code == 'TH075', tripped.code)
    check('work excess guidance',
          'Extremes' in tripped.msg and 'raw_pt' in tripped.msg,
          tripped.msg)

clear()
try:
    ex.extract_stems(BIG)
    vtripped = None
except ex.ExtractionWorkLimit as e:
    vtripped = e
check('vertex excess trips', vtripped is not None)
if vtripped is not None:
    check('vertex excess code TH075', vtripped.code == 'TH075',
          vtripped.code)

try:
    ex.extract_stems([[(0.5, 0, 1), (100, 0, 1), (100, 100, 1)]])
    malformed = None
except ex.ExtractionError as e:
    malformed = e
check('malformed outline still TH070',
      malformed is not None and malformed.code == 'TH070'
      and type(malformed).__name__ == 'MalformedOutline',
      repr(malformed))

# explicit specification stays uncapped on the huge outline
check('extreme uncapped', ex.extreme(BIG, 0, 'Top') == 10002)

# --- propagation keeps TH075 (stage4 Diag / geo Undef) --------------
import stage4_cases as s4  # noqa: E402
clear()
try:
    s4.sel_pair(BIG, 'Leftmost')
    diag = None
except s4.Diag as e:
    diag = e
check('stage4 Diag TH075', diag is not None and diag.code == 'TH075',
      repr(diag))

import geo  # noqa: E402
clear()
try:
    geo._translate(lambda: ex.extract_stems(BIG))
    undef = None
except geo.Undef as e:
    undef = e
check('geo Undef TH075', undef is not None and undef.code == 'TH075',
      repr(undef))

import refparser  # noqa: E402
check('refparser phase geometry',
      refparser.CODE_PHASE.get('TH075') == 'geometry',
      str(refparser.CODE_PHASE.get('TH075')))

# --- registry: 94 codes (TH075 + TH239), spec == catalog, TH075 present -------------
spec_path = ROOT / 'spec/truesharp-spec-7.1.0-rc1-draft.md'
spec = spec_path.read_text(encoding='utf-8')
rows = re.findall(
    r'^\| \*\*`(TH\d{3})`\*\* \| ([A-Za-z][A-Za-z0-9]*) \| (.*?) \|$',
    spec, re.M)
spec_codes = {c for c, _, _ in rows}
msgs = diag_catalog.load_messages(spec_path)
check('registry 94 codes', len(rows) == 94 and len(spec_codes) == 94,
      f'rows={len(rows)}')
check('catalog == spec set',
      spec_codes == set(diag_catalog.ENTRIES) == set(msgs))
check('catalog names == spec names',
      all(diag_catalog.ENTRIES[c][0] == n for c, n, _ in rows))
check('TH075 registered name',
      dict((c, n) for c, n, _ in rows).get('TH075')
      == 'ExtractionWorkLimitExceeded')
check('TH070 meaning unchanged',
      dict((c, n) for c, n, _ in rows).get('TH070')
      == 'UnsupportedFontProfile')
info = diag_catalog.Catalog(spec_path).describe('TH075')
check('TH075 catalog message+hint',
      info['name'] == 'ExtractionWorkLimitExceeded'
      and '80,000,000' in info['message']
      and '16,384' in info['message']
      and 'Extremes' in info['hint'] and 'raw_pt' in info['hint'],
      repr(info))
check('TH075 in geometry phase row',
      '| 幾何抽出 |' in spec
      and '`TH075` |' in spec.split('| 幾何抽出 |')[1].splitlines()[0])

# --- spec / LIMITATIONS wording sync --------------------------------
for phrase in ('80,000,000単位', '16,384', 'TH075',
               '性能保証ではない', '集約上限は置かない',
               '壁時計'):
    check(f'spec item11 phrase {phrase}', phrase in spec)
check('spec no old no-cap rule',
      '規範上限は置かない' not in spec
      and '時間切れ診断は置かない' not in spec)
check('spec critical-set unproven',
      '臨界集合の完全性は未証明' in spec)

limitations = (ROOT / 'LIMITATIONS.md').read_text(encoding='utf-8')
for phrase in ('TH075', '80,000,000単位', '16,384',
               '性能保証ではありません', '集約上限はありません',
               '臨界集合の完全性は\n  未証明です'):
    check(f'LIMITATIONS phrase {phrase[:20]}', phrase in limitations)

readme = (ROOT / 'README.md').read_text(encoding='utf-8')
check('README TH075 + unproven',
      'TH075' in readme and '臨界集合の完全性は未証明' in readme)

# living-doc counts say 94, not 92/93
for rel in ('README.md', 'LIMITATIONS.md', 'docs/cli-reference.md',
            'docs/faq.md', 'docs/tutorial.md',
            'docs/TrueSharp-7.1-統合報告.md',
            'docs/formal-completion-criteria.md', 'diag_catalog.py',
            'test_cli.py'):
    text = (ROOT / rel).read_text(encoding='utf-8')
    check(f'count 94 in {rel}',
          '94' in text and not re.search(
              r'92 ?(コード|codes|件)|全92|診断92', text), rel)

# --- total-time decision: no aggregate cap --------------------------
# One H extraction charges ~527 units (stems).  With a 2,000-unit
# per-call budget, 20 sequential extractions charge ~10k in
# aggregate (>5 budgets) and must all pass: the budget is per
# public call and resets, there is no whole-font total.  A
# whole-font aggregate cap at any multiple would eventually
# false-stop legitimate many-glyph use; see report.
saved = ex.WORK_LIMIT
ex.WORK_LIMIT = 2000
ok_calls = 0
try:
    for _ in range(20):
        clear()
        ex.extract_stems(H)
        ex.extract_bars(H)
        ok_calls += 1
except ex.ExtractionWorkLimit:
    pass
finally:
    ex.WORK_LIMIT = saved
check('no aggregate cap: 20 glyph extractions pass', ok_calls == 20,
      str(ok_calls))

# normal glyph still passes under the real limits
clear()
check('normal H passes', ex.sel_pair(H, 'Leftmost')['left']['coord'] == 0)

# --- CLI end-to-end: supported font, pathological glyph -> TH075 ----
dejavu = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
check('DejaVu present (missing = FAIL, no skip)', dejavu.is_file())
if dejavu.is_file():
    from array import array
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    from fontTools.ttLib.tables.ttProgram import Program
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        font = TTFont(str(dejavu))
        g = font['glyf']['H']
        g.numberOfContours = 1
        g.program = Program()
        coords = [(i, 0) for i in range(10002)] + \
                 [(10001 - i, 500) for i in range(10002)]
        g.coordinates = GlyphCoordinates(coords)
        g.endPtsOfContours = [len(coords) - 1]
        g.flags = array('B', [1] * len(coords))
        g.recalcBounds(font['glyf'])
        font['glyf']['H'] = g
        bad_font = tmp / 'bigH.ttf'
        font.save(str(bad_font))
        r = subprocess.run(
            [sys.executable, str(ROOT / 'truesharp.py'), '--no-config',
             str(ROOT / 'examples/hint-H.tsharp'),
             '--input-font', str(bad_font),
             '-o', str(tmp / 'out.ttf')],
            capture_output=True, text=True)
        check('CLI pathological glyph exit1', r.returncode == 1,
              f'rc={r.returncode} err={r.stderr[:200]}')
        check('CLI reports TH075 with name',
              'TH075' in r.stderr
              and 'ExtractionWorkLimitExceeded' in r.stderr,
              r.stderr[:300])
        check('CLI does not report TH070 for work limit',
              'error: TH070' not in r.stderr, r.stderr[:300])
        check('CLI writes no output on TH075',
              not (tmp / 'out.ttf').exists())

print(f'compiler179 F4 B: PASS {PASS} FAIL {FAIL}')
sys.exit(1 if FAIL else 0)
