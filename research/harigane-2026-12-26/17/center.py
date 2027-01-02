"""HARIGANE 17. Six terminal Y readings, including the initial reading.

All calibration blocks have zero sum. The prior history may be open.
Python 3.10+, exact integers or Fraction, no external dependencies.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bridge as b
from bridge import S, B, T, J, K, BASE, add, scale, neg, d, read, state, require


def pair(x):
    return x, neg(x)


def triangle(x, y):
    return x, y, neg(add(x, y))


BLOCKS = (
    pair(S), pair(J), pair(add(S, J)), triangle(S, B),
    triangle(add(J, K), add(scale(3, T), neg(B))),
)
ORDER = tuple(combinations(BASE, 2))


def sub(a, c):
    return tuple(x - y for x, y in zip(a, c, strict=True))


def rows(block):
    u, _, l = state(block)
    require(u == b.ZERO, 'expected a closed block')
    cols = [d(x, l, y) for x, y in ORDER] + [read(block, x) for x in BASE]
    return list(zip(*cols))


def inverse(m):
    n = len(m)
    a = [list(map(F, row)) + [F(i == k) for k in range(n)]
         for i, row in enumerate(m)]
    det = F(1)
    for i in range(n):
        k = next(k for k in range(i, n) if a[k][i])
        if k != i:
            a[i], a[k] = a[k], a[i]
            det = -det
        v = a[i][i]
        det *= v
        a[i] = [x / v for x in a[i]]
        for j in range(n):
            if j != i and a[j][i]:
                a[j] = [x - a[j][i] * y for x, y in zip(a[j], a[i])]
    return det, tuple(tuple(row[n:]) for row in a)


def outputs(h, blocks=BLOCKS):
    """Reference measurement. A single run; only endpoints are sampled."""
    h = tuple(h)
    out = [read(h, state(h)[2])]
    for block in blocks:
        h += block
        out.append(read(h, state(h)[2]))
    return tuple(out)


@lru_cache(maxsize=1)
def calibration():
    det, inv = inverse([r for block in BLOCKS for r in rows(block)])
    require(det == F(2**37, 9), 'calibration determinant')
    return inv, outputs(())


def decode(ys, difference):
    ys = tuple(tuple(y) for y in ys)
    if len(ys) != 6 or any(len(y) != 3 for y in ys):
        raise ValueError('expected six triples including the baseline')
    if any(not isinstance(x, (int, F)) for y in ys for x in y):
        raise TypeError('expected int or Fraction')
    inv, empty = calibration()
    # In the paired comparison the known tail-only term cancels.
    zs = ys if difference else tuple(sub(y, e) for y, e in zip(ys, empty))
    rhs = [x for a, c in zip(zs[1:], zs) for x in sub(a, c)]
    coeff = [sum(u * v for u, v in zip(row, rhs)) for row in inv]
    area = b.clean((w, c * v) for c, (x, y) in zip(coeff[:10], ORDER)
                   for w, v in b.wedge(x, y).items())
    weight = add(*(scale(c, x) for c, x in zip(coeff[10:], BASE)))
    if not difference and b.by_probes(area, weight) != ys[0]:
        raise ValueError('inconsistent baseline for a single history')
    return area, weight


def recover(ys):
    """Recover (rho,Q) of one history from six cumulative readings."""
    return decode(ys, False)


def recover_delta(ys):
    """Recover (delta rho,delta Q) from six ON-minus-OFF readings."""
    return decode(ys, True)


def check():
    rs = [r for block in BLOCKS for r in rows(block)]
    require([b.rank(rs[:3*i]) for i in range(1, 6)] == [3, 6, 9, 12, 15],
            'rank profile')
    for block in BLOCKS:
        u, p, _, _, y = b.inspect(block)
        require(u == b.ZERO and p == y == (0, 0, 0), 'silent block')
    require(outputs(()) == ((0, 0, 0),) * 4 + ((0, 8, 0), (-8, -16, -24)),
            'cumulative tail readings')
    # The partial reconstructions use the indicated columns only.
    area_tests = BLOCKS[:3] + (pair(add(B, T)),)
    rr = [r for block in area_tests for r in rows(block)]
    require(b.rank([r[:10] for r in rr]) == 10 and
            b.rank([r[10:] for r in rr]) == 0, 'rho only')
    require(inverse([r[:10] for r in rr[:10]])[0] == -F(2**25, 27), 'rho minor')
    tri = triangle(S, b.diag(0, 1, -1))
    rot = b.mat(lambda i, j: 2 - 3 * int(i == j))
    tri2 = tuple(b.mul(b.mul(rot, x), rot) for x in tri)
    qr = rows(tri) + rows(tri2)
    require(b.rank([r[:10] for r in qr]) == 0 and
            b.rank([r[10:] for r in qr]) == 5, 'Q only')
    require(inverse([r[10:] for r in qr[:5]])[0] == -186624, 'Q minor')
    cases = [(), (S,), (J, B, K), tuple(BASE), tuple(reversed(BASE)),
             (scale(F(1, 3), T), B, neg(S), J)]
    cases += [triangle(x, y) + (K,) for x, y in ORDER]
    cases += [pair(x) + (T,) for x in BASE]
    ref = cases[3]
    reference = outputs(ref)
    for h in cases:
        obs = outputs(h)
        area, weight = b.rho(h), state(h)[2]
        require(recover(obs) == (area, weight), 'single history')
        delta = tuple(sub(y, z) for y, z in zip(obs, reference))
        require(recover_delta(delta) ==
                (b.difference(area, b.rho(ref)), add(weight, neg(state(ref)[2]))),
                'paired differences')
    print('PASS center: 6 readings, 12 marks, determinant 2^37/9; '
          f'component ranks 10 and 5; {len(cases)} single and paired checks')


if __name__ == '__main__':
    check()
