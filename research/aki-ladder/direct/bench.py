"""Raw-word scaling. Print a fresh run, or save it locally with --save."""
import argparse
from array import array
import json
from math import comb
from pathlib import Path
import platform
from random import Random
from statistics import median
import sys
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from point import Index

SEED = 20270101
BUILDS, QUERIES = 3, 101
CASES = [(n, 8) for n in (1024, 4096, 16384, 65536)] + [
    (4096, s) for s in (4, 16, 32)
]


def sample(n, s):
    """Distinct raw words. Match endpoint colours and cancel depth zero."""
    rng = Random(SEED + n)
    words = {}
    while len(words) < s:
        front = ''.join(rng.choice("ijk") for _ in range(n - 2))
        colour = 0
        for a in front:
            colour ^= "1ijk".index(a)
        word = front + ("ii", "jk", "ki", "ij")[colour]
        if word in words:
            continue
        # Compute sign of reversed word from the six negative products.
        z, sign = 0, 1
        for a in word:
            if a + "1ijk"[z] in ("ii", "jj", "kk", "ji", "kj", "ik"):
                sign *= -1
            z ^= "1ijk".index(a)
        if z:
            raise ArithmeticError("incorrect endpoint")
        words[word] = sign * (-1 if len(words) % 2 else 1)
    return words


def timed(fn, repeats):
    times = []
    for _ in range(repeats):
        start = perf_counter_ns()
        value = fn()
        times.append(perf_counter_ns() - start)
        del value
    return median(times)


def case(n, s):
    data = sample(n, s)
    build = timed(lambda: Index(data), BUILDS)
    idx = Index(data)
    pairs = comb(s, 2)
    if len(idx.pairs) != pairs or idx.steps != pairs * (n - 1):
        raise ArithmeticError("unexpected number of comparisons")
    if idx.M(0) != 0 or idx.M(1) <= 0:
        raise ArithmeticError("expected first detection at depth one")
    scope = ((n // 4, 3 * n // 4),)
    calls = dict(M1=lambda: idx.M(1, scope),
                 energy=lambda: idx.energy(scope), locate=idx.locate)
    results = {k: fn() for k, fn in calls.items()}  # warm each query
    answer = results["locate"]
    if answer.get("d") != 1 or results["M1"] <= 0:
        raise ArithmeticError("incorrect depth or inconclusive scope")
    runs = {k: timed(fn, QUERIES) for k, fn in calls.items()}
    return dict(n=n, s=s, pairs=pairs, steps=idx.steps,
                rank_payload_bytes=pairs*n*array("Q").itemsize,
                build_ns=build, query_ns=runs,
                search_histograms=answer["search_histograms"],
                M1=int(results["M1"]), support_status=results["energy"]["status"],
                first_gap=answer["witness"]["I"][0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true", help="overwrite benchmark.json")
    args = parser.parse_args()
    case(512, 4)  # discard the warm-up
    out = dict(python=platform.python_implementation()+" "+platform.python_version(),
               seed=SEED, build_samples=BUILDS, query_samples=QUERIES,
               statistic="median wall clock nanoseconds per call",
               rows=[case(n, s) for n, s in CASES])
    text = json.dumps(out, indent=2)
    if args.save:
        (ROOT / "benchmark.json").write_text(text+"\n", encoding="utf8")
    print(text)


if __name__ == "__main__":
    main()
