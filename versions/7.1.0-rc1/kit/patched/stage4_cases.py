#!/usr/bin/env python3
"""Stage-4 acceptance cases T07/H04/H05/H08 (source-driven reference checker).

Fixes the stage-3 re-audit defects (reports/stage3-acceptance-audit.md):
diagnostics are actually raised with code + source position, selector
thresholds are the values fixed in the spec draft 3.6.1 (slope 0.25,
projection overlap >= 1/2, opposing distance > 0), TH032 resolves
aliases (origin metadata preserved), and H08 runs source constraints
through representative-point identity with diagnostic ordering.
Still a reference checker, not a full TrueSharp compiler; that limit
is stated in every detail string. Stage 5 re-audit
(reports/stage5-reaudit.md): T07/H04/H05/H08 therefore count only as
PASS（参照モデル範囲） in the harness, never as acceptance PASS.
H05 additionally resolves HorizontalBar.Middle (and Top/Bottom/Height),
selector use inside control blocks / call arguments / return /
reassignment / shadowing, and diagnoses unknown geometric-looking
chains instead of silently skipping them.
"""
import os, re, sys
from fractions import Fraction
_BASE = os.environ.get('TS_VT_DIR', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BASE)
import vtlib
from vtlib import *
from stage2_cases import Diag, run_outline, RECT

BIN = ('ftrun', 'ftrun2121')
NOAUTO = 0x8000 | 0x8

# ---------- lexer with positions ----------
TOK = re.compile(r'\s*(?://[^\n]*|/\*.*?\*/|("(?:[^"\\]|\\.)*")|'
                 r'([A-Za-z_][A-Za-z0-9_]*)|([0-9]+(?:\.[0-9]+)?(?:\.(?:px|funits|frames))?)|'
                 r'(<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||\+=|-=|\*=|/=|%=|&=|\|=|\^=|=>|->|\.\.|.))',
                 re.S)

def lex(src):
    toks, i = [], 0
    while i < len(src):
        if src[i:].strip() == '':
            break
        m = TOK.match(src, i)
        if not m:
            raise Diag('TH001', f'lex error at {i}')
        i = m.end()
        if m.group(0).strip().startswith(('//', '/*')):
            continue
        val = next(g for g in m.groups() if g is not None)
        kind = 'str' if m.group(1) else 'id' if m.group(2) else \
               'num' if m.group(3) else 'op'
        start = m.start() + (len(m.group(0)) - len(m.group(0).lstrip()))
        line = src.count('\n', 0, start) + 1
        col = start - src.rfind('\n', 0, start)
        toks.append((kind, val, line, col))
    toks.append(('eof', '', src.count('\n') + 1, 1))
    return toks

class Src:
    def __init__(s, src):
        s.toks, s.i = lex(src), 0
    def pk(s, k=0):
        return s.toks[min(s.i + k, len(s.toks) - 1)]
    def nx(s):
        x = s.toks[s.i]; s.i += 1; return x
    def is_(s, v, k=0):
        return s.pk(k)[1] == v
    def eat(s, v):
        if s.is_(v):
            return s.nx()
        raise Diag('TH001', f'expected {v!r} got {s.pk()[1]!r} at {s.pk()[2]}:{s.pk()[3]}')
    def accept(s, v):
        if s.is_(v):
            s.nx(); return True
        return False
    def skip_balanced(s, open_v='{', close_v='}'):
        s.eat(open_v); depth = 1
        while depth:
            x = s.nx()
            if x[1] == open_v: depth += 1
            elif x[1] == close_v: depth -= 1
            elif x[0] == 'eof': raise Diag('TH001', 'unterminated block')

# ---------- selector extraction: single API (K04-2) ----------
# Implementation lives in extraction.py only.  This module keeps the
# historical names and translates ExtractionError to Diag(code,msg)
# for the Checker / fullpath route.
import extraction as _ex
from extraction import (  # noqa: F401
    _on_curve, _sections, _candidate_edges, _has_curve,
    _coverage_curve, material_coverage, _material_ok, _merge_pairs,
    _pair_edges, extract_stems, extract_bars, edge_of, pair_edges,
    extreme)


def _diag_wrap(fn):
    def wrapped(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except _ex.ExtractionError as e:
            raise Diag(e.code, e.msg) from e
    wrapped.__name__ = fn.__name__
    return wrapped


sel_pair = _diag_wrap(_ex.sel_pair)
sel_bar = _diag_wrap(_ex.sel_bar)
baseline_cap_pts = _diag_wrap(_ex.baseline_cap_pts)

# ---------- source checker for glyph bodies ----------
GEO_OPS = {'AlignToGrid', 'ConstrainTo', 'Shift', 'ShiftX', 'ShiftY',
           'InterpolateBetween', 'Touch'}
GEO_BUILTINS = {'VerticalPair', 'HorizontalBar', 'Contour', 'Baseline',
                'CapHeight', 'raw_pt'}
GEO_MEMBERS = {'Outer', 'Inner', 'Left', 'Right', 'Top', 'Bottom',
               'Width', 'Height', 'Extremes', 'Leftmost', 'Rightmost',
               'Middle'}

class Checker:
    """Parses one glyph("..") { ... } source against an outline.

    Collects diagnostics (code, line, col, msg); fatal diagnostics do
    not stop collection where recovery is possible, and the reported
    order is source order within the phase (spec draft F01).
    In a composite (compose) glyph, any direct geometric selector
    reference -- direct, via alias, in control blocks, call arguments,
    return, reassignment or shadowing -- is TH032 (5.5.6 item 4).
    Unknown geometric-looking chains are diagnosed, never skipped.
    """
    def __init__(s, contours, cap_ref=None, const_tokens=None,
                 selector_band=20):
        s.contours = contours
        # Tokens.const int values (name -> int) for Contour[i] /
        # raw_pt(i) ConstExpr indices: a token-constant index
        # resolves to the same vertex as the literal, so DoF /
        # constraint accounting must see the resolved index, not
        # a diagged placeholder (spec 3.2.2/5.3).  Tokens.val is
        # dynamic in this context (TH044, owned by fullpath) and
        # is never passed here.
        s.const_tokens = dict(const_tokens or {})
        # CapHeight reference y0 (spec 6.1): 'H' ymax if a contoured
        # 'H' exists, else font-wide head.yMax.  None = standalone
        # single-glyph default in baseline_cap_pts.
        s.cap_ref = cap_ref
        s.selector_band = selector_band
        s.diags = []
        s.token_env = {}     # TokenRef alias name -> Tokens.<name>
        s.constraints = {}   # (pt, axis) -> (opkey, pos), static only
        s.shifts = []        # (pt, axis, pos) Phase 3 displacements
        s.anchored = set()   # axes with a static anchor
        s.geo_used = False
        s.selector_failed = False
        s.compose = False
        s.in_when = False
        s.in_compute = 0    # compute-block nesting (Shift legal)
        s.conditional = 0   # if/while/for nesting (no DoF anchor)
        # InterpolateBetween predicate set (spec 3.6.1 item 3):
        # (pt, axis) actually constrained for reference purposes --
        # Align/Constrain/Touch expanded to constituent vertices
        # (SHP followers included), unconditional non-compute
        # Shift, and resolved InterpolateBetween targets.  A
        # compute/conditional/when Shift anchors DoF (5.3) or not,
        # but never counts here.
        s.pred_pts = set()
        # Static subset of pred_pts (Align/Constrain/Touch and
        # InterpolateBetween, followers included): an interp
        # target already statically constrained on its axis is
        # TH068 even when it is only an SHP follower, not the
        # representative recorded in s.constraints.
        s.pred_static = set()
        # compiler178 F2: first static statement touching each
        # (pt, axis) in pred_static, and the exact conflict
        # records behind each TH068 diagnostic position, so the
        # presentation layer names the true counterpart instead
        # of guessing candidates from statement shapes.  A
        # record with other=None is a same-statement overlap /
        # degenerate interpolation: no counterpart exists.
        s.pred_static_origin = {}  # (pt, axis) -> (pos, opkey)
        s.conflict_info = {}  # (line, col) -> [record, ...]
        s._last_obj = None
        # Deferred InterpolateBetween records: the target axis of
        # a raw_pt (no intrinsic axis) is the axis both references
        # are commonly constrained on, which is only known once
        # the whole glyph (all phases, chains included) is seen.
        s.interps = []      # dict(target, axis, refs, pos, axes)
        # Deferred pair-alias tie judgements (spec 3.6.1 item 7,
        # K04 round3): a pair selector bound without a member
        # (val p = VerticalPair.Leftmost;) is not judged as
        # whole-pair use at declaration.  Each record is judged
        # at every use with that use's part; a record never used
        # is diagnosed TH067 at the declaration position when
        # the glyph ends (unused-alias behaviour unchanged).
        s._deferred = []    # dict(head, which, pos, msg, used)

    def diag(s, code, pos, msg):
        s.diags.append((code, pos[0], pos[1], msg))

    def _conflict(s, pos, pt, axis, other, kind):
        """Record one exact TH068 conflict (compiler178 F2).

        other is the counterpart statement position (line, col)
        in glyph text, or None when the conflict is within the
        diagnostic statement itself (constituent overlap /
        degenerate interpolation) and no counterpart exists.
        A counterpart at the diagnostic position itself is the
        same statement, so it collapses to None: naming it as
        the other side would be a false counterpart."""
        if other is not None and tuple(other) == tuple(pos):
            other = None
            kind = 'same-statement'
        rec = {'pt': pt, 'axis': axis,
               'other': tuple(other) if other else None,
               'kind': kind}
        lst = s.conflict_info.setdefault(tuple(pos), [])
        if rec not in lst:
            lst.append(rec)

    def constrain(s, pt, axis, opkey, pos, anchor=True):
        if s.in_when:
            return  # conditional when displacement: not a static constraint
        k = (pt, axis)
        # Conflict separation (spec 3.6.1, 5.3 Phase 3 note):
        # TH068 is between different *static* constraints on one
        # vertex/axis (Phase 2 Align/Constrain vs Interpolate, or
        # duplicate Interpolate targets).  A Phase 3 Shift is a
        # dynamic displacement applied after Phase 2, so Shift vs
        # a static constraint and Shift vs Shift (additive, in
        # source order) are legal; Shift vs the InterpolateBetween
        # target on the same vertex/axis is TH062, reported at the
        # Shift statement.  Identical static repeats are idempotent.
        if opkey.startswith('Shift'):
            if s.constraints.get(k, (None,))[0] == \
                    'InterpolateBetween':
                s.diag('TH062', pos,
                       f'InterpolationConflict pt={pt} axis={axis}: '
                       f'Shift vs InterpolateBetween')
            s.shifts.append((pt, axis, pos))
        elif opkey == 'InterpolateBetween':
            for p, a, spos in s.shifts:
                if (p, a) == k:
                    s.diag('TH062', spos,
                           f'InterpolationConflict pt={pt} '
                           f'axis={axis}: Shift vs InterpolateBetween')
                    break
            if k in s.constraints:
                s.diag('TH068', pos,
                       f'ConstraintConflict pt={pt} axis={axis}: '
                       f'{s.constraints[k][0]} at '
                       f'{s.constraints[k][1]} vs {opkey}')
                s._conflict(pos, pt, axis,
                            s.constraints[k][1], 'static')
            else:
                s.constraints[k] = (opkey, pos)
        else:
            if k in s.constraints \
                    and s.constraints[k][0] != opkey:
                s.diag('TH068', pos,
                       f'ConstraintConflict pt={pt} axis={axis}: '
                       f'{s.constraints[k][0]} at '
                       f'{s.constraints[k][1]} vs {opkey}')
                s._conflict(pos, pt, axis,
                            s.constraints[k][1], 'static')
            elif k not in s.constraints:
                s.constraints[k] = (opkey, pos)
        if anchor:
            s.anchored.add(axis)
            if axis in ('X', 'Y'):
                if opkey.startswith('Shift'):
                    if s.in_compute == 0:
                        s.pred_pts.add((pt, axis))
                elif opkey == 'InterpolateBetween':
                    s.pred_pts.add((pt, axis))
                    s.pred_static.add((pt, axis))
                    s.pred_static_origin.setdefault(
                        (pt, axis), (tuple(pos), opkey))
                else:
                    # Align/Constrain/Touch touch the representative
                    # plus SHP followers; ConstrainTo touches both
                    # pair edges (outer MDAP[0]+SHP, inner MIRP+SHP).
                    pts = {pt}
                    obj = s._last_obj
                    if obj is not None and not obj.get('diagged'):
                        pts |= set(obj.get('pts') or [])
                        if obj.get('kind') == 'pair':
                            for side in ('outer', 'inner', 'left',
                                         'right', 'bottom', 'top'):
                                edge = obj.get(side)
                                if isinstance(edge, dict):
                                    pts |= set(edge.get('pts') or [])
                    s.pred_pts |= {(q, axis) for q in pts}
                    s.pred_static |= {(q, axis) for q in pts}
                    for q in pts:
                        s.pred_static_origin.setdefault(
                            (q, axis), (tuple(pos), opkey))

    def _builtin_diag(s, name, pos):
        """TH032 for a direct selector reference in a composite glyph.
        Returns True if diagnosed (so callers do not duplicate it)."""
        if s.compose:
            s.diag('TH032', pos,
                   'GeometricSelectorsInCompositeDisallowed: '
                   f'{name}; hint the component glyph instead')
            s.geo_used = True
            return True
        return False

    def _index_value(s, joined):
        """Contour[i] / raw_pt(i) ConstExpr index value, or None.

        Integer arithmetic over literals and Tokens.const int
        references; anything else (dynamic, typed, unknown token)
        is None and stays a diagged placeholder here -- arity /
        constancy / type diagnosis is owned by fullpath."""
        def sub(m):
            v = s.const_tokens.get(m.group(1))
            return f'({v})' if isinstance(v, int) else m.group(0)
        expr = re.sub(r'Tokens\.([A-Za-z_]\w*)', sub, joined)
        if re.fullmatch(r'-?[0-9(][0-9+\-*/%()]*', expr) \
                and any(c.isdigit() for c in expr):
            try:
                return eval(expr, {'__builtins__': {}}, {})
            except Exception:
                return None
        return None

    def resolve_chain(s, p, env, defer_pair=False):
        obj = s._resolve_chain(p, env, defer_pair=defer_pair)
        if obj is not None:
            s._last_obj = obj
        return obj

    def _pair_placeholder(s, head, which, diagged=True):
        return {'kind': 'pair',
                'axis': 'X' if head == 'VerticalPair' else 'Y',
                'left': {'pts': [0]}, 'right': {'pts': [0]},
                'outer': {'pts': [0]}, 'inner': {'pts': [0]},
                'bottom': {'pts': [0]}, 'top': {'pts': [0]},
                'origin': f'{head}.{which}', 'diagged': diagged}

    def _resolve_deferred(s, obj, member, pos):
        """Judge a deferred pair alias at one use site (item 7):
        member=None is whole-pair use, otherwise only that
        member's constituents decide the tie.  Failure is
        diagnosed at the use position, not the declaration."""
        rec = obj['_deferred']
        rec['used'] = True
        try:
            return sel_pair(s.contours, rec['which'], pos,
                            member=member) \
                if rec['head'] == 'VerticalPair' \
                else sel_bar(s.contours, rec['which'], pos,
                             member=member)
        except Diag as d:
            s.diag(d.code, pos, d.msg)
            s.selector_failed = True
            return s._pair_placeholder(rec['head'], rec['which'])

    def _resolve_chain(s, p, env, defer_pair=False):
        """Parse a selector/alias chain; return resolved object or None.
        defer_pair=True only for a binding right-hand side: a
        memberless pair selector whose whole-pair tie is TH067
        becomes a deferred alias judged at each use (item 7).
        TH004/TH014 are never deferred."""
        t = p.pk(); pos = (t[2], t[3]); name = t[1]
        diagged = False
        if name == '(':
            # parenthesized chain: (VerticalPair.Leftmost.Outer)
            p.nx()
            obj = s.resolve_chain(p, env, defer_pair=defer_pair)
            if obj is None:
                return None
            p.accept(')')
            diagged = bool(obj.get('diagged'))
        elif name in ('VerticalPair', 'HorizontalBar'):
            diagged = s._builtin_diag(name, pos)
            p.nx()
            if not p.accept('.'):
                if not diagged:
                    s.diag('TH014', pos, f'InapplicableSelectorMethod {name} alone')
                return {'kind': 'pair', 'axis': 'X' if name == 'VerticalPair' else 'Y',
                        'left': {'pts': [0]}, 'right': {'pts': [0]},
                        'outer': {'pts': [0]}, 'inner': {'pts': [0]},
                        'bottom': {'pts': [0]}, 'top': {'pts': [0]},
                        'origin': name, 'diagged': True}
            which = p.nx()[1]
            # Used-part tie judgement (spec 3.6.1 item 7, K04 round2
            # integration): peek at the member chain that follows
            # (the loop below consumes it).  A single named member
            # is the used part; Width/Height or no member uses the
            # whole pair.  Parenthesized chains reach here through
            # resolve_chain recursion with the member inside the
            # parens still ahead in the token stream.
            used_member = None
            k = 0
            while p.is_('.', k) and p.pk(k + 1)[1] in GEO_MEMBERS:
                mname = p.pk(k + 1)[1]
                if mname in ('Width', 'Height'):
                    used_member = None
                    break
                if used_member is None:
                    used_member = mname
                k += 2
            try:
                obj = sel_pair(s.contours, which, pos,
                               member=used_member) \
                    if name == 'VerticalPair' \
                    else sel_bar(s.contours, which, pos,
                                 member=used_member)
            except Diag as d:
                if defer_pair and not diagged and d.code == 'TH067' \
                        and used_member is None:
                    # Pair-alias declaration: do not judge the
                    # whole pair here.  A later single-member use
                    # may resolve on the used part alone; each
                    # use is judged separately, and an unused
                    # alias is TH067 at this position (check()).
                    rec = dict(head=name, which=which, pos=pos,
                               msg=d.msg, used=False)
                    s._deferred.append(rec)
                    obj = s._pair_placeholder(name, which,
                                              diagged=False)
                    obj['_deferred'] = rec
                else:
                    if not diagged:
                        s.diag(d.code, pos, d.msg)
                    # Diagged placeholder, not None: returning None
                    # made geo_stmt re-read the chain as unknown
                    # and add a contradictory TH004 at the same
                    # position, which then outranked TH067 in
                    # diagnostic ordering (C03: ambiguous
                    # extraction must report TH067).
                    obj = s._pair_placeholder(name, which)
                    s.selector_failed = True
        elif name == 'Contour':
            diagged = s._builtin_diag(name, pos)
            p.nx()
            try:
                p.eat('[')
                inner, depth = [], 1
                while depth:
                    x = p.nx()
                    if x[1] == '[': depth += 1
                    elif x[1] == ']':
                        depth -= 1
                        if depth == 0: break
                    inner.append(x[1])
                joined = ''.join(inner)
                # Constant index expression (Tokens.const resolved via
                # const_tokens); a dynamic / typed index is validated by
                # the fullpath index stage.  Here it becomes a
                # diagged placeholder, not a spurious TH014/TH004.
                idx = s._index_value(joined)
                p.eat('.'); p.eat('Extremes'); p.eat('.'); m = p.nx()[1]
                if idx is None:
                    return {'kind': 'point', 'axis': None, 'pts': [0],
                            'rep': 0, 'origin': 'Contour',
                            'diagged': True}
            except Exception:
                if not diagged:
                    s.diag('TH014', pos, 'InapplicableSelectorMethod Contour form')
                return {'kind': 'point', 'axis': None, 'pts': [0], 'rep': 0,
                        'origin': 'Contour', 'diagged': True}
            if not 0 <= idx < len(s.contours):
                if not diagged:
                    s.diag('TH108', pos,
                           f'ContourIndexOutOfBounds Contour[{idx}]')
                s.selector_failed = True
                return {'kind': 'point', 'axis': None, 'pts': [0],
                        'rep': 0, 'origin': f'Contour[{idx}]',
                        'diagged': True}
            if m not in ('Top', 'Bottom', 'Left', 'Right'):
                if not diagged:
                    s.diag('TH014', pos,
                           f'InapplicableSelectorMethod Extremes.{m}')
                return {'kind': 'point', 'axis': None, 'pts': [0],
                        'rep': 0, 'origin': 'Contour', 'diagged': True}
            c = s.contours[idx]
            if not c:
                if not diagged:
                    s.diag('TH004', pos,
                           f'UndefinedSelector Contour[{idx}].Extremes.{m}: '
                           'empty contour')
                s.selector_failed = True
                return {'kind': 'point', 'axis': None, 'pts': [0],
                        'rep': 0, 'origin': f'Contour[{idx}]',
                        'diagged': True}
            on = [(i, q) for i, q in enumerate(c) if q[2]]
            pool = on or list(enumerate(c))
            pick = {'Top': lambda z: (-z[1][1], z[0]), 'Bottom': lambda z: (z[1][1], z[0]),
                    'Left': lambda z: (z[1][0], z[0]), 'Right': lambda z: (-z[1][0], z[0])}[m]
            pt = min(pool, key=pick)[0] + sum(len(x) for x in s.contours[:idx])
            obj = {'kind': 'point', 'axis': 'Y' if m in ('Top', 'Bottom') else 'X',
                   'pts': [pt], 'rep': pt, 'origin': f'Contour[{idx}].Extremes.{m}'}
        elif name in ('Baseline', 'CapHeight'):
            diagged = s._builtin_diag(name, pos)
            p.nx()
            # Spec 3.6.1 item 9 (U03): union of horizontal candidate
            # edges whose mean Y is in the band around y0 (Baseline
            # 0, CapHeight 'H' ymax / head.yMax) -- not vertices near
            # this glyph's own ymin/ymax.
            try:
                pts = baseline_cap_pts(s.contours, name,
                                       cap_ref=s.cap_ref,
                                       band=s.selector_band)
            except Diag as d:
                if not diagged:
                    s.diag(d.code, pos, d.msg)
                obj = {'kind': 'edge', 'axis': 'Y', 'pts': [0],
                       'rep': 0, 'origin': name, 'diagged': True}
                s.selector_failed = True
            else:
                obj = {'kind': 'edge', 'axis': 'Y', 'pts': pts,
                       'rep': min(pts), 'origin': name}
        elif name == 'raw_pt':
            diagged = s._builtin_diag(name, pos)
            p.nx(); p.eat('(')
            inner, depth = [], 1
            while depth:
                x = p.nx()
                if x[1] == '(':
                    depth += 1
                elif x[1] == ')':
                    depth -= 1
                    if depth == 0:
                        break
                elif x[0] == 'eof':
                    break
                inner.append(x[1])
            joined = ''.join(inner)
            # ConstExpr index (negative / expression allowed);
            # arity/constancy/type are validated by fullpath, a
            # non-literal here is a diagged placeholder, not TH001
            pt = s._index_value(joined)
            if pt is not None:
                obj = {'kind': 'point', 'axis': None, 'pts': [pt],
                       'rep': pt, 'origin': 'raw_pt'}
            else:
                obj = {'kind': 'point', 'axis': None, 'pts': [0],
                       'rep': 0, 'origin': 'raw_pt', 'diagged': True}
        elif name in env:
            p.nx(); obj = env[name]      # origin metadata preserved
            diagged = bool(obj.get('diagged')) if isinstance(obj, dict) else False
        else:
            return None
        if obj is not None and diagged:
            obj = dict(obj, diagged=True)
        # member chain: .Outer/.Inner/.Left/.Right/.Top/.Bottom/.Width/.Height
        while p.is_('.') and p.pk(1)[1] in GEO_MEMBERS:
            if isinstance(obj, dict) and obj.get('_deferred'):
                # Deferred pair alias used through a member chain:
                # Width/Height anywhere in the chain is whole-pair
                # use; otherwise the first member is the used part.
                chain = []
                k = 0
                while p.is_('.', k) and p.pk(k + 1)[1] in GEO_MEMBERS:
                    chain.append(p.pk(k + 1)[1]); k += 2
                used = None if any(c in ('Width', 'Height')
                                   for c in chain) else chain[0]
                obj = s._resolve_deferred(obj, used, pos)
                diagged = bool(obj.get('diagged'))
            p.nx(); m = p.nx()[1]
            if obj is None:
                continue
            if m in ('Width', 'Height'):
                obj = dict(obj, width=True)
            elif obj['kind'] == 'pair':
                try:
                    obj = edge_of(obj, m)
                except KeyError:
                    if not diagged:
                        s.diag('TH014', pos,
                               f'InapplicableSelectorMethod {obj["origin"]}.{m}')
                    obj = dict(obj, diagged=True)
            if diagged and isinstance(obj, dict):
                obj = dict(obj, diagged=True)
        return obj

    def _skip_args(s, p):
        args = []
        if p.is_('('):
            depth = 0
            while True:
                x = p.nx(); args.append(x)
                if x[1] == '(': depth += 1
                elif x[1] == ')':
                    depth -= 1
                    if depth == 0: break
                elif x[0] == 'eof':
                    break
        return args

    def _scan_tokens_geo(s, toks, env, context):
        """Diagnose selector references inside a skipped region
        (call arguments, return expression, compute body, ...)."""
        i = 0
        while i < len(toks):
            kind, val, line, col = toks[i]
            pos = (line, col)
            if val in GEO_BUILTINS:
                # stab displacement.exceptions の左辺セレクタは正当な
                # 変位ターゲット指定 (5.6.2) である。ただし抽出
                # そのものは通常どおり行い、候補なし TH004・曖昧
                # TH067 を黙って落とさない (A06)。チェーンの先に
                # '=>' があれば例外アーム左辺とみなす。左辺形式
                # (TH014) と Contour 範囲 (TH108) は fullpath 側の
                # 検証が所有するため、ここでは抽出診断だけ残す。
                if context == 'stab' and not s.compose:
                    j = i + 1
                    while j < len(toks) and toks[j][1] not in (',', ';', '}'):
                        if toks[j][1] == '=>':
                            break
                        j += 1
                    if j < len(toks) and toks[j][1] == '=>':
                        s.geo_used = True
                        ndiag = len(s.diags)
                        sub = Src(' '.join(x[1] for x in toks[i:j]))
                        s.resolve_chain(sub, env)
                        s.diags[ndiag:] = [
                            (code, pos[0], pos[1], msg)
                            for code, _l, _c, msg in s.diags[ndiag:]
                            if code in ('TH004', 'TH067')]
                        i = j + 1
                        continue
                if s.compose:
                    s._builtin_diag(val, pos)
                else:
                    s.geo_used = True
                    s.diag('TH056' if context == 'compute' else 'TH004', pos,
                           f'geometric selector {val} in {context}')
                # skip its member chain so it is reported once
                i += 1
                while i + 1 < len(toks) and toks[i][1] == '.':
                    i += 2
                continue
            if val in env and i + 2 < len(toks) and toks[i + 1][1] == '.' \
                    and toks[i + 2][1] in GEO_OPS:
                if s.compose and not env[val].get('diagged'):
                    s.diag('TH032', pos,
                           'GeometricSelectorsInCompositeDisallowed: '
                           f'{env[val]["origin"]} via alias {val} in {context}; '
                           'hint the component glyph instead')
                    s.geo_used = True
                i += 3
                continue
            i += 1

    def geo_stmt(s, p, env):
        t = p.pk(); pos = (t[2], t[3])
        save = p.i
        obj = s.resolve_chain(p, env)
        if obj is None:
            # Unknown leading identifier. If the chain is geometric-
            # looking (selector members and/or a geometric op), it
            # must be diagnosed, never silently skipped (stage5).
            p.i = save
            chain = [p.nx()[1]]
            while p.is_('.') and p.pk(1)[0] == 'id':
                p.nx(); chain.append(p.nx()[1])
            if len(chain) >= 2 and (chain[-1] in GEO_OPS
                                    or any(c in GEO_MEMBERS for c in chain[1:])):
                args = s._skip_args(p)
                s._scan_tokens_geo(args, env, 'arguments')
                p.accept(';')
                s.geo_used = True
                if s.compose:
                    s.diag('TH032', pos,
                           'GeometricSelectorsInCompositeDisallowed: '
                           f'{".".join(chain)}; hint the component glyph instead')
                elif chain[-1] in GEO_OPS:
                    s.selector_failed = True
                    s.diag('TH004', pos,
                           f'UndefinedSelector {".".join(chain[:-1])}')
                else:
                    s.diag('TH014', pos,
                           f'InapplicableSelectorMethod {".".join(chain)}')
                return True
            p.i = save
            return False
        if not p.is_('.'):
            # bare selector reference as a statement
            if p.is_(';'):
                p.eat(';')
                s.geo_used = True
                if obj.get('_deferred'):
                    # Bare reference is TH014 alone; do not also
                    # report the deferred tie at glyph end.
                    obj['_deferred']['used'] = True
                if not obj.get('diagged'):
                    s.diag('TH014', pos,
                           f'InapplicableSelectorMethod {obj["origin"]} alone')
                return True
            p.i = save
            return False
        if obj.get('_deferred'):
            # Memberless operation on a pair alias is whole-pair
            # use: judge the tie here, at the use position.
            obj = s._resolve_deferred(obj, None, pos)
            s._last_obj = obj
        p.eat('.'); op = p.nx()[1]
        args = s._skip_args(p)
        if op != 'InterpolateBetween':
            s._scan_tokens_geo(args, env, 'arguments')
        if not p.accept(';'):
            p.accept(',')  # WhenArm action terminator
        if op not in GEO_OPS:
            if not obj.get('diagged'):
                s.diag('TH014', pos, f'InapplicableSelectorMethod {op}')
            return True
        s.geo_used = True
        if s.compose:
            if not obj.get('diagged'):
                s.diag('TH032', pos,
                       'GeometricSelectorsInCompositeDisallowed: '
                       f'{obj["origin"]} via {op}; '
                       'hint the component glyph instead')
            return True
        if (s.in_compute or s.conditional) and op in (
                'AlignToGrid', 'ConstrainTo',
                'InterpolateBetween', 'Touch'):
            # Static geometric ops are Phase 2/5 and cannot be
            # scheduled from compute/control; Shift* is the
            # Phase 3 dynamic displacement and is legal there.
            if not obj.get('diagged'):
                s.diag('TH056', pos,
                       f'StaticGeometricOpInComputeDisallowed {op}')
            return True
        if obj.get('diagged'):
            # Extraction already diagnosed (TH004/TH067/...): the
            # placeholder pts=[0] must not register constraints, or
            # AlignToGrid+MDRP on pt 0 fabricates a TH068 that then
            # outranks the real extraction diagnostic (I06/I07).
            return True
        axis = obj['axis']
        if op in ('AlignToGrid', 'Touch'):
            if obj['kind'] == 'pair':
                outer, inner = pair_edges(obj)
                s.constrain(min(outer['pts']), axis, 'AlignToGrid', pos)
                s.constrain(min(inner['pts']), axis, 'MDRP', pos)
            else:
                s.constrain(obj['rep'], axis or 'X', 'AlignToGrid', pos)
                if axis is None:
                    s.constrain(obj['rep'], 'Y', 'AlignToGrid', pos)
        elif op == 'ConstrainTo':
            tok = ''.join(a[1] for a in args[1:-1])
            while tok.startswith('(') and tok.endswith(')'):
                tok = tok[1:-1]
            # Identity is the CVT token, not the spelling: a
            # TokenRef alias of Tokens.W is the same constraint
            # as Tokens.W itself (idempotent repeat, C11).
            if tok in s.token_env:
                tok = 'Tokens.' + s.token_env[tok]
            _, inner = pair_edges(obj) if obj['kind'] == 'pair' else (None, {'pts': [obj['rep']]})
            s.constrain(min(inner['pts']), axis or 'X', f'ConstrainTo({tok})', pos)
        elif op in ('Shift', 'ShiftX', 'ShiftY'):
            ax = {'ShiftX': 'X', 'ShiftY': 'Y'}.get(op, axis)
            if obj['kind'] == 'pair':
                outer, inner = pair_edges(obj)
                pts = outer['pts'] + inner['pts']
            else:
                pts = obj['pts']
            for pt in pts:
                # Unconditional Phase 3 displacement anchors DoF;
                # a conditional (if/while/for) one does not, but
                # still conflicts with InterpolateBetween (TH062).
                s.constrain(pt, ax, f'{op}({[a[1] for a in args]})',
                            pos, anchor=(s.conditional == 0))
        elif op == 'InterpolateBetween':
            # Defer: a raw_pt target has no intrinsic axis; its
            # axis is the common constrained axis of the two
            # references (spec 3.6.1 item 3), known only after
            # the whole glyph is seen.  when/control placement is
            # TH014/TH056 in the type stage and registers nothing.
            if not s.in_when and s.conditional == 0 \
                    and obj['kind'] == 'point':
                s.interps.append(dict(
                    target=obj['rep'], axis=axis,
                    refs=s._interp_refs(args, env), pos=pos,
                    axes=()))
            s._last_obj = obj
        return True

    def _interp_refs(s, args, env):
        """Reference point ids of InterpolateBetween(p1, p2), or
        None when a reference is not a resolved PointRef (the
        type/resource stages own that diagnostic: TH104/TH108)."""
        inner = args[1:-1] if len(args) >= 2 else []
        parts, depth, start = [], 0, 0
        for q, x in enumerate(inner):
            depth += (x[1] in '([{') - (x[1] in ')]}')
            if depth == 0 and x[1] == ',':
                parts.append(inner[start:q]); start = q + 1
        if inner:
            parts.append(inner[start:])
        if len(parts) != 2:
            return None
        refs = []
        for part in parts:
            if not part:
                return None
            sub = Src(' '.join(x[1] for x in part))
            ndiag = len(s.diags)
            used = [rec['used'] for rec in s._deferred]
            robj = s.resolve_chain(sub, env)
            del s.diags[ndiag:]  # positions are relative; not ours
            # Speculative resolve: a deferred alias judged here
            # must not count as used (its diag was just deleted).
            for rec, u in zip(s._deferred, used):
                rec['used'] = u
            if robj is None or robj.get('diagged') \
                    or robj['kind'] != 'point' \
                    or sub.pk()[0] != 'eof':
                return None
            refs.append(robj['rep'])
        return refs

    def _resolve_interps(s):
        """Resolve deferred InterpolateBetween axes (3.6.1(3)).

        Intrinsic-axis target: that axis, both references must be
        constrained on it (TH055 otherwise).  raw_pt target: every
        axis both references are commonly constrained on (one or
        both; empty common set is TH055).  Chains resolve in
        dependency order regardless of source order; a dependency
        cycle is TH064 and records depending on it do not also
        report TH055.  Identical reference points are the
        degenerate constraint TH068."""
        pending = list(s.interps)
        tainted = set()   # targets in a TH064 cycle

        def potential_map():
            """Axes each pending record could still constrain its
            target on: its intrinsic axis, or (raw_pt) the common
            axis its references are already constrained on or
            could be constrained on by a pending
            InterpolateBetween.  Dependency is per axis (Phase
            5a Y / 5b X): a record that can only constrain Y
            does not make an X record depend on it, so a
            cross-axis loop is TH055 (the reference is
            unconstrained on X), not TH064.  Computed as a
            shrinking fixpoint from {X, Y} (each record shrinks
            at most twice), not by recursion over the graph."""
            pot = {id(rec): ({rec['axis']} if rec['axis']
                             else {'X', 'Y'}) for rec in pending}
            changed = True
            while changed:
                changed = False
                for rec in pending:
                    if rec['axis'] or rec['refs'] is None:
                        continue
                    common = None
                    for r in rec['refs']:
                        axes = {a for (p, a) in s.pred_pts if p == r}
                        for other in pending:
                            if other['target'] == r:
                                axes |= pot[id(other)]
                        common = axes if common is None \
                            else common & axes
                    new = common or set()
                    if new != pot[id(rec)]:
                        pot[id(rec)] = new
                        changed = True
            return pot

        while pending:
            pot = potential_map()

            def depends(rec, other):
                # Disjoint non-empty potential axes: no dependency
                # (cross-axis, TH055).  An empty potential set
                # means some reference is unconstrained on every
                # axis; the reference graph still decides cycle
                # (TH064) vs chain (TH055 after the chain head).
                return other['target'] in (rec['refs'] or ()) and (
                    not pot[id(rec)] or not pot[id(other)]
                    or bool(pot[id(rec)] & pot[id(other)]))
            ready = None
            for rec in pending:
                if rec['refs'] is None \
                        or rec['refs'][0] == rec['refs'][1]:
                    ready = rec; break
                if not any(other is not rec and depends(rec, other)
                           for other in pending) \
                        and rec['target'] not in rec['refs']:
                    ready = rec; break
            if ready is None:
                # No ready record: the pending dependency graph
                # has a cycle.  Report TH064 for cycle members
                # only, then continue with their dependents.
                def reaches(start, goal, seen):
                    if start is goal:
                        return True
                    if id(start) in seen:
                        return False
                    seen.add(id(start))
                    return any(reaches(o, goal, seen)
                               for o in pending
                               if depends(start, o))
                cycle = [rec for rec in pending
                         if any(reaches(o, rec, set())
                                for o in pending
                                if depends(rec, o))]
                if not cycle:
                    cycle = pending[:1]
                for rec in cycle:
                    s.diag('TH064', rec['pos'],
                           'CircularInterpolation '
                           f"pt={rec['target']}")
                    rec['axes'] = ()
                    tainted.add(rec['target'])
                    pending.remove(rec)
                continue
            rec = ready
            pending.remove(rec)
            if rec['refs'] is None:
                rec['axes'] = ()
                continue
            if rec['refs'][0] == rec['refs'][1]:
                s.diag('TH068', rec['pos'],
                       'ConstraintConflict degenerate '
                       f"InterpolateBetween refs={rec['refs']}")
                s._conflict(rec['pos'], rec['target'],
                            rec['axis'], None, 'degenerate')
                rec['axes'] = ()
                continue
            ref_axes = [{a for (p, a) in s.pred_pts if p == r}
                        for r in rec['refs']]
            if rec['axis']:
                axes = [rec['axis']] if all(
                    rec['axis'] in ra for ra in ref_axes) else []
            else:
                axes = [a for a in ('Y', 'X')
                        if a in ref_axes[0] and a in ref_axes[1]]
            if not axes:
                if not any(r in tainted for r in rec['refs']):
                    s.diag('TH055', rec['pos'],
                           'UnconstrainedReferencePoint '
                           f"target={rec['target']} "
                           f"refs={rec['refs']} "
                           f"ref_axes={ref_axes}")
                rec['axes'] = ()
                continue
            rec['axes'] = tuple(axes)
            ndiag = len(s.diags)
            for a in axes:
                if (rec['target'], a) in s.pred_static:
                    s.diag('TH068', rec['pos'],
                           'ConstraintConflict '
                           f"pt={rec['target']} axis={a}: static "
                           'constraint vs InterpolateBetween')
                    _origin = s.pred_static_origin.get(
                        (rec['target'], a))
                    s._conflict(
                        rec['pos'], rec['target'], a,
                        _origin[0] if _origin else None,
                        'static' if _origin else 'unknown')
                    # Shift conflict still applies on this axis.
                    for p, sa, spos in s.shifts:
                        if (p, sa) == (rec['target'], a):
                            s.diag('TH062', spos,
                                   'InterpolationConflict '
                                   f"pt={p} axis={a}")
                            break
                else:
                    s.constrain(rec['target'], a,
                                'InterpolateBetween', rec['pos'])
            # Both-axes records can raise the same code at the
            # same position twice; report it once.
            seen, kept = set(), []
            for d in s.diags[ndiag:]:
                if d[:3] not in seen:
                    seen.add(d[:3]); kept.append(d)
            s.diags[ndiag:] = kept

    def _skip_stmt_scan(s, p, env, context='statement'):
        toks = []
        depth = 0
        while True:
            x = p.pk()
            if x[0] == 'eof' or (depth == 0 and x[1] in (';', '}')):
                break
            if x[1] in ('(', '[', '{'):
                depth += 1
            elif x[1] in (')', ']', '}'):
                depth -= 1
            toks.append(p.nx())
        s._scan_tokens_geo(toks, env, context)
        p.accept(';')

    def _block(s, p, env):
        """Process a { ... } block with a child env (shadowing)."""
        p.eat('{')
        child = dict(env)
        while not p.is_('}') and p.pk()[0] != 'eof':
            s._stmt(p, child)
        p.eat('}')

    def _stmt(s, p, env):
        t = p.pk(); pos = (t[2], t[3])
        v = t[1]
        if v == 'compose':
            s.compose = True
            p.nx(); s._skip_args(p); p.accept(';')
        elif v in ('val', 'var'):
            p.nx(); name = p.nx()[1]
            annot = []
            if p.accept(':'):
                while not p.is_('=') and not p.is_(';'):
                    annot.append(p.nx()[1])  # type annotation
            if p.accept('='):
                # TokenRef alias identity for ConstrainTo: only a
                # TokenRef-annotated Tokens.<name> binding, or
                # propagation from an existing TokenRef alias,
                # counts (a bare Tokens.<name> value is px).
                rhs = []
                q = p.i
                while q < len(p.toks) and p.toks[q][1] != ';':
                    rhs.append(p.toks[q][1]); q += 1
                while len(rhs) >= 2 and rhs[0] == '(' \
                        and rhs[-1] == ')':
                    rhs = rhs[1:-1]
                if len(rhs) == 3 and rhs[0] == 'Tokens' \
                        and rhs[1] == '.' and 'TokenRef' in annot:
                    s.token_env[name] = rhs[2]
                elif len(rhs) == 1 and rhs[0] in s.token_env:
                    s.token_env[name] = s.token_env[rhs[0]]
                else:
                    s.token_env.pop(name, None)
                save = p.i
                ndefer = len(s._deferred)
                obj = s.resolve_chain(p, env, defer_pair=True)
                if obj is not None and p.is_(';'):
                    env[name] = obj; p.eat(';')
                else:
                    # Not a plain binding: the deferred record
                    # belongs to no alias; drop it (the scan /
                    # type stage owns this statement's diag).
                    del s._deferred[ndefer:]
                    p.i = save
                    s._skip_stmt_scan(p, env, 'binding')
                    env.pop(name, None)
            else:
                p.accept(';')
        elif v == 'unsafe':
            p.nx()
            if p.is_('('):
                s._skip_args(p)
            if p.is_('{'):
                s._block(p, env)
        elif v == 'asm':
            p.nx()
            if p.is_('{'):
                p.skip_balanced()
            p.accept(';')
        elif v == 'when':
            if s.compose:
                s.diag('TH032', pos, 'GeometricSelectorsInCompositeDisallowed: '
                                     'when; hint the component glyph instead')
            p.nx(); s._skip_args(p)
            # body may contain selector ops; scan/process it so a
            # selector inside when is not silently skipped. In a
            # composite the when itself is already TH032, so scan
            # only for additional distinct references outside compose.
            if p.is_('{'):
                if s.compose:
                    start = p.i
                    p.skip_balanced()
                    s._scan_tokens_geo(p.toks[start:p.i], env, 'when')
                    # when already diagnosed; drop duplicate TH032s from body
                    seen = False
                    kept = []
                    for d in s.diags:
                        if d[0] == 'TH032' and d[1] == pos[0]:
                            if seen:
                                continue
                            seen = True
                        kept.append(d)
                    s.diags = kept
                else:
                    # Parse WhenArms: MatchRange => action.  Conditional
                    # displacement does not anchor DoF or conflict.
                    p.eat('{'); child = dict(env)
                    while not p.is_('}') and p.pk()[0] != 'eof':
                        if p.is_('in'):
                            p.nx()
                            while not p.is_('=>') and p.pk()[0] != 'eof':
                                p.nx()
                            p.accept('=>')
                        elif p.pk()[1] in ('<', '<=', '>', '>=', '=='):
                            p.nx(); p.nx(); p.accept('=>')
                        s.in_when = True
                        try:
                            if p.is_('{'):
                                # WhenAction block: { PostfixExpr; ... }
                                s._block(p, child)
                            else:
                                s._stmt(p, child)
                        finally:
                            s.in_when = False
                        p.accept(','); p.accept(';')
                    p.eat('}')
            s.geo_used = True
        elif v == 'stab':
            if s.compose:
                s.diag('TH032', pos, 'GeometricSelectorsInCompositeDisallowed: '
                                     'stab; hint the component glyph instead')
            p.nx()
            if p.is_('{'):
                start = p.i
                p.skip_balanced()
                if not s.compose:
                    s._scan_tokens_geo(p.toks[start:p.i], env, 'stab')
            s.geo_used = True
        elif v == 'compute':
            p.nx()
            if p.is_('{'):
                s.in_compute += 1
                try:
                    s._block(p, env)
                finally:
                    s.in_compute -= 1
        elif v in ('if', 'while', 'for'):
            p.nx(); header = s._skip_args(p)
            s.conditional += 1
            if v == 'for' and len(header) >= 2:
                # ForUpdate may be a Shift (spec 4.x): it is a
                # conditional displacement, so extraction
                # (TH004/TH067), static-op TH056 and the
                # InterpolateBetween TH062/predicate rules apply
                # exactly as in the loop body.  Skipping the
                # header silently dropped an ambiguous selector.
                parts, depth, start = [], 0, 1
                for q in range(1, len(header) - 1):
                    depth += (header[q][1] in '([{') - \
                        (header[q][1] in ')]}')
                    if depth == 0 and header[q][1] == ';':
                        parts.append(header[start:q]); start = q + 1
                parts.append(header[start:-1])
                if len(parts) == 3 and parts[2]:
                    upd = parts[2]
                    ndiag = len(s.diags)
                    sub = Src(' '.join(x[1] for x in upd) + ';')
                    s._stmt(sub, dict(env))
                    s.diags[ndiag:] = [
                        (code, upd[0][2], upd[0][3], msg)
                        for code, _l, _c, msg in s.diags[ndiag:]]
            try:
                if p.is_('{'):
                    s._block(p, env)
                else:
                    s._stmt(p, env)
                if v == 'if' and p.is_('else'):
                    p.nx()
                    if p.is_('{'):
                        s._block(p, env)
                    else:
                        s._stmt(p, env)
            finally:
                s.conditional -= 1
        elif v == 'else':
            p.nx()
            if p.is_('{'):
                s._block(p, env)
            else:
                s._stmt(p, env)
        elif v == 'fn':
            # function definition: geometric handles cannot be passed
            # or returned (TH054 / TH022); body selectors still count.
            p.nx(); p.nx()
            params = s._skip_args(p)
            geo_types = {'Selector', 'PointRef', 'EdgeRef', 'StemPair',
                         'VerticalStemPair', 'HorizontalStemPair', 'TokenRef'}
            if any(a[1] in geo_types for a in params):
                s.diag('TH032' if s.compose else 'TH054', pos,
                       'geometric handle type in function parameters')
            if p.accept('->'):
                rt = p.nx()
                if rt[1] in geo_types:
                    s.diag('TH032' if s.compose else 'TH054', pos,
                           'geometric handle type as function return')
            if p.is_('{'):
                s._block(p, env)
        elif v == 'return':
            p.nx()
            s._skip_stmt_scan(p, env, 'return')
        elif t[0] == 'id' and p.pk(1)[1] == '=':
            # reassignment: origin metadata follows the new binding
            name = p.nx()[1]; p.eat('=')
            if name in s.token_env:
                rhs = []
                q = p.i
                while q < len(p.toks) and p.toks[q][1] != ';':
                    rhs.append(p.toks[q][1]); q += 1
                while len(rhs) >= 2 and rhs[0] == '(' \
                        and rhs[-1] == ')':
                    rhs = rhs[1:-1]
                if len(rhs) == 3 and rhs[0] == 'Tokens' \
                        and rhs[1] == '.':
                    s.token_env[name] = rhs[2]
                elif len(rhs) == 1 and rhs[0] in s.token_env:
                    s.token_env[name] = s.token_env[rhs[0]]
                else:
                    s.token_env.pop(name, None)
            save = p.i
            ndefer = len(s._deferred)
            obj = s.resolve_chain(p, env, defer_pair=True)
            if obj is not None and p.is_(';'):
                env[name] = obj; p.eat(';')
            else:
                del s._deferred[ndefer:]
                p.i = save
                s._skip_stmt_scan(p, env, 'assignment')
                env.pop(name, None)
        elif s.geo_stmt(p, env):
            pass
        else:
            s._skip_stmt_scan(p, env)

    def check(s, src):
        p = Src(src)
        # A glyph containing compose(...) is composite regardless of
        # statement order, so selector use before it is still TH032.
        s.compose = any(tok[1] == 'compose' for tok in p.toks)
        p.eat('glyph'); p.eat('('); p.nx(); p.eat(')'); p.eat('{')
        env = {}
        while not p.is_('}') and p.pk()[0] != 'eof':
            s._stmt(p, env)
        end = p.pk(); p.eat('}')
        s._resolve_interps()
        for rec in s._deferred:
            if not rec['used']:
                # Unused pair alias: whole-pair tie judgement at
                # the declaration position (item 7, round3).
                s.diag('TH067', rec['pos'], rec['msg'])
                s.selector_failed = True
        if s.geo_used and not s.compose and not s.selector_failed:
            for axis in ('X', 'Y'):
                if axis not in s.anchored:
                    s.diag('TH002', (end[2], end[3]),
                           f'UnresolvedDoF axis={axis}')
        s.diags.sort(key=lambda d: (d[1], d[2]))
        return s.diags

def check_source(src, contours=RECT):
    return Checker(contours).check(src)

def codes(diags):
    return [d[0] for d in diags]

# ---------- T07 resource limits (diagnostics actually raised) ----------
def resource_check(src):
    """Parse fpgm/tape/compute source; raise Diag on limit violation.

    Limits (spec draft): call depth 32 (TH112), single tape <= 65534
    (TH031), total Storage incl. slot 0 <= 65535 (TH101), static stack
    peak <= 256 (TH102), glyph bytecode <= 65535 bytes (TH111).
    """
    p = Src(src)
    fns, tapes, peak, nstmt = {}, [], 0, 0
    while p.pk()[0] != 'eof':
        t = p.pk()
        if t[1] == 'fpgm':
            p.nx(); p.eat('{')
            while not p.is_('}'):
                p.eat('fn'); name = p.nx()[1]
                p.eat('(')
                while not p.is_(')'):
                    p.nx()
                p.eat(')')
                if p.accept('->'):
                    p.nx()
                p.eat('{'); calls = []
                depth = 1
                while depth:
                    x = p.nx()
                    if x[1] == '{': depth += 1
                    elif x[1] == '}': depth -= 1
                    elif x[0] == 'id' and p.is_('('):
                        calls.append(x[1])
                fns[name] = calls
            p.eat('}')
        elif t[1] == 'tape':
            pos = (t[2], t[3])
            p.nx(); p.eat('<'); p.nx(); p.eat(',')
            n = int(p.nx()[1]); p.eat('>'); p.nx(); p.eat(';')
            if n <= 0 or n > 65534:
                raise Diag('TH031', f'InvalidTapeLength N={n} at {pos}')
            tapes.append(n)
        elif t[1] == 'compute':
            p.nx(); p.eat('{')
            while not p.is_('}'):
                # var x: int = <expr>;  -- measure expression peak
                while not p.is_('='):
                    p.nx()
                p.eat('=')
                peak = max(peak, expr_peak(p))
                p.eat(';'); nstmt += 1
            p.eat('}')
        else:
            p.nx()
    # call depth from roots (functions not called by anyone, else all)
    called = {c for cs in fns.values() for c in cs}
    memo = {}
    def depth(n, seen=()):
        if n in seen:
            raise Diag('TH019', f'RecursionDisallowed {"->".join(seen + (n,))}')
        if n not in memo:
            memo[n] = 1 + max([depth(c, seen + (n,)) for c in fns.get(n, [])] + [0])
        return memo[n]
    roots = [n for n in fns if n not in called] or list(fns)
    d = max([depth(r) for r in roots] + [0])
    if d > 32:
        raise Diag('TH112', f'CallStackOverflow depth={d} > 32')
    total = 1 + sum(tapes)          # slot 0 included
    if total > 65535:
        raise Diag('TH101', f'StorageOverflow total={total} > 65535 '
                            f'(tapes={tapes}, slot0 included)')
    if peak > 256:
        raise Diag('TH102', f'StackDepthExceeded peak={peak} > 256')
    # bytecode length: compile equivalent statements with the mini compiler
    from tsc import Comp
    from stage2_cases import decl, asg, L, V, B_
    if nstmt:
        body = [decl('x', L(1))] + [asg('x', B_('+', V('x'), L(1)))] * (nstmt - 1) \
               + [decl('res', V('x'))]
        code = Comp({}).compile_main(body, 'res')
        if len(code) > 65535:
            raise Diag('TH111', f'BytecodeOverflow len={len(code)} > 65535')
    return {'depth': d, 'storage': total, 'peak': peak, 'stmts': nstmt}

def expr_peak(p):
    """Peak of a +-only expression: leaf 1, bin max(l, 1+r)."""
    def parse():
        if p.is_('('):
            p.nx(); v = parse_expr(); p.eat(')'); return v
        p.nx()                       # literal / identifier
        return 1
    def parse_expr():
        left = parse()
        while p.pk()[1] in ('+', '-', '*', '/'):
            p.nx(); right = parse()
            left = max(left, 1 + right)
        return left
    return parse_expr()

def _chain_src(n):
    fns = []
    for i in range(n):
        body = f'return f{i+1}(p);' if i + 1 < n else 'return p;'
        fns.append(f'fn f{i}(p: int) -> int {{ {body} }}')
    return 'fpgm { ' + ' '.join(fns) + ' }'

def _expect_diag(src, code):
    try:
        resource_check(src)
    except Diag as d:
        assert d.code == code, (d.code, code, d.msg)
        return d.msg
    raise AssertionError(f'expected {code}, no diagnostic')

def case_t07():
    assert resource_check(_chain_src(32))['depth'] == 32
    m1 = _expect_diag(_chain_src(33), 'TH112')
    # single tape violation is TH031, separated from total TH101
    _expect_diag('tape<int, 65535> a;', 'TH031')
    assert resource_check('tape<int, 65534> a;')['storage'] == 65535
    m2 = _expect_diag('tape<int, 40000> a; tape<int, 25535> b;', 'TH101')
    def nest(n):
        e = '1'
        for _ in range(n):
            e = f'1 + ({e})'
        return f'compute {{ var x: int = {e}; }}'
    assert resource_check(nest(255))['peak'] == 256
    m3 = _expect_diag(nest(256), 'TH102')
    m4 = _expect_diag('compute { ' + 'var x: int = 1; ' +
                      'x = x + 1; ' * 9000 + '}', 'TH111')
    return (f'depth32 OK, 33->{m1}; tape65535->TH031, total65535 OK, '
            f'65536->{m2}; peak256 OK, 257->{m3}; bytecode->{m4} '
            '(source-driven reference checker, not full compiler; '
            'ftruncnt peak measurement still missing)')

# ---------- H04 fixed thresholds, boundary verification ----------
def case_h04():
    # slope exactly 0.25 accepted; just above rejected TH004
    edge = [[(0, 0, 1), (350, 1400, 1), (650, 1400, 1), (300, 0, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); '
                     'Baseline.AlignToGrid(); }', edge)
    assert codes(d) == [], d
    over = [[(0, 0, 1), (351, 1400, 1), (651, 1400, 1), (300, 0, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', over)
    assert codes(d) == ['TH004', 'TH002', 'TH002'] or codes(d)[0] == 'TH004', d
    # overlap exactly 1/2 accepted; below rejected
    half = [[(100, 0, 1), (100, 1400, 1)], [(400, 700, 1), (400, 2100, 1)]]
    assert extract_stems(half), 'overlap=1/2 must form a stem'
    under = [[(100, 0, 1), (100, 1400, 1)], [(400, 701, 1), (400, 2101, 1)]]
    assert not extract_stems(under), 'overlap<1/2 must not form a stem'
    # micro-slope align on FT: outer snapped, width preserved on grid
    slanted = [[(110, 0, 1), (100, 1400, 1), (400, 1400, 1), (410, 0, 1)]]
    prog = (op('SVTCA1') + P(0) + bytes([0x2F])
            + P(1) + op('SLOOP') + P(1) + bytes([0x33])
            + P(2) + bytes([0xC0 + 0x1D])
            + P(1) + op('SLOOP') + P(3) + bytes([0x32])
            + op('IUP0') + op('IUP1'))
    ppem = 13
    for bn, pts in run_outline(slanted, prog, ppem=ppem).items():
        assert pts[0][0] % 64 == 0, (bn, pts)
        width = pts[2][0] - pts[0][0]
        assert width % 64 == 0 and abs(width - 300 * ppem / 32) <= 32, (bn, pts, width)
    amb = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
           [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', amb)
    assert codes(d)[0] == 'TH067', d
    return ('slope=0.25 accepted, 351/1400->TH004; overlap=1/2 forms stem, '
            '<1/2 none; micro-slope aligned both FT builds (outer snapped, '
            'width grid-aligned); tied->TH067 '
            '(thresholds fixed in spec draft 3.6.1; source-driven checker)')

# ---------- H05 composite TH032 via alias + component hint ----------
def case_h05():
    cases = [
        ('glyph("X") { compose("A" @(0, 0)); '
         'VerticalPair.Leftmost.AlignToGrid(); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val e: EdgeRef = VerticalPair.Leftmost.Outer; e.AlignToGrid(); }',
         ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val p = VerticalPair.Leftmost; val e = p.Inner; e.ShiftX(1.px); }',
         ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'when (ppem) { in 9..20 => Contour[0].Extremes.Top.ShiftY(1.px) } }',
         ['TH032']),
        # selector names in string/comment must not be flagged
        ('glyph("VerticalPair") { compose("A" @(0, 0)); '
         '// VerticalPair.Leftmost.AlignToGrid();\n'
         'compute { var x: int = 1; } }', []),
        ('glyph("X") { compose("A" @(0, 0)); compute { var x: int = 1; } }', []),
        ('glyph("X") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }', []),
        # stage5: HorizontalBar was silently skipped before
        ('glyph("X") { compose("A" @(0, 0)); '
         'HorizontalBar.Middle.AlignToGrid(); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val b = HorizontalBar.Middle; b.Top.ShiftY(1.px); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'HorizontalBar.Middle.Height.ConstrainTo(bar_h); }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val e = HorizontalBar.Middle.Bottom; e.AlignToGrid(); }', ['TH032']),
        # control block, call argument, return, reassignment, shadowing
        ('glyph("X") { compose("A" @(0, 0)); '
         'if (ppem > 9) { HorizontalBar.Middle.AlignToGrid(); } }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'compute { var x: int = f(HorizontalBar.Middle); } }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'fn g() -> int { return HorizontalBar.Middle; } }', ['TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'var e = Baseline; e = HorizontalBar.Middle.Top; e.AlignToGrid(); }',
         ['TH032', 'TH032']),
        ('glyph("X") { compose("A" @(0, 0)); '
         'val e = Baseline; if (ppem > 9) { val e = HorizontalBar.Middle; '
         'e.AlignToGrid(); } }', ['TH032', 'TH032']),
        # unknown geometric-looking chain: diagnosed, not skipped
        ('glyph("X") { compose("A" @(0, 0)); '
         'Foo.Bar.AlignToGrid(); }', ['TH032']),
        ('glyph("X") { Foo.Bar.AlignToGrid(); }', ['TH004']),
        # non-composite HorizontalBar resolves (RECT bar, Y anchored;
        # X anchored by VerticalPair) with no diagnostic
        ('glyph("X") { HorizontalBar.Middle.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }', []),
        ('glyph("X") { HorizontalBar.Middle.Top.AlignToGrid(); '
         'VerticalPair.Leftmost.AlignToGrid(); }', []),
    ]
    for src, exp in cases:
        d = check_source(src)
        assert codes(d) == exp, (src, d, exp)
        if exp:
            assert d[0][1] >= 1 and d[0][2] >= 1, d   # position present
    # component-side hint: hint glyph A, composite Aacute inherits it
    import comptest
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables import ttProgram
    with vtlib.temp_ttf('t_comp-') as path:
        comptest.build(path, [('Aacute', [('A', 0, 0), ('acute', 150, 1500)], None)])
        base = {}
        for b in BIN:
            vtlib.FTRUN = './' + b
            r, _ = vtlib.run(path, ppem=13, interp=35,
                             flags=NOAUTO | 0x80, gids=(4,))
            base[b] = r[0]['pts'][0][0]
        f = TTFont(path)
        prog = op('SVTCA1') + P(0) + bytes([0x2F]) + op('IUP0') + op('IUP1')
        t = ttProgram.Program(); t.fromBytecode(prog)
        f['glyf']['A'].program = t
        f.save(path)
        flags, _ = comptest.parse_flags(path, 'Aacute')
        assert len(flags) == 2 and flags[0][2:] == (0, 0) and flags[1][2:] == (150, 1500)
        for b in BIN:
            vtlib.FTRUN = './' + b
            r, _ = vtlib.run(path, ppem=13, interp=35,
                             flags=NOAUTO | 0x80, gids=(4,))
            assert r[0]['err'] == 0, (b, r[0])
            # component hint moves composite pt0 off its unhinted position
            assert r[0]['pts'][0][0] != base[b], (b, r[0]['pts'], base)
    return ('direct/alias/alias-of-alias/when/HorizontalBar.Middle(+Top/Bottom/'
            'Height)/control-block/call-arg/return/reassignment/shadowing/'
            'unknown-geo-chain in compose -> TH032 with position; '
            'unknown geo chain outside compose -> TH004; non-composite '
            'HorizontalBar resolves; string/comment not flagged; pure compute OK; component A hint '
            'moves composite pt0 from unhinted x both FT builds, structure preserved '
            '(source-driven reference checker, not full compiler)')

# ---------- H08 source constraints, identity, ordering ----------
def case_h08():
    # DoF: X anchored only -> TH002 for Y
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }')
    assert codes(d) == ['TH002'] and 'axis=Y' in d[0][3], d
    # undefined selector (steep outline)
    steep = [[(600, 0, 1), (100, 1400, 1), (400, 1400, 1), (900, 0, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', steep)
    assert codes(d)[0] == 'TH004', d
    # identical repeat via alias is idempotent (representative identity)
    d = check_source('glyph("G") { VerticalPair.Leftmost.Outer.AlignToGrid(); '
                     'val e = VerticalPair.Leftmost.Outer; e.AlignToGrid(); '
                     'Baseline.AlignToGrid(); }')
    assert codes(d) == [], d
    # different constraint on same rep/axis -> TH068 at second statement
    src = ('glyph("G") {\n'
           '  VerticalPair.Leftmost.AlignToGrid();\n'
           '  VerticalPair.Leftmost.Width.ConstrainTo(stem_w);\n'
           '  Baseline.AlignToGrid();\n}')
    d = check_source(src)
    assert codes(d) == ['TH068'] and d[0][1] == 3, d
    # diagnostic order follows source order
    src2 = ('glyph("G") {\n'
            '  VerticalPair.Leftmost.Width.ConstrainTo(a);\n'
            '  VerticalPair.Leftmost.Width.ConstrainTo(b);\n'
            '  Baseline.AlignToGrid();\n}')
    d = check_source(src2)
    assert codes(d) == ['TH068'] and d[0][1] == 3, d
    # ambiguous extraction
    amb = [[(100, 0, 1), (100, 600, 1), (300, 600, 1), (300, 0, 1)],
           [(100, 800, 1), (100, 1400, 1), (300, 1400, 1), (300, 800, 1)]]
    d = check_source('glyph("G") { VerticalPair.Leftmost.AlignToGrid(); }', amb)
    assert codes(d)[0] == 'TH067', d
    return ('X-only -> TH002(axis=Y); steep -> TH004; alias identical repeat '
            'idempotent; AlignToGrid vs Width.ConstrainTo -> TH068 at line3; '
            'ConstrainTo(a) vs (b) -> TH068 source order; tied -> TH067 '
            '(source-driven reference checker, not full compiler)')

CASES = {'T07': case_t07, 'H04': case_h04, 'H05': case_h05, 'H08': case_h08}

if __name__ == '__main__':
    try:
        print(CASES[sys.argv[1]]())
    except Exception as e:
        print(f'FAIL({type(e).__name__}): {e}')
        sys.exit(1)
