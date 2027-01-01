"""HARIGANE 15. Exact finite checks for the conditional adaptive lower bound.
Standard library, Python 3.10+. This file writes no data.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from silver import S, J, T, K, BASE, add, scale, q, pcols, rank, require, rows

TRIPLE = (S, J, add(S, J))
Q1, Q2, Q3 = map(q, TRIPLE)
Z = (0,)*5


def apply(m, x):
    return tuple(sum(a*b for a, b in zip(row, x, strict=True)) for row in m)


def Bcol(r, L):
    return apply(zip(*pcols(L)), r)


def baseline(h):
    L = add(*(scale(a, X) for a, X in zip(h[10:], BASE, strict=True)))
    return Bcol(h[:10], L)


def area(a, b, c, t):
    return tuple(F(x, 4) for x in (b, -2*a, 2*t, c, 0, 2*t, -c, -2*c, 4*t, -2*a))


def determinant(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def check_polynomial():
    m = [row[:10] for row in rows(TRIPLE)]
    require(rank(m) == 9, "first three area blocks")
    require(rank([sum(x, ()) for x in (Q1, Q2, T, K, Q3)]) == 5, "quotient basis")
    require(any(area(0, 0, 0, 1)), "nonzero line")
    # A polynomial of degree at most three in each variable is determined
    # by a 4x4x4x4 grid. All four arguments here are independent.
    count = 0
    for a, b, c, t in product(range(4), repeat=4):
        r = area(a, b, c, t)
        require(apply(m, r) == (0,)*6+(a, b, c), "first three readings")
        cols = tuple(Bcol(r, L) for L in (T, K, Q3))
        require(cols == ((2*t, c, b), (b, a, 2*t), (a, b, c)), "columns")
        g = -4*b*t*t+4*a*c*t-b*(a*a-b*b+c*c)
        require(determinant(cols) == g, "determinant polynomial")
        if (a, b, c) == (1, 0, 1):
            require(g == 4*t, "simple root")
        count += 1
    return count


def collision(last, base, shift, label):
    m = rows(TRIPLE+(last,))
    other = tuple(a+b for a, b in zip(base, shift, strict=True))
    require(base != other, "different states")
    require(baseline(base) == baseline(other) == (0, 0, 0), "base Y")
    v = apply(m, base)
    require(v == apply(m, other), "same four observations")
    require(v[:6] == (0,)*6, "correct zero branch")
    pure = rank([row[:10] for row in m])
    # The last three extra rows annihilate exactly span(q1,q2) in Q-space.
    extra = [tuple(int(j == i) for j in range(15)) for i in (12, 13, 14)]
    full = rank(m+extra)
    actual = "pure" if pure < 10 else "intersect" if full < 15 else "complement"
    require(label == actual, "wrong class")
    return dict(branch=label, third=v[6:9], fourth=v[9:], pure=pure, augmented=full)


def run():
    n = check_polynomial()
    r = area(1, 0, 1, 0)+Z
    checks = [
        collision(T, r, area(0, 0, 0, 1)+Z, "pure"),
        collision(add(T, J), r,
                  (0, 0, -2, 0, 0, -2, 0, 0, -4, 0, -1, 1, 0, 0, 0),
                  "intersect"),
        collision(add(S, K), area(5, 2, 4, 2)+Z,
                  (-F(1, 2), 1, -3, 1, 0, -2, 0, 1, -3, 1, 0, 1, 1, 0, 0),
                  "complement"),
    ]
    return dict(grid=n, collisions=checks)


if __name__ == "__main__":
    from json import dumps
    print(dumps(run(), default=str, indent=2))
