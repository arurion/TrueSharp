#!/usr/bin/env python3
"""A01: blind2 (spec-only, all 91 diagnostics) vs fullpath single entry.

Corpus = blind2's own self-test trigger cases (written from spec only).
Profile (Modify) cases and outline-schema cases (TH070-TH072 via outline
descriptor) have no fullpath entry; they are counted separately and
backed by modify/ test suites, not claimed as agreement here.
Warnings: blind2 warnings vs fullpath warning codes.
"""
import os, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
sys.setrecursionlimit(100000)
from fullpath import compile_source
import a01_blind2 as blind2

def to_contours(outline):
    if not outline or not isinstance(outline, dict):
        return None
    glyphs = outline.get('glyphs')
    if isinstance(glyphs, list):
        return None  # duplicate-item schema case: no fullpath entry
    if glyphs is None:
        return None
    out = {}
    for name, item in glyphs.items():
        out[name] = [[(p['x'], p['y'], p['onCurve']) for p in c]
                     for c in item['contours']]
    return out

def main():
    agree = disagree = skipped = 0
    rows = []
    for code, source, outline, profile in blind2._cases():
        if profile is not None:
            skipped += 1
            rows.append((code, 'SKIP-PROFILE', None, None))
            continue
        contours = to_contours(outline)
        if outline is not None and contours is None:
            skipped += 1
            rows.append((code, 'SKIP-OUTLINE-SCHEMA', None, None))
            continue
        b = blind2.check2(source, outline, profile)
        try:
            r = compile_source(source, contours)
            fcodes = list(r.codes)
            fok = r.ok
        except Exception as e:
            disagree += 1
            rows.append((code, 'FULLPATH-EXC', b.code,
                         f'{type(e).__name__}: {e}'))
            continue
        if code in blind2.WARNING_CODES:
            bw = [w[0] for w in b.warnings]
            ok = fok and b.accepted is True and code in bw \
                and code in fcodes
            rows.append((code, 'AGREE' if ok else 'DISAGREE',
                         bw, fcodes))
        else:
            ok = b.accepted is False and not fok \
                and fcodes and fcodes[0] == code == b.code
            rows.append((code, 'AGREE' if ok else 'DISAGREE',
                         b.code, fcodes[:3]))
        if ok:
            agree += 1
        else:
            disagree += 1
    for row in rows:
        print(row)
    print(f'agree={agree} disagree={disagree} skipped={skipped} '
          f'total={len(rows)}')
    return 1 if disagree else 0

if __name__ == '__main__':
    sys.exit(main())
