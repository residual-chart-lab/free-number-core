"""HARIGANE 17. Same terminal states in three arms, different active intervals.

All coordinates are exact. Run python -IB collision.py from this directory.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import B, S, T, ZERO, add, scale, wedge, require
from observe import clean
from seven import coords
from source import events, raw, measure, compare
from window import Track


NAT, SHAM, FLIP = 1, 0, -1
ARMS = (NAT, SHAM, FLIP)
HOST = ((1, 3, -1),)
A2 = (((0, 0), (1, 3)), ((0, 1), (4, 5)))
B2 = (((1, 4), (0, 0)), ((0, 1), (3, 5)), ((0, 2), (5, 6)))


def moments(track, layout):
    return (sum(b-a for a, b in layout),
            sum(track.interval(a, b) for a, b in layout))


def pulses(layout, arm):
    # The sham keeps both marks of every pair, at the same gap.
    return tuple((a, a if arm == SHAM else b, arm if arm else 1)
                 for a, b in layout)


def predicted(track, layout, arm, host):
    n = track.n
    h, w = moments(track, layout)
    b = -2 * (arm*h + sum(t*(j-i) for i, j, t in host))
    c = -2 * (arm*w + sum(t*track.interval(i, j) for i, j, t in host))
    labels = [track.label(i+1) for i in range(n)]
    alpha = sum((2*i+1-n)*v for i, v in enumerate(labels))
    beta = F(n+n*n+2*(len(host)+len(layout)), 3) - sum(v*v for v in labels)
    r = clean((word, s*v) for x, y, s in ((S, B, alpha), (S, T, b), (B, T, c))
              for word, v in wedge(x, y).items())
    return (ZERO, r, scale(beta, B)), (0, 0, 4*beta*b)


def test_group(track, layouts, host, expect=None, answer=None):
    """Compare direct histories against the full-coordinate formula and each other."""
    reference = None
    for layout in layouts:
        records = {}
        for arm in ARMS:
            history = events(track, host+pulses(layout, arm))
            obs = coords(history), raw(history)
            require(obs == predicted(track, layout, arm, host), 'coordinate formula')
            records[arm] = obs
        if reference is not None:
            require(records == reference, 'three-arm collision')
        reference = records
        if expect is not None:
            require(tuple(records[a][1][2] for a in ARMS) == expect, 'Y table')
        if answer is not None:
            traces = [measure(events(track, host+pulses(layout, arm)))
                      for arm in (SHAM, NAT, FLIP)]
            require(compare(track, *traces) == ('candidate', 1, *answer),
                    'the single-pair decoder sees the same candidate')
    return reference


def strict_counts(track):
    # Exactly two nonempty, strictly separated intervals, ordered left to right.
    counts = Counter(moments(track, ((a, b), (c, d)))
                     for a, b, c, d in combinations(range(track.n+1), 4))
    singles = {moments(track, ((a, b),))
               for a, b in combinations(range(track.n+1), 2)}
    require(len(singles) == track.n*(track.n+1)//2, 'one-pair uniqueness')
    return counts, len(singles.intersection(counts))


def uniform_witness(track):
    # Positions of the first six increasing labels after within-block swaps.
    pos = {track.label(i): i for i in range(1, 7)}
    def one(j):
        i = pos[2*j-1-track.n]
        return i-1, i
    return (((0, 0), (2, 4)), (one(2), one(5)), (one(1), one(6)))


def check():
    track = Track(4, F(1, 7))
    require(tuple(track.label(i) for i in range(1, 9)) ==
            (-7, -5, -1, -3, 1, 3, 5, 7), 'labels')
    require({moments(track, a) for a in A2} == {(2, -6)}, 'A2 moments')
    require({moments(track, a) for a in B2} == {(3, -9)}, 'B2 moments')
    main = test_group(track, (((1, 3),),), HOST,
                      (0, -F(6848, 3), -F(13696, 3)), (1, 3))
    test_group(track, A2, (), (F(6848, 3), 0, -F(6848, 3)), (1, 3))
    extra = test_group(track, A2, HOST, (0, -2272, -4544), (1, 3))
    test_group(track, B2, (), (3424, 0, -3424), (1, 4))
    test_group(track, B2, HOST, (1136, -2272, -5680), (1, 4))
    for arm in ARMS:
        g, h = main[arm][0], extra[arm][0]
        require(g[:2] == h[:2] and h[2] == add(g[2], scale(F(2, 3), B)),
                'compared with the published one-pair witness')
    groups, _ = strict_counts(track)
    require(Counter(groups.values()) == {1: 30, 2: 25, 3: 10, 4: 4},
            '126 configurations, 69 classes')
    for mask in range(4):
        counts, overlap = strict_counts(Track(2, F(mask, 4)))
        require((len(counts), overlap) == ((5, 1) if mask in (0, 3) else (4, 0)),
                'two-block boundary')
    for mask in range(8):
        tr = Track(3, F(mask, 8))
        layouts = uniform_witness(tr)
        require(layouts[1] != layouts[2] and
                all(a < b < c < d for (a, b), (c, d) in layouts[1:]),
                'distinct strict alternatives')
        test_group(tr, layouts, (), answer=(2, 4))
    print('PASS collision | A2 and B2, three arms, with and without the same host')
    print('8 slots: 126 strictly separated two-pair layouts, 69 endpoint classes')
    print('PASS all 4 two-block and 8 three-block swap masks')


if __name__ == '__main__':
    check()
