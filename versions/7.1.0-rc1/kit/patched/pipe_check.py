import sys,os; _BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
import vtlib
from vtlib import *
from pipe import mk,shp,MDRP,MDAP1,MDAP0,OUT,INN
def stem(outer_rep,outer_f,inner_rep,inner_f,preserve,fl):
    md=MDAP0 if preserve else MDAP1
    return md(outer_rep)+(shp(1,outer_f) if outer_f else b'')+MDRP(inner_rep,fl)+(shp(0,inner_f) if inner_f else b'')
def program(preserve=False):
    fl=0x00 if preserve else 0x1D
    g=op('SVTCA0')
    g+=stem(0,[6,7],8,[14,15],preserve,fl)
    g+=stem(2,[3,4],10,[11,12],preserve,fl)
    g+=op('SVTCA1')
    g+=stem(0,[1,2],8,[9,10],preserve,fl)
    g+=stem(6,[4,5],14,[12,13],preserve,fl)
    g+=op('IUP0')+op('IUP1')
    return g
def sc(fu,p): return (fu*p*64+1024)//2048
def r64(x): return (x+32)&~63 if x>=0 else -((-x+32)&~63)
def odist(dfu,p):   # FT: FT_MulFix(delta funits, scale), symmetric rounding
    v=(abs(dfu)*p*64+1024)//2048; return v if dfu>=0 else -v
def dist(dfu,p,pres):
    d=odist(dfu,p)
    if pres: return d
    d=r64(d)
    if dfu>=0 and d<64: d=64
    if dfu<0 and d>-64: d=-64
    return d
def expected(p,pres):
    md=(lambda v:v) if pres else r64
    Y={};X={}
    Y[0]=md(sc(0,p)); d=dist(200,p,pres)
    for q in (0,6,7): Y[q]=Y[0]
    for q in (8,14,15): Y[q]=Y[0]+d
    Y[2]=md(sc(1400,p))
    for q in (2,3,4): Y[q]=Y[2]
    d2=dist(-200,p,pres)
    for q in (10,11,12): Y[q]=Y[2]+d2
    X[0]=md(sc(100,p))
    for q in (0,1,2): X[q]=X[0]
    dl=dist(200,p,pres)
    for q in (8,9,10): X[q]=X[0]+dl
    X[6]=md(sc(900,p))
    for q in (6,4,5): X[q]=X[6]
    dr=dist(-200,p,pres)
    for q in (14,12,13): X[q]=X[6]+dr
    return X,Y
def check(binname,p,pres,interp=35,prog=None):
    with vtlib.temp_ttf('pipeO-') as _path:
        mk(_path,prog or program(pres))
        vtlib.FTRUN=os.path.join(_BASE,binname)
        r,_=run(_path,ppem=p,interp=interp,flags=NOAUTO,gids=(1,))
    d=r[0]
    if d['err']: return [('err',d['err'])]
    X,Y=expected(p,pres); pts=d['pts'][:16]; bad=[]
    for i in range(16):
        if i in X and pts[i][0]!=X[i]: bad.append(('x',i,pts[i][0],X[i]))
        if i in Y and pts[i][1]!=Y[i]: bad.append(('y',i,pts[i][1],Y[i]))
    return bad
if __name__=='__main__':
    _fail=0; _tot=0
    for pres in (False,True):
      for b in ('ftrun','ftrun2121'):
        tot=0;badc=0;ex=None
        for p in range(8,65):
            r=check(b,p,pres); tot+=1
            if r: badc+=1; ex=ex or (p,r[:4])
        print(f"preserve={pres!s:5s} {b:10s} ppem 8..64: {tot-badc}/{tot} exact", ex or '')
        _fail+=badc; _tot+=tot
    sys.exit(1 if (_fail or _tot==0) else 0)  # I01
