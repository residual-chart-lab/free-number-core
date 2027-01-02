"""HARIGANE 17. Seven sequential marks, only increments. Exact arithmetic.
Run with python -IB seven.py. No external packages.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations, product
from functools import lru_cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import (S,B,T,J,K,BASE,ZERO,ID,add,neg,scale,mul,mat,d,q,rank,
                    state,read,require,wedge,rho,by_probes)
from observe import clean
from meter import C,D,recover
from point import Index
PAIRS=tuple(combinations(BASE,2))
E=tuple(mat(lambda a,b:int((a,b)==(i,j))) for i,j in product(range(3),repeat=2) if (i,j)!=(2,2))
CUTS=tuple(combinations(range(8),5))
FIRST=(0,2,4,5,6)
SPECIAL=(S,J,add(S,J))

def lin(coords,base=BASE):
    return add(*(scale(c,x) for c,x in zip(coords,base,strict=True)))

def area(coords):
    return clean((w,k*v) for k,pair in zip(coords,PAIRS,strict=True) for w,v in wedge(*pair).items())

def diff(*vs):
    return tuple(a-sum(b) for a,*b in zip(*vs,strict=True))

def solve(rows,vals=None):
    # Exact determinant and optional right hand side, no column swaps.
    n=len(rows)
    t=[list(map(F,row))+([] if vals is None else [F(vals[i])]) for i,row in enumerate(rows)]
    det=F(1)
    for i in range(n):
        j=next((j for j in range(i,n) if t[j][i]),None)
        if j is None:
            return F(0),None
        if j!=i:
            t[i],t[j]=t[j],t[i]
            det=-det
        a=t[i][i]
        det*=a
        t[i]=[z/a for z in t[i]]
        for j in range(n):
            if j!=i and t[j][i]:
                t[j]=[v-t[j][i]*w for v,w in zip(t[j],t[i])]
    return det, None if vals is None else tuple(v[-1] for v in t)

@lru_cache(256)
def left(x):
    return tuple(zip(*(d(a,q(x),b) for a,b in PAIRS)))

def system(u,tail,ys=None):
    rows,values=[],[]
    past=()
    for i,x in enumerate(C+tail):
        if i in FIRST:
            v,_,l=state(past)
            z=add(u,v)
            rows.extend(a+b for a,b in zip(left(x),zip(*(d(z,e,x) for e in BASE))))
            if ys is not None:
                values.extend(diff(ys[i+1],ys[i],read(past,q(x)),d(u,q(x),v),d(z,add(l,q(x)),x)))
        past+=(x,)
    return rows,values

def triples():
    # Reproducible coordinates; no random or platform-specific calls.
    s=17
    for _ in range(56):
        coords=[]
        for j in range(15):
            s=48271*s % 2147483647
            coords.append(s%7-3)
        yield tuple(lin(coords[i:i+5]) for i in (0,5,10))

def mx(m,x):
    z=mul(m,x)
    return tuple(-2*(z[a][b]-z[b][a]) for a,b in ((2,1),(0,2),(1,0)))

def top(tail,matrices):
    rows=[]
    for i,x in enumerate((S,D)+tail):
        right=zip(*(mx(m,x) for m in matrices)) if i>=2 else [(0,)*len(matrices)]*3
        rows.extend(a+b for a,b in zip(left(x),right))
    return rows

def moddet(rows,p):
    t=[[int(a)%p for a in row] for row in rows]
    n=len(t)
    v=1
    for i in range(n):
        j=next((j for j in range(i,n) if t[j][i]),None)
        if j is None:
            return 0
        if i!=j:
            v=-v
            t[i],t[j]=t[j],t[i]
        v=v*t[i][i]%p
        inv=pow(t[i][i],-1,p)
        for j in range(i+1,n):
            if t[j][i]:
                c=t[j][i]*inv%p
                t[j]=[(a-c*b)%p for a,b in zip(t[j],t[i])]
    return v

def proof(p=1009):
    # Multiply each of the ten rho columns by 3 to clear denominators.
    cert=[]
    for tail in triples():
        r=[[3*v if j<10 else v for j,v in enumerate(row)] for row in top(tail,E)]
        require(all(F(v).denominator==1 for row in r for v in row),'denominator')
        cert.append([moddet([row[:10]+[row[10+j] for j in cols] for row in r],p) for cols in CUTS])
    return moddet(cert,p),solve(system(neg(add(*C)),SPECIAL)[0])[0]

def plan(ys):
    u=recover(ys)
    a=add(u,*C)
    if a==ZERO:
        return SPECIAL
    matrices=[mul(a,b) for b in BASE]
    for t in triples():
        if solve(top(t,matrices))[0]:
            for k in range(1,7):
                tail=tuple(scale(k,x) for x in t)
                if solve(system(u,tail)[0])[0]:
                    return tail
            raise ArithmeticError('scale certificate')
    raise ArithmeticError('span certificate')

def decode(ys,tail):
    if len(ys)!=8 or len(tail)!=3:
        raise ValueError('eight readings and three extra marks')
    u=recover(ys[:5])
    m,rhs=system(u,tail,ys)
    det,sol=solve(m,rhs)
    if not det:
        raise ValueError('singular design')
    ans=(u,area(sol[:10]),lin(sol[10:]))
    expected=render(ans,C+tail)
    require(all(diff(y,ys[0])==diff(v,expected[0]) for y,v in zip(ys,expected,strict=True)),'inconsistent record')
    return ans

def coords(h):
    u,_,l=state(h)
    return u,rho(h),l

def join(g,h):
    u,r,l=g
    v,s,m=h
    return add(u,v),clean([*r.items(),*s.items(),*wedge(u,v).items()]),add(l,m)

def inv(g):
    u,r,l=g
    return neg(u),{k:-v for k,v in r.items()},neg(l)

def power(g,n):
    u,r,l=g
    return scale(n,u),{k:v*n for k,v in r.items() if n*v},scale(n,l)

def render(g,marks):
    # Pair probes from the indexed quaternion implementation of Ladder Direct.
    out=[]
    for x in (None,)+marks:
        if x is not None:
            g=join(g,coords((x,)))
        _,r,l=g
        ans=[F(0)]*3
        if r:
            idx=Index(r,n=4)
            for a,b in product(range(3),repeat=2):
                if l[a][b]:
                    v=idx.response((1,3),'ijk'[a]+'ijk'[b])
                    for j in range(3):
                        ans[j]-=F(l[a][b],2)*v[1+j]
        out.append(tuple(ans))
    return tuple(out)

def run(g):
    a=render(g,C)
    tail=plan(a)
    b=render(join(g,coords(C)),tail)
    return a+b[1:],tail

def check():
    p,det=proof()
    print('certificate mod 1009:',p,'exception determinant:',det,flush=True)
    require(p and det,'certificate failed')
    examples=[(),(neg(add(*C)),),(S,B,T,J,K),(B,S,neg(B),neg(S))]
    for i in range(12):
        examples.append(tuple(lin([(19*i+11*j+17*i*j+5*h*h+7*h*i*j)%13-6 for h in range(5)]) for j in range(i+1)))
    for h in examples:
        g=coords(h)
        ys,t=run(g)
        require(decode(ys,t)==g,'decode')
        seq=h+C+t
        for i,y in enumerate(ys):
            prefix=seq[:len(h)+i]
            require(y==read(prefix,state(prefix)[2]),'direct agreement')
        shifted=[diff(y,(13,-7,101)) for y in ys]
        require(plan(shifted[:5])==t and decode(shifted,t)==g,'offset')
    print('PASS seven |',len(examples),'states | indexed quaternion vs matrix | offset invariance')

if __name__=='__main__':
    check()
