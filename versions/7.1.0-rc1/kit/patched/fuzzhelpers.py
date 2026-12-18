import sys,os,random,math,subprocess,re
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
import vtlib
from vtlib import *
import vthelpers as H
import model as M
from fractions import Fraction
LO,HI=-2**31,2**31-1
random.seed(20261214)
FPGM,INFO=H.build_fpgm()
def edge():
    s={0,1,2,3,31,32,33,63,64,65,127,128,255,256,32767,32768,65535,65536,33554431,33554432,33554433,2**30-1,2**30,2**30+1,2**31-2,2**31-1,127773,127774,16807,2836}
    o=set()
    for v in s:
        for sg in (1,-1):
            if LO<=sg*v<=HI: o.add(sg*v)
    o|={LO,LO+1}; return sorted(o)
E=edge()
def rnd():
    r=random.random()
    if r<.3: return random.choice(E)
    if r<.55: return random.randint(LO,HI)
    b=random.randint(1,31); x=random.randint(0,(1<<b)-1); return x if random.random()<.5 else -x
def run_font(binname,fpgm,progs,npts,flags=NOAUTO):
    vtlib.FTRUN=os.path.join(_BASE,binname)
    ng=len(progs)
    build_font(os.path.join(_BASE,'f_tmp.ttf'),progs[0],npts=npts,fpgm=fpgm,ng=ng,maxfdefs=16,maxstack=256,maxstorage=256,gprogs={i+1:progs[i] for i in range(1,ng)})
    r,_=run(os.path.join(_BASE,'f_tmp.ttf'),ppem=16,interp=35,flags=flags,gids=list(range(1,ng+1)))
    return r
def run_cases(name,fid,cases,ref,per=8,outs=1,extra=None,bins=('ftrun','ftrun2121')):
    # cases: list of arg tuples; ref(args)->expected (or tuple if outs=2)
    progs=[]; chunks=[cases[i:i+per] for i in range(0,len(cases),per)]
    for ch in chunks:
        g=op('SVTCA1')
        for i,a in enumerate(ch):
            g+=P(i*outs)+H.call_expr(name,*a)+op('SHPIX')
            if outs==2: g+=P(i*2+1)+P(H.MMD_REM)+op('RS')+op('SHPIX')
        progs.append(g)
    res={}
    for b in bins:
        r=run_font(b,FPGM,progs,npts=per*outs+8)
        bad=[];errs=0
        for ch,d in zip(chunks,r):
            if d['err']!=0: errs+=1; continue
            xs=[p[0] for p in d['pts']]
            for i,a in enumerate(ch):
                got=xs[i*outs] if outs==1 else (xs[i*2],xs[i*2+1])
                exp=ref(a)
                if got!=exp: bad.append((a,got,exp))
        res[b]=(len(cases),errs,bad)
    return res
def rep(name,res):
    for b,(n,errs,bad) in res.items():
        print(f'{name:12s} {b:10s} cases={n} glyph_errors={errs} mismatches={len(bad)}', bad[:3] if bad else '')
    return all(errs==0 and not bad and n>0 for n,errs,bad in res.values())  # I01
