"""First visible supports of a rational real tensor in the words i,j,k.

python -IB jump.py iijj=1 jjii=-1
python -IB jump.py --test
No matrix ranks or depth scan in the decoder. Complexity can be exponential.
"""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations, product
import sys


# Numeric order 0,1,2 corresponds to decreasing lex order E > H > F.
def marks(w):
    return tuple(i+1 for i,(a,b) in enumerate(zip(w,w[1:])) if a==0 or b==2)


def ranges(w):
    last = 0
    locked = set(marks(w))
    for i in range(1,len(w)+1):
        if i not in locked:
            yield w[last:i]
            last = i


def triples(k,r):
    """All digit words of sum r, in leading-first order."""
    if k==0:
        if not r:
            yield ()
        return
    for first in range(max(0,r-2*(k-1)),min(r,2)+1):
        for tail in triples(k-1,r-first):
            yield (first,)+tail


@lru_cache(maxsize=512)
def block(w):
    # Coefficient of t^r in (E+tH-t^2 F)^{tensor k}, normalized.
    return [(a,(-1)**(a.count(2)+w.count(2))) for a in triples(len(w),sum(w))]


def basis(w):
    for terms in product(*(block(part) for part in ranges(w))):
        key,sign = (),1
        for part,z in terms:
            key += part
            sign *= z
        yield key,sign


def split(tensor):
    """Quaternion units i=iH, j=E-F, k=i(E+F). Split real and imaginary parts."""
    choices = {'i': (1,), 'j': (0,2), 'k': (0,2)}
    data = [defaultdict(Fraction),defaultdict(Fraction)]
    if not tensor or len({len(w) for w in tensor})!=1 or not next(iter(tensor)):
        raise ValueError("Use words of one common positive length")
    for word,c in tensor.items():
        powers = len(word)-word.count('j')
        for out in product(*(choices[q] for q in word)):
            neg = sum(q=='j' and a==2 for q,a in zip(word,out))
            data[powers%2][out] += Fraction(c)*(-1)**(powers//2+neg)
    return data


def adapted(data):
    """Unitriangular back substitution over the rationals."""
    queue = []
    data = dict(data)
    for key in data:
        heappush(queue,key)
    while queue:
        w = heappop(queue)
        m = data.pop(w)
        if not m:
            continue
        yield w,m
        for u,c in basis(w):
            if u==w:
                continue
            if u not in data:
                data[u] = 0
                heappush(queue,u)
            data[u] -= c*m


def minimal(supports):
    found = []
    for k in sorted(set(supports),key=lambda x:(len(x),x)):
        if not any(set(j).issubset(k) for j in found):
            found.append(k)
    return found


def decode(tensor):
    """Return all inclusion-minimal working gap sets, [] for the zero tensor."""
    return minimal(marks(w) for part in split(tensor) for w,c in adapted(part))


# Independent reference in the original real quaternion basis. Used only for tests.
def mul(a,b):
    sign = 1 if a==0 or b==0 or (a,b) in ((1,2),(2,3),(3,1)) else -1
    return sign, a^b


def raw(tensor):
    n = len(next(iter(tensor)))
    record = []
    for d in range(n):
        for cuts in combinations(range(1,n),d):
            for args in product((1,2,3),repeat=d):
                probes = dict(zip(cuts,args))
                total = [0]*4
                for w,c in tensor.items():
                    s,h = Fraction(c),0
                    for i,q in enumerate(w,1):
                        for v in (' ijk'.index(q),probes.get(i,0)):
                            sign,h = mul(v,h)
                            s *= sign
                    total[h] += s
                if any(total):
                    record.append(cuts)
                    break
    return minimal(record)


def test():
    from random import Random
    rng = Random(629)
    count = 0
    for n in range(1,8):
        for w in product(range(3),repeat=n):
            b = list(basis(w))
            if b[0]!=(w,1) or any(v<=w for v,c in b[1:]):
                raise ArithmeticError(w)
            if list(adapted(dict(b)))!=[(w,1)]:
                raise ArithmeticError('basis inverse')
    for n in range(1,6):
        words = [''.join(w) for w in product('ijk',repeat=n)]
        groups = defaultdict(list)
        for w in words:
            sign,h = 1,0
            for q in w:
                factor,h = mul(' ijk'.index(q),h)
                sign *= factor
            groups[h].append((w,sign))
        tests = [{words[0]:0},{words[-1]:1}]
        for group in groups.values():
            tests.extend({u:a,v:-b} for (u,a),(v,b) in zip(group,group[1:]))
        for _ in range(10):
            tests.append({w:rng.randint(-3,3) for w in rng.sample(words,min(4,len(words)))})
        # Pure top spin: real part of (i + sqrt(-1) j)^{tensor n}.
        top = {w:(-1)**(w.count('j')//2) for w in words if 'k' not in w and w.count('j')%2==0}
        tests.append(top)
        if decode(top)!=[tuple(range(1,n))]:
            raise ArithmeticError(n)
        for x in tests:
            if decode(x)!=raw(x):
                raise ArithmeticError(x)
            count += 1
    print('PASS: basis through n=7 and',count,'real quaternion examples through n=5')


if __name__=='__main__':
    if sys.argv[1:]==['--test']:
        test()
    else:
        data = defaultdict(Fraction)
        for arg in sys.argv[1:] or ['iijj=1','jjii=-1']:
            w,c = arg.split('=')
            data[w] += Fraction(c)
        result = decode(data)
        print('input:',dict(data))
        print('first depth:',len(result[0]) if result else 'never (zero tensor)')
        print('minimal supports (1-based):',result)
