# Faithful Python model of spec section 7.3 pseudo-code, with int32 overflow detection on every stored/stack value.
import random, math
from fractions import Fraction
LO,HI=-2**31,2**31-1
class Ovf(Exception): pass
def c(x):
    if x<LO or x>HI: raise Ovf(x)
    return x
def tdiv_ref(a,b):
    q=abs(a)//abs(b); return q if (a<0)==(b<0) or q==0 else -q
def DIV_TRUNC(a,b):   # FreeType: FT_MulDiv_No_Round(a,64,b)
    c(a*64) if False else None
    s=-1 if (a<0)!=(b<0) else 1
    return s*((abs(a)*64)//abs(b))
def DIV_ROUND(a,b):
    s=-1 if (a<0)!=(b<0) else 1
    return s*((abs(a)*64+abs(b)//2)//abs(b))
DIV=DIV_TRUNC
def set_div(f):
    global DIV; DIV=f
# --- 7.3.2 tdiv_pos(u,v), u>=0, v>=1
def tdiv_pos(u,v):
    assert u>=0 and v>=1
    if u<=33554431:
        if v>u: return 0
        c(u*64)
        qf=DIV(u,v); Q=qf>>6
        if c(Q*v)>u: Q-=1
        return Q
    Q=0;R=0;ur=u
    for i in range(30,-1,-1):
        M=1<<i
        R=c(R+R)
        if ur>=M: ur=ur-M; R=c(R+1)
        if R>=v: R=R-v; Q=c(Q+M)
    return Q
def signed_tdiv(A,B,sat=True):
    # returns trunc(A/B); B!=0
    if B==LO:
        return 1 if A==LO else 0
    if B in (1,-1):
        if B==1: return A
        if A==LO: return HI   # saturate (runtime)
        return c(-A)
    if A==LO:
        absB=abs(B)
        Qp=tdiv_pos(HI,absB); Rp=HI-Qp*absB
        Q=Qp+1 if (Rp+1>=absB) else Qp
        s=-(1 if B>0 else -1)
        return -Q if s<0 else Q
    u=abs(A); v=abs(B); s=(1 if A>=0 else -1)*(1 if B>0 else -1)
    Q=tdiv_pos(u,v)
    return -Q if s<0 else Q
def signed_mod(A,B):
    if B in (1,-1): return 0
    q=signed_tdiv(A,B)
    return c(A-c(q*B))
# --- mod_mul_div (a>=0, 0<=w<=2^31-1, a<k, k>=2) -> (Q,R)
def mod_mul_div(a,w,k):
    assert 0<=a<k and 0<=w<=HI and k>=2
    Q=0;R=0;cq=0;cr=a
    for bit in range(31):
        if w==0: break
        if w%2==1:
            Q=c(Q+cq)
            if R>=k-cr: R=R-(k-cr); Q=c(Q+1)
            else: R=c(R+cr)
        w=tdiv_pos(w,2)
        if w>0:
            cq=c(cq+cq)
            if cr>=k-cr: cr=cr-(k-cr); cq=c(cq+1)
            else: cr=c(cr+cr)
    return Q,R
def lerp32(D0,D1,r,k):
    assert k>=2 and 0<r<k
    w=[k-r,r]; D=[D0,D1]
    t=[];s=[];Rr=[]
    for j in range(2):
        q=signed_tdiv(D[j],k); m=c(D[j]-c(q*k))
        if m<0: sj=-1; a=-m
        else: sj=1; a=m
        Qj,Rj=mod_mul_div(a,w[j],k)
        tj=c(c(w[j]*q)+sj*Qj)
        t.append(tj); s.append(sj); Rr.append(Rj)
    I=c(t[0]+t[1])
    s0,s1=s; R0,R1=Rr
    if s0==1 and s1==1:
        if R0>=k-R1: Rn=R0-(k-R1); I=c(I+1)
        else: Rn=R0+R1
    elif s0==-1 and s1==-1:
        if R0>=k-R1: Rn=-(R0-(k-R1)); I=c(I-1)
        else: Rn=-(R0+R1)
    else:
        Rn=s0*R0+s1*R1
    if I>0 and Rn<0: I-=1; Rn+=k
    elif I<0 and Rn>0: I+=1; Rn-=k
    if abs(Rn)>=k-abs(Rn):
        if Rn>0: I=c(I+1)
        elif Rn<0: I=c(I-1)
    return I
def lerp_ref(D0,D1,r,k):
    a=Fraction((k-r)*D0+r*D1,k)
    return int(math.floor(abs(a)+Fraction(1,2)))*(1 if a>=0 else -1)
# --- 7.3.4 casts
def mulEmul(A,B):
    # 7.3.1
    if -33554432<=A<=33554431: return MUL(c(A*64),B)
    return MUL(A,c(B*64))
def MUL(a,b):
    p=a*b; s=-1 if p<0 else 1
    return s*((abs(p)+32)//64)
def cast_px(f,ppem):
    if ppem<=0: return 0
    qf=signed_tdiv(f,32); rf=c(f-c(qf*32)); qp=ppem//32; rp=ppem%32
    t1=mulEmul(qf,ppem); t2=c(rf*qp); rr=(abs(rf)*rp+16)//32
    t3=rr if f>=0 else -rr
    return c(c(t1+t2)+t3)
def cast_px_ref(f,ppem):
    if ppem<=0: return 0
    a=Fraction(abs(f)*ppem,32); v=int(math.floor(a+Fraction(1,2))); return v if f>=0 else -v
def cast_funits(px,ppem):
    if ppem<=0: return 0
    if ppem==1: return mulEmul(px,32)
    q=signed_tdiv(px,ppem); m=c(px-c(q*ppem))
    qr,R=mod_mul_div(abs(m),32,ppem)
    rb=1 if R>=ppem-R else 0
    t1=mulEmul(q,32); t2=(qr+rb) if px>=0 else -(qr+rb)
    return c(t1+t2)
def cast_funits_ref(px,ppem):
    if ppem<=0: return 0
    a=Fraction(abs(px)*32,ppem); v=int(math.floor(a+Fraction(1,2))); return v if px>=0 else -v
