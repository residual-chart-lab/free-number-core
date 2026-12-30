"""Positive binomial formula and independent transfer-matrix cross-check.

Run python -IB ladder.py 30 to compare the two integer algorithms.
Optional second argument, e.g. 8, also compares with exact_ladder.py up to n=8.
"""
from collections import Counter
from math import comb
import sys


def weight_difference(m, r, length):
    """Difference at weights r,r+2 in [u^length] ((1-uz)(1-u/z))^(-m)."""
    if r < 0 or length < r or (length-r) % 2:
        return 0
    a, b = (length+r)//2, (length-r)//2
    numer = (r+1)*comb(m-1+a, a)*comb(m-2+b, b)
    result, rem = divmod(numer, a+1)
    if rem:
        raise ArithmeticError("expected integer")
    return result


def multiplicity(n, d, s):
    """Multiplicity of spin s first read at d probes in words of length n."""
    if n < 1 or d < 0 or d >= n or s < 0 or s > n:
        return 0
    m = n-d
    if m == 1:
        return int(s == n)
    return sum(comb(m-2, j) * (weight_difference(m, s, d-j)
                              + weight_difference(m, s-1, d-j))
               for j in range(min(m-2, d)+1))


def formula(n):
    return [[multiplicity(n, d, s) for s in range(n+1)] for d in range(n)]


def support_table(n, gaps):
    """One exact birth support (1-based gap indices). Clebsch-Gordan in twice-spin units."""
    gaps = tuple(gaps)
    if n < 1 or len(set(gaps)) != len(gaps) or not set(gaps) <= set(range(1,n)):
        raise ValueError("Specify distinct internal gaps")
    edges = [0]+[k for k in range(1,n) if k not in gaps]+[n]
    product = {0: 1}
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        twice_spin = 2*(b-a)-int(a>0)-int(b<n)
        out = Counter()
        for h, mult in product.items():
            for j in range(abs(h-twice_spin), h+twice_spin+1, 2):
                out[j] += mult
        product = out
    if any(k%2 for k in product):
        raise ArithmeticError("Half-integral total spin")
    return [product[2*j] for j in range(n+1)]


def transfer(top):
    """E=0, H=1, F=2. Count a mark if the left letter is E or the right is F."""
    partial = {(a == 0, 0, 1-a): 1 for a in range(3)}
    for n in range(1, top+1):
        numbers = Counter()
        more = Counter()
        for (zero, d, w), count in partial.items():
            numbers[d, w] += count
            for b in range(3):
                more[b == 0, d+int(zero or b == 2), w+1-b] += count
        yield [[numbers[d, s]-numbers[d, s+1] for s in range(n+1)]
               for d in range(n)]
        partial = more


def check(top, exact=0):
    if exact:
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from exact_ladder import table
    if not (0 <= exact <= top and top > 0):
        raise ValueError("Expected TOP >= EXACT >= 0, TOP positive")
    for n, counts in enumerate(transfer(top), 1):
        closed = formula(n)
        if closed != counts:
            raise ArithmeticError(f"Transfer mismatch at n={n}")
        if n <= exact and closed != table(n):
            raise ArithmeticError(f"Exact-rank mismatch at n={n}")
        if sum((2*s+1)*k for row in closed for s,k in enumerate(row)) != 3**n:
            raise ArithmeticError(f"Dimension mismatch at n={n}")
    print(f"Agreement with transfer count for n=1..{top}.")
    if exact:
        print(f"Agreement with exact linear algebra for n=1..{exact}.")


if __name__ == "__main__":
    check(int(sys.argv[1]) if len(sys.argv)>1 else 30,
          int(sys.argv[2]) if len(sys.argv)>2 else 0)
