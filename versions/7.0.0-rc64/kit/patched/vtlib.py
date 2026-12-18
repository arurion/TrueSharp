import subprocess, struct, os, re, tempfile
from contextlib import contextmanager

@contextmanager
def temp_ttf(prefix='ts-'):
    """Per-invocation temp .ttf path (parallel-suite isolation).

    Fixed shared names (t_stage2g.ttf etc.) let concurrent suites
    overwrite each other's font between build and FreeType run,
    producing spurious FAILs with the other suite's outline points.
    """
    fd, path = tempfile.mkstemp(prefix=prefix, suffix='.ttf')
    os.close(fd)
    try:
        yield path
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib import TTFont

OP = dict(
 SVTCA0=0x00,SVTCA1=0x01,SPVTCA0=0x02,SPVTCA1=0x03,SFVTCA0=0x04,SFVTCA1=0x05,
 SRP0=0x10,SRP1=0x11,SRP2=0x12,SZP0=0x13,SZP1=0x14,SZP2=0x15,SZPS=0x16,SLOOP=0x17,RTG=0x18,
 ELSE=0x1B,JMPR=0x1C,SCVTCI=0x1D,SSWCI=0x1E,SSW=0x1F,DUP=0x20,POP=0x21,CLEAR=0x22,SWAP=0x23,DEPTH=0x24,
 CINDEX=0x25,MINDEX=0x26,ALIGNPTS=0x27,UTP=0x29,LOOPCALL=0x2A,CALL=0x2B,FDEF=0x2C,ENDF=0x2D,
 MDAP0=0x2E,MDAP1=0x2F,IUP0=0x30,IUP1=0x31,SHP0=0x32,SHP1=0x33,
 SHPIX=0x38,IP=0x39,MSIRP0=0x3A,MSIRP1=0x3B,ALIGNRP=0x3C,RTDG=0x3D,MIAP0=0x3E,MIAP1=0x3F,
 SDB=0x5E,SDS=0x5F,ADD=0x60,SUB=0x61,DIV=0x62,MUL=0x63,ABS=0x64,NEG=0x65,FLOOR=0x66,CEILING=0x67,
 MAX=0x8B,MIN=0x8C,SCANTYPE=0x8D,INSTCTRL=0x8E,
 LT=0x50,LTEQ=0x51,GT=0x52,GTEQ=0x53,EQ=0x54,NEQ=0x55,ODD=0x56,EVEN=0x57,IF=0x58,EIF=0x59,
 AND=0x5A,OR=0x5B,NOT=0x5C,JROT=0x78,JROF=0x79,
 RS=0x43,WS=0x42,WCVTP=0x44,RCVT=0x45,GC0=0x46,GC1=0x47,SCFS=0x48,MD0=0x49,MD1=0x4A,MPPEM=0x4B,MPS=0x4C,
 FLIPON=0x4D,FLIPOFF=0x4E,SCANCTRL=0x85,SMD=0x1A,
 ROUND0=0x68,NROUND0=0x6C,WCVTF=0x70,
)
def op(name): return bytes([OP[name]])
def pushb(vals):
    out=b''
    for i in range(0,len(vals),8):
        ch=vals[i:i+8]; out+=bytes([0xB0+len(ch)-1])+bytes(ch)
    return out
def pushw(vals):
    out=b''
    for i in range(0,len(vals),8):
        ch=vals[i:i+8]; out+=bytes([0xB8+len(ch)-1])+b''.join(struct.pack('>h',v) for v in ch)
    return out
def P(*vals):
    """push small ints (-32768..65535 mixed) one instruction each group."""
    out=b''
    for v in vals:
        if 0<=v<=255: out+=pushb([v])
        elif -32768<=v<=32767: out+=pushw([v])
        else: raise ValueError(v)
    return out
def PC32(v):
    """spec 5.5.3(6) PushConst32"""
    if -32768<=v<=32767: return P(v)
    if 32768<=v<=65534: return P(32767)+P(v-32767)+op('ADD')
    if v==65535: return P(32767)+P(32767)+op('ADD')+P(1)+op('ADD')
    if -65536<=v<=-32769: return P(-32768)+P(v+32768)+op('ADD')
    if 2147450880<=v<=2147483647:
        b=P(32767)+P(16384)+op('MUL')+P(16384)+op('MUL')+P(32767)+op('ADD')
        d=v-2147450879
        if d<=32767: b+=P(d)+op('ADD')
        else: b+=P(32767)+op('ADD')+P(1)+op('ADD')
        return b
    lo=((v+32768)%65536)-32768
    hi=(v-lo)//65536
    b=PC32(hi)+P(16384)+op('MUL')+P(16384)+op('MUL')
    if lo!=0: b+=P(lo)+op('ADD')
    return b
def B(*names):
    out=b''
    for n in names:
        out+= op(n) if isinstance(n,str) else n
    return out
def assemble(*parts):
    return b''.join(p if isinstance(p,bytes) else op(p) for p in parts)

def build_font(path, glyph_prog, npts=64, fpgm=b'', prep=b'', cvt=None, ng=1, maxstack=256, maxstorage=65535,
               maxfdefs=None, maxtwilight=16, gprogs=None, upem=2048):
    order=['.notdef']+['g%d'%i for i in range(1,ng+1)]
    fb=FontBuilder(upem,isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x41:'g1'})
    glyphs={}
    for gi,name in enumerate(order):
        pen=TTGlyphPen(None)
        if gi==0:
            pen.moveTo((0,0));pen.lineTo((0,100));pen.lineTo((100,100));pen.lineTo((100,0));pen.closePath()
        else:
            n=npts
            # one contour with n distinct-ish points at (0,0) all on-curve
            pen.moveTo((0,0))
            for _ in range(n-1): pen.lineTo((0,0))
            pen.closePath()
        g=pen.glyph()
        if gi==1 and glyph_prog is not None:
            g.program=ttProgram.Program(); g.program.fromBytecode(glyph_prog)
        elif gprogs and gi in gprogs:
            g.program=ttProgram.Program(); g.program.fromBytecode(gprogs[gi])
        glyphs[name]=g
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n:(500,0) for n in order})
    fb.setupHorizontalHeader(ascent=1000,descent=-300)
    fb.setupNameTable({'familyName':'T','styleName':'Regular'})
    fb.setupOS2()
    fb.setupPost()
    f=fb.font
    if fpgm:
        t=ttProgram.Program(); t.fromBytecode(fpgm)
        from fontTools.ttLib import newTable
        f['fpgm']=newTable('fpgm'); f['fpgm'].program=t
    if prep:
        from fontTools.ttLib import newTable
        t=ttProgram.Program(); t.fromBytecode(prep)
        f['prep']=newTable('prep'); f['prep'].program=t
    if cvt is not None:
        from fontTools.ttLib import newTable
        f['cvt ']=newTable('cvt '); import array; f['cvt '].values=array.array('h',list(cvt))
    from fontTools.ttLib import newTable
    mp=f['maxp']; mp.tableVersion=0x00010000
    for k,v in dict(maxZones=2 if maxtwilight>0 else 1,maxTwilightPoints=maxtwilight,maxStorage=maxstorage,
        maxFunctionDefs=maxfdefs if maxfdefs is not None else 64,maxInstructionDefs=0,maxStackElements=maxstack,
        maxSizeOfInstructions=65535,maxComponentElements=0,maxComponentDepth=0,maxPoints=max(npts,4),maxContours=1,
        maxCompositePoints=0,maxCompositeContours=0).items(): setattr(mp,k,v)
    f.save(path)

FTRUN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ftrun')
def run(path, ppem=16, interp=35, flags=0x0, gids=(1,)):
    # flags: FT_LOAD_NO_AUTOHINT=0x8000 | NO_BITMAP 0x8; PEDANTIC=0x80
    out=subprocess.run([FTRUN,path,str(ppem),str(interp),'%x'%flags]+[str(g) for g in gids],capture_output=True,text=True,timeout=120)
    res=[]
    for line in out.stdout.strip().split('\n'):
        m=re.match(r'gid=(\d+) err=(\d+)(?: npts=(\d+))?(.*)',line)
        if not m: res.append(('raw',line)); continue
        gid,err,npts,rest=m.groups()
        pts=[tuple(int(x) for x in p.split(',')) for p in rest.split()] if rest.strip() else []
        res.append(dict(gid=int(gid),err=int(err),pts=pts))
    return res, out.stderr
def run_values(path, n, **kw):
    r,_=run(path,**kw)
    d=r[0]
    return d['err'],[p[0] for p in d['pts'][:n]]
NOAUTO=0x8000|0x8
