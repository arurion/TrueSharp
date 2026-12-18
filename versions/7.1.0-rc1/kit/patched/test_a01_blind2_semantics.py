#!/usr/bin/env python3
"""A01: blind2 extraction/predict vs fullpath generation semantics.

Extraction: for each outline x selector, blind2.extract2 status/verts
vs fullpath acceptance of a glyph using that selector (with the other
axis constrained so DoF does not mask extraction), plus direct
vertex-set comparison where fullpath exposes it via bytecode length
invariance is NOT claimed; status agreement is the claim.
Predict: phase sequence (excluding Phase1 Setup), metrics, cvt count,
when DELTAP/SHPIX split vs fullpath phase_trace/cvt, and the advance
actually written into the generated font's hmtx table (not merely
fullpath's metrics dict: whole-omission completion per spec 5.2.2
must reach the binary).
"""
import os, struct, sys
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE); os.chdir(_BASE)
from fullpath import compile_source
import a01_blind2 as blind2

RECT = [[(100,0,True),(500,0,True),(500,1400,True),(100,1400,True)]]
CURVED = [[(100,0,True),(100,700,False),(300,1400,True),
           (500,700,False),(500,0,True)]]
STACKED = [[(100,0,True),(500,0,True),(500,600,True),(100,600,True)],
           [(100,800,True),(500,800,True),(500,1400,True),(100,1400,True)]]
EMPTY = []
OUTLINES = [('rect', RECT), ('curved', CURVED),
            ('stacked', STACKED), ('empty', EMPTY)]
SELECTORS = ["VerticalPair.Leftmost", "VerticalPair.Rightmost",
             "HorizontalBar.Middle", "Baseline", "CapHeight",
             "Contour[0].Extremes.Top", "Contour[0].Extremes.Bottom",
             "Contour[0].Extremes.Left", "Contour[0].Extremes.Right"]

def outline_of(contours):
    return {"unitsPerEm": 2048, "glyphs": {"A": {"contours": [
        [{"x": x, "y": y, "onCurve": o} for x, y, o in c]
        for c in contours]}}}

def hmtx_advance(result, gid=1):
    """advanceWidth for gid from the generated hmtx table, honoring
    numberOfHMetrics compression (gids past the long-metric array
    share the last advance).  None if no font was synthesized."""
    hmtx = result.tables.get('hmtx')
    hhea = result.tables.get('hhea')
    if not hmtx or not hhea or len(hhea) < 36:
        return None
    num_h = struct.unpack('>H', hhea[34:36])[0]
    if num_h == 0:
        return None
    idx = min(gid, num_h - 1)
    if len(hmtx) < 4 * idx + 2:
        return None
    return struct.unpack('>H', hmtx[4 * idx:4 * idx + 2])[0]

def main():
    agree = disagree = undet = 0
    for name, contours in OUTLINES:
        for sel in SELECTORS:
            e = blind2.extract2(contours, sel, cap_ref=1400)
            src = (f'unsafe(IgnoreDof) glyph("A") '
                   f'{{ {sel}.AlignToGrid(); }}')
            r = compile_source(src, {'A': contours})
            fcode = r.codes[0] if r.codes else None
            if e['status'] == 'undetermined':
                undet += 1
                print((name, sel, 'UNDET', e['status'], fcode))
                continue
            if e['status'] == 'ok':
                ok = r.ok
            else:
                ok = (not r.ok) and fcode == e['status']
            print((name, sel, 'AGREE' if ok else 'DISAGREE',
                   e['status'], e['verts'], fcode))
            agree += ok
            disagree += not ok
    # predict vs generation
    cases = [
        ('align-when',
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); '
         'when(ppem) { in 9..20 => Baseline.Shift(0.125.px); } }',
         RECT),
        ('align-only',
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); }', RECT),
        ('curved-align',
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }', CURVED),
        ('tokens-metrics',
         'tokens { val W = 120.funits; } '
         'metrics("A") { advance = 1000.funits; } '
         'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); }', RECT),
    ]
    for name, src, contours in cases:
        p = blind2.predict(src, outline_of(contours))
        r = compile_source(src, {'A': contours})
        glyph_p = p.get('glyphs', {}).get('A', {})
        phases = [o['phase'] for o in glyph_p.get('ops', [])
                  if o['phase'] != 1]
        pred_adv = glyph_p.get('metrics', {}).get('advance')
        # Compare against the advance in the generated hmtx
        # (GID 1 = first declared glyph 'A'; GID 0 is .notdef),
        # and require fullpath's completed metrics dict to match
        # the binary as well.
        gen_adv = hmtx_advance(r, gid=1)
        if name == 'curved-align':
            # Premise changed (K04 round2, spec 3.6.1 item 5): the
            # curved outline's only vertical pair shares constituent
            # vertices, so it is not a candidate pair and both
            # implementations must reject with TH004 (previously
            # both accepted).  Agreement on the rejection is the
            # claim here, not acceptance.
            ok = (p['accepted'] is False and not r.ok
                  and p.get('code') == 'TH004'
                  and r.codes == ['TH004'])
            print((name, 'AGREE' if ok else 'DISAGREE', phases,
                   r.phase_trace.get('A'), p['resources'].get('cvt'),
                   len(r.cvt), 'pred_adv', pred_adv, 'hmtx_adv',
                   gen_adv, 'blind2_code', p.get('code'),
                   'fullpath_codes', r.codes))
            agree += ok
            disagree += not ok
            continue
        ok = (p['accepted'] is True and r.ok
              and phases == r.phase_trace.get('A')
              and p['resources'].get('cvt') == len(r.cvt)
              and pred_adv is not None
              and pred_adv == gen_adv
              and r.metrics.get('A', {}).get('advance') == gen_adv)
        print((name, 'AGREE' if ok else 'DISAGREE', phases,
               r.phase_trace.get('A'), p['resources'].get('cvt'),
               len(r.cvt), 'pred_adv', pred_adv, 'hmtx_adv', gen_adv,
               'blind2_code', p.get('code'), 'fullpath_codes',
               r.codes))
        agree += ok
        disagree += not ok
    print(f'agree={agree} disagree={disagree} undetermined={undet}')
    return 1 if disagree else 0

if __name__ == '__main__':
    sys.exit(main())
