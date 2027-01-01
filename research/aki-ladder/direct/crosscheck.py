"""Independent finite cross-checks. Run with python -IB crosscheck.py.

The oracles multiply the expanded words in the original order using a signed
unit table or real 4x4 matrices. Only the small cases enumerate placements.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point import Index, h_blocks, normal, zero_ternary
from ordinal import Ordinal


# ±1, ±2, ±3, ±4 encode the signed units 1, i, j, k.
TABLE = ((1, 2, 3, 4), (2, -1, 4, -3), (3, -4, -1, 2), (4, 3, -2, -1))


def basis_word(word, probes):
    p = 1
    for pos, letter in enumerate(word, 1):
        for symbol in letter + probes.get(pos, ""):
            p = TABLE["1ijk".index(symbol)][abs(p) - 1] * (1 if p > 0 else -1)
    return p


def basis_response(terms, gaps, axes):
    probes = dict(zip(gaps, axes))
    result = [0] * 4
    for word, coeff in terms:
        p = basis_word(word, probes)
        result[abs(p) - 1] += coeff if p > 0 else -coeff
    return tuple(result)


def prefix_regression():
    # The first two gaps have a depth-two solution. It must count as zero
    # when unranking the global depth-one solutions by prefix bisection.
    terms = {"iiii": 1, "ijij": 1, "jjjj": -1, "jiji": -1}
    index = Index(terms)
    order = Ordinal(index)
    for gaps in [(), (1,), (2,)]:
        assert all(not any(basis_response(terms.items(), gaps, axes))
                   for axes in product("ijk", repeat=len(gaps)))
        assert index.witness(gaps) is None
    assert basis_response(terms.items(), (1, 2), "ii") == (-4, 0, 0, 0)
    assert basis_response(terms.items(), (3,), "i") == (0, 4, 0, 0)
    assert order.count([(1, 2)]) == (2, 1)
    assert order.count() == (1, 1)
    assert order.locate(1, [(1, 2)])["witness"]["q"] == (-4, 0, 0, 0)
    witness = order.locate(1)["witness"]
    assert (witness["I"], witness["axes"], witness["q"]) == ((3,), "i", (0, 4, 0, 0))
    assert index.locate()["witness"] == witness
    print("Ordinal prefix regression passed (depth 2 in prefix, depth 1 at gap 3)")


def split(word, rng):
    """Vary block boundaries, including those of duplicate input words."""
    parts = []
    i = 0
    while i < len(word):
        motif = word[i:i + rng.randrange(1, 3)]
        k = 1
        while word.startswith(motif, i + k * len(motif)) and rng.random() < .8:
            k += 1
        parts.append((motif, k))
        i += k * len(motif)
    return parts


def cancellation_cases(n, rng):
    # Binary characters force cancellations. Alternating disjoint pairs of
    # colours ensure each adjacent change encodes a valid pure unit.
    m = rng.randrange(1, min(5, n + 1))
    forms = [rng.randrange(1 << m) for _ in range(n - 1)]
    goal = rng.randrange(1, 1 << m)
    terms = []
    for x in range(1 << m):
        colours = [0]
        for i, v in enumerate(forms):
            pair = (0, 3) if i % 2 else (1, 2)
            colours.append(pair[(x & v).bit_count() % 2])
        colours.append(n % 2)
        word = "".join("1ijk"[a ^ b] for a, b in zip(colours, colours[1:]))
        sign = 1 if basis_word(word, {}) > 0 else -1
        terms.append((split(word, rng), sign * (-1) ** (x & goal).bit_count()))
    return terms


def check_small(n, terms, rng, stats):
    index = Index(terms, n=n)
    order = Ordinal(index)
    expanded = [("".join(m * k for m, k in parts), c) for parts, c in terms]
    allowed = tuple(i for i in range(1, n) if rng.random() <= .79)
    scope = tuple((i, i) for i in reversed(allowed))
    shortest = []
    for depth in range(len(allowed) + 1):
        layer = []
        for gaps in sorted(combinations(allowed, depth), key=lambda g: g[::-1]):
            first = None
            energy = 0
            for axes in product("ijk", repeat=depth):
                q = basis_response(expanded, gaps, axes)
                assert index.response(gaps, axes) == q, (n, terms, gaps, axes)
                energy += sum(x * x for x in q)
                if first is None and any(q):
                    first = ("".join(axes), q)
                stats["trials"] += 1
            w = index.witness(gaps)
            assert index.energy([(i, i) for i in gaps])["E"] == energy
            assert (w and (w["axes"], w["q"])) == first
            if energy:
                layer.append((gaps, energy))
            stats["supports"] += 1
        if layer and not shortest:
            shortest = layer
    if not shortest:
        assert order.count(scope) == (None, 0)
        assert index.locate(scope)["status"] == "zero_on_scope"
        assert order.locate(scope=scope)["status"] == "zero_on_scope"
        return "zero"

    d = len(shortest[0][0])
    assert order.count(scope) == (d, len(shortest))
    total = sum(e for _, e in shortest)
    start = 0
    for k, (gaps, energy) in enumerate(shortest, 1):
        ranked = order.locate(k, scope)
        assert ranked["witness"]["I"] == gaps
        for ticket in (F(start, total), F(2 * start + energy, 2 * total)):
            hit = index.locate(scope, ticket=ticket)
            assert hit["d"] == d and hit["layer_energy"] == total
            assert hit["witness"] == ranked["witness"]
            assert hit["support_energy"] == energy
            assert hit["ticket_interval"] == (F(start, total), F(start + energy, total))
        start += energy
    return f"d{d}"


def enumerate_small():
    rng = Random(392)
    stats, depths = Counter(), Counter()
    for n in range(1, 8):
        for _ in range(45 if n < 6 else 8):
            terms = cancellation_cases(n, rng)
            depths[check_small(n, terms, rng, stats)] += 1
        for _ in range(10 if n < 6 else 4):
            terms = [(split("".join(rng.choices("ijk", k=n)), rng),
                      F(rng.randint(-5, 5), rng.randrange(1, 7)))
                     for _ in range(rng.randrange(9))]
            depths[check_small(n, terms, rng, stats)] += 1
    print(f"Small inputs {sum(depths.values())}, supports {stats['supports']}, "
          f"basis trials {stats['trials']}, depths {dict(depths)}")
    for _ in range(10_000):
        h = {rng.randrange(120): rng.randint(-10**9, 10**9)
             for _ in range(rng.randrange(1, 12))}
        if rng.random() < .5:
            h[0] = h.get(0, 0) - sum(c * 3**e for e, c in h.items())
        assert zero_ternary(h) == (sum(c * 3**e for e, c in h.items()) == 0)
    print("Signed ternary carry checks 10000")


def left(x, y):
    a, b, c, d = x
    rows = ((a, -b, -c, -d), (b, a, -d, c), (c, d, a, -b), (d, -c, b, a))
    return tuple(sum(r * s for r, s in zip(y, row)) for row in rows)


def matrix_response(terms, gaps, axes):
    probes = dict(zip(gaps, axes))
    out = [0] * 4
    for parts, coeff in terms:
        word = "".join(m * k for m, k in parts)
        z = (1, 0, 0, 0)
        for pos, s in enumerate(word, 1):
            z = left((0, int(s == "i"), int(s == "j"), int(s == "k")), z)
            if pos in probes:
                z = left((0, *probes[pos]), z)
        out = [v + coeff * w for v, w in zip(out, z)]
    return tuple(out)


def random_parts(n, rng):
    parts = []
    while n:
        m = rng.randrange(1, min(6, n) + 1)
        motif = "".join(rng.choices("ijk", k=m))
        k = rng.randrange(1, n // m + 1)
        parts.append((motif, k))
        n -= m * k
    return parts


def rational_probes():
    rng = Random(20270101)
    for _ in range(320):
        n = rng.randrange(1, 200)
        terms = [(random_parts(n, rng), F(rng.randrange(-3, 4), rng.randrange(1, 4)))
                 for _ in range(rng.randrange(1, 9))]
        gaps = tuple(sorted(rng.sample(range(1, n), rng.randrange(min(n, 8)))))
        axes = tuple(tuple(F(rng.randrange(-4, 5), rng.randrange(1, 8))
                           for _ in range(3)) for _ in gaps)
        assert matrix_response(terms, gaps, axes) == Index(terms).response(gaps, axes)
    print("Signed rational matrix checks 320")


def run_counts():
    count = 0
    for n in range(1, 15):
        for bits in product([0, 1], repeat=n - 1):
            cuts = [0] + [i for i, x in enumerate(bits, 1) if x] + [n]
            scope = normal(n, [(x, x) for x in cuts[1:-1]])
            assert h_blocks(n, scope) == sum(y - x > 1 for x, y in zip(cuts, cuts[1:]))
            count += 1
    print(f"Block counts through length 14 checked on {count} supports")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required. Run python -IB crosscheck.py")
    prefix_regression()
    enumerate_small()
    rational_probes()
    run_counts()
    print("PASS")
