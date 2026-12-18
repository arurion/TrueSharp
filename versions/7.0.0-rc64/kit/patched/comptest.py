import os
import sys,struct,subprocess; _BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
import vtlib
from vtlib import *
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
def build(path,comps,prog_for=None):
    order=['.notdef','A','acute','space']+[c[0] for c in comps]
    fb=FontBuilder(2048,isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({0x41:'A'})
    gl={}
    pen=TTGlyphPen(None); pen.moveTo((0,0));pen.lineTo((0,100));pen.lineTo((100,100));pen.lineTo((100,0));pen.closePath(); gl['.notdef']=pen.glyph()
    pen=TTGlyphPen(None); pen.moveTo((100,0));pen.lineTo((100,1400));pen.lineTo((500,1400));pen.lineTo((500,0));pen.closePath(); gl['A']=pen.glyph()
    pen=TTGlyphPen(None); pen.moveTo((0,0));pen.lineTo((0,200));pen.lineTo((200,200));pen.lineTo((200,0));pen.closePath(); gl['acute']=pen.glyph()
    gl['space']=TTGlyphPen(None).glyph()
    for name,parts,prog in comps:
        g=Glyph(); g.numberOfContours=-1; g.components=[]
        for (cn,x,y) in parts:
            c=GlyphComponent(); c.glyphName=cn; c.x=x; c.y=y; c.flags=0x0002   # ARGS_ARE_XY_VALUES only; others derived by fontTools
            g.components.append(c)
        if prog is not None:
            g.program=ttProgram.Program(); g.program.fromBytecode(prog)
        gl[name]=g
    fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n:(700 if n in ('A',) else 400, 0) for n in order})
    fb.setupHorizontalHeader(ascent=1500,descent=-300)
    fb.setupNameTable({'familyName':'T','styleName':'R'}); fb.setupOS2(); fb.setupPost()
    f=fb.font; mp=f['maxp']; mp.tableVersion=0x00010000
    for k,v in dict(maxZones=2,maxTwilightPoints=4,maxStorage=4,maxFunctionDefs=1,maxInstructionDefs=0,maxStackElements=64,maxSizeOfInstructions=256,maxComponentElements=4,maxComponentDepth=2,maxPoints=8,maxContours=2,maxCompositePoints=16,maxCompositeContours=4).items(): setattr(mp,k,v)
    f.save(path)
def parse_flags(path,name):
    f=TTFont(path); g=f['glyf']; gid=f.getGlyphID(name)
    data=f.getTableData('glyf'); loca=f['loca']
    d=data[loca[gid]:loca[gid+1]]
    off=10; out=[]
    while True:
        fl,gi=struct.unpack('>HH',d[off:off+4]); off+=4
        if fl&1: x,y=struct.unpack('>hh',d[off:off+4]); off+=4
        else: x,y=struct.unpack('>bb',d[off:off+2]); off+=2
        out.append((fl,gi,x,y))
        if not fl&0x20: break
    ilen=None
    if out[-1][0]&0x100: ilen=struct.unpack('>H',d[off:off+2])[0]
    return out,ilen
