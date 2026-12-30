"""Independent finite checks for MONOGENIC.md §§3–5 and §7.

Python 3.10+ standard library. Use python -IB check_monogenic.py [max_length].
Each 1 <= k,a <= max_length is checked separately (default 4). Here length
means one connected component, not total input length. Exact integer ranks.
"""
from itertools import product
from functools import lru_cache
from math import gcd
import sys


def check(flag, why):
    if not flag:
        raise ArithmeticError(why)


def mul(p, q):
    a,b,c,d = p
    x,y,z,w = q
    return (a*x-b*y-c*z-d*w, a*y+b*x+c*w-d*z,
            a*z-b*w+c*x+d*y, a*w+b*z-c*y+d*x)


def plus(*vectors):
    return tuple(map(sum, zip(*vectors)))


def scale(k, q):
    return tuple(k*t for t in q)


UNITS = tuple(tuple(int(i==j) for j in range(4)) for i in range(4))
AXES = UNITS[1:]
ZERO = (0,0,0,0)


def rank(cols):
    """Primitive integer elimination. Over Q the pivot count is exact."""
    pivots = {}
    for v in cols:
        for j in range(len(v)):
            val = v[j]
            if val == 0:
                continue
            if j not in pivots:
                pivots[j] = v
                break
            old = pivots[j]
            v = [old[j]*a-val*b for a,b in zip(v, old)]
            d = gcd(*v)
            if d > 1:
                v = [a//d for a in v]
    return len(pivots)


@lru_cache(None)
def index(r, zmax=None):
    """Multiplicity triples of a symmetric tensor slot."""
    return tuple((r-y-z,y,z) for z in range(r+1)
                 if zmax is None or z<=zmax for y in range(r-z+1))


def inc(u,j):
    return tuple(x+int(i==j) for i,x in enumerate(u))


@lru_cache(None)
def stf(r):
    """Solve the ordinary trace equation on the last two indices."""
    out = []
    for free in index(r,1):
        t = {}
        for u in index(r):
            x,y,z = u
            t[u] = (int(u == free) if z<2
                    else -t[x+2,y,z-2]-t[x,y+2,z-2])
        out.append(t)
    return out


@lru_cache(None)
def left(r):
    """Left monogenic extensions, verified against all contraction rows."""
    out = []
    for free,q in product(index(r,0),UNITS):
        t = {}
        for u in index(r):
            x,y,z = u
            if z==0:
                t[u] = q if u==free else ZERO
            else:
                t[u] = mul(AXES[2],plus(mul(AXES[0],t[x+1,y,z-1]),
                                        mul(AXES[1],t[x,y+1,z-1])))
        for u in index(r-1):
            check(plus(*(mul(e,t[inc(u,i)]) for i,e in enumerate(AXES)))==ZERO,
                  "left extension")
        out.append(t)
    return out


def psi(k,a):
    """Use ALL output components, not only free coordinates, to find rank."""
    rows = list(product(index(k-1),index(a-1)))
    vectors = [{u: (0,*(t[inc(u,i)] for i in range(3))) for u in index(k-1)}
               for t in stf(k)]
    cols = ([x for u,v in rows for x in mul(t[u],m[v])]
            for t,m in product(vectors,left(a-1)))
    got = rank(cols)
    check(got == 4*k*(2*a-1), "psi rank")
    check((2*k+1)*4*a-got == len(left(k+a-1)), "psi nullity")
    return got


def ends(k,a):
    """Two harmonic blocks: compare full rank with rank on planar coordinates."""
    def columns(zmax):
        def vector(t,u):
            return (0,*(t[inc(u,i)] for i in range(3)))
        rows = list(product(index(k-1,zmax),index(a-1,zmax)))
        for t,s in product(stf(k),stf(a)):
            yield [x for u,v in rows for x in mul(vector(t,u),vector(s,v))]
    got = rank(columns(None))
    check(got==rank(columns(0))==4*k*a, "two-end rank")
    return got


def decoder():
    for i,q in product(range(4),UNITS):
        # One basis input B_i=q, all other B's zero.
        f = [mul(mul(q,x),UNITS[i]) for x in UNITS]
        a = f[0]
        s = plus(*(mul(x,e) for x,e in zip(f[1:],AXES)))
        if i:
            check(s==a, "imaginary decoder")
        four_b0 = plus(a,scale(-1,s))
        check(four_b0==(ZERO if i else scale(4,q)), "scalar coefficient")
        w = plus(four_b0,scale(-2,a))
        for j,e in enumerate(AXES,1):
            four_bj = plus(mul(w,e),scale(-2,f[j]))
            check(four_bj==(scale(4,q) if j==i else ZERO), "imaginary coefficient")


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv)==2 else 4
    if limit < 1 or len(sys.argv)>2:
        raise SystemExit("pass a single positive component length")
    decoder()
    print("k a rank(Psi) rank(two ends)")
    for k,a in product(range(1,limit+1),repeat=2):
        print(k,a,psi(k,a),ends(k,a))
    print(f"PASS {limit**2} component pairs and 16 decoder basis inputs")
