"""Replay HARIGANE 01 without overwriting any recorded results."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def run(script, *args):
    return subprocess.check_output(
        [sys.executable, "-B", str(HERE / script), *args], encoding="utf-8"
    )


def recorded(name):
    return json.loads((HERE / name).read_bytes())


def compare_numbers(a, b):
    if isinstance(b, dict):
        assert a.keys() == b.keys()
        for key in b:
            compare_numbers(a[key], b[key])
    elif isinstance(b, list):
        assert len(a) == len(b)
        for actual, expected in zip(a, b):
            compare_numbers(actual, expected)
    else:
        assert math.isclose(a, b, abs_tol=1e-12, rel_tol=0), (a, b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time-engine", type=Path, help="Trusted Time Engine checkout")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O and PYTHONOPTIMIZE")

    assert json.loads(run("wire.py")) == recorded("wire.json")
    print("OK  exact examples, six shuffles, signed orbits and 24 orders")
    assert run("algebra.py").strip() == (HERE / "exhaustive.txt").read_text().strip()
    print("OK  59,049 ordered pairs")
    result = json.loads(run("retune.py"))
    assert result["max_absolute_error"] < 1e-12
    compare_numbers(result, recorded("retune.json"))
    print("OK  1,156 floating-point trials and the two steering trajectories")
    if args.time_engine is None:
        print("SKIP  optional Time Engine replay")
        return

    data = json.loads(run("te_before_host.py", str(args.time_engine.resolve())))
    assert data == recorded("te_before_host.json")
    tables = [m for row in data["pairs"] for m in row["cross_context_by_head"]]
    assert len(tables) == 147 and all(m[0] == m[1] for m in tables)
    assert sum(m[0][0] != m[0][1] for m in tables) == 141
    print("OK  Time Engine, 21 order pairs, 147 tables, 588 trial responses")


if __name__ == "__main__":
    main()
