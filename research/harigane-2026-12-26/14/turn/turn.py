"""HARIGANE 14. Exact checks for cuts in a rotating history. Python 3.10+."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def trim(p):
    while p and p[-1] == 0:
        p.pop()
    return tuple(p)


def divide(p, q):
    """Exact polynomial division by a monic integer polynomial, low terms first."""
    require(q and q[-1] == 1, 'monic')
    r = list(p)
    quotient = [0] * max(0, len(p) - len(q) + 1)
    for k in reversed(range(len(quotient))):
        c = r[k+len(q)-1]
        quotient[k] = c
        if c:
            for j, v in enumerate(q):
                r[k+j] -= c*v
    return trim(quotient), trim(r)


@lru_cache(None)
def phi(m):
    p = (-1,) + (0,)*(m-1) + (1,)
    for d in range(1, m):
        if m % d == 0:
            p, rem = divide(p, phi(d))
            require(not rem, 'cyclotomic division')
    return p


def turns(m):
    # t is an arbitrary primitive m-th root. A_j = 1 + t + ... + t^(j-1).
    # Encode a real determinant by 2*i times that determinant (integer coefficients).
    # Arrays are cyclic mod t^m-1. Test equality at primitive roots mod Phi_m.
    def zero(p):
        return not divide(p, phi(m))[1]

    def plus(*terms):
        return [sum(k*v[j] for k, v in terms) for j in range(m)]

    def wave(n):
        v = [0]*m
        v[n % m] += 1
        v[-n % m] -= 1
        return v

    def lap(p):
        return [2*v - p[j-1] - p[(j+1) % m] for j, v in enumerate(p)]

    def wed(i, n):
        # Direct determinant of the two prefix sums. Each crossing contributes
        # t^(b-a)-t^(a-b) with a in [0,i), b in [i,n).
        p = [0]*m
        for a in range(i):
            for b in range(i,n):
                p[(b-a) % m] += 1
                p[(a-b) % m] -= 1
        return p

    areas = [[0]*m]
    ncuts = nswaps = 0
    for n in range(1, 2*m+2):
        # f_n = f_(n-1) + det(U_(n-1), X_n)
        areas.append(plus((1, areas[-1]), (1, wed(n-1, n))))
        require(lap(areas[n]) == plus((n,wave(1)),(-1,wave(n))), ('area',m,n))
        cuts, roles = [], {}
        for i in range(1,n):
            ncuts += 1
            w = wed(i,n)
            require(lap(w) == plus((1,wave(i)),(1,wave(n-i)),(-1,wave(n))),
                    ('swap polynomial',m,n,i))
            invisible = zero(w)
            require(invisible == (0 in (i%m,n%m,(n-i)%m)), ('swap',m,n,i))
            if not invisible:
                continue
            nswaps += 1
            cuts.append(i)
            # Scalar D without its common factor 4/3. The suffix has length
            # n-i and is an overall rotation of the corresponding prefix.
            D = plus((n-i,areas[i]),(-i,areas[n-i]))
            roles[i] = D
            require(zero(plus((1,lap(D)),(-i,wave(n)),(n,wave(i)))), ('D',m,n,i))
            require(zero(D) == ((2*i)%m == 0 if n%m==0 else (2*n)%m==0),
                    ('D zero',m,n,i))
        if m < n < 2*m:
            require(cuts == [n-m,m], ('two cuts',m,n))
            require(zero(plus((1,roles[m]), (1,roles[n-m]))), 'opposite roles')
    return ncuts, nswaps


# Independent three-by-three matrix arithmetic. Every mark used below lies
# in span(S,T), so all Qs are proportional to B.
def matrix(fn):
    return tuple(tuple(fn(i,j) for j in range(3)) for i in range(3))


def add(*xs):
    return matrix(lambda i,j: sum(x[i][j] for x in xs))


def scale(c,x):
    return matrix(lambda i,j: c*x[i][j])


def mul(x,y):
    return matrix(lambda i,j: sum(x[i][k]*y[k][j] for k in range(3)))


S = ((1,0,0),(0,-1,0),(0,0,0))
T = ((0,1,0),(1,0,0),(0,0,0))
B = ((1,0,0),(0,1,0),(0,0,-2))
I = ((1,0,0),(0,1,0),(0,0,1))


def q(x):
    square = mul(x,x)
    return add(square,scale(-F(sum(square[j][j] for j in range(3)),3),I))


def weight(h):
    return add(*(q(x) for x in h))


def read(h, L):
    s = add(*(mul(mul(a,L),b) for a,b in combinations(h,2)))
    return tuple(-2*(s[i][j]-s[j][i]) for i,j in ((2,1),(0,2),(1,0)))


def answer(h):
    return read(h,weight(h))


def hidden(h):
    left = add()
    found = []
    for i in range(1,len(h)):
        left = add(left,h[i-1])
        right = add(*h[i:])
        if all(a*b1==b*a1 for (a,b),(a1,b1) in combinations(
              [(left[j][k],right[j][k]) for j in range(3) for k in range(3)],2)):
            found.append(i)
    return found


def roles(h,i):
    return read(h[:i],weight(h[i:])),read(h[i:],weight(h[:i]))


def examples():
    A = (S, scale(-1,S), S, T)
    C = (S, S, scale(-1,S), T)
    origin = (0,0,0)
    for h in (A,C):
        require([answer(h[:n]) for n in range(1,5)] ==
                [origin]*3 + [(0,0,F(16,3))], 'same log')
        require(add(*h) == add(S,T) and weight(h) == scale(F(4,3),B), 'sum and Q')
        require(read(h,B)==(0,0,4), 'order coefficient in planar wedge')
    require(hidden(A)==[2] and hidden(C)==[], 'different cuts')
    require(roles(A,2)==(origin,(0,0,F(8,3))), 'asymmetric roles')
    h=(S,T,scale(-1,S),scale(-1,T),S,T)
    require(hidden(h)==[2,4], 'quarter turn')
    require(roles(h,4)==((0,0,F(16,3)),)*2, 'equal nonzero roles')
    h=(S,add(T,scale(-1,S)),scale(-1,add(S,T)),add(S,scale(2,T)),add(S,scale(-1,T)))
    require([hidden(h[:n]) for n in range(2,6)] == [[],[1],[2],[]], 'migration')
    require(roles(h[:3],1)==(origin,(0,0,F(8,3))), 'first roles')
    require(roles(h[:4],2)==((0,0,F(28,3)),(0,0,-4)), 'second roles')


if __name__ == '__main__':
    examples()
    nums = [turns(m) for m in range(2,25)]
    print('PASS matrix checks: indistinguishable logs, equal nonzero roles, moving cut')
    print('PASS primitive roots m=2..24, n=1..2m+1:',
          sum(a for a,b in nums),'cuts,',sum(b for a,b in nums),'invisible swaps')
