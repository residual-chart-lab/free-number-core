"""Real-basis checks for the signed response, without complexification.
Usage: python -IB signs.py [maximum length, default 6].
"""
from functools import lru_cache
from itertools import combinations, product
import sys

# e0=1, e1=i, e2=j, e3=k. Entries are (sign, index).
TABLE = (
    ((1,0),(1,1),(1,2),(1,3)),
    ((1,1),(-1,0),(1,3),(-1,2)),
    ((1,2),(-1,3),(-1,0),(1,1)),
    ((1,3),(1,2),(-1,1),(-1,0)),
)


def response(S, probes):
    """Direct reversed product, probes given as 1-based positions -> unit."""
    v = [0]*4
    for word,c in S.items():
        a = 0
        for j,q in enumerate(word,1):
            s,a = TABLE[q][a]
            c *= s
            if j in probes:
                s,a = TABLE[probes[j]][a]
                c *= s
        v[a] += c
    return v


def times(x,y):
    out = [0]*4
    for i,a in enumerate(x):
        for j,b in enumerate(y):
            s,k = TABLE[i][j]
            out[k] += s*a*b
    return out


@lru_cache(None)
def stf(k):
    """Entries with zero or one k-unit are free. All others follow by trace."""
    words = list(product((1,2,3),repeat=k))
    out = []
    for ck in range(2):
        for ci in range(k-ck+1):
            @lru_cache(None)
            def value(i,c):
                if c<=1:
                    return int((i,c)==(ci,ck))
                return -value(i+2,c-2)-value(i,c-2)
            S = {w:value(w.count(1),w.count(3)) for w in words}
            for u in product((1,2,3),repeat=max(0,k-2)):
                if k>=2 and sum(S[u+(a,a)] for a in (1,2,3)):
                    raise ArithmeticError('trace')
            out.append({w:c for w,c in S.items() if c})
    return out


def tensor(parts):
    ret = {():1}
    for S in parts:
        ret = {u+v:a*b for u,a in ret.items() for v,b in S.items()}
    return ret


def ordinary_contraction(parts, args):
    v = [1,0,0,0]
    for S in parts:
        k = len(next(iter(S)))
        y = [0]+[S.get(args[:k-1]+(i,),0) for i in (1,2,3)]
        args = args[k-1:]
        v = times(y,v)
    return v


def check(limit):
    for n in range(1,limit+1):
        entries = 0
        for d in range(n):
            for gaps in combinations(range(1,n),d):
                ends = [0]+[i for i in range(1,n) if i not in gaps]+[n]
                spaces = [stf(b-a) for a,b in zip(ends,ends[1:])]
                opposite_works = True
                for parts in product(*spaces):
                    T = tensor(parts)
                    for args in product((1,2,3),repeat=d):
                        got = response(T,dict(zip(gaps,args)))
                        coeffs = ordinary_contraction(parts,args)
                        expected = [(-2)**d*a for a in coeffs]
                        opposite = [-(-2)**d*a for a in coeffs]
                        if got != opposite:
                            opposite_works = False
                        if got != expected:
                            raise ArithmeticError((n,gaps,args,got,expected))
                        entries += 1
                if opposite_works:
                    raise ArithmeticError('no witness against opposite sign')
        print('n =',n,' checks =',entries,' top coefficient =',(-2)**(n-1),
              ' opposite sign works:',opposite_works,flush=True)
    S = {(1,1):1,(2,2):-1}
    T = tensor([S,{(3,):1},S])
    got = response(T,{1:1,4:1})
    if got != [0,0,0,4]:
        raise ArithmeticError(got)
    print('PASS: all placements, all product basis tensors, all probe basis inputs')
    print('length 5, gaps 1 and 4 at i,i:',got,'in (1,i,j,k)')


if __name__=='__main__':
    check(int(sys.argv[1]) if len(sys.argv)>1 else 6)
