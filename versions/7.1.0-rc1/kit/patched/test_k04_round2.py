#!/usr/bin/env python3
"""K04 round 2: curve_extreme single API, candidate identity,
duplicate/degenerate/shared-vertex diagnostics, ov union measure,
exact Fraction coord/lo/hi/ov, used-part tie judgement.

Spec: 3.6.1 items 1/5/6/7/12.  Integration (round2): the Modify
generation route no longer carries its own curve_extreme copy;
modify/generate.py delegates to extraction.curve_extreme.  The
delegation (incl. the formerly divergent flat extremum, implied
joint, all-off-curve, empty contour, unknown direction cases) is
checked here through the Modify direct-API form.
"""
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "modify"))
import extraction as ex
import geo

PASS = FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


def code_of(fn):
    try:
        fn()
    except ex.ExtractionError as e:
        return e.code
    except Exception as e:  # noqa: BLE001
        return type(e).__name__
    return None


RECT = [[(0, 0, 1), (0, 700, 1), (100, 700, 1), (100, 0, 1)]]
H = [[(0, 0, 1), (0, 700, 1), (100, 700, 1), (100, 400, 1),
      (400, 400, 1), (400, 700, 1), (500, 700, 1), (500, 0, 1),
      (400, 0, 1), (400, 300, 1), (100, 300, 1), (100, 0, 1)]]

# --- curve_extreme canonical semantics (item 12) -------------------
check("curve flat top unions whole edge",
      ex.curve_extreme(RECT, 0, 'Top') == ([1, 2], Fraction(700)))
check("curve flat bottom/left/right",
      ex.curve_extreme(RECT, 0, 'Bottom') == ([0, 3], Fraction(0))
      and ex.curve_extreme(RECT, 0, 'Left') == ([0, 1], Fraction(0))
      and ex.curve_extreme(RECT, 0, 'Right') == ([2, 3], Fraction(100)))
peak = [[(0, 0, 1), (250, 1000, 0), (500, 0, 1)]]
check("curve interior peak constituents+value",
      ex.curve_extreme(peak, 0, 'Top') == ([0, 1, 2], Fraction(500)))
check("curve peak is not Extremes (single vertex)",
      ex.extreme(peak, 0, 'Top') == 0)
two_peaks = [[(0, 0, 1), (250, 1000, 0), (500, 0, 1), (750, 0, 1),
              (1000, 0, 1), (1250, 1000, 0), (1500, 0, 1)]]
check("curve disjoint tied loci TH067",
      code_of(lambda: ex.curve_extreme(two_peaks, 0, 'Top')) == 'TH067')
implied = [[(0, 0, 1), (100, 1000, 0), (300, 1000, 0), (400, 0, 1),
            (400, -100, 1), (0, -100, 1)]]
check("curve implied joint extremum attributed to both offs",
      ex.curve_extreme(implied, 0, 'Top') == ([1, 2], Fraction(1000)))
alloff = [[(0, 0, 0), (200, 800, 0), (400, 0, 0)]]
check("curve all-off true outline extremum",
      ex.curve_extreme(alloff, 0, 'Top') == ([0, 1, 2], Fraction(600)))
check("curve single point (on and off)",
      ex.curve_extreme([[(5, 5, 1)]], 0, 'Left') == ([0], Fraction(5))
      and ex.curve_extreme([[(5, 5, 0)]], 0, 'Left') == ([0], Fraction(5)))
check("curve empty contour TH004",
      code_of(lambda: ex.curve_extreme([[]], 0, 'Top')) == 'TH004')
check("curve index out of range TH108",
      code_of(lambda: ex.curve_extreme(RECT, 9, 'Top')) == 'TH108'
      and code_of(lambda: ex.curve_extreme(RECT, -1, 'Top')) == 'TH108')
check("curve unknown direction TH014 (not silently Left)",
      code_of(lambda: ex.curve_extreme(RECT, 0, 'Bogus')) == 'TH014')
check("extreme unknown direction TH014",
      code_of(lambda: ex.extreme(RECT, 0, 'Bogus')) == 'TH014')
# duplicate-closed constituents
dup_top = [[(0, 0, 1), (0, 700, 1), (0, 700, 1), (100, 700, 1),
            (100, 0, 1)]]
check("curve duplicate vertex closed",
      ex.curve_extreme(dup_top, 0, 'Top')[0] == [1, 2, 3])
# geo wrapper is the same API, errors translated with codes kept
g = geo.Glyph(RECT)
check("geo curve_extreme delegates",
      g.curve_extreme(0, 'Top') == ex.curve_extreme(RECT, 0, 'Top'))
try:
    g.curve_extreme(0, 'Bogus')
    check("geo curve_extreme TH014", False)
except geo.Undef as e:
    check("geo curve_extreme TH014", e.code == 'TH014', e.code)
try:
    geo.Glyph(two_peaks).curve_extreme(0, 'Top')
    check("geo curve_extreme TH067 Ambiguous", False)
except geo.Ambiguous:
    check("geo curve_extreme TH067 Ambiguous", True)

# Modify delegation: generate.curve_extreme (coords/flags/starts
# form) must be extraction.curve_extreme, including the cases where
# the removed legacy copy diverged.
try:
    import generate as gen
    mismatch = compared = 0
    for seed in range(60):
        rng = random.Random(4000 + seed)
        # one on/off/on arc plus a closing body: no flat axis piece
        # at the extremum, no consecutive offs
        c = [[(0, 0, 1),
              (rng.randrange(50, 450), rng.randrange(600, 1200), 0),
              (500, rng.randrange(0, 300), 1),
              (500, -200, 1), (0, -200, 1)]]
        flags = [[q[2] for q in c[0]]]
        coords = [[(q[0], q[1]) for q in c[0]]]
        # Top only: the closing body has flat Bottom/Left/Right
        # edges, where the canonical flat-locus union intentionally
        # diverges from the legacy TH067 (asserted above).
        for which in ('Top',):
            try:
                want = gen.curve_extreme(coords, flags, [0], 0, which)
                want_code = None
            except Exception as e:  # noqa: BLE001
                want, want_code = None, getattr(e, 'code', None)
            try:
                got = ex.curve_extreme(c, 0, which)
                got_code = None
            except ex.ExtractionError as e:
                got, got_code = None, e.code
            compared += 1
            if want_code != got_code or (want_code is None
                                         and want != got):
                mismatch += 1
                print("MISMATCH delegation curve", seed, which, want,
                      want_code, got, got_code)
    check(f"generate.curve_extreme delegates ({compared} cases)",
          mismatch == 0, f"mismatch={mismatch}")
except Exception as e:  # noqa: BLE001
    check("generate.curve_extreme delegates", False, repr(e))

try:
    import generate as _gen
    def _gcode(fn):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            return getattr(e, 'code', type(e).__name__)
        return None
    def _gform(c):
        return ([[(q[0], q[1]) for q in c[0]]],
                [[q[2] for q in c[0]]], [0])
    check("generate delegation flat top (was TH067 in legacy copy)",
          _gen.curve_extreme(*_gform(RECT), 0, 'Top')
          == ([1, 2], Fraction(700)))
    check("generate delegation implied joint",
          _gen.curve_extreme(*_gform(implied), 0, 'Top')
          == ([1, 2], Fraction(1000)))
    check("generate delegation all-off true outline",
          _gen.curve_extreme(*_gform(alloff), 0, 'Top')
          == ([0, 1, 2], Fraction(600)))
    check("generate delegation empty TH004 / unknown TH014 / range TH108",
          _gcode(lambda: _gen.curve_extreme([[]], [[]], [0], 0, 'Top'))
          == 'TH004'
          and _gcode(lambda: _gen.curve_extreme(*_gform(RECT), 0, 'Bogus'))
          == 'TH014'
          and _gcode(lambda: _gen.curve_extreme(*_gform(RECT), 9, 'Top'))
          == 'TH108')
except Exception as e:  # noqa: BLE001
    check("generate delegation divergent cases", False, repr(e))

# --- exact Fraction coord/lo/hi/ov --------------------------------
curve_stem = [[(0, 0, 1), (100, 900, 0), (0, 700, 1), (500, 700, 1),
               (500, 0, 1)]]
edges = ex._candidate_edges(curve_stem, False)
check("candidate coord/lo/hi are Fractions",
      all(isinstance(e[k], Fraction) for e in edges
          for k in ('coord', 'lo', 'hi')),
      [(e['coord'], e['lo'], e['hi']) for e in edges])
check("curve projection extremum exact (8100/11, not float)",
      any(e['hi'] == Fraction(8100, 11) for e in edges),
      [e['hi'] for e in edges])
check("pair ov is Fraction",
      all(isinstance(a['ov'], Fraction)
          for a, _b in ex.extract_stems(H)))

# --- candidate identity (item 1) ----------------------------------
check("identity carries contour/pts/coord/lo/hi/section/branch",
      all(len(e['identity']) == 7
          and e['identity'][0] == e['contour']
          and e['identity'][1] == tuple(e['pts'])
          and e['identity'][5] == e['section_id']
          for e in edges))
check("identical candidates deduplicated by identity",
      len({e['identity'] for e in edges}) == len(edges))


def fab_edge(pts, coord, lo, hi, contour=0, sec=0):
    return dict(pts=list(pts), coord=Fraction(coord), lo=Fraction(lo),
                hi=Fraction(hi), contour=contour,
                section_id=frozenset({sec}), curve_pieces=(),
                identity=(contour, tuple(pts), Fraction(coord),
                          Fraction(lo), Fraction(hi),
                          frozenset({sec}), ()))


# --- ov union measure + merge contour-pair rule (item 6) ----------
merged = ex._merge_pairs([
    (fab_edge([0, 1], 0, 0, 500, sec=0), fab_edge([2, 3], 100, 0, 500, sec=1)),
    (fab_edge([4, 5], 0, 200, 700, sec=2), fab_edge([6, 7], 100, 200, 700, sec=3)),
])
check("ov is union measure, not segment sum (700 not 1000)",
      len(merged) == 1 and merged[0][0]['ov'] == Fraction(700),
      merged)
check("merged constituents/section unioned",
      merged[0][0]['pts'] == [0, 1, 4, 5]
      and merged[0][0]['section_id'] == frozenset({0, 2})
      and merged[0][0]['identity'][0] == 'merged')
not_merged = ex._merge_pairs([
    (fab_edge([0, 1], 0, 0, 500, contour=0, sec=0),
     fab_edge([2, 3], 100, 0, 500, contour=0, sec=1)),
    (fab_edge([4, 5], 0, 0, 500, contour=1, sec=2),
     fab_edge([6, 7], 100, 0, 500, contour=1, sec=3)),
])
check("same coords, different contour pair: never merged",
      len(not_merged) == 2)
check("H stem ov unchanged (disjoint segments 300+300)",
      ex.sel_pair(H, 'Leftmost')['left']['ov'] == Fraction(600))
dup_contour = [RECT[0], list(RECT[0])]
check("duplicate contour tie TH067 (Leftmost and Middle)",
      code_of(lambda: ex.sel_pair(dup_contour, 'Leftmost')) == 'TH067'
      and code_of(lambda: ex.sel_bar(dup_contour, 'Middle')) == 'TH067')

# --- duplicate / degenerate / shared-vertex table (items 5/12) ----
dup_vertex = [[(0, 0, 1), (0, 0, 1), (0, 700, 1), (100, 700, 1),
               (100, 0, 1)]]
check("consecutive duplicate closed into edge constituents",
      ex.sel_pair(dup_vertex, 'Leftmost')['left']['pts'] == [0, 1, 2])
check("consecutive duplicate in Baseline union",
      ex.baseline_cap_pts(dup_vertex, 'Baseline') == [0, 1, 4])
degenerate = [[(0, 0, 1), (0, 700, 1)], [(100, 700, 1), (100, 0, 1)]]
check("two degenerate line contours may pair (material exempt)",
      ex.sel_pair(degenerate, 'Leftmost')['outer']['pts'] == [0, 1])
check("single point: no stem/bar candidate TH004",
      code_of(lambda: ex.sel_pair([[(0, 0, 1)]], 'Leftmost')) == 'TH004'
      and code_of(lambda: ex.sel_bar([[(0, 0, 1)]], 'Middle')) == 'TH004')
check("empty contours: Middle TH004, other contours still extract",
      code_of(lambda: ex.sel_bar([[]], 'Middle')) == 'TH004'
      and ex.sel_pair([[], RECT[0]], 'Leftmost')['outer']['pts'] == [0, 1])
check("flat glyph Middle TH004 (item 6)",
      code_of(lambda: ex.sel_bar([[(0, 5, 1), (100, 5, 1)]],
                                 'Middle')) == 'TH004')
shared = [[(100, 100, 1), (200, 100, 1), (300, 700, 1), (300, 600, 1),
           (100, 100, 1), (300, 0, 1), (300, 600, 1), (400, 0, 1),
           (300, 400, 1), (100, 100, 1)]]
check("shared-vertex pairs are not candidates",
      all(not (set(a['pts']) & set(b['pts']))
          for a, b in ex.extract_stems(shared) + ex.extract_bars(shared)))
check("unknown selector/member TH014",
      code_of(lambda: ex.sel_pair(H, 'Bogus')) == 'TH014'
      and code_of(lambda: ex.sel_pair(H, 'Leftmost',
                                      member='Top')) == 'TH014'
      and code_of(lambda: ex.sel_bar(H, 'Middle',
                                     member='Left')) == 'TH014')

# --- used-part tie judgement (item 7) ------------------------------
# Two holes share the outer left edge; Leftmost ties on centre X,
# Outer/Left agree, Inner differs.
two_holes = [[(0, 0, 1), (500, 0, 1), (500, 700, 1), (0, 700, 1)],
             [(100, 100, 1), (100, 300, 1), (200, 300, 1), (200, 100, 1)],
             [(100, 400, 1), (100, 600, 1), (200, 600, 1), (200, 400, 1)]]
check("tie on whole pair TH067",
      code_of(lambda: ex.sel_pair(two_holes, 'Leftmost')) == 'TH067')
r = ex.sel_pair(two_holes, 'Leftmost', member='Outer')
check("tie agreeing on used member Outer resolves",
      r['outer']['pts'] == [0, 3] and r['used_member'] == 'Outer', r)
check("tie differing on used member Inner TH067",
      code_of(lambda: ex.sel_pair(two_holes, 'Leftmost',
                                  member='Inner')) == 'TH067')
check("geo sel_stem member passthrough",
      geo.Glyph(two_holes).sel_stem('Leftmost',
                                    member='Outer')['outer']['pts']
      == [0, 3])

# Language route member= wiring (integration): Checker diagnosis and
# fullpath generation both judge the tie on the used member only.
try:
    from fullpath import compile_source
    def _lang(body):
        return compile_source(
            f'unsafe(IgnoreDof) glyph("A") {{ {body} }}',
            {'A': two_holes})
    r = _lang('VerticalPair.Leftmost.Outer.AlignToGrid();')
    check("language Outer tie resolves + generates",
          r.ok and bool(r.bytecode.get('A')), r.codes)
    r = _lang('val e = VerticalPair.Leftmost.Outer; e.AlignToGrid();')
    check("language alias-of-Outer tie resolves + generates",
          r.ok and bool(r.bytecode.get('A')), r.codes)
    check("language Inner tie TH067",
          _lang('VerticalPair.Leftmost.Inner.AlignToGrid();').codes
          == ['TH067'])
    check("language whole-pair tie TH067",
          _lang('VerticalPair.Leftmost.AlignToGrid();').codes
          == ['TH067'])
except Exception as e:  # noqa: BLE001
    check("language member= wiring", False, repr(e))

print(f"{PASS}/{PASS + FAIL} PASS (K04 round2)")
sys.exit(1 if FAIL else 0)
