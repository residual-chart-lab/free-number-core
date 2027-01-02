"""Recover a hidden sum from five readings in a single pass. See SUM.md.

Python 3.10+, standard library. Output order is (k32, k13, k21)
after the factor -2 in d(). Exact inputs only.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import (S, B, T, J, K, BASE, ZERO, ID, add, neg, scale, q, d,
                    read, state, require, by_probes, rho)

D = add(T, J, K)
C = (S, S, D, D)


def _spacing(L):
    if type(L) is not int or L < 1:
        raise ValueError("spacing must be a positive integer")


def _sub(u, v):
    return tuple(a-b for a, b in zip(u, v, strict=True))


def _curvatures(ys, L):
    _spacing(L)
    ys = tuple(tuple(v) for v in ys)
    if len(ys) != 5 or any(len(v) != 3 for v in ys):
        raise ValueError("five three-component readings required")
    if any(type(x) not in (int, F) for v in ys for x in v):
        raise TypeError("use int or Fraction components")

    def at(i, trace):
        return tuple(F(3, trace*L*L)*(a-2*b+c)
                     for a, b, c in zip(*ys[i:i+3]))

    return at(0, 2), at(2, 6)


def _decode(s, t):
    # s = d(U,I,S), t = d(U,I,D). One redundant component in t.
    if sum(t):
        raise ValueError("inconsistent D curvature")
    x, y, z = -s[2]/4, s[1]/2, s[0]/2
    p = t[0]/2 - x + y                  # b - c
    r = t[1]/2 - z + x                  # c - a
    c = (r-p)/3
    return ((c-r, x, y), (x, c+p, z), (y, z, c))


def recover(ys, L=1):
    """Return U at entry to the test. Read at 0,L,2L,3L,4L of S^(2L)D^(2L)."""
    s, t = _curvatures(ys, L)
    return _decode(s, _sub(t, d(scale(2*L, S), ID, D)))


def between(first, second, L=1):
    """Return the sum of all marks between the two tests, in one stream."""
    a, b = _curvatures(first, L)
    c, e = _curvatures(second, L)
    # The identical 2LS calibration offset cancels before decoding.
    delta = _decode(_sub(c, a), _sub(e, b))
    return add(delta, scale(-2*L, add(S, D)))


def sample(h, L=1):
    """Generate benchmark readings from h. No expansion of the two runs."""
    _spacing(L)
    h = tuple(h)
    u, _, w = state(h)
    ans = [read(h, w)]
    for a, b in ((L, 0), (2*L, 0), (2*L, L), (2*L, 2*L)):
        v = add(scale(a, S), scale(b, D))
        weight = add(w, scale(a, q(S)), scale(b, q(D)))
        ans.append(tuple(x+y+a*b*z for x, y, z in
                         zip(read(h, weight), d(u, weight, v), d(S, weight, D))))
    return tuple(ans)


def _minor():
    pairs = tuple(combinations(BASE, 2))
    rows = [list(map(F, row)) for l in BASE[:4]
            for row in zip(*(d(a, l, b) for a, b in pairs))][:10]
    det = F(1)
    for i in range(10):
        j = next((k for k in range(i, 10) if rows[k][i]), None)
        if j is None:
            return 0
        if j != i:
            rows[i], rows[j] = rows[j], rows[i]
            det = -det
        pivot = rows[i][i]
        det *= pivot
        for row in rows[i+1:]:
            t = row[i]/pivot
            for k in range(i, 10):
                row[k] -= t*rows[i][k]
    return det


def check():
    require(_minor() == 131072, "minor in rank lemma")
    hs = [()] + [(a,) for a in BASE] + list(product(BASE, repeat=2))
    hs.append((scale(F(2, 7), D), neg(S), J, B, add(K, T)))
    for h in hs:
        for L in (1, 2, 10**12):
            ys = sample(h, L)
            require(recover(ys, L) == add(*h), "sum recovery")
            if L <= 2:
                path = h
                for i, y in enumerate(ys):
                    require(read(path, state(path)[2]) == y, "direct history")
                    if L == 1:
                        require(by_probes(rho(path), state(path)[2]) == y, "ladder")
                    if i < 4:
                        path += (C[i],)*L

    h = hs[-1]
    for L in (1, 3):
        run = (S,)*(2*L) + (D,)*(2*L)
        for block in [(), (add(B, T),), (add(B, neg(T)),), (J, neg(J)), (K, T)]:
            before = sample(h, L)
            after = sample(h+run+block, L)
            require(between(before, after, L) == add(*block), "interval sum")

    # Equal interval sums can mask different external blocks.
    require(state((J, neg(J)))[2] != ZERO, "zero sum can change Q")
    return dict(minor=int(_minor()), sum_cases=3*len(hs), exact_expanded=2*len(hs),
                ladder_readings=5*len(hs), interval_cases=10, max_spacing=10**12)


if __name__ == "__main__":
    import json
    print(json.dumps(check(), indent=2))
