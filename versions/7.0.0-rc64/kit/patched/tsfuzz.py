import sys,random,os,subprocess,re
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from tsc import *
LO,HI=-2**31,2**31-1
class Ovf(Exception): pass
class Brk(Exception): pass
class Cnt(Exception): pass
class Ret(Exception):
    def __init__(s,v): s.v=v
def c32(x):
    if x<LO or x>HI: raise Ovf()
    return x
def tr(a,b):
    q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
def bo(a,b,o):
    x=a&0xFFFFFFFF; y=b&0xFFFFFFFF; z=(x&y,x|y,x^y)[o]; return z-(1<<32) if z>=1<<31 else z
def ev(e,env,fns):
    t=e[0]
    if t=='lit': return e[1]
    if t=='var': return env[e[1]]
    if t=='tread':
        tp=env[e[1]]; i=ev(e[2],env,fns); return tp[max(0,min(len(tp)-1,i))]
    if t=='cast':
        v=ev(e[2],env,fns); k=e[1]
        if k=='cpxi': return c32(v*64)
        if k=='cinp': return tr(v,64)
        if k=='cpx':
            r=(abs(v)*16+16)//32; return r if v>=0 else -r
        if k=='cfu': return c32(v*2)
    if t=='un':
        v=ev(e[2],env,fns)
        if e[1]=='-': return c32(-v)
        return 0 if v else 1
    if t=='and':
        a=ev(e[1],env,fns); return ev(e[2],env,fns) if a else 0
    if t=='or':
        a=ev(e[1],env,fns); return a if a else ev(e[2],env,fns)
    if t=='call':
        args=[ev(a,env,fns) for a in e[2]]
        f=fns[e[1]]; env2=dict(zip(f['params'],args))
        try: run_block(f['body'],env2,fns)
        except Ret as r: return r.v
        raise AssertionError('no return')
    o=e[1]; a=ev(e[2],env,fns); b=ev(e[3],env,fns)
    if o=='+': return c32(a+b)
    if o=='-': return c32(a-b)
    if o=='*': return c32(a*b)
    if o=='/':
        if b==0: return 0
        if a==LO and b==-1: return HI
        return tr(a,b)
    if o=='%':
        if b==0 or abs(b)==1: return 0
        return c32(a-tr(a,b)*b)
    if o in '&|^': return bo(a,b,'&|^'.index(o))
    if o=='<<':
        if b<=0: return a
        if b>=32: return 0
        return c32(a<<b)
    if o=='>>':
        if b<=0: return a
        if b>=32: return -1 if a<0 else 0
        return a>>b
    return int({'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,'==':a==b,'!=':a!=b}[o])
def run_block(sts,env,fns):
    for s in sts: run_stmt(s,env,fns)
def run_stmt(s,env,fns):
    t=s[0]
    if t in ('decl','assign'): env[s[1]]=ev(s[2],env,fns)
    elif t=='tape': env[s[1]]=[0]*s[2]
    elif t=='twrite':
        tp=env[s[1]]; i=ev(s[2],env,fns); tp[max(0,min(len(tp)-1,i))]=ev(s[3],env,fns)
    elif t=='if':
        if ev(s[1],env,fns): run_block(s[2],env,fns)
        else: run_block(s[3] or [],env,fns)
    elif t=='while':
        while ev(s[1],env,fns):
            try: run_block(s[2],env,fns)
            except Brk: break
            except Cnt: pass
    elif t=='for':
        run_stmt(s[1],env,fns)
        while ev(s[2],env,fns):
            try: run_block(s[4],env,fns)
            except Brk: break
            except Cnt: pass
            run_stmt(s[3],env,fns)
    elif t=='break': raise Brk()
    elif t=='continue': raise Cnt()
    elif t=='return': raise Ret(ev(s[1],env,fns))
# ---- analytic stack peak per spec 5.2 rules
UOPR={'cpxi':1,'cinp':5,'cpx':6,'cfu':7}
OPR={'*':3,'/':4,'%':5,'&':3,'|':3,'^':3,'<<':2,'>>':62}
def pk_e(e,b,fns):
    t=e[0]
    if t=='lit': return b+w_const(e[1])
    if t=='var': return b+1
    if t=='tread': return max(pk_e(e[2],b,fns),b+2)
    if t=='cast': return max(pk_e(e[2],b,fns),b+1+UOPR[e[1]],b+3 if e[1] in('cpx','cfu','cinp') else b+1)
    if t=='un': return pk_e(e[2],b,fns)
    if t=='and' or t=='or': return max(pk_e(e[1],b,fns),b+2,pk_e(e[2],b,fns))
    if t=='call':
        # L2R evaluation with spill of preceding args (tsc.py): each arg is
        # evaluated at base b, spill push reaches b+2, re-push/call b+N+1.
        args=e[2]; N=len(args)
        m=max([pk_e(a,b,fns) for a in args]+[b+N+1]+([b+2] if N>=2 else []))
        return max(m,pk_fn(e[1],b,fns))
    o=e[1]; m=max(pk_e(e[2],b,fns),pk_e(e[3],b+1,fns))
    if o in OPR: m=max(m,b+2+OPR[o])
    return m
def pk_fn(name,b,fns):
    f=fns[name]; N=len(f['params'])
    m=max([b+(N-i)+1 for i in range(N)]+[b])
    return max(m,pk_b(f['body'],b,fns))
def pk_b(sts,b,fns): return max([pk_s(s,b,fns) for s in sts]+[b])
def pk_s(s,b,fns):
    t=s[0]
    if t in ('decl','assign'): return max(b+1,pk_e(s[2],b+1,fns))
    if t=='tape': return b+2
    if t=='twrite': return max(pk_e(s[2],b,fns),b+2,pk_e(s[3],b+1,fns))
    if t=='if': return max(pk_e(s[1],b,fns),pk_b(s[2],b,fns),pk_b(s[3] or [],b,fns))
    if t=='while': return max(b+1,pk_e(s[1],b+1,fns),pk_b(s[2],b,fns))
    if t=='for': return max(pk_s(s[1],b,fns),b+1,pk_e(s[2],b+1,fns),pk_b(s[4],b,fns),pk_s(s[3],b,fns))
    if t in ('break','continue'): return b+1
    if t=='return': return max(pk_e(s[1],b,fns),b+2)
    return b
def pk_main(main,res,fns): return max(pk_b(main,0,fns),2)
# ---- generator
POOL=[0,1,2,3,4,5,7,10,-1,-2,-5,16,31,32,33,100,255,256,1000,-1000,32767,32768,65535,-32768,70000,1<<20,33554431,33554432,-33554432,1<<30,HI,LO,12345678]
class Gen:
    def __init__(s,rng): s.r=rng
    def lit(s):
        r=s.r.random()
        if r<.6: return ('lit',s.r.choice([0,1,2,3,4,5,7,10,-1,-2,-5,16,31,32]))
        return ('lit',s.r.choice(POOL))
    def intexp(s,vars_,d,fnames):
        r=s.r
        if d<=0 or r.random()<.25:
            return ('var',r.choice(vars_)) if vars_ and r.random()<.6 else s.lit()
        c=r.random()
        if c<.06 and getattr(s,'tapes',None): return ('tread',r.choice(list(s.tapes)),s.intexp(vars_,d-1,fnames))
        if c<.14: return ('cast',r.choice(['cpxi','cinp','cpx','cfu']),s.intexp(vars_,d-1,fnames))
        if c<.2: return ('un','-',s.intexp(vars_,d-1,fnames))
        if c<.34 and fnames:
            n=r.choice(fnames); return ('call',n,[s.intexp(vars_,d-1,[]) for _ in range(s.arity[n])])
        o=r.choice(['+','-','*','/','%','&','|','^','<<','>>','+','-'])
        if o in ('<<','>>'): b=('lit',r.randint(-1,33)) if r.random()<.5 else s.intexp(vars_,d-1,fnames)
        else: b=s.intexp(vars_,d-1,fnames)
        return ('bin',o,s.intexp(vars_,d-1,fnames),b)
    def boolexp(s,vars_,d,fnames):
        r=s.r
        if d<=0 or r.random()<.5:
            return ('bin',r.choice(['<','<=','>','>=','==','!=']),s.intexp(vars_,1,fnames),s.intexp(vars_,1,fnames))
        c=r.random()
        if c<.4: return ('and',s.boolexp(vars_,d-1,fnames),s.boolexp(vars_,d-1,fnames))
        if c<.8: return ('or',s.boolexp(vars_,d-1,fnames),s.boolexp(vars_,d-1,fnames))
        return ('un','!',s.boolexp(vars_,d-1,fnames))
    def block(s,vars_,depth,fnames,inloop,infn,n):
        out=[];vs=list(vars_)
        for _ in range(n):
            out+= [s.stmt(vs,depth,fnames,inloop,infn)]
            if out[-1][0]=='decl': vs.append(out[-1][1])
        return out
    cnt=0
    def newvar(s,p='v'): Gen.cnt+=1; return f'{p}{Gen.cnt}'
    def stmt(s,vs,depth,fnames,inloop,infn):
        r=s.r; c=r.random()
        if infn and inloop and r.random()<.12: return ('return',s.intexp(vs,2,fnames))
        if getattr(s,'tapes',None) and r.random()<.12:
            return ('twrite',r.choice(list(s.tapes)),s.intexp(vs,2,fnames),s.intexp(vs,2,fnames))
        if c<.28 or depth<=0:
            av=[v for v in vs if not v.startswith('i')]
            if av and r.random()<.5: return ('assign',r.choice(av),s.intexp(vs,2,fnames))
            return ('decl',s.newvar(),s.intexp(vs,2,fnames))
        if c<.5:
            return ('if',s.boolexp(vs,1,fnames),s.block(vs,depth-1,fnames,inloop,infn,r.randint(1,2)),
                    s.block(vs,depth-1,fnames,inloop,infn,r.randint(1,2)) if r.random()<.6 else None)
        if c<.62 and inloop and depth>0: return ('break',) if r.random()<.5 else ('continue',)
        if c<.82:
            i=s.newvar('i'); K=r.randint(0,4)
            body=s.block(vs+[i],depth-1,fnames,True,infn,r.randint(1,3))
            return ('for',('decl',i,('lit',0)),('bin','<',('var',i),('lit',K)),('assign',i,('bin','+',('var',i),('lit',1))),body)
        if c<.92:
            i=s.newvar('i'); K=r.randint(0,4)
            # while with counter guard: decl counter before is needed -> encode via for with no update using while
            body=s.block(vs+[i],depth-1,fnames,True,infn,r.randint(1,2))
            body=[('assign',i,('bin','+',('var',i),('lit',1)))]+body
            return ('wblock',i,K,body)
        av=[v for v in vs if not v.startswith('i')]
        return ('assign',r.choice(av),s.intexp(vs,2,fnames)) if av else ('decl',s.newvar(),s.lit())
def expand(sts):
    out=[]
    for s in sts:
        if s[0]=='wblock':
            _,i,K,body=s
            out+= [('decl',i,('lit',0)),('while',('bin','<',('var',i),('lit',K)),expand(body))]
        elif s[0]=='if': out.append(('if',s[1],expand(s[2]),expand(s[3]) if s[3] else None))
        elif s[0]=='for': out.append(('for',s[1],s[2],s[3],expand(s[4])))
        else: out.append(s)
    return out
