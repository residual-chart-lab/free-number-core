"""HARIGANE 17. Exhaustive two-message port tests. Standard library only."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb


SIGNS = (-1, 1)
CELLS = tuple(product(SIGNS, repeat=2))  # (assigned d, expected t)
PASS = (True,) * 4


def bits(table, sigma, calibrated):
    """Natural if d=t. Else swap the message, or clamp the known wrong sign."""
    wire, host = table
    result = []
    for d, t in CELLS:
        tau = sigma * t if calibrated and t != d else wire[t]
        result.append(host[d, tau] == t)
    return tuple(result)


def routed(table, eta):
    wire, host = table
    return all(wire[d] == eta * d for d in SIGNS) and all(
        host[d, tau] == eta * tau for d, tau in CELLS
    )


def exhaustive():
    """Do not assume the HARIGANE 16 receiver in the port theorem."""
    for sigma in SIGNS:
        counts = [Counter(), Counter()]
        for values in product(SIGNS, repeat=6):
            wire = dict(zip(SIGNS, values[:2]))
            host = dict(zip(CELLS, values[2:]))
            table = wire, host
            swap = bits(table, sigma, False)
            clamp = bits(table, sigma, True)
            assert all(swap) == any(routed(table, eta) for eta in SIGNS)
            assert all(clamp) == routed(table, sigma)
            for count, result in zip(counts, (swap, clamp)):
                count[result] += 1
        for count in counts:
            assert sum(count.values()) == 64 and len(count) == 16
            assert max(sum(b) for b in count if b != PASS) == 3
            for i in range(4):
                assert count[tuple(j != i for j in range(4))] > 0
        assert [count[PASS] for count in counts] == [2, 1]
        # Direct instruction via a bypass passes both natural tests.
        bypass = ({d: 1 for d in SIGNS}, {(d, m): d for d, m in CELLS})
        for calibrated in (True, False):
            assert bits(bypass, sigma, calibrated) == (True, False, False, True)
        # A reversed code and reversed decoder pass only the anonymous test.
        reverse = ({d: -sigma * d for d in SIGNS},
                   {(d, m): -sigma * m for d, m in CELLS})
        assert bits(reverse, sigma, False) == PASS
        assert not all(bits(reverse, sigma, True))
    return 128


def populations(n=4):
    """All multisets of n people, each with one of 16 pass/fail profiles."""
    by_totals = defaultdict(set)
    tested = 0
    for group in combinations_with_replacement(product((0, 1), repeat=4), n):
        totals = tuple(map(sum, zip(*group)))
        by_totals[totals].add(sum(all(row) for row in group))
        tested += 1
    assert len(by_totals) == (n + 1) ** 4
    for totals, feasible in by_totals.items():
        lo, hi = max(0, sum(totals) - 3 * n), min(totals)
        assert min(feasible) == lo and max(feasible) == hi
    assert tested == comb(n + 15, 15)
    return tested


def selection():
    """Selection can keep every success and discard every failure."""
    for profiles, cap in (
        (((True, False), (False, True)), Fraction(1, 2)),
        ((row for row in product((False, True), repeat=4) if row != PASS),
         Fraction(3, 4)),
    ):
        best = Fraction()
        for profile in profiles:
            for keep in product((False, True), repeat=len(profile)):
                hits = sum(a and b for a, b in zip(profile, keep))
                rate = Fraction(hits, len(profile))
                assert rate <= cap
                if sum(keep) and hits == sum(keep):
                    best = max(rate, best)
        assert best == cap


# Independent integer matrix calculation of section 4.  Use L = X^2,
# since subtracting a scalar identity contributes zero for commuting S, B.
S = ((1, 0, 0), (0, -1, 0), (0, 0, 0))
B = ((1, 0, 0), (0, 1, 0), (0, 0, -2))
T = ((0, 1, 0), (1, 0, 0), (0, 0, 0))


def add(a, b, sign=1):
    return tuple(tuple(x + sign * y for x, y in zip(u, v))
                 for u, v in zip(a, b))


def multiply(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col))
                       for col in zip(*b)) for row in a)


def harigane16():
    observed = Counter()
    for sigma, d, t in product(SIGNS, repeat=3):
        tau = sigma * t
        x = add(B, T, tau)
        l = multiply(x, x)
        z = add(multiply(multiply(S, l), B), multiply(multiply(B, l), S), -1)
        reply = tuple(-2 * sigma * z[i][j] for i, j in ((2, 1), (0, 2), (1, 0)))
        assert reply == (0, 0, 8 * t)
        if t == d:
            observed[d, tau] += 1
    assert observed == Counter(CELLS)
    return 8


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so the checks execute.")
    systems = exhaustive()
    groups = populations()
    selection()
    trials = harigane16()
    print(f"PASS port | {systems} signed cases | 16 profiles per test | "
          f"{groups} populations | selection 1/2, 3/4 | {trials} matrix responses")
