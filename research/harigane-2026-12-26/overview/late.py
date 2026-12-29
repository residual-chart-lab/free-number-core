"""Small, independent checks for HARIGANE 08-11. Run with python -B late.py."""

from cmath import phase, rect
from itertools import product
from math import degrees, radians


def repeated_questions():
    # A,B,C = 0,1,2. The two targets are the next two emitted letters.
    start = a, b, c = (0, 1, 1)
    targets = []
    for _ in range(8):
        u, v = (-a-b) % 3, (-b-c) % 3
        targets.append((u, v))
        a, b, c = b, c, u
    assert (a, b, c) == start and len(set(targets)) == 8
    # With K states and three possible messages, at most 3K target pairs
    # can use one message for both questions. Check matching protocols.
    results = []
    for k in (1, 2, 3):
        for questions in product(range(2), repeat=8):
            m = initial = targets[0][0] if k == 3 else 0
            changes = 0
            for (u, v), q in zip(targets, questions):
                # Rows indexed by memory. Each cell is (answer0, answer1, next).
                if k == 1:
                    row = [(0, 0, 0), (1, 2, 0), (2, 1, 0)]
                elif k == 2:
                    row = [[(2, 1, 0), (2, 0, 1), (1, 1, 1)],
                           [(0, 0, 1), (0, 1, 0), (1, 2, 0)]][m]
                else:
                    row = [(m, j, j) for j in range(3)]
                # Keep next memory independent of the question. Prefer a shared message.
                msg = min((i != j, i, j) for i, r in enumerate(row) if r[0] == u
                          for j, s in enumerate(row) if s[1] == v and r[2] == s[2])
                changes += msg[0]
                cell = row[msg[q+1]]
                assert cell[q] == (u, v)[q]
                m = cell[2]
            assert m == initial and changes == max(0, 8-3*k)
        results.append(changes)
    print("08  question-dependent replies per 8 beats, K=1,2,3:", results)


def directions():
    # Start at the fixed matrices, dropping a common positive factor of 3.
    for s in (1, -1):
        x, y, z = 0, 0, 1
        for expected in [(1, 0, 0), (0, s, 1), (2, 0, 0)]:
            x, y, z = s*y+z, s*x, x
            assert (x, y, z) == expected
    # Two diagonal maps keep x=1 and z=0. Track their slopes exactly.
    p = n = 1
    for t in range(97):
        assert abs(p) == abs(n) == 2**t and (p == n) == (t % 2 == 0)
        p, n = 2*p, -2*n
    print("09  first split at step 2; second example agrees at even steps (0..96)")


def timing():
    def move(x, op):
        a, b, c = x
        d = int(op == "G" and b != c)
        return (b, c, (a+d) % 3), d

    starts = {x for x in product(range(3), repeat=3) if len(set(x)) > 1}
    for op in "GJ":
        assert {move(x, op)[0] for x in starts} == starts  # Any fixed word permutes.
    water = set()
    x = (0, 0, 1)
    while x not in water:
        water.add(x)
        x, _ = move(x, "G")
    assert len(water) == 15 and len(starts) == 24
    stops = [0]*4
    for start in starts:
        x = start
        visited = x in water
        for op in "JGJ":
            x, _ = move(x, op)
            visited |= x in water
        assert visited
        x = start
        for i, op in enumerate("GJGJ"):
            x, d = move(x, op)
            if (op == "G" and d == 0) or i == 3:
                assert x in water
                stops[i] += 1
                break
    assert stops == [6, 0, 6, 12]
    print("10  fixed time: 15/24; visit including start: 24/24; GJGJ stops:", stops)


def removal():
    def step(state):
        u = sum(state)
        raw = [2*u + z*z*u.conjugate() for z in state]
        return [z/abs(z) for z in raw]

    for sign in (1, -1):
        z = rect(1, radians(45*sign))
        state = [1, 1, 1, z, -z]
        angles = []
        for i in range(1, 81):
            state = step(state)
            if i <= 2:
                kept = state[:3]
                assert all(abs(a-b) < 1e-12 for a, b in zip(kept, step(kept)))
                angles.append(degrees(phase(sum(kept))))
        angles.append(degrees(phase(sum(state))))  # All five at beat 80.
        expected = [0, sign*3.562498, sign*10.564079]
        assert all(abs(a-b) < 1e-6 for a, b in zip(angles, expected))
        print("11  removal after 1, 2; no removal at 80 (deg):", [round(a, 6) for a in angles])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    repeated_questions()
    directions()
    timing()
    removal()
