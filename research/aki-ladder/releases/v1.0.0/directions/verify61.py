"""Independent n=5 calculation from the schedule in OPTIMAL §§3–4.

Python 3.10+, standard library. No imports from either audit bundle.
Run without options to verify the supplied files, or --write to regenerate.
"""
import argparse
import csv
import io
import json
from fractions import Fraction
from itertools import product
from math import gcd, lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORDS = [''.join(x) for x in product('ijk', repeat=5)]
SEVEN = 'ii ij ik ji kj sk js'.split()
NINE = [''.join(x) for x in product('ijk', repeat=2)]
PLAN = [u + v for v in SEVEN for u in (SEVEN if v == 'ii' else NINE)]
OMIT = 1  # i component of iiii. Rows start at 0.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def column(word, probes):
    """Left action by each successive pure factor, starting at 1."""
    w, x, y, z = 1, 0, 0, 0
    for t in word[0]+''.join(p+a for p, a in zip(probes, word[1:], strict=True)):
        if t == 'i':
            w, x, y, z = -x, w, -z, y
        elif t == 'j':
            w, x, y, z = -y, z, w, -x
        elif t == 'k':
            w, x, y, z = -z, -y, x, w
        elif t == 's':
            w, x, y, z = -y-z, z-y, w+x, w-x
        else:
            raise ValueError(t)
    return w, x, y, z


PURE = {'i': (1, 0, 0), 'j': (0, 1, 0), 'k': (0, 0, 1), 's': (0, 1, 1)}


def measure(coefficients):
    """Recompute data independently. Multiply from the other end on the right."""
    terms = [(w, c) for w, c in zip(WORDS, coefficients, strict=True) if c]
    output = []
    for p, q, r, t in PLAN:
        total = [0]*4
        for (a, b, c, d, e), value in terms:
            w, x, y, z = value, 0, 0, 0
            for factor in (e, t, d, r, c, q, b, p, a):
                u, v, h = PURE[factor]
                w, x, y, z = (-x*u-y*v-z*h, w*u+y*h-z*v,
                              w*v+z*u-x*h, w*h+x*v-y*u)
            total = [total[0]+w, total[1]+x, total[2]+y, total[3]+z]
        output.extend(total)
    return output


def dot(row, data):
    return sum(x*y for x, y in zip(row, data, strict=True))


def solve(matrix, *targets):
    """Bareiss elimination with exact divisions, then rational back substitution."""
    n = len(matrix)
    rows = [list(a) + list(b) for a, b in zip(matrix, zip(*targets, strict=True), strict=True)]
    sign = previous = 1
    for j in range(n-1):
        k = next((i for i in range(j, n) if rows[i][j]), None)
        require(k is not None, 'singular matrix')
        if k != j:
            rows[j], rows[k] = rows[k], rows[j]
            sign = -sign
        pivot = rows[j][j]
        for i in range(j+1, n):
            a, b = rows[i], rows[j]
            factor = a[j]
            if not factor and pivot == previous:
                continue
            for col in range(j+1, len(a)):
                a[col], rem = divmod(pivot*a[col]-factor*b[col], previous)
                require(rem == 0, 'inexact division')
            a[j] = 0
        previous = pivot
    det = sign*rows[-1][n-1]
    require(det != 0, 'singular matrix')
    result = []
    for j, target in enumerate(targets, n):
        x = [0]*n
        for i in reversed(range(n)):
            x[i] = Fraction(rows[i][j]-dot(rows[i][i+1:n], x[i+1:]), rows[i][i])
        require([dot(row, x) for row in matrix] == list(target), 'solution mismatch')
        result.append(x)
    return det, result


def primitive(vec):
    scale = lcm(*(v.denominator for v in vec))
    integers = [int(v*scale) for v in vec]
    divisor = gcd(*integers)
    require(divisor > 0, 'zero witness')
    return [v//divisor for v in integers]


def omit(seq):
    return seq[:OMIT]+seq[OMIT+1:]


def alternating(n):
    """Two real coefficient tables. Append j + (-1)^r u k, with u^2 = -1."""
    real, imag = {'j': 1}, {'k': 1}
    for r in range(1, n):
        sign = (-1)**r
        real, imag = (
            {w+'j': c for w, c in real.items()} | {w+'k': -sign*c for w, c in imag.items()},
            {w+'j': c for w, c in imag.items()} | {w+'k': sign*c for w, c in real.items()})
    return real, imag


def calculate():
    require(len(set(PLAN)) == len(PLAN) == 61 and PLAN[0] == 'iiii', 'schedule')
    rows = [row for probes in PLAN for row in zip(*(column(w, probes) for w in WORDS))]
    require(len(rows) == 244 and all(len(row) == 243 for row in rows), 'shape')
    square = omit(rows)
    dense = [(-1)**k * (k+1) for k in range(243)]
    single = [int(w == 'ijkji') for w in WORDS]
    data = measure(dense)
    unit_data = measure(single)
    det, (a, b, z) = solve(square, omit(data), omit(unit_data), [1]+[0]*242)
    require(a == dense and b == single, 'reconstruction failed')
    for x, y in [(a, data), (b, unit_data)]:
        require([dot(row, x) for row in rows] == y, 'full response mismatch')
    blind = primitive(z)
    visible = measure(blind)
    require(visible[0] > 0 and not any(visible[1:]), 'blind example')
    require([dot(row, blind) for row in rows] == visible, 'blind response mismatch')
    pair = alternating(5)
    extras = []
    for component, terms in zip((2, 3), pair):
        x = [terms.get(w, 0) for w in WORDS]
        observed = measure(x)
        require(observed == [16*int(j == component) for j in range(244)], 'alternating example')
        require([dot(row, x) for row in rows] == observed, 'alternating response mismatch')
        extras.append(observed)

    # Find the unique row relation using the transpose, without weights from §4.
    det_t, (weights,) = solve(list(zip(*square)), [-x for x in rows[OMIT]])
    require(det == det_t, 'transpose determinant')
    weights.insert(OMIT, 1)
    relation = primitive(weights)
    require(all(dot(col, relation) == 0 for col in zip(*rows)), 'row relation')
    require(dot(relation, data) == dot(relation, unit_data) == 0, 'data relation')
    table = io.StringIO()
    writer = csv.writer(table, lineterminator='\n')
    writer.writerow(['trial', 'probes']+[f'{k}_{s}' for k in ('single','dense','blind','X','Y','relation')
                                         for s in ('real','i','j','k')]+['rank_without_trial'])
    deletion = {239: [], 240: []}
    for t, probe in enumerate(PLAN):
        h = slice(4*t, 4*t+4)
        rank = 240 if any(relation[h]) else 239
        deletion[rank].append(probe)
        writer.writerow([t+1, probe, *unit_data[h], *data[h], *visible[h],
                         *extras[0][h], *extras[1][h], *relation[h], rank])
    require(det == -(1 << 593), 'determinant regression')
    require(visible[:4] == [32,0,0,0] and len(deletion[239]) == 32, 'loss regression')
    report = dict(rows=len(rows), columns=len(WORDS), omitted='iiii_i',
                  determinant=det, rank=len(square), single_word='ijkji',
                  dense_nonzero=sum(bool(v) for v in a), dense_iiii=data[:4],
                  witness={w: c for w, c in zip(WORDS, blind) if c},
                  witness_iiii=visible[:4], witness_all_other_trials_zero=True,
                  X=pair[0], Y=pair[1], X_iiii=extras[0][:4], Y_iiii=extras[1][:4],
                  relation_nonzero_entries=sum(map(bool, relation)),
                  deletion_ranks={k:len(v) for k, v in deletion.items()})
    return {'results.json': json.dumps(report, indent=2)+'\n', 'trials.csv': table.getvalue()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    files = calculate()
    for name, data in files.items():
        if args.write:
            (HERE/name).write_bytes(data.encode('ascii'))
        else:
            require((HERE/name).read_text(encoding='ascii') == data, 'changed file '+name)
    result = json.loads(files['results.json'])
    print('244 x 243. Minor = -2^593. All 243 coefficients recovered for both inputs.')
    print('Only iiii sees these inputs:', result['witness_iiii'], result['X_iiii'], result['Y_iiii'])
    print('Ranks after one trial is removed:', result['deletion_ranks'])
    print('Wrote files.' if args.write else 'Recalculated and matched both supplied files.')
