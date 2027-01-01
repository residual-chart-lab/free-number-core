"""A single pass with a known tail. Only exact rational arithmetic."""
import sys
from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
from functools import lru_cache
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import (S,B,T,J,K,BASE,ZERO,ID,add,neg,scale,q,d,wedge,read,
                    AXES,D,IJ,require,rho,rank,inspect)
from point import Index

PAIRS = tuple(combinations(BASE, 2))
ORIGIN = (0,0,0)

def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))

def vsum(*args):
    return tuple(map(sum,zip(*args)))

def times(c,x):
    return tuple(c*v for v in x)

def Q(H):
    return add(*map(q,H))

def Y(H):
    return read(H,Q(H))

def trace(H):
    return [Y(H[:i]) for i in range(1,len(H)+1)]

@lru_cache(None)
def pcols(L):
    return tuple(d(x,L,y) for x,y in PAIRS)

def rows(C):
    """D_i rows. Order of columns is the 10 pairs, then 5 marks."""
    V = ZERO
    m = []
    for x in C:
        cols = pcols(q(x)) + tuple(d(V,b,x) for b in BASE)
        m.extend(zip(*cols))
        V = add(V,x)
    return m

def target(C):
    return list(zip(*(pcols(Q(C))+(ORIGIN,)*5)))

def profile(C):
    m = rows(C)
    r = rank(m)
    s = rank(m+target(C))
    return dict(rank=r,augmented=s,missing=s-r,both=(s==r))

def increments(C, baseline, after):
    if len(C)!=len(after):
        raise ValueError("need one reading per mark")
    prev = baseline
    for actual,own in zip(after,trace(C)):
        now = sub(actual,own)
        yield sub(now,prev)
        prev = now

def eliminate(a, rhs):
    """Return determinant and one solution, or None on inconsistency."""
    m = [[*map(F,r), F(x)] for r,x in zip(a,rhs,strict=True)]
    ncol = len(m[0])-1
    pivots = []
    det = F(1)
    for j in range(ncol):
        i = len(pivots)
        k = next((k for k in range(i,len(m)) if m[k][j]), None)
        if k is None:
            continue
        pivots.append(j)
        if k!=i:
            m[i],m[k] = m[k],m[i]
            det = -det
        z = m[i][j]
        det *= z
        m[i] = [x/z for x in m[i]]
        for k,row in enumerate(m):
            if k!=i and row[j]:
                m[k]=[x-y*row[j] for x,y in zip(row,m[i])]
    if any(row[-1] for row in m[len(pivots):]):
        return 0,None
    sol = [F(0)]*ncol
    for i,j in enumerate(pivots):
        sol[j] = m[i][-1]
    if len(pivots)!=ncol or len(m)!=ncol:
        det = None
    return det,tuple(sol)

def recover(C,baseline,after):
    m = rows(C)
    diff = tuple(increments(C,baseline,after))
    obs = sum(diff,())
    det,v = eliminate(m,obs)
    if v is None:
        raise ValueError("inconsistent with linear observations")
    result = dict(**profile(C),increments=diff,det=det)
    if result['both']:
        a = tuple(sum(u*w for u,w in zip(row,v)) for row in target(C))
        result.update(a=a,b=sub(vsum(*diff),a))
    if result['rank']==15:
        result['state15']=v
    return result

def ladder(area,L):
    """Use the unmodified Ladder Direct engine for the two-gap contraction."""
    idx = Index(area,n=4)
    v = [F(0)]*3
    for i,j in IJ:
        if L[i][j]:
            r = idx.response((1,3),AXES[i]+AXES[j])
            for k in D:
                v[k] -= F(L[i][j],2)*r[1+k]
    return tuple(v)

A = (S, add(B,neg(S)), neg(B))
C = (neg(T), add(T,neg(B)), B)
