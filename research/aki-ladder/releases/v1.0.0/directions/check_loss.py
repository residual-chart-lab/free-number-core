"""Recompute left nullspaces over Q. Check all 1- and 2-trial losses, n=1..6."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import gcd
from verify61 import SEVEN, NINE, column, alternating, dot, primitive, require


def schedule(n):
    # The second entry predicts which suffix weights are nonzero.
    if n == 1:
        return [('', True)]
    if n % 2 == 0:
        return [(p+s, active) for s, active in schedule(n-1) for p in 'ijk']
    return [(p+s, active and p in ('ii','ij','ik','ji','js','jj','jk'))
            for t, (s, active) in enumerate(schedule(n-2))
            for p in (SEVEN if t == 0 else NINE)]


def echelon(data):
    """Integer row operations, dividing out common factors. Return pivots and rows."""
    basis = {}
    for values in data:
        v = list(values)
        for k in range(len(v)):
            if not v[k]:
                continue
            if k not in basis:
                basis[k] = v
                break
            b = basis[k]
            a, d = v[k], b[k]
            tail = [d*x-a*y for x, y in zip(v[k+1:], b[k+1:])]
            g = gcd(*tail)
            if not g:
                break
            v[k] = 0
            v[k+1:] = tail if g == 1 else [x//g for x in tail]
    return basis


def left_kernel(words, probes):
    # Each input word gives one column, with four rows for each trial.
    cols = [[x for p in probes for x in column(w, p)] for w in words]
    pivots = echelon(cols)
    require(len(pivots) == len(words), 'rank loss before deletion')
    m = 4*len(probes)
    checks = []
    for f in sorted(set(range(m))-pivots.keys()):
        v = [0]*m
        v[f] = 1
        for k in sorted(pivots, reverse=True):
            row = pivots[k]
            v[k] = Fraction(-dot(v[k+1:], row[k+1:]), row[k])
        z = primitive(v)
        require(all(dot(z, a) == 0 for a in cols), 'not a relation')
        checks.append(z)
    return checks


def check_family(n):
    x, y = alternating(n)
    m = n//2
    if n % 2:
        expected = [(0,0,(-4)**m,0), (0,0,0,(-4)**m)]
    else:
        b = 2*(-4)**(m-1)
        expected = [(0,b,0,0), (b,0,0,0)]
    for terms, target in zip((x,y), expected):
        for p in product('ijk', repeat=n-1):
            result = [0]*4
            for w, c in terms.items():
                result = [u+c*v for u,v in zip(result, column(w,p))]
            want = target if all(t == 'i' for t in p) else (0,)*4
            require(tuple(result) == want, (n, p, result, want))


def check(n):
    plan = schedule(n)
    probes = [p for p,_ in plan]
    active = (4*6**((n-1)//2)+1)//5 * (1 if n%2 else 3)
    require(sum(on for _,on in plan) == active, 'active count')
    words = [''.join(w) for w in product('ijk', repeat=n)]
    checks = left_kernel(words, probes)
    require(len(checks) == (1 if n%2 else 3), 'relation count')
    if n == 3:
        # Real part of each left product g*F. Imaginary entries change sign.
        g = [1,1,0,0, 0,0,0,1, 0,0,0,1, 0,0,1,-1, 0,0,0,0, 0,0,0,0, 1,0,0,0]
        require(all(dot(g, [x for p in probes for x in column(w,p)]) == 0 for w in words),
                'seven-pair weight relation')
    counts = []
    for size in (1, 2):
        losses = Counter()
        for erased in combinations(range(len(plan)), size):
            sub = [[r[4*t+j] for t in erased for j in range(4)] for r in checks]
            rank = len(echelon(sub))
            labels = {probes[t][:1] for t in erased if plan[t][1]}
            predicted = int(bool(labels)) if n%2 else (0,2,3)[len(labels)]
            require(rank == predicted, (n, erased, rank, predicted))
            losses[4*size-rank] += 1
        counts.append(dict(sorted(losses.items())))
    check_family(n)
    print(f'n={n} rank={len(words)} trials={len(probes)} active={active}',
          'loss:count for 1 and 2 erasures', *counts, flush=True)


if __name__ == '__main__':
    for n in range(1, 7):
        check(n)
