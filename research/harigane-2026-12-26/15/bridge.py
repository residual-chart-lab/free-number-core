"""Finite real STF histories. Two independent paths: quaternions vs matrix products.
Python 3.10+, standard library. All arithmetic is rational.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from observe import clean, response, tensor, certificate

D = range(3)
IJ = list(product(D,repeat=2))
AXES = 'ijk'


def mat(f):
    return tuple(tuple(f(i,j) for j in D) for i in D)


def diag(*v):
    return mat(lambda i,j:v[i] if i==j else 0)


def edge(i,j):
    return mat(lambda a,b:int({a,b}=={i,j}))


ZERO = diag(0,0,0)
ID = diag(1,1,1)
S,B,T,J,K = BASE = (diag(1,-1,0),diag(1,1,-2),edge(0,1),edge(0,2),edge(1,2))


def scale(q,X):
    return mat(lambda i,j:q*X[i][j])


def add(*M):
    return mat(lambda i,j:sum(A[i][j] for A in M))


def neg(M):
    return scale(-1,M)


def mul(A,B):
    return mat(lambda i,j:sum(A[i][k]*B[k][j] for k in D))


def q(X):
    m = mul(X,X)
    return add(m,scale(-F(sum(m[i][i] for i in D),3),ID))


def d(X,L,Y):
    z = mul(mul(X,L),Y)
    return tuple(-2*(z[i][j]-z[j][i]) for i,j in ((2,1),(0,2),(1,0)))


def read(H,L):
    return tuple(sum(v[k] for v in (d(a,L,b) for a,b in combinations(H,2))) for k in D)


def state(H):
    for m in H:
        if any(m[i][j]!=m[j][i] for i,j in IJ) or sum(m[i][i] for i in D):
            raise ValueError('expected symmetric, trace-free marks')
    return add(*H),read(H,ID),add(*(q(x) for x in H))


def word(X):
    return {AXES[i]+AXES[j]:X[i][j] for i,j in IJ if X[i][j]}


def wedge(X,Y):
    a,b = word(X),word(Y)
    return clean((w,sign*F(c,2)) for s,t,sign in ((a,b,1),(b,a,-1))
                 for w,c in tensor(s,t).items())


def rho(H):
    # Online update with a running sum. No list of historical pairs is needed.
    U,area = ZERO,{}
    for X in H:
        area = clean([*area.items(),*wedge(U,X).items()])
        U = add(U,X)
    return area


def by_probes(area,L):
    out = [F(0)]*3
    for a,b in IJ:
        v = response(area,(1,3),AXES[a]+AXES[b])
        for k in D:
            out[k] -= F(L[a][b]*v[k+1],2)
    return tuple(out)


def inspect(H):
    U,p,Q = state(H)
    A = rho(H)
    Y = read(H,Q)
    require(by_probes(A,ID)==p and by_probes(A,Q)==Y,'read mismatch')
    return U,p,Q,A,Y


def require(flag,why):
    if not flag:
        raise ArithmeticError(why)


def rank(rows):
    pivots = {}
    for v in rows:
        v = list(map(F,v))
        for i in sorted(pivots):
            if v[i]:
                v = [x-v[i]*y for x,y in zip(v,pivots[i])]
        i = next((j for j,x in enumerate(v) if x),None)
        if i is not None:
            pivots[i] = [x/v[i] for x in v]
    return len(pivots)


def area_rank(weights):
    return rank(zip(*[sum((d(X,L,Y) for L in weights),())
                      for X,Y in combinations(BASE,2)]))


def loop(X,Y):
    return X,Y,neg(X),neg(Y)


def observation(H):
    return inspect(H)[4]


def difference(A,C):
    return clean([*A.items(),*((w,-v) for w,v in C.items())])


def log_pair(H1,H2,title):
    u,v = inspect(H1),inspect(H2)
    require(u[:3]==v[:3],title+' old readings disagree')
    return dict(title=title,U=u[0],p=u[1],Q=u[2],Y_A=u[4],Y_B=v[4],
                area_difference=difference(u[3],v[3]))


def run():
    # Verify identities on a full basis, independently of the history example.
    for a,b in product(BASE,repeat=2):
        W = wedge(a,b)
        for L in (ID,)+BASE:
            require(by_probes(W,L)==d(a,L,b),'basis mismatch')
        for x,y in IJ:
            v = response(W,(1,3),AXES[x]+AXES[y])
            comm = mul(a,b)
            require(v[0]==-2*(comm[x][y]-comm[y][x]),'real part')
    tests = [q(X) for X in (S,J,add(B,T),add(B,J),add(B,K))]
    require(rank([sum(m,()) for m in tests])==5,'q span')
    inc = [area_rank([ID]+tests[:r]) for r in range(6)]
    require(inc[0]==3 and inc[-1]==10 and area_rank(tests)==10,'area ranks')
    # Rank on each unknown after extracting the indicated output differences.
    rQ = rank(zip(*[sum((d(a,L,b) for a,b in combinations(BASE,2)),()) for L in BASE]))
    rU = rank(zip(*[sum((d(a,q(b),b) for b in BASE),()) for a in BASE]))
    require((rU,rQ)==(5,5),'U,Q identifiability')
    # First loop in HARIGANE 01.
    require(inspect(loop(S,T))[1]==(0,0,8),'orientation')
    A,C = loop(S,B),loop(B,S)
    X = add(B,T)
    pair = (X,neg(X))
    before = log_pair(A,C,'before')
    first = log_pair(A+(X,),C+(X,),'after X')
    after = log_pair(A+pair,C+pair,'after X,-X')
    require(before['p']==before['Y_A']==before['Y_B']==(0,0,0),'before')
    require(after['Q']==add(scale(F(-8,3),B),scale(4,T)),'Q')
    require(after['Y_A']==(0,0,32) and after['Y_B']==(0,0,-32),'after')
    require(first['Y_A']==(0,0,16) and first['Y_B']==(0,0,-16),'first')
    require(first['area_difference']==before['area_difference'],'first delta')
    require(rho(A)==rho(A+pair) and rho(C)==rho(C+pair),'area must not change')
    require(after['area_difference']==before['area_difference'],'same difference')
    ctrl = log_pair(A+(S,neg(S)),C+(S,neg(S)),'diagonal control')
    require(ctrl['Y_A']==ctrl['Y_B']==(0,0,0),'control')
    # Control with a well-defined old normalized readout (nonzero p).
    H = loop(scale(2,S),scale(2,T))
    nz = log_pair(H+A+pair,H+C+pair,'nonzero p control')
    require(nz['p']==(0,0,32) and nz['Y_A']!=nz['Y_B'],'nonzero control')
    delta = before['area_difference']
    cert = certificate('HARIGANE 01, difference of two opposite loops',
                       4,delta.items(),depth=2)
    require(cert['global_test']['d']==2 and cert['global_test']['witness']['J']==(1,3),
            'gap certificate')
    require(all(response(delta,(1,3),a*2)==(0,0,0,0) for a in AXES),'tied axes')
    # Sharp lower bound for a future read with Y alone.
    A0,C0 = (S,neg(S)),(B,neg(B))
    require(all(inspect(h)[0]==ZERO and not rho(h) for h in (A0,C0)),'zero pair')
    suffix = (S,T)
    low = [observation(h+suffix) for h in (A0,C0)]
    require(low==[(0,0,F(16,3)),(0,0,F(-16,3))],'two-mark lower bound')
    return dict(basis_identity_checks=25*6,area_rank_with_I_then_tests=inc,
                area_rank_traceless_only=area_rank(tests),ranks_U_Q=[rU,rQ],
                stages=[before,first,after,ctrl,nz],certificate=cert,
                two_mark_lower_bound=low)


if __name__=='__main__':
    import json
    print(json.dumps(run(),default=str,indent=2))
