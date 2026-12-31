"""Exact real-3D matrix lenses and the old HARIGANE 03 commutator output.

Run python -IB replay.py. No packages, no network. --write refreshes results.json.
"""
import argparse
import json
import sys
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import algebra as old
import bridge as ref

D = range(3)
I, S, B, T, J, K = ref.ID, *ref.BASE
mat, mul, add, scale = ref.mat, ref.mul, ref.add, ref.scale
mv = old.mv
zero = (0, 0, 0)


def check(test, reason):
    if not test:
        raise ArithmeticError(reason)


def tr(a):
    return sum(a[i][i] for i in D)


def transpose(a):
    return tuple(zip(*a))


def det(m):
    return sum(a*b for a,b in zip(m[0],old.cross(m[1],m[2])))


def minus(u,v):
    return tuple(a-b for a,b in zip(u,v,strict=True))


def times(c,v):
    return tuple(c*a for a in v)


def transform(m,a):
    x = mul(mul(m, a), transpose(m))
    return add(x,scale(-F(tr(x),3),I))


def p03(history):
    """One streaming scan. Only running U, p and the incoming mark are needed."""
    total, p = ref.ZERO, zero
    for a in history:
        delta = old.crossed(total, a)[1:]
        p = tuple(x+y for x,y in zip(p,delta))
        total = add(total,a)
    return p


def lens(history, m):
    return p03(transform(m,a) for a in history)


def calibrated(m, p):
    return times(F(1,det(m)),mv(transpose(m),p))


def two_reads(history, q):
    """Replay a reusable raw tuple twice, given q; no p or rho supplied."""
    c = 1+max(sum(map(abs,row)) for row in q)
    plus, minus_m = (add(scale(c,I),scale(s,q)) for s in (1,-1))
    both = [calibrated(m,lens(history,m)) for m in (plus,minus_m)]
    return times(F(1,4*c), minus(*both))


# Simultaneous storage protocol for unknown future Q. The basis order is S B T J K.
LENSES = (I,add(scale(2,I),S),add(scale(3,I),B),add(scale(2,I),T))
PAIRS = tuple(combinations(ref.BASE,2))


def code(history):
    """Each new lens sees exactly the original marks, never another lens's output."""
    a,b,c,d = [lens(history,m) for m in LENSES]
    return a+b+c+(d[2],)


def invert(matrix):
    size = len(matrix)
    rows = [list(map(F,row)) + [F(i == j) for j in range(size)]
            for i,row in enumerate(matrix)]
    determinant = F(1)
    for j in range(size):
        k = next(k for k in range(j,size) if rows[k][j])
        if j != k:
            determinant = -determinant
            rows[k],rows[j] = rows[j],rows[k]
        pivot = rows[j][j]
        determinant *= pivot
        rows[j] = [a/pivot for a in rows[j]]
        for k in range(size):
            if k != j:
                rows[k] = [a-rows[k][j]*b for a,b in zip(rows[k],rows[j])]
    return determinant, [row[size:] for row in rows]


def reconstruct(stored,inverse):
    """Return the coefficients of rho in the fixed basis of ten wedges."""
    return [sum(x*y for x,y in zip(row,stored,strict=True)) for row in inverse]


def future_read(coeff,q):
    out = zero
    for c,(a,b) in zip(coeff, PAIRS, strict=True):
        # d(a,q,b) = -2 axl(a q b - b q a).
        out = tuple(x+c*y for x,y in zip(out,ref.d(a,q,b)))
    return out


def exchanges():
    rows = []
    for a,b in product((1,-1),repeat=2):
        h = ref.loop(S,B) if a == 1 else ref.loop(B,S)
        x = add(B,scale(b,T))
        k = (x,scale(-1,x))
        uh,ph,qh,rh,yh = ref.inspect(h)
        uk,pk,qk,rk,yk = ref.inspect(k)
        check(uh == uk == ref.ZERO and ph == pk == yh == yk == zero, 'solo')
        check(not rk and qh == scale(F(-4,3),B),'separate records')
        check(qk == add(qh,scale(4*b,T)), 'host weight')
        m = add(scale(F(7,3),I),scale(F(1,4),qk))
        check(m == add(I,scale(F(1,2),mul(x,x))), 'mark vs weight')
        check(mul(m,m) == add(scale(F(19,3),I),qk) and det(m)==9,'M squared')
        raw = lens(h,m)
        y = minus(calibrated(m,raw),times(F(19,3),ph))
        check(raw == (0,0,96*a*b) and y == (0,0,32*a*b), 'exchange')
        check(y == ref.by_probes(rh,qk) == two_reads(h,qk), 'two scans')
        check(ref.inspect(h+k) == ref.inspect(k+h) and ref.observation(h+k)==y,'order')
        check(ref.rho(h+k)==rh and ref.rho(k+h)==rh,'area invariance')
        x0 = add(B,scale(b,S))
        k0 = (x0,scale(-1,x0))
        m0 = add(scale(F(7,3),I),scale(F(1,4),ref.state(k0)[2]))
        check(lens(h,m0)==ref.observation(h+k0)==zero,'diagonal control')
        rows.append(dict(a=a,b=b,Q_K=qk,M=m,raw_p=raw,Y=y))
    return rows


def run():
    checks = 0
    # Include a reflected nonsymmetric matrix so transpose and orientation matter.
    lenses = (*LENSES,((1,2,0),(0,1,1),(0,0,-2)))
    for m in lenses:
        l = mul(transpose(m),m)
        c = F(tr(l),3)
        target = add(l,scale(-c,I))
        for h in PAIRS:
            check(calibrated(m,lens(h,m)) == ref.by_probes(ref.rho(h),l), 'Gram identity')
            check(minus(calibrated(m,lens(h,m)),times(c,p03(h))) ==
                  ref.by_probes(ref.rho(h),target), 'one scan plus stored p')
            checks += 1

    # Compute the independent responses to all ten wedge basis inputs.
    rows = transpose([code(h) for h in PAIRS])
    ranks = [ref.rank(rows[:n]) for n in (3,6,9,10)]
    determinant,inverse = invert(rows)
    check(ranks == [3,6,9,10] and determinant == -3131031158784000,'memory')
    check(all(row[0]==0 for row in rows[:9]) and rows[9][0]==48, 'last coordinate')
    for j,h in enumerate(PAIRS):
        check(reconstruct(code(h),inverse)==[int(i==j) for i in range(10)],'inverse')
    # Check all five traceless weights, not only the examples in the note.
    check(ref.area_rank(ref.BASE)==10,'traceless separation')
    histories = [*PAIRS, (), ref.loop(S,B), ref.loop(B,S), (S,B,T,J,K),
                 (add(S,K),scale(F(-1,3),T),add(B,J))]
    future = 0
    for h in histories:
        coeff = reconstruct(code(h),inverse)
        area = ref.rho(h)
        for q in (*ref.BASE,ref.state(h)[2]):
            target = ref.by_probes(area,q)
            check(future_read(coeff,q)==target==two_reads(h,q),'future Q')
            future += 1
    h1,h2 = ref.loop(S,B),ref.loop(B,S)
    check(ref.state(h1)==ref.state(h2),'old record equality')
    probes = [ref.read(h1,l) for l in ref.BASE]
    check(probes==[zero,zero,(0,0,8),(0,8,0),(8,0,0)],'off-diagonal channels')
    return dict(replay_identity_tests=checks,future_read_tests=future,
                output_order=['i','j','k'],exchanges=exchanges(),
                basis=['S','B','T','J','K'],column_order=[''.join(x) for x in combinations('SBTJK',2)],
                lenses=LENSES,stored_components=['ijk','ijk','ijk','k'],
                matrix=rows,determinant=determinant,prefix_ranks=ranks,
                diagonal_loop_p=[lens(h1,m) for m in LENSES],
                reversed_loop_p=[lens(h2,m) for m in LENSES])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    result=run()
    data=json.dumps(result,default=lambda x: int(x) if x.denominator==1 else str(x),indent=2)+'\n'
    path=HERE/'results.json'
    if args.write:
        path.write_bytes(data.encode('ascii'))
    else:
        check(path.read_text(encoding='ascii')==data,'results.json mismatch')
    print('PASS',result['replay_identity_tests'],'lens checks,',
          result['future_read_tests'],'future reads, 4 exchanges, ranks',result['prefix_ranks'])
