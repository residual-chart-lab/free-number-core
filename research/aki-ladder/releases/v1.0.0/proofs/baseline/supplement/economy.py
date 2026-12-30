"""Aki Ladder: independent quaternion trials by support, plus a final-stage plan.

Run python -IB economy.py 5. Supports are 1-based; examples:
    list(schedule(4, 2))                  # 18 trials, global through depth 2
    list(schedule(4, 1, (2,)))            # 4 trials, support family {}, {2}
    list(schedule(4, 3))                  # includes the conditional top stage
Each trial (J, axes) can be used in observe.response(t, J, axes).
"""
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys


def runs(n, support):
    """Join at support; return the numbers of joined edges in each component."""
    cuts = [0] + [i for i in range(1, n) if i not in support] + [n]
    return [b-a-1 for a, b in zip(cuts, cuts[1:])]


def local(l, end):
    # X=i gives xy, Y=j and Z=k span x^2,y^2.
    for a in range(l+1):
        yield 'j'*a + 'k'*(l-a)
    if not end:
        for a in range(l):
            yield 'i' + 'j'*a + 'k'*(l-1-a)


def top(n):
    """Top stage only. The lower responses must be known or zero."""
    prefix = ''
    while n > 3:
        yield prefix + 'j'*(n-1)
        yield prefix + 'j'*(n-4) + 'kkk'
        prefix += 'iii'
        n -= 3
    for word in {1: ('',), 2: ('i','j'), 3: ('ii','ij','jj')}[n]:
        yield prefix + word


def stage(n, support):
    """Additional trials after all proper subsets of this support."""
    lengths = runs(n, support)
    if len(lengths) == 1:
        yield from top(n)
        return
    pools = [local(l, j in (0, len(lengths)-1)) for j,l in enumerate(lengths)]
    for words in product(*pools):
        yield ''.join(words)


def schedule(n, d, allowed=None):
    """All supports inside allowed through depth d, in increasing depth order."""
    gaps = tuple(range(1,n))
    I = gaps if allowed is None else tuple(allowed)
    if (n < 1 or I != tuple(sorted(set(I))) or not set(I) <= set(gaps)
            or not 0 <= d <= len(I)):
        raise ValueError('invalid length, depth or allowed gaps')
    for k in range(d+1):
        for J in combinations(I,k):
            for p in stage(n,J):
                yield J,p


def check(n, audit):
    words = list(product((2,3,4), repeat=n))
    rows = [[]]
    counts = []
    for d in range(n):
        trials = [(J,p) for J in combinations(range(1,n),d) for p in stage(n,J)]
        if len(set(trials)) != len(trials):
            raise ArithmeticError('duplicate trial')
        counts.append(len(trials))
        for J,p in trials:
            if len(J) != len(p):
                raise ArithmeticError('wrong probe length')
            probes = [1]*(n-1)
            for gap,axis in zip(J,p):
                probes[gap-1] = 2 + 'ijk'.index(axis)
            out = [{} for _ in range(4)]
            for col, w in enumerate(words):
                value = audit.value(w, probes)
                out[abs(value)-1][col] = 1 if value > 0 else -1
            rows[0].extend(out)
    # Before top, every tested scalar row must be independent. At top the
    # rank should reach all 3**n dimensions even with the reduced schedule.
    lower_count = sum(counts[:-1])
    lower = rows[0][:4*lower_count]
    before = next(audit.ranks([lower], [0]))
    after = next(audit.ranks(rows, [0]))
    if (before != 3**n-(2*n+1) or before != 4*lower_count or after != 3**n
            or counts[-1] != (2*n+3)//3):
        raise ArithmeticError((n,counts,before,after))
    # Each proper allowed set has all its joint information in its own subset.
    for k in range(n-1):
        for I in combinations(range(1,n),k):
            cuts = [0,*I,n]
            bound = prod(3 if b-a == 1 else 4 for a,b in zip(cuts,cuts[1:]))
            if 4*sum(1 for _ in schedule(n,k,I)) != bound:
                raise ArithmeticError((n,I))
    print('n =', n, 'trials by layer', counts, 'rank before/after top', before, after)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import rank_audit
    limit = int(sys.argv[1]) if len(sys.argv)>1 else 5
    for n in range(1, limit+1):
        check(n, rank_audit)
