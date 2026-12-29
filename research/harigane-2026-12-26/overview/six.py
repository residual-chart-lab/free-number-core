"""HARIGANE 12. Verify the joint readout on a six-cycle with integer intervals.

Python 3.10+, standard library. No sampling of probes. See SIX.md for the
reduction to a sign and for why a zero interval needs separate handling.
"""
from fractions import Fraction
from math import isqrt

SCALE = 10**70


def ceiling(n, d):
    return -((-n) // d)


class Interval:
    """Closed real interval [lo/SCALE, hi/SCALE]."""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __add__(self, other):
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        products = [a * b for a in (self.lo, self.hi)
                    for b in (other.lo, other.hi)]
        return Interval(min(products) // SCALE, ceiling(max(products), SCALE))

    def inverse_sqrt(self):
        if self.lo <= 0:
            raise ValueError("Cannot certify a positive squared norm")
        lower = isqrt(SCALE * self.lo)
        upper = isqrt(SCALE * self.hi) + 1
        return Interval(SCALE**2 // upper, ceiling(SCALE**2, lower))


def exact(value):
    x = Fraction(value) * SCALE
    return Interval(x.numerator // x.denominator, ceiling(x.numerator, x.denominator))


def arctan_inverse(n):
    # Alternating series through its 60th term, then add the first omitted term.
    x = sum(Fraction((-1)**j, (2*j + 1)*n**(2*j + 1)) for j in range(60))
    return Interval(exact(x).lo, exact(x + Fraction(1, 121*n**121)).hi)


PI = exact(16)*arctan_inverse(5) - exact(4)*arctan_inverse(239)


def point(degrees, wobble):
    x = PI * exact(Fraction(degrees, 180))
    if not -SCALE < x.lo <= x.hi < SCALE:
        raise ValueError("Taylor bound requires |x| < 1")
    a, b, term = exact(1), exact(0), exact(1)
    for j in range(1, 41):
        term = term * x * exact(Fraction(1, j))
        if j % 2:
            b = b + (term if j % 4 == 1 else -term)
        else:
            a = a + (term if j % 4 == 0 else -term)
    # Taylor remainder <= 1/41! < 1e-49. Each coordinate is 1-Lipschitz.
    radius = wobble + SCALE // 10**49
    error = Interval(-radius, radius)
    return a + error, b + error


def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def times(x, k):
    return x[0] * k, x[1] * k


def dot(x, y):
    return x[0]*y[0] + x[1]*y[1]


def turn(z, u):
    w = add(u, times(z, exact(2)*dot(z, u)))
    return times(w, dot(w, w).inverse_sqrt())


def signs(wobble, steps):
    seats = [point(d, wobble) for d in (19, -17, 9, -3, 5, -13)]
    for t in range(steps + 1):
        def at(i):
            return seats[i % 6]

        row = []
        for i in range(6):
            c, d = [add(at(i+k), at(i+2*k)) for k in (1, -1)]
            area = c[0]*d[1] - c[1]*d[0]
            delta = add(c, times(d, exact(-1)))
            f = area*area - dot(delta, delta)
            row.append("+" if f.lo > 0 else "-" if f.hi < 0 else "?")
        yield "".join(row)
        if t < steps:
            seats = [turn(z, add(z, add(at(i-1), at(i+1)))) for i, z in enumerate(seats)]


if __name__ == "__main__":
    expected = ["------", "------", "+--+--", "++-++-"] + ["++++++"]*5
    for label, w, steps in [("nominal", 0, 8), ("box +/-1e-7 rad", SCALE//10**7, 4)]:
        rows = list(signs(w, steps))
        print(label, *rows)
        if rows != expected[:steps+1]:
            raise SystemExit("Sign check failed or inconclusive")
    print("12 OK")
