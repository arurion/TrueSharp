import os
import struct,subprocess,random,sys
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from vtlib import *
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
def u16(x): return struct.pack('>H',x)
def u32(x): return struct.pack('>I',x)
def fmt4(mapping):
    """spec 5.2.5(4): mapping {cp(BMP<=0xFFFE):gid}. returns bytes or raises OverflowError"""
    cps=sorted(c for c in mapping if c<=0xFFFE)
    runs=[]
    for c in cps:
        if runs and c==runs[-1][-1]+1: runs[-1].append(c)
        else: runs.append([c])
    segs=[];gia=[]
    # compute layout: first pass to know segCount
    segCount=len(runs)+1
    for r in runs:
        d={(mapping[c]-c)%65536 for c in r}
        if len(d)==1: segs.append((r[0],r[-1],d.pop(),None))
        else: segs.append((r[0],r[-1],0,[mapping[c] for c in r]))
    segs.append((0xFFFF,0xFFFF,1,None))
    garr=[]; 
    out_start=[];out_end=[];out_delta=[];out_ro=[]
    for i,(s,e,d,arr) in enumerate(segs):
        out_start.append(s);out_end.append(e);out_delta.append(d)
        if arr is None: out_ro.append(0)
        else:
            # idRangeOffset: bytes from &idRangeOffset[i] to glyphIdArray element
            off=(segCount-i)*2+len(garr)*2
            out_ro.append(off); garr+=arr
    length=16+8*segCount+2*len(garr)
    if length>65535 or segCount*2>65535: raise OverflowError(length)
    sc2=segCount*2
    import math
    es=2**int(math.floor(math.log2(segCount))); sr=es*2; rs=int(math.log2(es))
    b=u16(4)+u16(length)+u16(0)+u16(sc2)+u16(sr)+u16(rs)+u16(sc2-sr)
    b+=b''.join(u16(x) for x in out_end)+u16(0)+b''.join(u16(x) for x in out_start)
    b+=b''.join(u16(x) for x in out_delta)+b''.join(u16(x) for x in out_ro)+b''.join(u16(x) for x in garr)
    assert len(b)==length
    return b
def fmt12(mapping):
    cps=sorted(mapping); groups=[]
    for c in cps:
        g=mapping[c]
        if groups and c==groups[-1][1]+1 and g==groups[-1][2]+(c-groups[-1][0]): groups[-1][1]=c
        else: groups.append([c,c,g])
    length=16+12*len(groups)
    return u16(12)+u16(0)+u32(length)+u32(0)+u32(len(groups))+b''.join(u32(a)+u32(b)+u32(c) for a,b,c in groups)
def cmap_table(mapping):
    f4=fmt4(mapping); f12=fmt12(mapping)
    hdr=u16(0)+u16(2)
    o4=4+16; o12=o4+len(f4)
    return hdr+u16(3)+u16(1)+u32(o4)+u16(3)+u16(10)+u32(o12)+f4+f12
def make_font(path,mapping,nglyphs):
    build_font(path,None,npts=4,ng=nglyphs-1)
    f=TTFont(path)
    t=DefaultTable('cmap'); t.data=cmap_table(mapping); f['cmap']=t
    f.save(path)
def lookup(binname,path,pl,en,cps):
    o=subprocess.run([os.path.join(_BASE,binname),path,str(pl),str(en)],input='\n'.join(map(str,cps)),capture_output=True,text=True)
    if o.returncode: return o.stdout.strip()
    return {int(a):int(b) for a,b in (l.split() for l in o.stdout.strip().split('\n'))}
