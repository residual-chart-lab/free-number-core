"""Real quaternion audit. Standard Python 3.10+, e.g. python -IB rank_audit.py 5.
Ranks are exact over Q using only integer row operations. Gaps are 1-based.
"""
from itertools import product
from math import gcd, prod
import sys

# Signed units encoded by +/-1,...,+/-4 for 1,i,j,k.
TABLE = ((1, 2, 3, 4), (2, -1, 4, -3), (3, -4, -1, 2), (4, 3, -2, -1))


def mul(a, b):
    x = TABLE[abs(a)-1][abs(b)-1]
    return x if a*b > 0 else -x


def value(word, probes):
    q = word[0]
    for a, p in zip(word[1:], probes):
        q = mul(a, mul(p, q))
    return q


def ranks(rows, supports):
    """Return rank, plus rank after appending the four compression rows."""
    pivots = {}
    for group in (supports, [0]):
        for mask in group:
            for original in rows[mask]:
                v = original
                while v:
                    j = min(v)
                    u = pivots.get(j)
                    if u is None:
                        pivots[j] = v
                        break
                    a, b = v[j], u[j]
                    v = {i: x*b for i, x in v.items()}
                    for i, x in u.items():
                        v[i] = v.get(i, 0) - x*a
                    g = gcd(*v.values()) or 1
                    v = {i: x//g for i, x in v.items() if x}
        yield len(pivots)


def residual_example():
    # Blocks cut at {2,3}. Reverse multiplication of each pair builds 1 or a.
    one = (2, -2)
    pieces = []
    for a, pair in zip((2, 3, 4), ((4, 3), (2, 4), (3, 2))):
        pieces += [(1, one+(a,)+(-pair[0], pair[1])), (-1, pair+(-a,)+one)]
    for x, y in product(range(1, 5), repeat=2):
        got = [0]*4
        for sign, word in pieces:
            q = value(word, (1, x, y, 1))
            got[abs(q)-1] += sign if q > 0 else -sign
        expected = [0]*4
        if y == 1:
            expected[x-1] += 4
        if x == 1:
            expected[y-1] -= 4
        if got != expected:
            raise ValueError((x, y, got, expected))
    print("n=5 witness: empty and R23 zero, R2(x)=4x, R3(y)=-4y")


def audit(n):
    words = list(product((2, 3, 4), repeat=n))
    rows = [[] for _ in range(1 << (n-1))]
    for probes in product((1, 2, 3, 4), repeat=n-1):
        mask = sum((p != 1) << j for j, p in enumerate(probes))
        out = [{} for _ in range(4)]
        for col, w in enumerate(words):
            q = value(w, probes)
            out[abs(q)-1][col] = 1 if q > 0 else -1
        rows[mask].extend(out)
    deficits = []
    for mask in range(len(rows)):
        cuts = [0] + [i for i in range(1, n) if mask & (1 << (i-1))] + [n]
        joint = next(ranks(rows, [j for j in range(len(rows)) if j & mask == j]))
        lengths = [b-a for a, b in zip(cuts, cuts[1:])]
        predicted = prod(3 if d == 1 else 4 for d in lengths)
        single, with_empty = ranks(rows, [mask])
        if joint != predicted or single != min(3**n, 4*3**mask.bit_count()):
            raise ValueError((n, cuts, single, joint))
        long = [j for j, length in enumerate(lengths) if length >= 2]
        extra = 4 if any((b-a) % 2 for a,b in zip(long, long[1:])) else 0
        if with_empty != single + extra:
            raise ValueError((n, cuts, with_empty, single, extra))
        # rank on K = rank after adjoining compression minus rank of compression.
        if single != joint:
            deficits.append((tuple(cuts[1:-1]), joint-single, joint-with_empty))
    exact = []
    for d in range(n):
        by_size = [m for m in range(len(rows)) if m.bit_count() == d]
        at = next(ranks(rows, by_size))
        through = next(ranks(rows, [m for m in range(len(rows)) if m.bit_count() <= d]))
        if at != through:
            raise ValueError((n, d, at, through))
        exact.append(at)
    print("n =", n, "exact = through", exact, "support gaps (I, full, K)", deficits)


if __name__ == "__main__":
    residual_example()
    for n in range(1, 1 + (int(sys.argv[1]) if len(sys.argv) > 1 else 5)):
        audit(n)
