"""HARIGANE 12. Only Python's standard library. All angles in radians internally.
Slot 0 is named A during a test; step itself does not know about A.
"""
import cmath
from math import pi, sin, cos, atan2, radians, degrees, asin
from functools import lru_cache


def unit(z):
    if abs(z) < 1e-14:
        raise ValueError("undefined direction")
    return z / abs(z)


def ray(t):
    return complex(cos(t), sin(t))


def step(state):
    # Projected cubic insertion, using the previous snapshot at every seat.
    n = len(state)
    out = []
    for j, z in enumerate(state):
        u = state[j-1] + z + state[(j+1) % n]
        out.append(unit(2*u + z*z*u.conjugate()))
    return tuple(out)


def six(scale=1.0, q=(8,-6,-2), p=11):
    return tuple(ray(radians(scale*(q[j%3]+(-1)**j*p))) for j in range(6))


def linear(state):
    """First-order control used only during preparation, angles near 0."""
    a=list(map(cmath.phase,state))
    return tuple(ray((7*x+a[j-1]+a[(j+1)%len(a)])/9) for j,x in enumerate(a))


def located(state, i):
    return state[i:]+state[:i]


def distance(state):
    c,d=center(state),center(state,-1)
    if abs(c-d)<1e-14:
        raise ValueError("coincident or unresolved centers")
    return abs((c.conjugate()*d).imag)/abs(c-d)


def prepared(kind="cross", n=5, angle=None):
    if n < 5 or n % 2 != 1 or (kind in ("focus","single") and n<7):
        raise ValueError("odd n >= 5, focus/single need n >= 7")
    u = radians((3 if kind == "focus" else 20) if angle is None else angle)
    a = [0.0]*n
    if kind == "far":
        a[n//2] = u
    elif kind in ("cross", "focus"):
        a[1], a[2] = u, -u
        if kind == "focus":
            r = atan2(sin(2*u), 2-cos(2*u))
            a[3] = r + asin(2*cos(u)*sin(r))
    elif kind == "single":
        a[3] = u
    elif kind != "flat":
        raise ValueError(kind)
    for j in range(1,n//2+1):
        a[-j] = -a[j]
    return tuple(map(ray,a))


def evolve(state, t):
    for _ in range(t):
        state = step(state)
    return state


def query(state, x, replay=()):
    # Always branch from the same state. Only the copy is touched.
    s = list(state)
    s[0] = x
    mid = list(step(s))
    if replay:
        frozen = step(state)
        for i in replay:
            mid[i] = frozen[i]
    end = step(mid)
    return (cmath.phase(end[2]), cmath.phase(end[-2]))


def center(state, sign=1):
    return state[sign] + state[2*sign]


def mate(c,x):
    return (abs(c)**2-1)*(c+x)/abs(c+x)**2 - c


def split(state):
    # output angles, degrees. right arm in the note = +.
    return degrees(query(state, -1)[0]-query(state, 1)[0])


@lru_cache(None)
def mesh(n):
    return tuple(ray(2*pi*i/n) for i in range(n))


def polygon(state,n):
    coords = [query(state,x) for x in mesh(n)]
    u,v = coords[0]
    z = [(degrees(a-u),degrees(b-v)) for a,b in coords]
    return sum(x0*y1-y0*x1 for (x0,y0),(x1,y1) in zip(z,z[1:]))/2


def trace(kind="cross", n=5, length=32):
    state = prepared(kind,n)
    rows = []
    for t in range(length+1):
        c = center(state)
        rows.append(dict(t=t, angles=[round(degrees(cmath.phase(z)),12) for z in state],
                         a=round(c.real,14), b=round(c.imag,14),
                         split_deg=round(split(state),12)))
        state = step(state)
    return rows


if __name__ == "__main__":
    s=six()
    for t in range(9):
        values=[distance(located(s,i)) for i in range(6)]
        print(t," ".join(f"{v:.7f}" for v in values),sum(v>1 for v in values))
        s=step(s)
