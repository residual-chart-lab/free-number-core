"""Two reusable marks suffice for all placement distinctions. Python 3.10+.

advance(kept, incoming) is the online selector. It only inspects its arguments.
No archive, random choices, learned parameters, or global measurement cache.
"""
from itertools import combinations, product, permutations
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import ZERO, ID, q, d


def parallel(x, y):
    """Nonzero input matrices, proportional over the reals."""
    a, b = next((a,b) for u,v in zip(x,y) for a,b in zip(u,v) if a)
    return all(a*z == b*t for u,v in zip(x,y) for t,z in zip(u,v))


def advance(kept, incoming):
    if len(kept) > 2:
        raise ValueError("at most two old marks")
    marks = tuple(x for x in (*kept, incoming) if x != ZERO)
    if not marks:
        return ()
    data = tuple((x,q(x)) for x in marks)
    first = None
    for (x,u),(y,v) in combinations(data,2):
        if any(d(x,ID,y)):
            if not parallel(u,v):
                return (x,y)     # No blind direction ever again.
            if first is None:
                first = (x,y)
    if first:
        return first            # Noncommuting with a shared axis.
    for x,u in data:
        if not parallel(u,q(u)):
            return (x,)         # Simple spectrum, no exceptional tag.
    for (x,u),(y,v) in combinations(data,2):
        if not parallel(u,v):
            return (x,y)        # Commuting, different squared directions.
    for x,u in data:
        if not parallel(x,u):
            return (x,)         # A simple representative of the plane + tag.
    return marks[:1]            # One uniaxial line.


def select(stream):
    kept = ()
    for mark in stream:
        kept = advance(kept, mark)
    return kept


def merge(left, right):
    """Two independently reduced chunks; only the class is order invariant."""
    for x in right:
        left=advance(left,x)
    return left


def probe(kept, delta):
    """Return an insertion and a follow-up, or None if no distinction is possible."""
    for x,y in product(kept,repeat=2):
        if any(d(delta,q(y),x)):
            return x,y
    return None


def verify():
    from reader import compute, direct, update
    from gaps import (pairs, S,B,T,J,K, add,neg,scale,insert,signature,output,
                      vs,test)
    from bridge import diag
    from functools import lru_cache
    alphabet=(ZERO,B,S,T,J,K,add(B,S),diag(1,-2,1),add(S,K),add(T,J),
              diag(1,2,-3),diag(-2,1,1))
    # Only the verifier caches repeated calculations.
    ref=lru_cache(None)(compute)
    transition=lru_cache(None)(advance)
    count=[0,0,0]
    sizes=set()
    def visit(h,code,kept):
        test(len(kept)<=2 and all(x in h for x in kept),'alphabet')
        test(ref(kept)==code and direct(h)==code[0],'two marks vs all pairs')
        count[len(kept)]+=1
        sizes.add(len(code[0]))
        if len(h)<4:
            for x in alphabet:
                visit(h+(x,),update(code,x),transition(kept,x))
    visit((),compute(()),())
    test(sizes=={0,1,2,3,5},'all dimensions')
    print('PASS two: words',sum(count),'retained 0/1/2:',count)
    # The cyclic frame change acts transitively on these three marks.
    tri=(T,J,K)
    test(direct(tri)==() and all(direct((x,)) for x in tri),'symmetry')
    reps={frozenset(select(h)) for h in permutations(tri)}
    test(len(reps)==3 and all(direct(tuple(r))==() for r in reps),'three representatives')
    witness=(B,S,T,add(B,S))
    test([len(direct(witness[:i])) for i in range(5)]==[5,3,2,1,0],'chain')
    for h in permutations(witness):
        for i in range(5):
            for j in range(i,5):
                a,b,c=map(select,(h[:i],h[i:j],h[j:]))
                u,v=merge(merge(a,b),c),merge(a,merge(b,c))
                test(compute(u)==compute(v)==compute(h),'merge class')
    print('PASS merge: 360 ordered splits, three symmetric representatives, four strict changes.')
    # At a single known pair of positions, even unbounded copies of one
    # mark cannot detect the difference. A mixed two-mark test can.
    h=pairs(T,B,S)+pairs(add(B,S),add(B,neg(S)),scale(2,S))
    Q=signature(h)[2]
    for x in h:
        test(not any(d(B,Q,x)) and not any(d(B,q(x),x)),'all single-type powers')
    kept=select(iter(h))
    x,y=probe(kept,B)
    test(kept==(T,add(B,S)) and (x,y)==kept,'stored pair')
    def diff(f):
        return vs(output(insert(h,3,x)+f),output(insert(h,2,x)+f))
    test(diff(())==(0,0,0) and diff((y,))==(0,0,16),'sharp two-mark witness')
    print('PASS sharp case: retained T and B+S, gap 3 minus gap 2: 0 -> 16 k.')


if __name__=='__main__':
    verify()
