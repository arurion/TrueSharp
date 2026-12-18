import os
# Reference geometry compiler following spec 3.6 / 5.3: selectors -> phases 2a,2b,3,5,6
# Selector extraction itself is NOT implemented here (K04-2): the
# single implementation is extraction.py, shared with the
# verification route (stage4_cases/fullpath) and Modify generation.
# This module only translates extraction results / op forms and
# emits Phase 2/3/5 code.  Resolved ops ('align_pair',
# 'constrain_pts', 'align_pts', 'touch_pts', 'shift_pts') carry
# verified constituent vertices and never re-extract by name;
# legacy name ops are resolved once here through extraction.py.
import sys,array
from fractions import Fraction
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from vtlib import *
import extraction as _ex
from extraction import _candidate_edges, _coverage_curve, _on_curve  # noqa: F401  (compat names)
class DoF(Exception): pass
class Undef(Exception):
    def __init__(self,msg='',code='TH004'):
        super().__init__(msg); self.code=code; self.msg=msg
class Ambiguous(Exception):
    code='TH067'
def area(c): return sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))/2

def material_coverage(contours,a,b,axis,segs=None,crit_all=None):
    """Compat wrapper: geo axis 0=X stems, 1=Y bars.  segs/crit_all
    are ignored (extraction.py caches its own material context)."""
    return _ex.material_coverage(contours,a,b,'Y' if axis==1 else 'X')

def _translate(fn):
    try:
        return fn()
    except _ex.AmbiguousSelector as e:
        raise Ambiguous(e.msg) from e
    except _ex.ExtractionError as e:
        raise Undef(e.msg,code=e.code) from e

class Glyph:
    band=20
    def __init__(s,contours,capH=None):
        s.contours=contours; s.pts=[]; s.cidx=[]; s.start=[]
        for ci,c in enumerate(contours):
            s.start.append(len(s.pts))
            for p in c: s.pts.append(p); s.cidx.append(ci)
        s.n=len(s.pts)
        xs=[p[0] for p in s.pts]; ys=[p[1] for p in s.pts]
        s.xmin,s.xmax,s.ymin,s.ymax=(min(xs),max(xs),min(ys),max(ys)) if xs else (0,0,0,0)
        s.cx=Fraction(s.xmin+s.xmax,2); s.cy=Fraction(s.ymin+s.ymax,2)
        s.capH=capH if capH is not None else s.ymax
        s.edges=s.find_edges()
    def pid(s,ci,k): return s.start[ci]+k
    def find_edges(s):
        """Legacy exact same-coord runs (not selector extraction;
        kept for attribute compatibility, unused by sel_*)."""
        out=[]
        for ci,c in enumerate(s.contours):
            n=len(c)
            for axis in (0,1):
                other=1-axis
                for k in range(n):
                    if c[k][axis]==c[(k+1)%n][axis] and c[k]!=c[(k+1)%n]:
                        if c[(k-1)%n][axis]==c[k][axis] and c[(k-1)%n]!=c[k] and n>2: continue
                        run=[k]; j=k
                        while c[j%n][axis]==c[(j+1)%n][axis] and c[j%n]!=c[(j+1)%n] and len(run)<n:
                            j+=1; run.append(j%n)
                            if (j+1)%n==k: break
                        idx=[s.pid(ci,q%n) for q in run]
                        a,b=c[run[0]],c[run[-1]]
                        d=(b[0]-a[0],b[1]-a[1])
                        normal=(d[1],-d[0])
                        nrm=(1 if normal[0]>0 else -1 if normal[0]<0 else 0, 1 if normal[1]>0 else -1 if normal[1]<0 else 0)
                        out.append(dict(axis=axis,coord=c[run[0]][axis],pts=sorted(idx),lo=min(c[q%n][other] for q in run),hi=max(c[q%n][other] for q in run),ink=nrm,contour=ci))
        return out
    def stems(s,axis):
        """axis 0: vertical stems, 1: horizontal bars; extraction.py
        pairs converted to the geo dict form (outer/inner/lo/hi/ov)."""
        pairs=_translate(lambda: _ex.extract_stems(s.contours) if axis==0
                         else _ex.extract_bars(s.contours))
        out=[]
        for a,b in pairs:
            for e in (a,b):
                e['axis']=axis
                d=(e['q'][0]-e['p'][0],e['q'][1]-e['p'][1])
                normal=(d[1],-d[0])
                ink=1 if normal[axis]>0 else -1 if normal[axis]<0 else 0
                e['ink']=(ink,ink)
            ca=abs(a['coord']-(s.cx if axis==0 else s.cy))
            cb=abs(b['coord']-(s.cx if axis==0 else s.cy))
            outer,inner=(a,b) if ca>=cb else (b,a)
            out.append(dict(outer=outer,inner=inner,lo=a,hi=b,axis=axis,
                            ov=a.get('ov',0)))
        return out
    def sel_stem(s,name,member=None):
        # member: used-part tie judgement (spec 3.6.1 item 7); the
        # returned pair's other side is then unspecified.
        if name in ('Leftmost','Rightmost'):
            p=_translate(lambda: _ex.sel_pair(s.contours,name,
                                              member=member))
            return dict(outer=p['outer'],inner=p['inner'],lo=p['left'],
                        hi=p['right'],axis=0,ov=p['left'].get('ov',0))
        if name=='Middle':
            p=_translate(lambda: _ex.sel_bar(s.contours,name,
                                             member=member))
            return dict(outer=p['outer'],inner=p['inner'],lo=p['bottom'],
                        hi=p['top'],axis=1,ov=p['bottom'].get('ov',0))
        raise Undef(name)
    def sel_edge(s,name):
        """Baseline/CapHeight (spec 3.6.1 item 9) via extraction.py;
        capH is the caller-supplied CapHeight reference (default own
        ymax is only the standalone single-glyph fallback)."""
        if name not in ('Baseline','CapHeight'):
            raise Undef(name)
        pts=_translate(lambda: _ex.baseline_cap_pts(
            s.contours,name,
            cap_ref=s.capH if name=='CapHeight' else None,band=s.band))
        return dict(axis=1,pts=pts,
                    coord=Fraction(0 if name=='Baseline' else s.capH))
    def extreme(s,ci,which):
        return _translate(lambda: _ex.extreme(s.contours,ci,which))
    def curve_extreme(s,ci,which):
        """True-curve extremum (constituents, Fraction value) via
        the single extraction API (spec 3.6.1 item 12).  This is
        the Modify 'curve_align' semantics; it is not Extremes."""
        return _translate(lambda: _ex.curve_extreme(s.contours,ci,which))
# ---------- program ops
# Resolved (no re-extraction): ('align_pair',outer_pts,inner_pts,axis)
# ('constrain_pts',outer_pts,inner_pts,axis,cvt) ('align_pts',pts,axis)
# ('touch_pts',pts,axis) ('shift_pts',pts,axis,dx26.6) ('interp',tp,p1,p2,axis)
# Legacy name ops (resolved once via extraction.py):
# ('align',('stem',name)|('edge',name)|('pt',ci,which)|('raw',n)|('stem_outer',name))
# ('constrain',stem_name,'Width'|'Height',cvt) ('shift',('edge',name)|('pt',ci,which),axis,dx)
def _resolve_ops(g,ops):
    out=[]
    for o in ops:
        if o[0]=='align':
            t=o[1]
            if t[0]=='stem':
                st=g.sel_stem(t[1])
                out.append(('align_pair',list(st['outer']['pts']),
                            list(st['inner']['pts']),st['axis']))
            elif t[0]=='stem_outer':
                st=g.sel_stem(t[1])
                out.append(('align_pts',list(st['outer']['pts']),st['axis']))
            elif t[0]=='edge':
                out.append(('align_pts',list(g.sel_edge(t[1])['pts']),1))
            elif t[0]=='pt':
                ax=1 if t[2] in ('Top','Bottom') else 0
                out.append(('align_pts',[g.extreme(t[1],t[2])],ax))
            else:
                out.append(o)   # raw
        elif o[0]=='constrain':
            st=g.sel_stem(o[1])
            out.append(('constrain_pts',list(st['outer']['pts']),
                        list(st['inner']['pts']),st['axis'],o[3]))
        elif o[0]=='shift':
            _,tgt,ax,dx=o
            if tgt[0]=='edge':
                out.append(('shift_pts',list(g.sel_edge(tgt[1])['pts']),ax,dx,True))
            else:
                out.append(('shift_pts',[g.extreme(tgt[1],tgt[2])],ax,dx,False))
        else:
            out.append(o)
    return out

def compile_geo(g,ops,preserve=False,ignore_dof=False,constrain_flags=None,phase3=b''):
    # constrain_flags: MIRP flag override (Modify Keep+Append uses 0x00 so
    # cvt_cut_in cannot silently discard the generated CVT distance;
    # AlignToGrid MDRP/MDAP flags stay governed by `preserve`).
    ops=_resolve_ops(g,ops)
    touched={0:set(),1:set()}
    code={'2a':b'','2b':b'','3':b'','5a':b'','5b':b''}
    md=0x2E if preserve else 0x2F
    fl=0x00 if preserve else 0x1D
    def batch(pts,sh):
        if not pts: return b''
        out=b''
        for i in range(0,len(pts),254):
            ch=pts[i:i+254]; out+=P(len(ch))+op('SLOOP')+b''.join(PC32(p) for p in ch)+bytes([0x32+sh])
        return out
    def rep(pts): return min(pts)
    def _pk(pts): return tuple(sorted(set(pts)))
    # Outer align_pts companion merges into constrain_pts of the same
    # outer edge: constrain outer MDAP becomes MDAP[1], separate
    # align not emitted twice (fullpath Phase 2 merge rule).
    aligned_outer=set(); merged_align_pts=set()
    for o in ops:
        if o[0]=='constrain_pts':
            for a in ops:
                if a[0]=='align_pts' and a[2]==o[3] and _pk(a[1])==_pk(o[1]):
                    aligned_outer.add((o[3],_pk(o[1])))
                    merged_align_pts.add(id(a))
    # Idempotent emission (spec 3.6.1, C11) by resolved physical
    # target.  Touch covered by Align/Constrain-outer and outer
    # align covered by pair align are not emitted separately.
    align_cover=set(); constrain_outers=set(); stem_align_outers=set()
    for o in ops:
        if o[0]=='align_pair':
            align_cover.add((o[3],_pk(list(o[1])+list(o[2]))))
            align_cover.add((o[3],_pk(o[1])))
            stem_align_outers.add((o[3],_pk(o[1])))
        elif o[0]=='align_pts':
            align_cover.add((o[2],_pk(o[1])))
        elif o[0]=='align' and o[1][0]=='raw':
            align_cover.add((0,(o[1][1],))); align_cover.add((1,(o[1][1],)))
        elif o[0]=='constrain_pts':
            constrain_outers.add((o[3],_pk(o[1])))
    def _static_key(o):
        if o[0]=='align_pair':
            return ('align-stem',o[3],_pk(o[1]),_pk(o[2]))
        if o[0]=='align_pts':
            return ('align-pts',o[2],_pk(o[1]))
        if o[0]=='align' and o[1][0]=='raw':
            return ('align-raw',o[1][1])
        if o[0]=='touch_pts':
            return ('touch',o[2],_pk(o[1]))
        if o[0]=='constrain_pts':
            return ('constrain',o[3],_pk(o[1]),_pk(o[2]),o[4])
        return None
    _seen=set(); _ops=[]
    for o in ops:
        if o[0]=='touch_pts' and ((o[2],_pk(o[1])) in align_cover
                                 or (o[2],_pk(o[1])) in constrain_outers):
            continue
        if o[0]=='align_pts' and (id(o) in merged_align_pts
                                  or (o[2],_pk(o[1])) in stem_align_outers):
            continue
        key=_static_key(o)
        if key is not None:
            if key in _seen: continue
            _seen.add(key)
        _ops.append(o)
    ops=_ops
    pend_interp=[]
    for o in ops:
        k=o[0]
        if k=='align_pair':
            _,ob,ib,ax=o; key='2b' if ax==0 else '2a'
            code[key]+=P(rep(ob))+bytes([md])+batch([p for p in ob if p!=rep(ob)],1)+P(rep(ib))+bytes([0xC0+fl])+batch([p for p in ib if p!=rep(ib)],0)
            touched[ax].update(ob); touched[ax].update(ib)
        elif k=='align':
            p=o[1][1]   # raw
            for ax in (1,0):
                code['2a' if ax==1 else '2b']+=P(p)+bytes([md]); touched[ax].add(p)
        elif k=='constrain_pts':
            _,ob,ib,ax,cvt=o; key='2b' if ax==0 else '2a'
            outer_md=md if (ax,_pk(ob)) in aligned_outer else 0x2E
            code[key]+=P(rep(ob))+bytes([outer_md])+batch([p for p in ob if p!=rep(ob)],1)+P(rep(ib))+P(cvt)+bytes([0xE0+(fl if constrain_flags is None else constrain_flags)])+batch([p for p in ib if p!=rep(ib)],0)
            touched[ax].update(ob); touched[ax].update(ib)
        elif k=='shift_pts':
            pts,ax,dx=o[1],o[2],o[3]
            use_batch=o[4] if len(o)>4 else len(pts)!=1
            op_axis=op('SVTCA0') if ax==1 else op('SVTCA1')
            if not use_batch:
                code['3']+=op_axis+PC32(pts[0])+PC32(dx)+op('SHPIX')
            else:
                c=op_axis+P(5)+PC32(dx)+op('WS')       # s_tmp slot 5
                for i in range(0,len(pts),254):
                    ch=pts[i:i+254]; c+=P(len(ch))+op('SLOOP')+b''.join(PC32(p) for p in ch)+P(5)+op('RS')+op('SHPIX')
                code['3']+=c
            touched[ax].update(pts)
        elif k=='align_pts':
            _,pts,ax=o; key='2b' if ax==0 else '2a'
            if pts:
                code[key]+=P(rep(pts))+bytes([md])+batch([q for q in pts if q!=rep(pts)],1)
                touched[ax].update(pts)
        elif k=='touch_pts':
            _,pts,ax=o; key='2b' if ax==0 else '2a'
            if pts:
                code[key]+=P(rep(pts))+bytes([0x2E])+batch([q for q in pts if q!=rep(pts)],1)
                touched[ax].update(pts)
        elif k=='interp':
            pend_interp.append(o)
    # phase 5 (single pass, source order; test inputs are DAG-ordered)
    for _,tp,p1,p2,ax in pend_interp:
        key='5a' if ax==1 else '5b'
        code[key]+=PC32(p1)+op('SRP1')+PC32(p2)+op('SRP2')+P(1)+op('SLOOP')+PC32(tp)+bytes([0x39]); touched[ax].add(tp)
    # DoF check
    if not ignore_dof:
        for ci,c in enumerate(g.contours):
            idx=set(range(g.start[ci],g.start[ci]+len(c)))
            for ax in (0,1):
                if not (idx&touched[ax]): raise DoF((ci,'XY'[ax]))
    pro=op('SVTCA0')
    if preserve: pro+=pushw([0x07FF])+op('SCANCTRL')+P(4)+op('SCANTYPE')
    body=pro
    body+=op('SVTCA0')+code['2a']+op('SVTCA1')+code['2b']
    body+=code['3']
    # Phase 3 dynamic compute/shift fragment (spec 5.3 item 3):
    # after Phase 2 static constraints, before Phase 5 IP, so an
    # unconditional Shift of an interpolation reference point is
    # in effect when IP reads it (C10 predicate generation side)
    body+=phase3
    body+=op('SVTCA0')+code['5a']+op('SVTCA1')+code['5b']
    body+=op('IUP0')+op('IUP1')
    return body,touched
