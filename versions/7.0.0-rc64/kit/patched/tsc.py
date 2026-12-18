import os
# Mini TrueSharp compiler for the scalar-int subset, following spec 5.5 / 7.3 code generation rules.
import sys
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from vtlib import *
import vthelpers as H
LO,HI=-2**31,2**31-1
def w_const(v):
    if -32768<=v<=32767: return 1
    if v==65535: return 3
    return 2
def PCS(v):   # spec 5.5.3(6) PushConst32 exact (incl. (iii) w=3 form)
    if v==65535: return pushw([32767])+pushw([32767])+pushb([1])+op('ADD')+op('ADD')
    return PC32(v)
USER_FID0=20
TZ0=60
class Fn_:
    pass
class Comp:
    def __init__(s,fns):
        s.fns=fns            # name -> dict(params, body)
        s.slots={}           # (scope,name)->slot
        s.next=H.Fn.nextslot
        s.helperfids=dict(H.FID)
        s.fid={n:USER_FID0+i for i,n in enumerate(fns)}
        s.fnslots={}
        s.tapes={}
    def slot(s,scope,name):
        k=(scope,name)
        if k not in s.slots: s.slots[k]=s.next; s.next+=1
        return s.slots[k]
    # ----- expressions -> bytes
    def E(s,e,sc):
        t=e[0]
        if t=='lit': return PCS(e[1])
        if t=='var': return PCS(s.slot(sc,e[1]))+op('RS')
        if t=='un':
            return s.E(e[2],sc)+(op('NEG') if e[1]=='-' else op('NOT'))
        if t=='bin':
            o=e[1]; A=s.E(e[2],sc); B=s.E(e[3],sc)
            if o in ('+','-'): return A+B+op('ADD' if o=='+' else 'SUB')
            cmp={'<':'LT','<=':'LTEQ','>':'GT','>=':'GTEQ','==':'EQ','!=':'NEQ'}
            if o in cmp: return A+B+op(cmp[o])
            if o=='*': return A+B+s.mul_stack()
            if o in ('/','%'):
                # zero-divisor guard lives inside the helper only
                # (spec 5.5.7); no caller-side guard here.
                fn='signed_tdiv' if o=='/' else 'signed_mod'
                return A+B+PCS(H.FID[fn])+op('CALL')
            if o in ('&','|','^'):
                return A+B+PCS({'&':0,'|':1,'^':2}[o])+PCS(H.FID['bitop'])+op('CALL')
            if o=='<<':
                return A+B+op('DUP')+pushb([0])+op('LTEQ')+op('IF')+op('POP')+op('ELSE')+op('DUP')+pushb([32])+op('GTEQ')+op('IF')+op('POP')+op('POP')+pushb([0])+op('ELSE')+PCS(H.FID['shl5'])+op('CALL')+op('EIF')+op('EIF')
            if o=='>>':
                return A+B+op('DUP')+pushb([0])+op('LTEQ')+op('IF')+op('POP')+op('ELSE')+op('DUP')+pushb([32])+op('GTEQ')+op('IF')+op('POP')+pushb([0])+op('LT')+op('NEG')+op('ELSE')+PCS(H.FID['ashr_spec'])+op('CALL')+op('EIF')+op('EIF')
            raise ValueError(o)
        if t=='tread':
            base,N=s.tapes[e[1]]
            # e[3] (optional) = lexical unsafe: clamp omitted (3.3)
            clamp=b'' if len(e)>3 and e[3] else pushb([0])+op('MAX')+PCS(N-1)+op('MIN')
            return s.E(e[2],sc)+clamp+PCS(base)+op('ADD')+op('RS')
        if t=='cast':
            k=e[1]; A=s.E(e[2],sc)
            if k=='cpxi':  # cast<px>(int): E*64, dynamic overflow saturates
                return (A+op('DUP')+PCS(33554431)+op('GT')+op('IF')
                        +op('POP')+PCS(HI)+op('ELSE')
                        +op('DUP')+PCS(-33554432)+op('LT')+op('IF')
                        +op('POP')+PCS(LO)+op('ELSE')
                        +PCS(4096)+op('MUL')+op('EIF')+op('EIF'))
            if k=='cinp': return A+PCS(64)+PCS(H.FID['signed_tdiv'])+op('CALL')   # cast<int>(px)=trunc(E/64)
            if k=='cpx':  return A+op('MPPEM')+PCS(H.FID['cast_px'])+op('CALL')
            if k=='cfu':  return A+op('MPPEM')+PCS(H.FID['cast_funits'])+op('CALL')
        if t=='and':   # A && B
            return s.E(e[1],sc)+op('DUP')+op('IF')+op('POP')+s.E(e[2],sc)+op('ELSE')+op('EIF')
        if t=='or':    # A || B
            return s.E(e[1],sc)+op('DUP')+op('NOT')+op('IF')+op('POP')+s.E(e[2],sc)+op('ELSE')+op('EIF')
        if t=='call':
            # Spec 5.5.3(6) / E08: evaluate arguments strictly left-to-right.
            # Preceding args are spilled to fresh scratch slots (unique per
            # call site, so nested calls cannot clobber them), the last arg
            # is evaluated, then spilled args are re-pushed in reverse so
            # the stack top is Arg_1 for the callee prologue.
            name,args=e[1],e[2]
            if len(args)<=1:
                code=b''.join(s.E(a,sc) for a in args)
                return code+PCS(s.fid[name])+op('CALL')
            scratch=[]
            code=b''
            for a in args[:-1]:
                slot=s.next; s.next+=1; scratch.append(slot)
                code+=s.E(a,sc)+PCS(slot)+op('SWAP')+op('WS')
            code+=s.E(args[-1],sc)
            for slot in reversed(scratch):
                code+=PCS(slot)+op('RS')
            return code+PCS(s.fid[name])+op('CALL')
        raise ValueError(t)
    def mul_stack(s):
        sh6=(op('DUP')+op('ADD'))*6
        c=pushb([2])+op('CINDEX')+PCS(-33554432)+op('GTEQ')+op('IF')
        c+=pushb([2])+op('CINDEX')+PCS(33554431)+op('LTEQ')+op('IF')
        c+=op('SWAP')+sh6+op('SWAP')+op('MUL')+op('ELSE')+sh6+op('MUL')+op('EIF')
        c+=op('ELSE')+sh6+op('MUL')+op('EIF')
        return c
    # ----- statements -> items; jumps resolved by fixpoint
    # item forms: bytes | ('label',name) | ('jmp',label,kind) kind in 'JMPR'
    #             ('jrof_push',label)  : push offset-to-label (relative to the JROF that follows later) -> handled with ('jrof',label,condbytes)
    def S(s,st,sc,loop):
        t=st[0]
        if t in ('decl','assign'):
            return [PCS(s.slot(sc,st[1]))+s.E(st[2],sc)+op('WS')]
        if t=='twrite':
            base,N=s.tapes[st[1]]
            clamp=b'' if len(st)>4 and st[4] else pushb([0])+op('MAX')+PCS(N-1)+op('MIN')
            addr=s.E(st[2],sc)+clamp+PCS(base)+op('ADD')
            return [addr+s.E(st[3],sc)+op('WS')]
        if t=='if':
            it=[s.E(st[1],sc)+op('IF')]+s.B(st[2],sc,loop)
            if st[3]: it+= [op('ELSE')]+s.B(st[3],sc,loop)
            return it+[op('EIF')]
        if t=='while': return s.loop(None,st[1],None,st[2],sc)
        if t=='for':
            return s.S(st[1],sc,loop)+s.loop(None,st[2],st[3],st[4],sc)
        if t=='break': return [('jmp',loop[0],)]
        if t=='continue': return [('jmp',loop[1],)]
        if t=='return': return [s.E(st[1],sc),('jmp','__ret__')]
        raise ValueError(t)
    def B(s,sts,sc,loop):
        it=[]
        for x in sts: it+=s.S(x,sc,loop)
        return it
    _lab=0
    def newlab(s,p): Comp._lab+=1; return f'{p}{Comp._lab}'
    def loop(s,_,cond,update,body,sc):
        ls,lc,le=s.newlab('S'),s.newlab('C'),s.newlab('E')
        it=[('label',ls),('jrof',le,s.E(cond,sc))]
        it+=s.B(body,sc,(le,lc))
        it+=[('label',lc)]
        if update: it+=s.S(update,sc,(le,lc))
        it+=[('jmp',ls),('label',le)]
        return it
    # assemble with fixpoint on offset widths
    def assemble(s,items):
        widths={}
        for _ in range(60):
            # layout
            addr=0;labels={};pos=[]
            for k,x in enumerate(items):
                if isinstance(x,bytes): pos.append(addr); addr+=len(x)
                elif x[0]=='label': pos.append(addr); labels[x[1]]=addr
                elif x[0]=='jmp': pos.append(addr); addr+=widths.get(k,1)+1   # push (len) + JMPR(1)
                elif x[0]=='jrof': pos.append(addr); addr+=widths.get(k,1)+len(x[2])+1
            out=bytearray(); changed=False
            for k,x in enumerate(items):
                if isinstance(x,bytes): out+=x
                elif x[0]=='label': pass
                elif x[0]=='jmp':
                    jaddr=pos[k]+widths.get(k,1)   # address of JMPR opcode
                    off=labels[x[1]]-jaddr
                    push=PCS(off); 
                    if len(push)!=widths.get(k,1): widths[k]=len(push); changed=True
                    out+=push+op('JMPR')
                elif x[0]=='jrof':
                    jaddr=pos[k]+widths.get(k,1)+len(x[2])
                    off=labels[x[1]]-jaddr
                    push=PCS(off)
                    if len(push)!=widths.get(k,1): widths[k]=len(push); changed=True
                    out+=push+x[2]+op('JROF')
            if not changed: return bytes(out)
        raise RuntimeError('no fixpoint')
    def compile_fn(s,name):
        f=s.fns[name]; sc=name
        code=b''
        for p in f['params']:   # top = first arg (spill/re-push call convention)
            code+=PCS(s.slot(sc,p))+op('SWAP')+op('WS')
        items=s.B(f['body'],sc,None)+[('label','__ret__')]
        # 'return' jumps to label __ret__ ; label name shared per function: rename per fn
        items=[('label',f'__ret__') if x==('label','__ret__') else x for x in items]
        body=s.assemble(items)
        return PCS(s.fid[name])+op('FDEF')+code+body+op('ENDF')
    def tape_init(s,name,N):
        base=s.next; s.next+=N; s.tapes[name]=(base,N)
        c=b''
        if N<=16:
            for i in range(N): c+=PCS(base+i)+pushb([0])+op('WS')
        else:
            c+=PCS(base); q=N//16
            for j in range(12):
                if (q>>j)&1: c+=PCS(TZ0+j)+op('CALL')
            c+=(op('DUP')+pushb([0])+op('WS')+pushb([1])+op('ADD'))*(N%16)+op('POP')
        return c
    def compile_main(s,main,result):
        pre=b''
        rest=[]
        for st in main:
            if st[0]=='tape': pre+=s.tape_init(st[1],st[2])
            else: rest.append(st)
        main=rest
        items=s.B(main,'main',None)
        if pre: items=[pre]+items
        code=s.assemble(items)
        return op('SVTCA1')+code+PCS(0)+s.E(('var',result),'main')+op('SHPIX')

def tz_fpgm(kmax=11, base=TZ0):
    # Only the stages a tape actually needs (spec 3.3: tz_0..tz_k,
    # k = floor(log2(N/16))); default keeps the full 226B set.
    # base is the FID of tz_0 (Modify Profile: BaseFDEF offset).
    code=PC32(base)+op('FDEF')+((op('DUP')+pushb([0])+op('WS')+pushb([1])+op('ADD'))*16)+op('ENDF')
    for j in range(1,kmax+1):
        code+=PC32(base+j)+op('FDEF')+PC32(base+j-1)+op('CALL')+PC32(base+j-1)+op('CALL')+op('ENDF')
    return code

def tz_k_for(n):
    # Highest tz stage a tape of length n needs, or None (n<=16).
    return (n//16).bit_length()-1 if n>16 else None
