# Mini compiler (storage-slot variables, structured IF) producing the spec 7.3.x shared fpgm helpers as real TrueType bytecode.
from vtlib import *
import threading
# Guards global FID/slot mutation during helper relocation so
# same-process parallel generation cannot interleave (D03/E01).
RELOC_LOCK = threading.RLock()
BIN={'add':'ADD','sub':'SUB','lt':'LT','le':'LTEQ','gt':'GT','ge':'GTEQ','eq':'EQ','ne':'NEQ','and':'AND','or':'OR','mul64':'MUL','div64':'DIV','min':'MIN','max':'MAX'}
UN={'neg':'NEG','abs':'ABS','not':'NOT'}
FID={}
class Fn:
    nextslot=1
    def __init__(self,name,fid,args,locals_=(),slots=None):
        self.name=name; self.fid=fid; FID[name]=fid; self.args=list(args)
        names=list(args)+list(locals_)
        self.slot={}
        for n in names:
            self.slot[n]=Fn.nextslot; Fn.nextslot+=1
        self.nslots=len(names)
    def E(self,x):
        if isinstance(x,int): return PC32(x)
        if isinstance(x,str): return PC32(self.slot[x])+op('RS')
        t=x[0]
        if t in BIN: return self.E(x[1])+self.E(x[2])+op(BIN[t])
        if t in UN: return self.E(x[1])+op(UN[t])
        if t=='mulE':   # spec 7.3.1 inline int multiply
            a,b=x[1],x[2]
            cond=self.E(a)+PC32(-33554432)+op('GTEQ')+self.E(a)+PC32(33554431)+op('LTEQ')+op('AND')
            then=self.E(a)+PC32(4096)+op('MUL')+self.E(b)+op('MUL')
            els=self.E(a)+self.E(b)+PC32(4096)+op('MUL')+op('MUL')
            return cond+op('IF')+then+op('ELSE')+els+op('EIF')
        if t=='call':   # ('call', fname, args...) -> leaves result on stack
            return b''.join(self.E(a) for a in x[2:])+PC32(FID[x[1]])+op('CALL')
        raise ValueError(x)
    def S(self,st):
        t=st[0]
        if t=='set': return PC32(self.slot[st[1]])+self.E(st[2])+op('WS')
        if t=='if':
            b=self.E(st[1])+op('IF')+self.B(st[2])
            if len(st)>3 and st[3]: b+=op('ELSE')+self.B(st[3])
            return b+op('EIF')
        if t=='raw': return st[1]
        if t=='push': return self.E(st[1])
        if t=='pop': return PC32(self.slot[st[1]])+op('SWAP')+op('WS')
        if t=='setslot':  # absolute slot write
            return PC32(st[1])+self.E(st[2])+op('WS')
        raise ValueError(st)
    def B(self,sts): return b''.join(self.S(s) for s in sts)
    def define(self,body,ret):
        code=b''
        for a in reversed(self.args): code+=PC32(self.slot[a])+op('SWAP')+op('WS')
        code+=self.B(body)+self.E(ret)
        return PC32(self.fid)+op('FDEF')+code+op('ENDF'), len(code)+len(PC32(self.fid))+2
def v(n): return n
LO,HI=-2147483648,2147483647
fns={}
# --- tdiv_pos(u,v)
F=Fn('tdiv_pos',0,['u','v'],['res','qf','q','R','ur','Q'])
body=[('set','res',0),
 ('if',('gt','v','u'),[('set','res',0)],[
   ('if',('le','u',33554431),[
      ('set','qf',('div64','u','v')),
      ('set','q',('mul64','qf',1)),
      ('if',('gt',('mul64','q',4096),'qf'),[('set','q',('sub','q',1))]),
      ('if',('gt',('mulE','q','v'),'u'),[('set','q',('sub','q',1))]),
      ('set','res','q')],
   [('set','Q',0),('set','R',0),('set','ur','u')]+sum([[
      ('set','R',('add','R','R')),
      ('if',('ge','ur',1<<i),[('set','ur',('sub','ur',1<<i)),('set','R',('add','R',1))]),
      ('if',('ge','R','v'),[('set','R',('sub','R','v')),('set','Q',('add','Q',1<<i))])] for i in range(30,-1,-1)],[])
   +[('set','res','Q')])])]
fns['tdiv_pos']=(F,body,'res')
# --- signed_tdiv(A,B): zero-divisor guard inside the helper, one
# place only (spec 5.5.7 / 7.3.2); call sites must not add their own.
F=Fn('signed_tdiv',1,['A','B'],['res','absB','Qp','Rp','Q','u','vv'])
body=[('if',('eq','B',0),[('set','res',0)],[
 ('if',('eq','B',LO),[('set','res',('call','__dummy') if False else 0),('if',('eq','A',LO),[('set','res',1)])],[
  ('if',('eq','B',1),[('set','res','A')],[
   ('if',('eq','B',-1),[('if',('eq','A',LO),[('set','res',HI)],[('set','res',('neg','A'))])],[
    ('if',('eq','A',LO),[
        ('set','absB',('abs','B')),
        ('set','Qp',('call','tdiv_pos',HI,'absB')),
        ('set','Rp',('sub',HI,('mulE','Qp','absB'))),
        ('set','Q','Qp'),
        ('if',('ge',('add','Rp',1),'absB'),[('set','Q',('add','Qp',1))]),
        ('if',('gt','B',0),[('set','res',('neg','Q'))],[('set','res','Q')])],
     [('set','u',('abs','A')),('set','vv',('abs','B')),
      ('set','Q',('call','tdiv_pos','u','vv')),
      ('if',('ne',('lt','A',0),('lt','B',0)),[('set','res',('neg','Q'))],[('set','res','Q')])])])])])])]
fns['signed_tdiv']=(F,body,'res')
# --- signed_mod(A,B): calls tdiv_pos directly (callDepth = 2, spec 5.5.8);
# zero-divisor guard inside the helper, one place only (spec 5.5.7).
F=Fn('signed_mod',2,['A','B'],['res','absB','Qp','Rp','r','u','vv','Q'])
body=[('if',('eq','B',0),[('set','res',0)],[('set','res',0),
 ('if',('or',('eq','B',1),('eq','B',-1)),[('set','res',0)],[
  ('if',('eq','B',LO),[('if',('eq','A',LO),[('set','res',0)],[('set','res','A')])],[
   ('if',('eq','A',LO),[
       ('set','absB',('abs','B')),
       ('set','Qp',('call','tdiv_pos',HI,'absB')),
       ('set','Rp',('sub',HI,('mulE','Qp','absB'))),
       ('set','r',('add','Rp',1)),
       ('if',('ge','r','absB'),[('set','r',0)]),
       ('set','res',('neg','r'))],
    [('set','u',('abs','A')),('set','vv',('abs','B')),
     ('set','Q',('call','tdiv_pos','u','vv')),
     ('set','r',('sub','u',('mulE','Q','vv'))),
     ('if',('lt','A',0),[('set','res',('neg','r'))],[('set','res','r')])])])])])]
fns['signed_mod']=(F,body,'res')
# --- mod_mul_div(a,w,k) -> Q ; R in slot s_mmd_rem
F=Fn('mod_mul_div',3,['a','w','k'],['Q','R','cq','cr','h','s_mmd_rem'])
steps=[]
for bit in range(31):
    steps.append(('if',('ne','w',0),[
        ('set','h',('call','tdiv_pos','w',2)),
        ('if',('ne',('sub',('sub','w','h'),'h'),0),[
            ('set','Q',('add','Q','cq')),
            ('if',('ge','R',('sub','k','cr')),[('set','R',('sub','R',('sub','k','cr'))),('set','Q',('add','Q',1))],
                                              [('set','R',('add','R','cr'))])]),
        ('set','w','h'),
        ('if',('gt','w',0),[
            ('set','cq',('add','cq','cq')),
            ('if',('ge','cr',('sub','k','cr')),[('set','cr',('sub','cr',('sub','k','cr'))),('set','cq',('add','cq',1))],
                                               [('set','cr',('add','cr','cr'))])])]))
body=[('set','Q',0),('set','R',0),('set','cq',0),('set','cr','a')]+steps+[('set','s_mmd_rem','R')]
fns['mod_mul_div']=(F,body,'Q')
MMD_REM=F.slot['s_mmd_rem']
# --- lerp32(D0,D1,r,k)
F=Fn('lerp32',4,['D0','D1','r','k'],['w0','w1','q0','m0','s0','a0','Q0','R0','q1','m1','s1','a1','Q1','R1','t0','t1','I','Rn'])
def part(j):
    D='D%d'%j; w='w%d'%j
    return [('set','q%d'%j,('call','signed_tdiv',D,'k')),
            ('set','m%d'%j,('sub',D,('mulE','q%d'%j,'k'))),
            ('if',('lt','m%d'%j,0),[('set','s%d'%j,-1),('set','a%d'%j,('neg','m%d'%j))],[('set','s%d'%j,1),('set','a%d'%j,'m%d'%j)]),
            ('set','Q%d'%j,('call','mod_mul_div','a%d'%j,w,'k')),
            ('setslot',None,None)]  # placeholder replaced below
body=[('set','w0',('sub','k','r')),('set','w1','r')]
for j in (0,1):
    D='D%d'%j; w='w%d'%j
    body+=[('set','q%d'%j,('call','signed_tdiv',D,'k')),
           ('set','m%d'%j,('sub',D,('mulE','q%d'%j,'k'))),
           ('if',('lt','m%d'%j,0),[('set','s%d'%j,-1),('set','a%d'%j,('neg','m%d'%j))],[('set','s%d'%j,1),('set','a%d'%j,'m%d'%j)]),
           ('set','Q%d'%j,('call','mod_mul_div','a%d'%j,w,'k')),
           ('set','R%d'%j,('raw_rs',MMD_REM)) ,
           ('set','t%d'%j,('add',('mulE',w,'q%d'%j),('mulE','s%d'%j,'Q%d'%j)))]
# support raw_rs expr
_old_E=Fn.E
def _E(self,x):
    if isinstance(x,tuple) and x[0]=='raw_rs': return PC32(x[1])+op('RS')
    return _old_E(self,x)
Fn.E=_E
body+=[('set','I',('add','t0','t1')),
 ('if',('and',('eq','s0',1),('eq','s1',1)),[
     ('if',('ge','R0',('sub','k','R1')),[('set','Rn',('sub','R0',('sub','k','R1'))),('set','I',('add','I',1))],[('set','Rn',('add','R0','R1'))])],[
   ('if',('and',('eq','s0',-1),('eq','s1',-1)),[
     ('if',('ge','R0',('sub','k','R1')),[('set','Rn',('neg',('sub','R0',('sub','k','R1')))),('set','I',('sub','I',1))],[('set','Rn',('neg',('add','R0','R1')))])],
     [('set','Rn',('add',('mulE','s0','R0'),('mulE','s1','R1')))])]),
 ('if',('and',('gt','I',0),('lt','Rn',0)),[('set','I',('sub','I',1)),('set','Rn',('add','Rn','k'))],[
   ('if',('and',('lt','I',0),('gt','Rn',0)),[('set','I',('add','I',1)),('set','Rn',('sub','Rn','k'))])]),
 ('if',('ge',('abs','Rn'),('sub','k',('abs','Rn'))),[
     ('if',('gt','Rn',0),[('set','I',('add','I',1))],[('if',('lt','Rn',0),[('set','I',('sub','I',1))])])])]
fns['lerp32']=(F,body,'I')
# --- schrage(X) = 16807*X mod (2^31-1)
F=Fn('schrage',5,['X'],['q','m','t'])
body=[('set','q',('call','tdiv_pos','X',127773)),
      ('set','m',('sub','X',('mulE','q',127773))),
      ('set','t',('sub',('mulE',16807,'m'),('mulE',2836,'q'))),
      ('if',('le','t',0),[('set','t',('add','t',HI))])]
fns['schrage']=(F,body,'t')
# --- bitop(A,B,opc)
F=Fn('bitop',6,['A','B','opc'],['sa','sb','a','b','bit31','res','ba','bb','hit'])
body=[('if',('lt','A',0),[('set','sa',1),('set','a',('sub','A',LO))],[('set','sa',0),('set','a','A')]),
      ('if',('lt','B',0),[('set','sb',1),('set','b',('sub','B',LO))],[('set','sb',0),('set','b','B')]),
      ('if',('eq','opc',0),[('set','bit31',('and','sa','sb'))],[
        ('if',('eq','opc',1),[('set','bit31',('or','sa','sb'))],[('set','bit31',('ne','sa','sb'))])]),
      ('set','res',0),('if',('eq','bit31',1),[('set','res',LO)])]
for i in range(30,-1,-1):
    M=1<<i
    body+=[('set','ba',0),('set','bb',0),
      ('if',('ge','a',M),[('set','ba',1),('set','a',('sub','a',M))]),
      ('if',('ge','b',M),[('set','bb',1),('set','b',('sub','b',M))]),
      ('set','hit',('or',('or',('and',('eq','opc',0),('and','ba','bb')),('and',('eq','opc',1),('or','ba','bb'))),('and',('eq','opc',2),('ne','ba','bb')))),
      ('if',('eq','hit',1),[('set','res',('add','res',M))])]
fns['bitop']=(F,body,'res')
# --- shl(A,N): A * 2^N
F=Fn('shl',7,['A','N'],['a'])
body=[('set','a','A')]+[('if',('ge','N',i),[('set','a',('add','a','a'))]) for i in range(1,32)]
fns['shl']=(F,body,'a')
# --- ashr(A,N): floor(A/2^N), 0<=N<=31
F=Fn('ashr',8,['A','N'],['neg','u','res','p','h'])
body=[('if',('lt','A',0),[('set','neg',1),('set','u',('sub',-1,'A'))],[('set','neg',0),('set','u','A')])]
body+=[('set','p',1)]+[('if',('ge','N',i),[('set','p',('add','p','p'))]) for i in range(1,31)]
body+=[('if',('ge','N',31),[('set','res',0)],[('set','res',('call','tdiv_pos','u','p'))]),
       ('if',('eq','neg',1),[('set','res',('sub',-1,'res'))])]
fns['ashr']=(F,body,'res')
# --- cast_px(f,ppem), cast_funits(px,ppem)
# Dynamic overflow saturates to HI/LO (spec 3.5.1), checked before the
# main decomposition so no intermediate wraps: cast_px can only
# overflow for ppem>32, with exact thresholds
#   Tpos=floor((32*HI+15)/ppem), Tneg=floor((32*2^31+15)/ppem)
# computed from HI=qp*ppem+rp as 32*qp+floor((32*rp+15)/ppem) resp.
# 32*qp+floor((32*rp+47)/ppem).  cast_funits can only overflow for
# ppem<32, with threshold ppem*2^26 (px>=T -> HI, px<-T -> LO).
F=Fn('cast_px',9,['f','ppem'],['res','qf','rf','qp','rp','t1','t2','rr','sgn'])
_main_px=[
   ('set','qf',('call','signed_tdiv','f',32)),
   ('set','rf',('sub','f',('mulE','qf',32))),
   ('set','qp',('call','signed_tdiv','ppem',32)),
   ('set','rp',('sub','ppem',('mulE','qp',32))),
   ('set','t1',('mulE','qf','ppem')),
   ('set','t2',('mulE','rf','qp')),
   ('set','rr',('call','signed_tdiv',('add',('mulE',('abs','rf'),'rp'),16),32)),
   ('if',('lt','f',0),[('set','rr',('neg','rr'))]),
   ('set','res',('add',('add','t1','t2'),'rr'))]
body=[('set','sgn',0),
  ('if',('le','ppem',0),[('set','res',0),('set','sgn',1)]),
  ('if',('gt','ppem',32),[
   ('set','qp',('call','signed_tdiv',HI,'ppem')),
   ('set','rp',('sub',HI,('mulE','qp','ppem'))),
   ('set','t1',('add',('mulE','qp',32),
        ('call','signed_tdiv',('add',('mulE','rp',32),15),'ppem'))),
   ('set','t2',('add',('mulE','qp',32),
        ('call','signed_tdiv',('add',('mulE','rp',32),47),'ppem'))),
   ('if',('gt','f','t1'),[('set','res',HI),('set','sgn',1)]),
   ('if',('lt','f',('neg','t2')),[('set','res',LO),('set','sgn',1)])]),
  ('if',('eq','sgn',0),_main_px)]
fns['cast_px']=(F,body,'res')
F=Fn('cast_funits',10,['px','ppem'],['res','q','m','Q','R','rb','t1','t2'])
_main_fu=[
  ('if',('eq','ppem',1),[('set','res',('mulE','px',32))],[
   ('set','q',('call','signed_tdiv','px','ppem')),
   ('set','m',('sub','px',('mulE','q','ppem'))),
   ('set','Q',('call','mod_mul_div',('abs','m'),32,'ppem')),
   ('set','R',('raw_rs',MMD_REM)),
   ('set','rb',0),
   ('if',('ge','R',('sub','ppem','R')),[('set','rb',1)]),
   ('set','t1',('mulE','q',32)),
   ('set','t2',('add','Q','rb')),
   ('if',('lt','px',0),[('set','t2',('neg','t2'))]),
   ('set','res',('add','t1','t2'))])]
body=[('set','rb',0),
  ('if',('le','ppem',0),[('set','res',0),('set','rb',1)]),
  ('if',('and',('gt','ppem',0),('lt','ppem',32)),[
   ('set','t1',('mulE','ppem',67108864)),
   ('if',('ge','px','t1'),[('set','res',HI),('set','rb',1)]),
   ('if',('lt','px',('neg','t1')),[('set','res',LO),('set','rb',1)])]),
  ('if',('eq','rb',0),_main_fu)]
fns['cast_funits']=(F,body,'res')
def build_fpgm(names=None):
    code=b''; info={}
    for n,(F,body,ret) in fns.items():
        if names and n not in names: continue
        c,sz=F.define(body,ret); code+=c; info[n]=(F.fid,sz,F.nslots)
    return code,info
def call_expr(name,*args):
    return b''.join(PC32(a) for a in args)+PC32(FID[name])+op('CALL')

# --- ashr_spec(A,N): spec 7.3.5(2) in_m/out_m stack-pair algorithm (callDepth 1), N in 0..31
F=Fn('ashr_spec',11,['A','N'],['neg','u','q','in_m','out_m','cnt','cnt0','res'])
body=[('if',('eq','N',0),[('set','res','A')],[
  ('if',('lt','A',0),[('set','neg',1),('set','u',('sub',-1,'A'))],[('set','neg',0),('set','u','A')]),
  ('if',('ge','N',31),[('set','res',('neg','neg'))],[
    ('set','in_m',1)]+[('if',('ge','N',i),[('set','in_m',('add','in_m','in_m'))]) for i in range(1,31)]+[
    ('set','out_m',1),('set','cnt',('sub',31,'N')),('set','cnt0','cnt')]+
    sum([[('if',('gt','cnt',0),[('push','in_m'),('push','out_m'),
        ('if',('gt','cnt',1),[('set','in_m',('add','in_m','in_m')),('set','out_m',('add','out_m','out_m'))]),
        ('set','cnt',('sub','cnt',1))])] for s_ in range(30)],[])+
    [('set','q',0)]+
    sum([[('if',('gt','cnt0',s_),[('pop','out_m'),('pop','in_m'),
        ('if',('ge','u','in_m'),[('set','u',('sub','u','in_m')),('set','q',('add','q','out_m'))])])] for s_ in range(29,-1,-1)],[])+
    [('if',('eq','neg',1),[('set','res',('sub',-1,'q'))],[('set','res','q')])])])]
fns['ashr_spec']=(F,body,'res')

# --- spec 5.5.8(3)/7.3.5(3) shl: 5-stage bit-select (n>=16,8,4,2,1), fid 12
F=Fn('shl5',12,['A','N'],['a','n'])
body=[('set','a','A'),('set','n','N')]
for k in (16,8,4,2,1):
    body.append(('if',('ge','n',k),[('set','a',('add','a','a')) for _ in range(k)]+[('set','n',('sub','n',k))]))
fns['shl5']=(F,body,'a')
