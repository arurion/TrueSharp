#!/usr/bin/env python3
"""compiler182 integration pins: RC2 recut after Gemini
independent-verification conditions (AT-01..AT-20, document
contradiction resolution, F7 corpus rerun).  Counts here are
this suite only; not added to acceptance denominators.
Not a formal-completion/GA/freeze declaration."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
PASS = FAIL = 0
def check(cond, name):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print('FAIL', name)
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()
pyproject = read('pyproject.toml')
check('version = "7.1.0"' in pyproject, 'pyproject 7.1.0 version')
cli = read('truesharp.py')
check('TrueSharp 7.1.0' in cli and 'formal completion declared 2026-12-30' in cli,
      'CLI formal state')
init = read('packaging/truesharp/__init__.py')
check('__version__ = "7.1.0"' in init, 'package __version__ 7.1.0')
ext = read('kit/patched/extraction.py')
check('polygonal coverage exact scanline' in ext
      and '64 * len(segs)' in ext, 'AT-20 exact scanline charge')
check(os.path.exists(os.path.join(
    ROOT, 'reports/gemini-independent-verification-2026-12-30.md')),
    'Gemini verification record imported')
for name in ('README.md', 'LIMITATIONS.md', 'docs/compatibility.md',
             'docs/formal-acceptance.md'):
    check('7.1.0（正式版、2026-12-30宣言）' in read(name)
          or '正式完成宣言' in read(name), f'{name} formal state')
lim = read('LIMITATIONS.md')
check('Linux x86_64' in lim, 'measured OS stated')
check('内部API・信頼境界外' in lim, 'tz/256 boundary stated')
fa = read('docs/formal-acceptance.md')
check('AT-01〜AT-20' in fa and '404スイート' in fa,
      'formal acceptance AT + suite count')
check('層A1,200件' in fa and '層B1,870件' in fa,
      'formal acceptance F7 rerun')
dec = read('docs/formal-completion-decisions.md')
check('RC2切り直し' in dec, 'RC2 recut decision recorded')
spec = read('spec/truesharp-spec-7.1.0.md')
check('compiler182、RC2切り直し' in spec, 'spec changelog RC2')
print(f'compiler182 integration: PASS {PASS} FAIL {FAIL}')
raise SystemExit(1 if FAIL else 0)
