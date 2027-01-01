"""HARIGANE 16. Exact quaternion and matrix checks. Python 3.10+."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product, permutations, combinations
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import (AXES,D,IJ,BASE,ID,ZERO,S,B,T,add,neg,scale,mat,mul,q,d,
                    diag,require,read,state,rho,wedge,by_probes,rank)
from point import Index

A = (S, add(B,neg(S)), neg(B))
V0 = (0,0,0)
PAIRS = ((1,2),(0,2),(0,1))

def Y(h):
    return read(h,state(h)[2])

def trace(h):
    return tuple(Y(h[:t]) for t in range(1,len(h)+1))

def off(m):
    return tuple(m[i][j] for i,j in PAIRS)

def transpose(m):
    return mat(lambda i,j:m[j][i])

def turn(r,x):
    return mul(mul(r,x),transpose(r))

def act(r,v):
    return tuple(sum(r[i][j]*v[j] for j in D) for i in D)

def axis_mark(i,sign):
    a,b=PAIRS[i]
    return mat(lambda j,k:(-2 if j==i else 1) if j==k else
               sign*int((j,k) in ((a,b),(b,a))))

def rotation(a,b,c):
    # Unit quaternion proportional to (1,a,b,c); the rotation is rational.
    w=1+a*a+b*b+c*c
    r=((1+a*a-b*b-c*c,2*(a*b-c),2*(a*c+b)),
       (2*(a*b+c),1-a*a+b*b-c*c,2*(b*c-a)),
       (2*(a*c-b),2*(b*c+a),1-a*a-b*b+c*c))
    require(mul(r,transpose(r))==scale(w*w,ID),'orthogonality')
    return scale(F(1,w),r)

def direct(idx,L):
    out=[F(0)]*3
    for i,j in IJ:
        if L[i][j]:
            v=idx.response((1,3),AXES[i]+AXES[j])
            for k in D:
                out[k]-=v[1+k]*F(L[i][j],2)
    return tuple(out)

def check():
    pairs=tuple(combinations(BASE,2))
    stacked=[v for L in BASE for v in zip(*(d(a,L,b) for a,b in pairs))]
    require(rank(stacked)==10,'full row span')
    generators=tuple(mat(lambda i,j: (int((i-j)%3==1)-int((j-i)%3==1))
                         if i!=k and j!=k else 0) for k in D)
    for h in BASE:
        weights=[add(mul(g,h),neg(mul(h,g))) for g in generators]
        for a,b in pairs:
            require(sum(d(a,L,b)[i] for i,L in enumerate(weights))==0,
                    'kernel equations')
    require(rho(A)==wedge(S,B),'base')
    base=state(A)
    require(base[:2]==(ZERO,V0) and state(A[::-1])==base,'ordinary summaries')
    fixed={s:Index(rho(A[::s]),n=4) for s in (1,-1)}
    count=0
    for h in permutations(A):
        require(state(h)==base and trace(h)==(V0,)*3,'silent prefix')
        for i,sign in product(D,(1,-1)):
            x=axis_mark(i,sign)
            require(mul(mul(x,x),x)==scale(4,x) and sum(mul(x,x)[j][j] for j in D)==8,
                    'spectrum')
            expected=tuple(8*sign*int(j==i) for j in D)
            if rho(h)!=rho(A):
                expected=tuple(-v for v in expected)
            hh=h+(x,)
            require(Y((x,))==V0 and rho(hh)==rho(h),'area frozen')
            require(Y(hh)==by_probes(rho(hh),state(hh)[2])==expected,'axis and sign')
            require(state(hh)==state((x,)+h) and rho((x,)+h)==rho(h),'time order')
            count+=1
    x=add(B,T)
    require(trace(A+(x,))==(V0,V0,V0,(0,0,8)),'append')
    require(trace((x,)+A)==(V0,(0,0,F(-20,3)),(0,0,16),(0,0,8)),'prepend')
    for m in BASE:
        require(d(S,m,B)==tuple(4*z for z in off(m)),'off-diagonal formula')
    triax=diag(1,2,-3)
    x2=mul(triax,triax)
    deriv=[]
    for i,j in PAIRS:
        omega=mat(lambda a,b:int((a,b)==(i,j))-int((a,b)==(j,i)))
        delta=add(mul(omega,x2),neg(mul(x2,omega)))
        deriv.append(d(S,delta,B))
    require(tuple(deriv)==diag(20,32,12),'Jacobian')
    n=0
    for abc in product(range(-2,3),repeat=3):
        r=rotation(*abc)
        for mark,sign_limit in ((triax,None),(x,-1),(B,1)):
            m=turn(r,mark)
            val=tuple(4*z for z in off(mul(m,m)))
            if sign_limit:
                require(sign_limit*val[0]*val[1]*val[2]>=0,'uniaxial sign')
            for s in (1,-1):
                target=tuple(s*z for z in val)
                h=A[::s]+(m,)
                require(Y(h)==direct(fixed[s],state(h)[2])==target,'rational orbit')
                n+=1
        h=tuple(turn(r,m) for m in A+(x,))
        require(Y(h)==act(r,(0,0,8)),'change of frame')
    # No signed vector from either input alone under all proper rotations.
    turns=[diag(*(1 if i==j else -1 for i in D)) for j in D]
    require(all(turn(r,m)==m for m in A for r in turns),'diagonal symmetry')
    z=diag(-1,-1,1)
    w=((0,1,0),(1,0,0),(0,0,-1))
    for h,syms in ((A,turns),((x,),(z,w))):
        require(all(turn(r,m)==m for m in h for r in syms),'symmetry')
        require(rank([row for r in syms for row in add(r,neg(ID))])==3,'fixed vector')
    return dict(signed_tests=count,orbits=n,frame_changes=125,
                jacobian=deriv,order_last=trace(A+(x,)),order_first=trace((x,)+A))

if __name__=='__main__':
    import json
    print(json.dumps(check(),default=str,indent=2))
