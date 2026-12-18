import os
import struct,sys,random
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from cmapspec import *
def s16(x): return struct.pack('>h',x)
def pairpos(pairs):
    """pairs: sorted list of ((g1,g2),val). returns PairPosFormat1 bytes (spec 5.2.4)"""
    sets={}
    for (a,b),v in pairs: sets.setdefault(a,[]).append((b,v))
    firsts=sorted(sets); n=len(firsts)
    hdr=10+2*n; cov=4+2*n
    body=u16(1)+u16(0)+u16(0x0004)+u16(0)+u16(n)   # coverageOffset patched below
    psets=[b''.join([u16(len(sets[a]))]+[u16(b)+s16(v) for b,v in sorted(sets[a])]) for a in firsts]
    cov_off=hdr
    offs=[];cur=hdr+cov
    for p in psets: offs.append(cur); cur+=len(p)
    out=u16(1)+u16(cov_off)+u16(0x0004)+u16(0)+u16(n)+b''.join(u16(o) for o in offs)
    out+=u16(1)+u16(n)+b''.join(u16(a) for a in firsts)+b''.join(psets)
    return out,offs
def pp_len(pairs):
    sets={}
    for (a,b),v in pairs: sets.setdefault(a,0); sets[a]+=1
    n=len(sets); return 10+2*n+4+2*n+sum(2+4*c for c in sets.values())
def chunk(pairs):
    """greedy max contiguous chunks with length<=65535 (spec 5.2.4(2))"""
    chunks=[];cur=[]
    for p in pairs:
        if cur and pp_len(cur+[p])>65535:
            chunks.append(cur);cur=[]
        cur.append(p)
    if cur: chunks.append(cur)
    return chunks
def gpos(pairs):
    pairs=sorted(pairs)
    single=pp_len(pairs)<=65535
    # script/feature lists
    langsys=u16(0)+u16(0xFFFF)+u16(1)+u16(0)
    script=u16(4)+u16(0)+langsys
    scriptlist=u16(1)+b'DFLT'+u16(8)+script
    if single: lookups=[None]; chunks=[pairs]
    else: chunks=chunk(pairs); lookups=[None]*len(chunks)
    m=len(chunks)
    feature=u16(0)+u16(m)+b''.join(u16(i) for i in range(m))
    featurelist=u16(1)+b'kern'+u16(8)+feature
    # lookup list
    lk_offsets=[];lk_bytes=[];payloads=[]
    # layout: LookupList header (2+2m) | lookups ... | payloads
    base=2+2*m
    if single:
        pp,_=pairpos(chunks[0])
        lk=u16(2)+u16(0)+u16(1)+u16(8)+pp
        lookup_bytes=[lk]
    else:
        # each lookup: type9 flag0 count1 off(8) + ExtensionPosFormat1(8 bytes: fmt,extType,off32) ; payload after all lookups
        lk_sizes=[8+8]*m
        pay=[pairpos(c)[0] for c in chunks]
        total_lk=sum(lk_sizes)
        lookup_bytes=[];pos_payload=total_lk
        cur_lk_start=base
        payload_start=base+total_lk
        pstart=payload_start
        for i in range(m):
            this_lk_start=base+16*i
            ext_start=this_lk_start+8
            off32=pstart-ext_start
            lookup_bytes.append(u16(9)+u16(0)+u16(1)+u16(8)+u16(1)+u16(2)+u32(off32))
            pstart+=len(pay[i])
        lookup_bytes.append(b''.join(pay))
    lookuplist=None
    if single:
        lookuplist=u16(1)+u16(4)+lookup_bytes[0]
    else:
        offs=[2+2*m+16*i for i in range(m)]
        lookuplist=u16(m)+b''.join(u16(o) for o in offs)+b''.join(lookup_bytes[:m])+lookup_bytes[m]
    hdrlen=10
    so=hdrlen; fo=so+len(scriptlist); lo=fo+len(featurelist)
    for o in (so,fo,lo):
        if o>65535: raise OverflowError('hdr offset')
    return u16(1)+u16(0)+u16(so)+u16(fo)+u16(lo)+scriptlist+featurelist+lookuplist, m, single
