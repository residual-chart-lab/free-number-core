"""Finite audit of the real Aki ladder: no project imports, tables or data.

Python 3.10+. Run python -IB path_audit.py 6 (> report.json if desired).
All tests use integer and rational arithmetic. Any failed check raises even on -O.
"""

from fractions import Fraction
from functools import reduce
from itertools import combinations, product
from math import comb, gcd, prod
from operator import xor
import json
import sys


def check(ok, detail):
    if not ok:
        raise ArithmeticError(detail)


# Real units indexed by the two-bit labels 0=1, 1=i, 2=j, 3=k.
# SIGN[a][b] * unit(a XOR b) is unit(a)*unit(b).
SIGN = ((1, 1, 1, 1),
        (1,-1, 1,-1),
        (1,-1,-1, 1),
        (1, 1,-1,-1))


def multiply(w, gaps):
    """Multiply an actual reversed word with a basis probe at every gap."""
    q, sign = w[0], 1
    for b, a in zip(gaps, w[1:]):
        sign *= SIGN[b][q]
        q ^= b
        sign *= SIGN[a][q]
        q ^= a
    return q, sign


def observations(n, words, grade, subsets):
    """Construct signed rows. Separately check the path-character identity."""
    empty = (0,)*(n-1)
    routes = []
    for w in words:
        g, sign = multiply(w, empty)
        check(g == grade, 'input grade')
        path = []
        for x in w[:-1]:
            path.append((path[-1] if path else 0) ^ x)
        routes.append((tuple(path), sign))
    out = {I: [] for I in subsets}
    for probes in product(range(4), repeat=n-1):
        I = tuple(t for t in range(1, n) if probes[t-1])
        row = []
        # Factor the probes to the far right. A noncommuting crossing costs -1.
        q, psign = multiply((0,)*n, probes)
        prefactor = psign*SIGN[grade][q]
        for w, (path, bare) in zip(words, routes):
            result, signed = multiply(w, probes)
            flips = sum(bool(y) and y != x for y,x in
                        ((path[t-1],probes[t-1]) for t in I))
            check((grade^q, prefactor*bare*(-1)**flips) == (result,signed),
                  ('Hamilton / character',w,probes))
            row.append(signed)
        out[I].append(row)
    return out, [path for path, _ in routes]


def extend(basis, rows):
    """Fraction-free echelon with pivots recorded in order of discovery."""
    for x in rows:
        for p, b in basis:
            if x[p]:
                div = gcd(x[p], b[p])
                alpha, beta = b[p]//div, x[p]//div
                x = [alpha*u-beta*v for u,v in zip(x,b)]
        if not any(x):
            continue
        p = next(i for i,t in enumerate(x) if t)
        if abs(x[p]) != 1:
            g = gcd(*x)
            if g != 1:
                x = [v//g for v in x]
        basis.append((p,x))
    return len(basis)


def duals(basis):
    """Integral multiples of the dual basis, using only earlier pivot columns."""
    for j,(p,row) in enumerate(basis):
        v = {p:1}
        for i in range(j-1,-1,-1):
            col,prev = basis[i]
            rem = sum(prev[k]*w for k,w in v.items())
            if rem:
                a = prev[col]//gcd(prev[col],rem)
                if a != 1:
                    v = {k:a*w for k,w in v.items()}
                v[col] = -(rem*a)//prev[col]
        yield row, v, row[p]*v[p]


def minus_square(words):
    """-D_z^2 on real tensors, D_z i=j, D_z j=-i, D_z k=0."""
    lookup = {w:i for i,w in enumerate(words)}
    operator = []
    for index, w in enumerate(words):
        active = [r for r,b in enumerate(w) if b!=3]
        terms = [(index, len(active))]
        for a,b in combinations(active,2):
            z = list(w)
            z[a] ^= 3
            z[b] ^= 3
            terms.append((lookup[tuple(z)], -2 if w[a]==w[b] else 2))
        operator.append(terms)
    return operator


def spectrum(n, words, basis, labels, moments):
    """Accumulate real power traces of each support increment, grade by grade."""
    K = minus_square(words)
    for label,(x,dual,den) in zip(labels,duals(basis)):
        moments[label][0] += 1
        for h in range(1,n+1):
            x = [sum(x[k]*v for k,v in row) for row in K]
            moments[label][h] += Fraction(sum(x[k]*v for k,v in dual.items()),den)


def spins_from_traces(traces):
    """Project onto each real eigenvalue r^2 by Lagrange interpolation."""
    weights = []
    for r in range(len(traces)):
        coeff, den = [1], 1 if r==0 else 2
        for j in range(len(traces)):
            if j==r:
                continue
            den *= r*r-j*j
            coeff = [u-j*j*v for u,v in zip([0]+coeff,coeff+[0])]
        s = sum(a*b for a,b in zip(traces,coeff))/den
        check(s.denominator==1 and s>=0, ('bad weight',s))
        weights.append(int(s))
    ans = [u-v for u,v in zip(weights,weights[1:]+[0])]
    check(min(ans)>=0, ('bad spin',ans))
    return ans


def audit_one_grade(n, words, g, subsets, ranks, moments, exact):
    obs, paths = observations(n, words, g, subsets)
    basis, labels = [], []
    for depth in range(n):
        lower = basis.copy()
        same = []
        for I in subsets:
            if len(I)!=depth:
                continue
            allowed = set(I)
            joint_rows = (x for J in subsets if allowed.issuperset(J) for x in obs[J])
            joint = extend([], joint_rows)
            projected = {tuple(p[t-1] for t in I) for p in paths}
            check(joint==len(projected), ('path projection',n,g,I))
            single = extend([],obs[I])
            extend(same,obs[I])
            gain = extend(lower.copy(),obs[I])-len(lower)
            before = len(basis)
            extend(basis,obs[I])
            check(len(basis)-before==gain, ('supports do not split',n,g,I))
            labels.extend([I]*gain)
            for i,count in enumerate((single,joint,gain)):
                ranks[I][i] += count
        check(len(same)==len(basis), ('exact depth vs through depth',n,g,depth))
        exact[depth] += len(same)
    check(len(basis)==len(words)==len(labels), ('final injectivity',n,g))
    spectrum(n,words,basis,labels,moments)


# These are ONLY comparison targets, never inputs to the rank/spin engine.
def lengths(n, cuts):
    points = [0,*sorted(cuts),n]
    return [b-a for a,b in zip(points,points[1:])]


def claimed_I(n, I):
    blocks = lengths(n,I)
    h = sum(k>1 for k in blocks)
    joint = prod(4 if k>1 else 3 for k in blocks)
    single = 4*3**len(I) if h else 3**n
    joins = lengths(n,set(range(1,n))-set(I))
    spins = [0]*(n+1)
    if len(joins)==1:
        spins[n]=1
    else:
        # Integer coupling of the two end factors followed by the interior.
        for s in range(abs(joins[0]-joins[-1]),joins[0]+joins[-1]):
            spins[s]=1
        for t in joins[1:-1]:
            new = [0]*(n+1)
            for s,c in enumerate(spins):
                if c:
                    for k in range(abs(s-(t-1)),s+t):
                        new[k] += c
            spins = new
    return single, joint, spins


def claimed_A(n, depth, s):
    m = n-depth
    if m==1:
        return int(s==n)
    def w(r,L):
        if not 0<=r<=L or (L-r)%2:
            return 0
        a,b = (L+r)//2,(L-r)//2
        return Fraction(r+1,a+1)*comb(m-1+a,a)*comb(m-2+b,b)
    return sum(comb(m-2,j)*(w(s,depth-j)+w(s-1,depth-j))
               for j in range(min(m-2,depth)+1))


def audit(n):
    subsets = [I for d in range(n) for I in combinations(range(1,n),d)]
    ranks = {I:[0,0,0] for I in subsets}
    moments = {I:[Fraction(0)]*(n+1) for I in subsets}
    exact = [0]*n
    buckets = [[] for _ in range(4)]
    for w in product((1,2,3),repeat=n):
        buckets[reduce(xor,w)].append(w)
    for g,words in enumerate(buckets):
        if words:
            audit_one_grade(n,words,g,subsets,ranks,moments,exact)
    records = []
    layers = [[0]*(n+1) for _ in range(n)]
    for I in subsets:
        single,joint,gain = ranks[I]
        spins = spins_from_traces(moments[I])
        check((single,joint,spins)==claimed_I(n,I), ('rank or spin',n,I))
        check(gain==sum((2*s+1)*c for s,c in enumerate(spins)),('dimension',n,I))
        for s,c in enumerate(spins):
            layers[len(I)][s] += c
        records.append(dict(I=I,rank_R=single,rank_joint=joint,
                            dim_N=3**n-joint,increment=gain,spins=spins))
    for d,row in enumerate(layers):
        for s,c in enumerate(row):
            check(c==claimed_A(n,d,s),('Theorem A',n,d,s))
    return dict(n=n, checked_entries=3**n*4**(n-1),
                bucket_sizes=list(map(len,buckets)), exact_and_through=exact,
                layer_dims=[x-y for x,y in zip(exact,[0]+exact)],
                layer_spins=layers, by_support=records)


if __name__ == '__main__':
    limit = int(sys.argv[1]) if len(sys.argv)>1 else 5
    if limit<1:
        raise ValueError('length must be positive')
    results = []
    for degree in range(1,limit+1):
        results.append(audit(degree))
        print('PASS n =',degree,'layers',results[-1]['layer_dims'],file=sys.stderr)
    print(json.dumps(results, indent=2))
