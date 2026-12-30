"""Rank gained by the unprobed test, via the real Hamilton matrices."""
from pathlib import Path
from itertools import combinations, product
from functools import reduce
from operator import xor
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from path_audit import observations, extend, lengths, check

def audit(n):
    sets = [s for r in range(n) for s in combinations(range(1,n),r)]
    counts = dict.fromkeys(sets,0)
    for g in range(4):
        words = [w for w in product((1,2,3),repeat=n) if reduce(xor,w)==g]
        if not words:
            continue
        rows,_ = observations(n,words,g,sets)
        for s in sets:
            basis = []
            before = extend(basis,rows[s])
            counts[s] += extend(basis,rows[()])-before
    for s,y in counts.items():
        long = [t for t,l in enumerate(lengths(n,s)) if l>1]
        want = 4*int(any((b-a)%2 for a,b in zip(long,long[1:])))
        check(y==want,(n,s,y,want))
    return len(sets),sum(y==4 for y in counts.values())

if __name__=='__main__':
    for n in range(1,7):
        print('n, supports, gain-four supports:',n,*audit(n),flush=True)
