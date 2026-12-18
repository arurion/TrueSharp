import sys,os; _BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
import vtlib
from vtlib import *
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib import newTable
import array
# 'O'-like glyph: outer rect (CW) with edge midpoints, inner rect (CCW) with edge midpoints. 2 contours.
# outer: 0:(100,0) 1:(100,700) 2:(100,1400) 3:(500,1400) 4:(900,1400) 5:(900,700) 6:(900,0) 7:(500,0)
# inner: 8:(300,200) 9:(500,200) 10:(700,200) 11:(700,700) 12:(700,1200) 13:(500,1200) 14:(300,1200) 15:(300,700)
OUT=[(100,0),(100,700),(100,1400),(500,1400),(900,1400),(900,700),(900,0),(500,0)]
INN=[(300,200),(300,1200),(700,1200),(700,200)]   # placeholder; replaced below
INN=[(300,200),(300,700),(300,1200),(500,1200),(700,1200),(700,700),(700,200),(500,200)]
def mk(path,prog,cvt=None,prep=b'',fpgm=b''):
    fb=FontBuilder(2048,isTTF=True); fb.setupGlyphOrder(['.notdef','O']); fb.setupCharacterMap({0x4f:'O'})
    gl={}
    pen=TTGlyphPen(None); pen.moveTo((0,0));pen.lineTo((0,100));pen.lineTo((100,100));pen.lineTo((100,0));pen.closePath(); gl['.notdef']=pen.glyph()
    pen=TTGlyphPen(None)
    pen.moveTo(OUT[0])
    for p in OUT[1:]: pen.lineTo(p)
    pen.closePath(); pen.moveTo(INN[0])
    for p in INN[1:]: pen.lineTo(p)
    pen.closePath(); g=pen.glyph(); g.program=ttProgram.Program(); g.program.fromBytecode(prog); gl['O']=g
    fb.setupGlyf(gl); fb.setupHorizontalMetrics({'.notdef':(500,0),'O':(1000,100)}); fb.setupHorizontalHeader(ascent=1500,descent=-300)
    fb.setupNameTable({'familyName':'T','styleName':'R'}); fb.setupOS2(); fb.setupPost()
    f=fb.font
    mp=f['maxp']; mp.tableVersion=0x00010000
    for k,v in dict(maxZones=2,maxTwilightPoints=4,maxStorage=16,maxFunctionDefs=4,maxInstructionDefs=0,maxStackElements=64,maxSizeOfInstructions=4096,maxComponentElements=0,maxComponentDepth=0,maxPoints=16,maxContours=2,maxCompositePoints=0,maxCompositeContours=0).items(): setattr(mp,k,v)
    if cvt is not None:
        f['cvt ']=newTable('cvt '); f['cvt '].values=array.array('h',cvt)
    if prep:
        t=ttProgram.Program(); t.fromBytecode(prep); f['prep']=newTable('prep'); f['prep'].program=t
    f.save(path)
SLOOP=lambda n:P(n)+op('SLOOP')
def shp(flag,pts):  # batch SHP[flag] over pts
    return SLOOP(len(pts))+b''.join(P(p) for p in pts)+bytes([0x32+flag])
MDAP1=lambda p:P(p)+bytes([0x2F]); MDAP0=lambda p:P(p)+bytes([0x2E])
MDRP=lambda p,f:P(p)+bytes([0xC0+f]); MIRP=lambda p,c,f:P(p)+P(c)+bytes([0xE0+f])
def prog(preserve=False):
    mdap=MDAP0 if preserve else MDAP1
    fl=0x00 if preserve else 0x1D
    g=op('SVTCA0')
    # 2a: Y axis. Outer contour top/bottom edges as one stem pair? use two edges each as MDAP + followers
    g+=mdap(0)+shp(1,[6,7])            # bottom outer edge (y=0)   : rep 0, followers 6,7
    g+=mdap(2)+shp(1,[3,4])            # top outer edge  (y=1400)  : rep 2, followers 3,4
    g+=mdap(8)+shp(1,[6+3,7+3-0][0:0]) if False else b''
    g+=MDAP1(8) if not preserve else MDAP0(8)
    g+=shp(1,[9,10])                   # inner bottom edge (y=200)
    g+=mdap(14-0)+shp(1,[13,12])       # inner top edge (y=1200): rep 14? (300,1200)=10? see below
    g+=op('SVTCA1')
    g+=mdap(0)+shp(1,[1,2])            # outer left edge x=100
    g+=MDRP(6,fl)+shp(0,[4,5])         # outer right edge x=900 as .Inner of stem (rp0=0)
    g+=mdap(8)+shp(1,[15,14])          # inner left x=300
    g+=MDRP(10,fl)+shp(0,[12,11])      # inner right x=700
    g+=op('IUP0')+op('IUP1')
    return g
