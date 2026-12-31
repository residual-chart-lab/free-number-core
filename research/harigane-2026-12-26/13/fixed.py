"""Exact fixed 5+3 protocol. Python 3.10+, standard library. No file writes."""
from itertools import combinations
from functools import lru_cache
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import context as c
from bridge import BASE, S, B, T, J, K, ZERO, add, neg, scale, d, by_probes
from replay import invert, reconstruct

X, Z = add(J, K), neg(S)
R, L = add(T, neg(K)), B
# (sum, Q); all three partners have zero order tensor.
OPEN = ((X, R), (Z, L), (add(X, Z), ZERO))
CLOSED = tuple(c.triple(a) for a in c.X5)


def rows(v, weight):
    return tuple(zip(*(d(e, weight, v) for e in BASE)))


def proof():
    # The first two readings minus the third remove the unknown shared weight.
    n = tuple(tuple(a+b for a,b in zip(p,q))
              for p,q in zip(rows(X,R), rows(Z,L)))
    c.check(n == ((-2,2,2,0,-2), (-2,-2,-2,0,-2), (-2,2,2,0,0)), 'kernel')
    determinants = []
    for t in range(7):
        w = add(T, neg(B), scale(t, J))
        cols = [d(w,e,X) + d(w,e,Z) for e in BASE]
        cols.append(d(w,R,X) + d(w,L,Z))
        value, _ = invert(list(zip(*cols)))
        c.check(value == -128*(4+t*t)**2*(8+t*t), 'determinant identity')
        determinants.append(int(value))
    return determinants


@lru_cache(maxsize=32)
def minor(m):
    for subset in combinations(range(9),5):
        block = [m[i] for i in subset]
        if c.rank(block) == 5:
            return subset, invert(block)[1]
    raise ArithmeticError('all minors vanished')


def solve(baseline, five, three, inv):
    """Only the baseline and eight measured triples enter the decoder."""
    rhs = sum((c.lin((1,v),(-1,baseline)) for v in five), ())
    coords = reconstruct(rhs, inv)
    rho, q = c.order(coords[:10]), c.matrix(coords[10:])
    c.check(by_probes(rho, q) == baseline, 'base consistency')
    m, y = [], []
    for (v, r), obs in zip(OPEN, three, strict=True):
        weight = add(q,r)
        m.extend(rows(v,weight))
        y.extend(c.lin((1,obs),(-1,by_probes(rho,weight))))
    # Pick equations after reading Q. No new partner is chosen or queried.
    subset, inverse = minor(tuple(m))
    u = reconstruct([y[i] for i in subset], inverse)
    c.check(all(sum(a*b for a,b in zip(row,u)) == b0
                for row,b0 in zip(m,y)), 'tail consistency')
    return c.matrix(u), rho, q


def run():
    determinants = proof()
    inv = invert([row for h in CLOSED for row in c.joint_rows(h)])[1]
    closed = tuple(map(c.stats, CLOSED))
    cases = [c.stats(h) for h in ((), (S,), (B,J,T,K), c.loop(S), c.loop(T), *CLOSED)]
    for j in range(10):
        rho = c.order(tuple(int(j == k) for k in range(10)))
        for u in BASE:
            # Include an entire zero block for each possible fixed arm.
            for q in (neg(R), neg(L), ZERO, add(S,B,T,J,K)):
                cases.append((u, rho, q))
    for state in cases:
        _,rho,q = state
        baseline = by_probes(rho,q)
        def sense(partner):
            _, area, weight = c.join(state,partner)
            return by_probes(area,weight)
        five = [sense(k) for k in closed]
        three = [sense((v,{},r)) for v,r in OPEN]
        c.check(solve(baseline,five,three,inv) == state, '5+3 recovery')
    print('PASS fixed: determinant at 0..6 =', determinants)
    print('PASS fixed: baseline + 5 closed + 3 open,',len(cases),'states recovered.')


if __name__ == '__main__':
    run()
