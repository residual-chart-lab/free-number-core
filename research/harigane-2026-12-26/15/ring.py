"""HARIGANE 15. One stale reply in the six-seat rule of HARIGANE 14.
Python 3.10+, standard library only. No rounding or file access.
"""
from fractions import Fraction as F
from itertools import product


def check(ok, *details):
    if not ok:
        raise ArithmeticError(details)


def add(u, v):
    return (u[0] + v[0], u[1] + v[1])


def scale(k, u):
    return (k*u[0], k*u[1])


def dot(u, v):
    return u[0]*v[0] + u[1]*v[1]


def det(u, v):
    return u[0]*v[1] - u[1]*v[0]


def same_ray(u, v):
    check(dot(u, u) and dot(v, v), "undefined direction")
    return det(u, v) == 0 and dot(u, v) > 0


def apply(z, u):
    return add(u, scale(2*dot(z, u), z))


def baseline(state):
    return tuple(apply(z, add(z, add(state[j-1], state[(j+1) % 6])))
                 for j, z in enumerate(state))


def replies(state, remote):
    # Ordered key (sender, receiver). Either x or A_z x, never normalized.
    return {(i, j): apply(z, state[i]) if remote else state[i]
            for j, z in enumerate(state) for i in ((j-1) % 6, (j+1) % 6)}


def deliver(state, remote, previous=None, wire=None):
    packets = replies(state, remote)
    if wire is not None:
        packets[wire] = replies(previous, remote)[wire]

    def at(j, z):
        left, right = packets[(j-1) % 6, j], packets[(j+1) % 6, j]
        if remote:
            return add(scale(3, z), add(left, right))
        return apply(z, add(z, add(left, right)))

    return tuple(at(j, z) for j, z in enumerate(state))


E, J = (1, 0), (0, 1)
M = scale(-1, E)


def six():
    start = (E, J, M)*2
    now = (J,)*6
    first = baseline(start)
    check(first == (J, scale(3, J), J)*2)
    check(all(same_ray(a, b) for a, b in zip(first, now)))
    steady = (scale(9, J),)*6
    for state in (start, now):
        check(baseline(state) == deliver(state, False) == deliver(state, True))
    check(baseline(now) == steady)
    for sender, local, remote, same in (
            (5, (-1, 6), (-3, 6), False),
            (1, (0, 9), (0, 7), True)):
        wire = (sender, 0)
        a, b = (deliver(now, mode, start, wire) for mode in (False, True))
        check(a[1:] == b[1:] == steady[1:])
        check((a[0], b[0]) == (local, remote))
        diff = add(a[0], scale(-1, b[0]))
        check(dot(diff, diff) == 4 and same_ray(a[0], b[0]) == same)
        print(f"{sender}->0  local={a[0]}  remote={b[0]}  "
              f"det={det(a[0], b[0])}  dot={dot(a[0], b[0])}  same={same}")
    # Same visible state at t=1, but a constant prehistory has a different buffer.
    for mode in (False, True):
        check(deliver(now, mode, now, (5, 0)) == steady)


def old_example():
    # HARIGANE 14, case A. Signs at seat 2 can be certified without square roots.
    a = tuple((F(i, 17), F(j, 17)) for i, j in
              ((-15, 8), (-8, -15), (17, 0), (-8, 15), (-15, -8), (-17, 0)))
    raw = baseline(a)
    check(same_ray(raw[2], E))
    check(same_ray(raw[1], (-246, -389)) and same_ray(raw[3], (-246, 389)))
    check(246**2 + 389**2 == 211837 < 492**2)
    check(apply(E, J) == apply(M, J) and apply(E, E) == apply(M, E))
    print("14 A  seat 2: +E, +E, -E; same operator over both changes")


def local_check():
    # Exact sample of the local polynomial, not a reachability experiment.
    points = (E, M, J, scale(-1, J), (F(3, 5), F(4, 5)), (F(-5, 13), F(12, 13)))
    count = 0
    for z, old, y, x in product(points, repeat=4):
        base = apply(z, add(z, y))
        p, q = apply(z, x), apply(old, x)
        u, v = add(base, p), add(base, q)
        delta = add(p, scale(-1, q))
        c, s = dot(z, old), det(z, old)
        X, Y = dot(z, x), det(z, x)
        check(dot(delta, delta) == 4*s*s)
        check(det(u, v) == det(base, scale(-1, delta))
              + 6*c*s*X*X + 8*s*s*X*Y - 2*c*s*Y*Y)
        count += 1
    check([x for x in points if same_ray(apply(E, x), apply(J, x))]
          == list(points[:4]))
    print(f"local identities: {count} rational cases")


if __name__ == "__main__":
    six()
    old_example()
    local_check()
