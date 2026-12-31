"""Integer intervals. An initial angular perturbation w bounds each coordinate by w."""
from math import isqrt
from fractions import Fraction as F
S=10**70
def ceil(n,d): return -((-n)//d)
class I:
    def __init__(self,l,h=None):
        self.l,self.h=l,l if h is None else h
    def __add__(a,b): return I(a.l+b.l,a.h+b.h)
    def __neg__(a): return I(-a.h,-a.l)
    def __sub__(a,b): return a+-b
    def __mul__(a,b):
        v=[x*y for x in (a.l,a.h) for y in (b.l,b.h)]
        return I(min(v)//S,ceil(max(v),S))
    def root(a):
        assert a.l>0
        return I(isqrt(S*a.l),1+isqrt(S*a.h))
    def inv(a):
        assert a.l>0
        return I(S*S//a.h,ceil(S*S,a.l))
def rat(x):
    x=F(x)*S
    return I(x.numerator//x.denominator,ceil(x.numerator,x.denominator))
def atan(n):
    a=sum(F((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(60))
    return I(rat(a).l,rat(a+F(1,121*n**121)).h)
pi=rat(16)*atan(5)-rat(4)*atan(239)
def point(d,w):
    x=pi*rat(F(d,180))
    assert -S<x.l<=x.h<S
    a,b,t=I(S),I(0),I(S)
    for j in range(1,41):
        t=t*x*rat(F(1,j))
        if j%2: b=b+(t if j%4==1 else -t)
        else: a=a+(t if j%4==0 else -t)
    # remainder <= 1/41! < 1e-49
    r=w+10**21
    return a+I(-r,r),b+I(-r,r)
def add(a,b): return a[0]+b[0],a[1]+b[1]
def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def mul(a,k): return a[0]*k,a[1]*k
def update(a,u):
    b=add(u,mul(a,rat(2)*dot(a,u)))
    return mul(b,dot(b,b).root().inv())
def certify(power=10,steps=4):
    s=[point(d,0 if power is None else S//10**power) for d in (19,-17,9,-3,5,-13)]
    table=[]
    for t in range(steps+1):
        get=lambda j:s[j%6]
        row=[]
        for i in range(6):
            c,d=[add(get(i+k),get(i+2*k)) for k in (1,-1)]
            v=c[0]*d[1]-d[0]*c[1]
            u=add(c,mul(d,I(-S)))
            f=v*v-dot(u,u)
            row.append('+' if f.l>0 else '-' if f.h<0 else '?')
        table.append(''.join(row))
        s=[update(z,add(z,add(get(i-1),get(i+1)))) for i,z in enumerate(s)]
    return table
if __name__=='__main__':
    print(certify(None,8))
    for n in range(5,13): print(n,certify(n))
