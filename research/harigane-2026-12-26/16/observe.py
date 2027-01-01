"""Exact differential witnesses. A word is a tensor of i,j,k in original order.
The reader implements Hamilton multiplication directly. No ladder import.
Inputs and outputs are rational. JSON stores fractions as strings.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb

AXES = 'ijk'
UNITS = '1ijk'
ZERO = (0,0,0,0)


def clean(terms):
    out = defaultdict(F)
    for w,c in terms:
        if not w or not set(w) <= set(AXES):
            raise ValueError('expected nonempty i,j,k words')
        if not isinstance(c,(int,F)):
            raise TypeError('use int or Fraction')
        out[w] += c
    return {w:c for w,c in sorted(out.items()) if c}


def tensor(*parts):
    t = {'':1}
    for u in parts:
        t = clean((w+v,a*b) for w,a in t.items() for v,b in u.items())
    return t


def left(x,q):
    a,b,c,d = q
    return {'i':(-b,a,-d,c),'j':(-c,d,a,-b),'k':(-d,-c,b,a)}[x]


def response(t, gaps=(), probes=''):
    """Full four real components. No projection or normalization."""
    if len(gaps)!=len(probes) or tuple(sorted(set(gaps)))!=tuple(gaps):
        raise ValueError('use increasing distinct gaps and one axis per gap')
    if not set(probes)<=set(AXES):
        raise ValueError('invalid probe')
    insert = dict(zip(gaps,probes))
    out = ZERO
    for w,c in t.items():
        if any(g<=0 or g>=len(w) for g in gaps):
            raise ValueError('invalid gap')
        q = (c,0,0,0)
        for r,x in enumerate(w,1):
            q = left(x,q)
            if r in insert:
                q = left(insert[r],q)
        out = tuple(a+b for a,b in zip(out,q))
    return out


def through(n,d):
    return sum(comb(n-1,k)*3**k for k in range(d+1))


def supports(I,d):
    return [J for k in range(d+1) for J in combinations(I,k)]


def certificate(name, n, terms, allowed=None, depth=None, selected=None, budget=None):
    """Measurements on the same frozen difference. Report global and local bounds.
    A 'complete' flag refers only to the tests actually covered by this scope.
    """
    G = tuple(range(1,n))
    I = G if allowed is None else tuple(allowed)
    if n<1 or I!=tuple(sorted(set(I))) or not set(I)<=set(G):
        raise ValueError('invalid scope')
    if depth is None:
        depth = len(I)
    if not 0<=depth<=len(I) or (budget is not None and budget<0):
        raise ValueError('invalid depth or budget')
    frozen = clean(terms)
    if any(len(w)!=n for w in frozen):
        raise ValueError('wrong tensor length')
    plan = supports(I,depth) if selected is None else [tuple(j) for j in selected]
    if any(not set(j)<=set(I) or len(j)>depth for j in plan) or len(set(plan))!=len(plan):
        raise ValueError('invalid support list')
    rows, seen, hits = [], set(), []
    for j in plan:
        for x in product(AXES,repeat=len(j)):
            if budget is not None and len(rows)>=budget:
                break
            q = response(frozen,j,x)
            row = {'J':j,'x':''.join(x),'q':[str(v) for v in q]}
            rows.append(row)
            seen.add((j,x))
            if any(q):
                hits.append(row)

    def verdict(scope):
        hit = min(hits,key=lambda r:len(r['J']),default=None)
        top = len(scope) if hit is None else len(hit['J'])-1
        complete = all((j,x) in seen for j in supports(scope,top)
                       for x in product(AXES,repeat=len(j)))
        if hit is None:
            status = 'zero_on_scope' if complete else 'undetected'
            return dict(status=status)
        return dict(status='exact_depth' if complete else 'upper_bound',
                    d=len(hit['J']),witness=hit,all_shallower=complete)

    return dict(name=name,n=n,I=I,tensor={w:str(v) for w,v in frozen.items()},
                nominal_budget=budget,planned=plan,actual=len(rows),
                full_through_cost=through(n,depth),global_test=verdict(G),
                allowed_test=verdict(I),data=rows)


def noisy_nonzero(measured, eps):
    """Euclidean norm; eps bounds the total error on the difference vector."""
    if eps<0:
        raise ValueError('negative error bound')
    return 'nonzero_witness' if sum(x*x for x in measured)>eps*eps else 'unresolved'
