"""Full Cartesian grid with one trial omitted. Direct integer rank checks."""
from collections import Counter
from itertools import product
import json
from check_loss import echelon
from verify61 import HERE, PLAN, SEVEN, column, require


def trial_rows(words, probes):
    return list(zip(*(column(w, probes) for w in words)))


def test_grid(n, rotate):
    # s=j+k and d=j-k have length sqrt(2). Scaling does not change ranks.
    # Replace the second gap basis only, leaving the other axes unchanged.
    words = [''.join(w) for w in product('ijk', repeat=n)]
    axes = ['ijk']*(n-1)
    if rotate:
        axes[1] = 'isd'
    rows = {}
    for key in product(*axes):
        p = ''.join(key)
        if 'd' in p:
            a = trial_rows(words, p.replace('d','j'))
            b = trial_rows(words, p.replace('d','k'))
            rows[p] = [[x-y for x,y in zip(u,v)] for u,v in zip(a,b)]
        else:
            rows[p] = trial_rows(words,p)
    ranks = Counter()
    for erased in rows:
        rank = len(echelon(row for p, block in rows.items() if p != erased for row in block))
        require(rank == 3**n - 2*int(len(set(erased)) == 1), (n,erased,rank))
        ranks[rank] += 1
    print(f'n={n} grid={axes}: rank:count {dict(sorted(ranks.items()))}', flush=True)


def extra():
    report = json.loads((HERE/'results.json').read_text(encoding='ascii'))
    extra = 'jijj'
    require(extra not in PLAN, 'trial already present')
    values = []
    for name in ('witness','X','Y'):
        terms = report[name]
        values.append([sum(c*column(w, extra)[i] for w,c in terms.items()) for i in range(4)])
    require(values == [[0,0,-40,40],[0]*4,[0]*4], 'extra trial')
    words = [''.join(w) for w in product('ijk',repeat=5)]
    # All 255 other four-direction trials, each tested on each of the 243 inputs.
    rank = len(echelon(row for p in product('ijks',repeat=4) if ''.join(p) != 'iiii'
                       for row in trial_rows(words,p)))
    require(rank == 241, 'four-direction grid')
    print(f'{extra} on W, X, Y: {values}. Rank of the 255 trials: {rank}.')


def seed():
    words = [''.join(w) for w in product('ijk',repeat=3)]
    for r in (0,1):
        ranks = []
        for letter in 'ijks':
            pairs = [p[:r]+p[r].replace('s', letter)+p[r+1:] for p in SEVEN]
            ranks.append(len(echelon(row for p in pairs for row in trial_rows(words,p))))
        require(ranks == ([23,25,26,27], [24,26,25,27])[r], 'seed ranks')
        print(f'gap {r+1}, replace s by i,j,k,s: {ranks}')


if __name__ == '__main__':
    seed()
    for n in range(2,6):
        test_grid(n, False)
        if n > 2:
            test_grid(n, True)
    extra()
