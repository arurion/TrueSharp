import os
import sys,random
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from geo import *
from mk import mkfont
import vtlib
def sgn(x): return -1 if x<0 else 1
def r64(x): return ((x+32)&~63) if x>=0 else -((-x+32)&~63)
def muldiv(a,b,c):
    if c==0: return 0
    s=sgn(a)*sgn(b)*sgn(c); return s*((abs(a)*abs(b)+abs(c)//2)//abs(c))
class Sim:
    def __init__(s,g,ppem,cvt):
        s.g=g; s.ppem=ppem; s.cvt=[s.mf(c) for c in cvt]
        s.fu=[[p[0] for p in g.pts],[p[1] for p in g.pts]]
        s.org=[[s.mf(v) for v in a] for a in s.fu]
        s.cur=[list(a) for a in s.org]; s.rp0=s.rp1=s.rp2=0; s.ax=1
    def mf(s,v): return sgn(v)*((abs(v)*s.ppem*64+1024)//2048)
    def mdap(s,p,rnd):
        a=s.ax
        if rnd: s.cur[a][p]=r64(s.cur[a][p])
        s.rp0=s.rp1=p
    def shp(s,fol,which):
        a=s.ax; ref=s.rp1 if which==1 else s.rp2
        d=s.cur[a][ref]-s.org[a][ref]
        for f in fol: s.cur[a][f]+=d
    def orgdist(s,p,q):
        a=s.ax; return s.mf(s.fu[a][p]-s.fu[a][q])
    def finish(s,p,distance,setrp0):
        a=s.ax; cd=s.cur[a][p]-s.cur[a][s.rp0]; s.cur[a][p]+=distance-cd
        s.rp1=s.rp0; s.rp2=p
        if setrp0: s.rp0=p
    def mdrp(s,p,fl):
        od=s.orgdist(p,s.rp0); d=od
        if fl&4: d=r64(d)
        if fl&8:
            if od>=0 and d<64: d=64
            elif od<0 and d>-64: d=-64
        s.finish(p,d,bool(fl&16))
    def mirp(s,p,ci,fl):
        a=s.ax; od=s.org[a][p]-s.org[a][s.rp0]; cd=s.cvt[ci]     # FreeType MIRP: scaled org difference (MDRP uses orus)
        if (od^cd)<0: cd=-cd
        if fl&4:
            if abs(cd-od)>68: cd=od
            d=r64(cd)
        else: d=cd
        if fl&8:
            if od>=0 and d<64: d=64
            elif od<0 and d>-64: d=-64
        s.finish(p,d,bool(fl&16))
    def ip(s,p,r1,r2):
        a=s.ax; ob=s.fu[a][r1]; cb=s.cur[a][r1]
        old=s.fu[a][r2]-ob; cr=s.cur[a][r2]-cb
        od=s.fu[a][p]-ob; cdist=s.cur[a][p]-cb
        nd=(muldiv(od,cr,old) if old else od) if od else 0
        s.cur[a][p]+=nd-cdist
def simulate(g,ops,ppem,cvt,preserve):
    S=Sim(g,ppem,cvt); fl=0 if preserve else 0x1D; rnd=not preserve
    exact={0:set(),1:set()}
    def edge_foll(pts): r=min(pts); return r,[p for p in pts if p!=r]
    Y=[];X=[];SH=[];IPs=[]
    aligned_outer={o[1][1] for o in ops if o[0]=='align' and o[1][0]=='stem_outer'}
    for o in ops:
        if o[0]=='align':
            t=o[1]
            if t[0]=='stem':
                st=g.sel_stem(t[1]); (Y if st['axis']==1 else X).append(('stem',st,None))
            elif t[0]=='edge': Y.append(('edge',g.sel_edge(t[1]),None))
            elif t[0]=='pt':
                p=g.extreme(t[1],t[2]); (Y if t[2] in('Top','Bottom') else X).append(('pt',p,None))
        elif o[0]=='constrain':
            st=g.sel_stem(o[1]); (Y if st['axis']==1 else X).append(('con',st,o[3],o[1]))
        elif o[0]=='shift': SH.append(o)
        elif o[0]=='interp': IPs.append(o)
    for ax,lst in ((1,Y),(0,X)):
        S.ax=ax
        for it in lst:
            if it[0]=='stem':
                st=it[1]; ob=st['outer']['pts']; ib=st['inner']['pts']; ro,fo=edge_foll(ob); ri,fi=edge_foll(ib)
                S.mdap(ro,rnd); S.shp(fo,1); S.mdrp(ri,fl); S.shp(fi,0); exact[ax].update(ob+ib)
            elif it[0]=='edge':
                pts=it[1]['pts']; r,f=edge_foll(pts); S.mdap(r,rnd); S.shp(f,1); exact[ax].update(pts)
            elif it[0]=='pt': S.mdap(it[1],rnd); exact[ax].add(it[1])
            elif it[0]=='con':
                st=it[1]; ob=st['outer']['pts']; ib=st['inner']['pts']; ro,fo=edge_foll(ob); ri,fi=edge_foll(ib)
                S.mdap(ro,rnd if it[3] in aligned_outer else False); S.shp(fo,1); S.mirp(ri,it[2],fl); S.shp(fi,0); exact[ax].update(ob+ib)
    for o in SH:
        _,tgt,ax,dx=o; S.ax=ax
        pts=g.sel_edge(tgt[1])['pts'] if tgt[0]=='edge' else [g.extreme(tgt[1],tgt[2])]
        for p in pts: S.cur[ax][p]+=dx
        exact[ax].update(pts)
    for ax in (1,0):
        for o in IPs:
            _,tp,p1,p2,a2=o
            if a2!=ax: continue
            S.ax=ax; S.ip(tp,p1,p2); exact[ax].add(tp)
    return S,exact
def gen_glyph(rng):
    kind=rng.choice(['H','T','L','E','F','RING','I'])
    W=rng.choice([600,800,1000,1200]); Hh=rng.choice([1000,1400,1600]); s=rng.choice([120,160,200,240,300]); bh=rng.choice([100,160,200,240])
    by=rng.randint(int(Hh*.3),int(Hh*.55))
    extra=rng.random()<.5
    def ex(pts):  # add collinear midpoints on long edges
        out=[]
        for i,p in enumerate(pts):
            out.append(p); q=pts[(i+1)%len(pts)]
            if extra and (p[0]==q[0] or p[1]==q[1]) and abs(p[0]-q[0])+abs(p[1]-q[1])>=500 and rng.random()<.6:
                out.append(((p[0]+q[0])//2,(p[1]+q[1])//2))
        return out
    if kind=='H': c=[[(0,0),(0,Hh),(s,Hh),(s,by+bh),(W-s,by+bh),(W-s,Hh),(W,Hh),(W,0),(W-s,0),(W-s,by),(s,by),(s,0)]]
    elif kind=='T': c=[[(W//2-s//2,0),(W//2-s//2,Hh-bh),(0,Hh-bh),(0,Hh),(W,Hh),(W,Hh-bh),(W//2+s//2,Hh-bh),(W//2+s//2,0)]]
    elif kind=='L': c=[[(0,0),(0,Hh),(s,Hh),(s,bh),(W,bh),(W,0)]]
    elif kind=='E': c=[[(0,0),(0,Hh),(W,Hh),(W,Hh-bh),(s,Hh-bh),(s,by+bh),(W-s,by+bh),(W-s,by),(s,by),(s,bh),(W,bh),(W,0)]]
    elif kind=='F': c=[[(0,0),(0,Hh),(W,Hh),(W,Hh-bh),(s,Hh-bh),(s,by+bh),(W-s,by+bh),(W-s,by),(s,by),(s,0)]]
    elif kind=='RING': c=[[(0,0),(0,Hh),(W,Hh),(W,0)],[(s,bh),(W-s,bh),(W-s,Hh-bh),(s,Hh-bh)]]
    else: c=[[(0,0),(0,Hh),(s,Hh),(s,0)]]
    c=[ex(x) for x in c]
    return kind,Glyph(c,capH=Hh)
def gen_ops(rng,g,ncvt):
    ops=[]; used=set()
    def tryadd(op_):
        ops.append(op_)
    names=[]
    try: g.sel_stem('Leftmost'); names.append('Leftmost')
    except (Undef,Ambiguous): pass
    try:
        r=g.sel_stem('Rightmost'); l=g.sel_stem('Leftmost')
        if r['outer']['pts']!=l['outer']['pts'] and r['inner']['pts']!=l['inner']['pts'] and r['outer']['pts']!=l['inner']['pts']: names.append('Rightmost')
    except (Undef,Ambiguous): pass
    try: g.sel_stem('Middle'); names.append('Middle')
    except (Undef,Ambiguous): pass
    for n in names:
        c=rng.random()
        if c<.4: ops.append(('align',('stem',n)))
        elif c<.75: ops.append(('constrain',n,'Width' if n!='Middle' else 'Height',rng.randrange(ncvt)))
    for e in ('Baseline','CapHeight'):
        try: g.sel_edge(e)
        except (Undef,Ambiguous): continue
        if rng.random()<.6: ops.append(('align',('edge',e)))
    # ensure DoF via extremes
    touched={0:set(),1:set()}
    try:
        _,t=compile_geo(g,ops,ignore_dof=True); touched=t
    except Exception: pass
    for ci,c in enumerate(g.contours):
        idx=set(range(g.start[ci],g.start[ci]+len(c)))
        if not idx&touched[1]: ops.append(('align',('pt',ci,rng.choice(['Top','Bottom']))))
        if not idx&touched[0]: ops.append(('align',('pt',ci,rng.choice(['Left','Right']))))
    # optional edge shift (Phase 3) on an edge not otherwise constrained -> use Baseline/CapHeight if not aligned
    if rng.random()<.4:
        for e in ('Baseline','CapHeight'):
            if ('align',('edge',e)) not in ops:
                try: g.sel_edge(e); ops.append(('shift',('edge',e),1,rng.choice([-32,-16,16,24,32,64]))); break
                except (Undef,Ambiguous): pass
    # optional interpolation: untouched-in-axis target between two touched points
    _,t=compile_geo(g,ops,ignore_dof=True)
    for ax in (1,0):
        if rng.random()<.5 and len(t[ax])>=2:
            cand=[p for p in range(g.n) if p not in t[ax]]
            if cand:
                tp=rng.choice(cand); p1,p2=rng.sample(sorted(t[ax]),2)
                if g.pts[p1][ax]!=g.pts[p2][ax]: ops.append(('interp',tp,p1,p2,ax)); t[ax].add(tp)
    return ops
def run_case(rng,verbose=False,bins=('ftrun','ftrun2121'),ppems=(8,9,10,11,12,13,14,16,17,20,24,29,33,40,48)):
    kind,g=gen_glyph(rng)
    cvt=[rng.choice([100,160,200,240,300,60,500]) for _ in range(4)]
    ops=gen_ops(rng,g,len(cvt))
    results=[]; compared=0; total=0
    for preserve in (False,True):
        try: prog,_=compile_geo(g,ops,preserve=preserve)
        except DoF as e: return ('DoF',kind,e)
        except Undef as e: return ('Undef',kind,e)
        with vtlib.temp_ttf('geo_t-') as _path:
         mkfont(_path,[list(c) for c in g.contours],prog,cvt=cvt,maxstorage=16)
         for b in bins:
            vtlib.FTRUN=os.path.join(_BASE,b)
            for ppem in ppems:
                r,_=vtlib.run(_path,ppem=ppem,interp=35,flags=NOAUTO|0x80,gids=(1,))
                d=r[0]
                if d['err']: results.append(('vmerr',kind,preserve,b,ppem,d['err'])); continue
                S,ex=simulate(g,ops,ppem,cvt,preserve)
                total+=2*g.n; compared+=len(ex[0])+len(ex[1])  # I05 denominator
                for ax in (0,1):
                    for p in ex[ax]:
                        if d['pts'][p][ax]!=S.cur[ax][p]:
                             results.append(('mismatch',kind,preserve,b,ppem,'XY'[ax],p,d['pts'][p][ax],S.cur[ax][p],ops)); break
    return ('ok',kind,results,compared,total)
if __name__=='__main__':
    import collections
    seed0,seed1=int(sys.argv[1]),int(sys.argv[2])
    cnt=collections.Counter(); bad=[]; compared=0; total=0
    for sd in range(seed0,seed1):
        rng=random.Random(sd)
        r=run_case(rng)
        cnt[r[0]]+=1
        if r[0]=='ok':
            compared+=r[3]; total+=r[4]
            if r[2]: bad.append((sd,r[2][:2]))
    print(dict(cnt)); print('cases with mismatches/errors:',len(bad))
    print(f'compared axis coords: {compared}/{total} = {compared/total:.1%}' if total else 'compared axis coords: 0/0')  # I05
    print('NOTE: only touched (exact) axis coords compared; untouched/IUP coords excluded')
    for sd,b in bad[:5]: print(sd,b)

    sys.exit(1 if (bad or total==0) else 0)  # I01
