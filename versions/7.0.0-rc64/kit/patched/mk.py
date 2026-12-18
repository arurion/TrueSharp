import os
import sys,array
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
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
