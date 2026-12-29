"""Selected HARIGANE 03-07 checks. Run python -B early.py, without -O.
No files or packages required. The examples are deterministic replays.
"""
from collections import Counter, defaultdict
from itertools import product


def rotation(skip=None):
    # Integer numerators of an exact rotation, starting at (1,0).
    x, y, d = 1, 0, 1
    c, den = [x], [d]
    word, context, seen = "", None, {}
    guesses, changes = {}, {}
    fixed_hits = hits = 0

    def compare(i, j):
        return c[i] * den[j] - c[j] * den[i]

    def vote(pair, point):
        # Dot products with the two references are cosines of the lags.
        diff = compare(point - pair[0], point - pair[1])
        assert diff
        return "B" if diff > 0 else "A"

    for z in range(2048):
        visit = word == context
        if visit:
            left, right = pending
            keep = compare(left, z) < 0 and compare(z, right) < 0
            if z == 392:
                assert keep and pending == (309, 82)
            guess = vote(active, z)
            fixed_guess = vote(initial, z)
        # Only now reveal the successor label of point z.
        x, y, d = -527*x + 336*y, -336*x - 527*y, 625*d
        c.append(x)
        den.append(d)
        label = "A" if y < 0 else "B"
        if context is None and len(word) == 8:
            old, previous = seen.setdefault(word, (z, label))
            if previous != label:
                assert (word, old, z, previous) == ("BABBABAB", 16, 21, "B")
                context = word
                active = pending = initial = (old, z)
        elif visit:
            if z == 392:
                assert label == "B"
            guesses[z + 1] = guess
            hits += guess == label
            fixed_hits += fixed_guess == label
            if keep and z != skip:
                pending = (z, right) if label == "B" else (left, z)
            if guess != label:
                active = pending
                changes[z + 1] = active
        word = (word + label)[-8:]
    assert len(guesses) == 181 and fixed_hits == 158
    return hits, guesses, changes


def step(s):
    a, b, c = s
    return b, c, (-a-b) % 3


def q(s):
    a, b, c = s
    return (-a+b+c) % 3


def silent(state):
    # No further reports. Return the queried label and decision count.
    for k in range(1, 5):
        a, b, c = state
        if a == c:
            return b, k
        state = step(state)
    raise AssertionError("no query")


def seats():
    waits = Counter()
    targets = defaultdict(Counter)
    for s in product(range(3), repeat=3):
        assert q(step(s)) == q(s)
        assert silent(s)[0] == q(s)  # even if initialized without contact
        if s[1] == s[2]:
            continue
        y = step(s)[2]  # third seat at tick 1
        a, b, c = step(step(step(step(s))))
        next_y = step((a, b, c))[2]  # tick 5
        assert {y, next_y, q(s)} == {0, 1, 2}
        assert step((a, c, b))[2] == y and q((a, c, b)) == q(s)
        assert b != c  # swapped state also belongs to the enumerated family
        for h, g in product(range(3), repeat=2):
            # The delayed branch repeats the same report until read.
            u, v = h, g
            for k in range(4):
                if u == y:
                    break
                u, v = v, (u-v+y) % 3
            else:
                raise AssertionError("no read")
            waits[k] += 1
            if k:
                state = h, g, (h-g+y) % 3
                assert silent(state) == (y, k)
                targets[state[1:]][y, k] += 1
    assert waits == {0: 54, 1: 36, 2: 36, 3: 36}
    assert sum(max(cell.values()) for cell in targets.values()) == 54
    print("05-07: 18 worlds, waits", dict(sorted(waits.items())))
    print("Label and timing after first wait: 108/108, last two slots alone at most 54/108")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    hits, kept, changes = rotation()
    other, omitted, alt = rotation(skip=392)
    assert (hits, other) == (179, 178)
    assert changes == {61: (60, 21), 476: (392, 475)}
    assert alt[476] == (309, 475)
    assert [t for t in kept if kept[t] != omitted[t]] == [869]
    assert (kept[869], omitted[869]) == ("B", "A")
    print("03-04: fixed 158/181, updated 179/181, omit point 392 only 178/181")
    print("Activated after 476, different forecast only at 869")
    seats()
