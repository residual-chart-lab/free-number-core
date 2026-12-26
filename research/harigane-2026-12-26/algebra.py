"""Independent integer audit of the grade-two crossed bridge in oriented R3."""
from itertools import product, combinations
from collections import Counter

T=((1,2,3,4),(2,-1,4,-3),(3,-4,-1,2),(4,3,-2,-1))
D=range(3)
P=tuple(product(D, repeat=2))
def crossed(S,Tm):
    q=[0]*4
    for i,j in P:
        for k,l in P:
            r=1
            for a in (l,j,k,i):
                r=(1 if r>0 else -1)*T[abs(r)-1][a+1]
            q[abs(r)-1]+=(1 if r>0 else -1)*S[i][j]*Tm[k][l]
    return tuple(q)
def mul(A,B):
    return tuple(tuple(sum(A[i][k]*B[k][j] for k in D) for j in D) for i in D)
def mv(A,v):
    return tuple(sum(A[i][k]*v[k] for k in D) for i in D)
def cross(u,v):
    return tuple(u[i]*v[j]-u[j]*v[i] for i,j in ((1,2),(2,0),(0,1)))
def rank(vs):
    basis=[]
    for v in vs:
        if not basis:
            if any(v): basis.append(v)
        elif len(basis)==1:
            if any(cross(basis[0],v)): basis.append(v)
        elif sum(a*b for a,b in zip(v,cross(*basis))):
            return 3
    return len(basis)
def check(A,B):
    AB=mul(A,B)
    c=tuple(AB[i][j]-AB[j][i] for i,j in ((2,1),(0,2),(1,0)))
    assert crossed(A,B)==(2*sum(AB[i][i] for i in D),)+tuple(-2*u for u in c)
    if not any(c):
        return 0,False
    r1=[c,mv(A,c),mv(B,c)]
    r2=r1+[mv(M,v) for M in (A,B) for v in r1]
    r=rank(r2)
    assert r in (1,3)
    assert (r==1)==(rank(r1)==1)
    assert any(mv(B,c)) == any(any(mv(B,v)) for v in r2)
    return r,any(mv(B,c))

def st(a,b,c,d,e): return ((a,c,d),(c,b,e),(d,e,-a-b))
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    S=st(1,-1,0,0,0)
    U=st(0,0,1,0,0)
    B=st(1,1,0,0,0)
    assert crossed(S,U)==(0,0,0,4)
    assert check(S,U)==(1,False)
    assert check(S,B)==check(U,B)==(0,False)
    assert mv(B,crossed(S,U)[1:])==(0,0,-8)
    A=st(0,0,1,1,0); C=st(1,-2,0,0,0)
    c=crossed(A,C)[1:]
    assert rank([c,mv(A,c),mv(C,c)])==2 and check(A,C)[0]==3
    mats=[st(*p) for p in product((-1,0,1),repeat=5)]
    print(Counter(check(a,b) for a,b in product(mats,repeat=2)))
