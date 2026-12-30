"""Audit the new schedules and inverse. Run python -IB check_trials.py.
Measurements are generated here by signed basis permutations, not optimal.encode.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, gcd
from pathlib import Path
from random import Random
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import optimal as op

B = 'ijk'
BASE = '1ijk'
SIGN = ((1,1,1,1), (1,-1,1,-1), (1,-1,-1,1), (1,1,-1,-1))


def check(ok,label):
    if not ok:
        raise ArithmeticError(label)


def signed_word(w,p):
    g,c = w[0],1
    for x,y in zip(p,w[1:],strict=True):
        c *= SIGN[x][g] * SIGN[y][x^g]
        g ^= x^y
    return g,c


def rows(words, p):
    r = [[0]*len(words) for _ in range(4)]
    for a in product(*[(2,3) if x=='s' else (BASE.index(x),) for x in p]):
        for t,w in enumerate(words):
            g,c = signed_word(w,a)
            r[g][t] += c
    return r


def determinant(a):
    """Integer determinant, fraction-free elimination with row swaps."""
    m = [r[:] for r in a]
    prev, sign = 1,1
    for j in range(len(m)-1):
        k = next((i for i in range(j,len(m)) if m[i][j]),None)
        if k is None:
            return 0
        if k!=j:
            m[j],m[k] = m[k],m[j]
            sign = -sign
        for i in range(j+1,len(m)):
            for h in range(j+1,len(m)):
                x,rem = divmod(m[i][h]*m[j][j]-m[i][j]*m[j][h],prev)
                check(rem==0,'Bareiss division')
                m[i][h] = x
        prev = m[j][j]
    return sign*m[-1][-1]


def rank(matrix):
    """Exact sparse integer row elimination, including dependent rows."""
    pivots = {}
    for row in matrix:
        u = {k:x for k,x in enumerate(row) if x}
        while u:
            k = min(u)
            if k not in pivots:
                pivots[k] = u
                break
            v = pivots[k]
            g = gcd(u[k],v[k])
            a,b = v[k]//g,u[k]//g
            u = {j:a*u.get(j,0)-b*v.get(j,0) for j in u.keys() | v.keys()}
            u = {j:x for j,x in u.items() if x}
            if u:
                div = gcd(*u.values())
                if div>1:
                    u = {j:x//div for j,x in u.items()}
    return len(pivots)


def three():
    words = list(product((1,2,3),repeat=3))
    mat = [r for p in op.SEVEN for r in rows(words,p)]
    det = determinant(mat[1:])
    check(det==-2**30, 'seven-trial minor')
    coeff = [x for a,b,c,d in op.WEIGHT for x in (a,-b,-c,-d)]
    check(all(sum(v*w for v,w in zip(coeff,col))==0 for col in zip(*mat)), 'seed relation')
    # Each column is a real tensor; decode all 27, with a fresh sign-table oracle.
    for word,obs in zip(words,zip(*mat),strict=True):
        inp = {''.join(BASE[x] for x in word):1}
        check(op.decode(3,[obs[q:q+4] for q in range(0,28,4)])==inp, 'basis')
    # Basis-axis-only comparison, including the possibility of closing either gap.
    # Each probe pair has one scalar row in each input grade. Full rank in
    # grade g=1,2,3 requires a nonzero 7x7 determinant in that grade.
    probes = [''.join(p) for p in product(BASE,repeat=2)]
    survivors = list(combinations(probes,7))
    counts = [len(survivors)]
    for g in (1,2,3,0):
        bucket = [w for w in words if w[0]^w[1]^w[2]==g]
        compact = {p:[signed_word(w,tuple(map(BASE.index,p)))[1] for w in bucket]
                   for p in probes}
        survivors = [s for s in survivors if rank([compact[p] for p in s])==len(bucket)]
        counts.append(len(survivors))
    eight = [a+b for a in B for b in B if a+b!='kj']
    check(not survivors and rank([r for p in eight for r in rows(words,p)])==27,
          'axis minimum')
    return dict(det=det, seven=list(op.SEVEN), basis_decoded=27,
                axis_seven_survivors_initial_then_1_2_3_0=counts, axis_eight=eight)


def cumulative(n,d):
    return 3**n if d==n-1 else sum(
        4*comb(n-h-2,j)*comb(2*(n-h)+h-j-1,h-j)
        for h in range(d+1) for j in range(min(h,n-h-2)+1))


def counts(n):
    below = (3**n-2*n-1)//4
    return dict(n=n, through_penultimate=below, extra_if_lower_known=(2*n+3)//3,
                staged=below+(2*n+3)//3, full=(3**n+3)//4)


def run(n):
    words = list(product((1,2,3),repeat=n))
    labels = [''.join(BASE[x] for x in w) for w in words]
    rng = Random(589+n)
    vals = [rng.choice((-9,-5,-2,1,4,8)) for w in words]
    stats = []
    for d in range(n):
        trials = list(op.exact_schedule(n,d))
        target = cumulative(n,d)
        check(len(trials)==len(set(trials))==(target+3)//4, 'trial count')
        check(all(len(p)==n-1 and n-1-p.count('1')==d for p in trials), 'depth')
        check(d==n-1 or all('s' not in p for p in trials), 'axes')
        mat = [r for p in trials for r in rows(words,p)]
        measured = rank(mat)
        check(measured==target, ('rank',n,d,measured,target))
        stats.append(dict(depth=d,trials=len(trials),rank=measured))
    # At top depth replay a dense input with a rational coefficient scale.
    data = [F(sum(c*x for c,x in zip(vals,row)),7) for row in mat]
    actual = op.decode(n,[data[j:j+4] for j in range(0,len(data),4)])
    check(actual==dict(zip(labels,[F(c,7) for c in vals])), 'dense round trip')
    return dict(n=n,exact=stats, dense_recovered=len(actual))


def main():
    if sys.argv[1:] not in ([],['--write']):
        raise SystemExit('pass no arguments to verify or --write to replace trials.json')
    certificate = three()
    print('Three:',certificate,flush=True)
    by_n = []
    for n in range(1,7):
        rec = run(n)
        by_n.append(rec)
        print(n,rec['exact'],flush=True)
    out = dict(length_three=certificate, tested=by_n, formula=[counts(n) for n in range(1,13)])
    file = ROOT/'trials.json'
    if sys.argv[1:]:
        file.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
    check(json.loads(file.read_text(encoding='utf-8'))==out, 'saved trials')
    print('PASS')


if __name__=='__main__':
    main()
