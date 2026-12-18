import os
import sys,array; _BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
import vtlib
from vtlib import *
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib import newTable
def mkfont(path,points_by_contour,prog,cvt=None,prep=b'',maxstorage=64,lsb_match=True):
    fb=FontBuilder(2048,isTTF=True); fb.setupGlyphOrder(['.notdef','G']); fb.setupCharacterMap({0x47:'G'})
    gl={}
    pen=TTGlyphPen(None); pen.moveTo((0,0));pen.lineTo((0,100));pen.lineTo((100,100));pen.lineTo((100,0));pen.closePath(); gl['.notdef']=pen.glyph()
    pen=TTGlyphPen(None)
    for c in points_by_contour:
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    g=pen.glyph(); g.program=ttProgram.Program(); g.program.fromBytecode(prog); gl['G']=g
    fb.setupGlyf(gl)
    allp=[p for c in points_by_contour for p in c]; xmin=min(p[0] for p in allp)
    fb.setupHorizontalMetrics({'.notdef':(500,0),'G':(2000,xmin)}); fb.setupHorizontalHeader(ascent=1500,descent=-300)
    fb.setupNameTable({'familyName':'T','styleName':'R'}); fb.setupOS2(); fb.setupPost()
    f=fb.font; mp=f['maxp']; mp.tableVersion=0x00010000; n=len(allp)
    for k,v in dict(maxZones=2,maxTwilightPoints=4,maxStorage=maxstorage,maxFunctionDefs=1,maxInstructionDefs=0,maxStackElements=300,maxSizeOfInstructions=8192,maxComponentElements=0,maxComponentDepth=0,maxPoints=n,maxContours=len(points_by_contour),maxCompositePoints=0,maxCompositeContours=0).items(): setattr(mp,k,v)
    if cvt is not None: f['cvt ']=newTable('cvt '); f['cvt '].values=array.array('h',cvt)
    if prep:
        t=ttProgram.Program(); t.fromBytecode(prep); f['prep']=newTable('prep'); f['prep'].program=t
    f.save(path)
def runb(binname,path,ppem=16,interp=35,flags=NOAUTO|0x80):
    vtlib.FTRUN=os.path.join(_BASE,binname)
    r,_=run(path,ppem=ppem,interp=interp,flags=flags,gids=(1,)); return r[0]
BIN=('ftrun','ftrun2121')
# ---------- (a) IP between rp1,rp2 after Phase 2 snaps; middle points (Y axis)
# one contour: 0:(0,0) 1:(0,300) 2:(0,700) 3:(0,1400)  -> point 0 & 3 constrained, 1,2 interpolated
pts=[[(0,0),(0,300),(0,700),(0,1400),(300,1400),(300,0)]]
prog=op('SVTCA0')+P(0)+bytes([0x2F])+P(3)+bytes([0x2F])          # MDAP[1] 0 ; MDAP[1] 3  (rounds y)
prog+=P(0)+op('SRP1')+P(3)+op('SRP2')+P(2)+op('SLOOP')+P(1)+P(2)+bytes([0x39])   # SRP1 0; SRP2 3; SLOOP 2; pts 1,2; IP
prog+=P(4)+bytes([0x2F])+P(5)+bytes([0x2F])
prog+=op('IUP0')+op('IUP1')
mkfont(os.path.join(_BASE,'ph_ip.ttf'),pts,prog)
def sc(fu,p): return (fu*p*64+1024)//2048
for b in BIN:
    d=runb(b,os.path.join(_BASE,'ph_ip.ttf'),ppem=13); y=[p[1] for p in d['pts']]
    p=13
    o0,o3=sc(0,p),sc(1400,p); c0=((o0+32)&~63); c3=((o3+32)&~63)
    exp=[]
    for fu in (300,700):
        # IP in FreeType interpolates using original (unscaled) distances
        num=(fu-0)*(c3-c0); den=1400
        v=c0+ (num*2+ (den if num>=0 else -den))//(2*den) if False else c0+round(num/den)
        exp.append(v)
    print(b,'IP: err',d['err'],'y[1],y[2] =',y[1],y[2],'expected ~',exp,'| rp1,rp2 snapped to',y[0],y[3])
# ---------- (b) SHPIX batches via s_tmp (Phase 3): 600 points, dx=+40 (26.6) , batches of 254
N=600
pts=[[(i,100) for i in range(N)]]
prog=op('SVTCA0')+P(5)+P(40)+op('WS')       # s_tmp=slot5 := 40
pl=list(range(0,N))
for i in range(0,N,254):
    ch=pl[i:i+254]
    prog+=P(len(ch))+op('SLOOP')+b''.join(P(q) for q in ch)+P(5)+op('RS')+op('SHPIX')
mkfont(os.path.join(_BASE,'ph_shpix.ttf'),pts,prog)
for b in BIN:
    for interp,fl in ((35,NOAUTO|0x80),):
        d=runb(b,os.path.join(_BASE,'ph_shpix.ttf'),ppem=16,interp=interp,flags=fl)
        base=sc(100,16)
        print(b,'SHPIX batches v%d: err'%interp,d['err'],'all points moved by +40:',all(p[1]-base==40 for p in d['pts']) if d['pts'] else None, 'npts',len(d['pts']))
# ---------- (e) MIRP cut-in behaviour with cvt
cvt=[300]            # funits
pts=[[(0,0),(0,500),(300,500),(300,0)]]
def prog_mirp(flag):
    return op('SVTCA0')+P(0)+bytes([0x2E])+P(1)+P(0)+bytes([0xE0+flag])+op('IUP0')+op('IUP1')
for flag,label in ((0x1D,'MIRP[0x1D]'),(0x00,'MIRP[0x00]')):
    mkfont(os.path.join(_BASE,'ph_mirp.ttf'),pts,prog_mirp(flag),cvt=cvt)
    for b in BIN:
        d=runb(b,os.path.join(_BASE,'ph_mirp.ttf'),ppem=16); print(b,label,'err',d['err'],'point1.y =',d['pts'][1][1],'(org dist 250, scaled cvt 150, cvt_cut_in 68)')
