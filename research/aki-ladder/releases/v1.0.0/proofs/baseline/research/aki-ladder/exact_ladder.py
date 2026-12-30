"""Spin-by-depth table from direct quaternion profile ranks.

Run: python -IB exact_ladder.py 7
Python >=3.10, standard library. No conjectured rank law is used.

After complexification H_C = Mat(2,C) and V_C = sl(2,C). Use H=diag(1,-1),
E=e12, F=e21 with SO(3) weights 0,1,-1. A gap is I if empty, or H,E,F if
occupied. The matrices have integer entries, so ranks over Q suffice.
The full profile is equivariant. Its row spaces are nested by depth. In a
spin-s copy each weight -s,...,s occurs once, so successive differences of
nonnegative weight counts recover spin multiplicities, with no choice of
a basis inside isotypic spaces.
"""
from itertools import combinations, product
from math import gcd
import sys


def profiles(n, d):
    for support in combinations(range(n - 1), d):
        for probes in product("HEF", repeat=d):
            gaps = ["I"] * (n - 1)
            for j, p in zip(support, probes):
                gaps[j] = p
            yield gaps


def rows(gaps):
    """For each probe word return all nonnegative-weight output rows.

    Multiply X_n P_(n-1) ... X_2 P_1 X_1 on the rightmost column vector
    first. Each column path through the word has a single nonzero entry
    or vanishes. The input word ID is its base-3 encoding (H=0,E=1,F=2).
    """
    weight = gaps.count("E") - gaps.count("F")
    for start in (0, 1):
        # keys = standard 2-vector basis index, values = {word ID: coefficient}
        paths = [{}, {}]
        paths[start][0] = 1
        for probe in gaps + ["I"]:
            a, b = paths
            # Left multiply by H, E or F, recording the choice as a digit.
            c = {3*j: x for j, x in a.items()}
            c.update({3*j+1: x for j, x in b.items()})
            e = {3*j: -x for j, x in b.items()}
            e.update({3*j+2: x for j, x in a.items()})
            if probe == "I":
                paths = [c, e]
            elif probe == "H":
                paths = [c, {j: -x for j, x in e.items()}]
            elif probe == "E":
                paths = [e, {}]
            else:
                paths = [{}, c]
        for end, row in enumerate(paths):
            w = start - end - weight
            if w >= 0 and row:
                yield w, row


def insert(pivots, row):
    """Fraction-free row echelon step. Only nonzero row scalings over Q."""
    while row:
        j = min(row)
        basis = pivots.get(j)
        if basis is None:
            pivots[j] = row
            return
        a, b = row[j], basis[j]
        g = gcd(a, b)
        a, b = a // g, b // g
        if b != 1:
            row = {i: v*b for i, v in row.items()}
        for i, v in basis.items():
            x = row.get(i, 0) - a*v
            if x:
                row[i] = x
            else:
                row.pop(i, None)
        if row:
            g = gcd(*row.values())
            if g > 1:
                row = {i: v//g for i, v in row.items()}


def table(n):
    """Rows d=0,...,n-1, columns spin 0,...,n. d=0 is compression."""
    pivots = [{} for _ in range(n+1)]
    out = []
    for d in range(n):
        old = list(map(len, pivots))
        for gaps in profiles(n, d):
            for w, row in rows(gaps):
                insert(pivots[w], row)
        delta = [len(p)-r for p, r in zip(pivots, old)] + [0]
        mult = [a-b for a, b in zip(delta, delta[1:])]
        if min(mult) < 0:
            raise ValueError("negative spin multiplicity")
        out.append(mult)
    if sum((2*s+1)*m for row in out for s, m in enumerate(row)) != 3**n:
        raise ValueError("profile does not have full rank")
    return out


if __name__ == "__main__":
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for n in range(1, top+1):
        print(f"n={n}, columns V0...V{n} | rank gain")
        for d, row in enumerate(table(n)):
            print(f"d={d}", *row, "|", sum((2*s+1)*m for s, m in enumerate(row)))
