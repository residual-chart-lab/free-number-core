"""Exact optimal full-depth encoder and constructive inverse. Python 3.10+.
Words use i,j,k in original order. Probe label s denotes j+k in ONE slot.
No imports from previous releases. All data arithmetic uses integers/rationals.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product, combinations

Z = (0,0,0,0)
ONE = (1,0,0,0)
I, J, K = (0,1,0,0), (0,0,1,0), (0,0,0,1)
AX = 'ijk'
P = dict(zip('1ijks', [ONE,I,J,K,(0,0,1,1)]))
NINE = tuple(x+y for x in AX for y in AX)
SEVEN = ('ii','ij','ik','ji','kj','sk','js')
# The first component of the weighted sum vanishes on pure triples.
WEIGHT = ((1,-1,0,0),(0,0,0,-1),(0,0,0,-1),(0,0,-1,1),Z,Z,ONE)


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def scale(c,a):
    return tuple(c*x for x in a)


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def mul(u,v):
    a,b,c,d = u
    e,f,g,h = v
    return (a*e-b*f-c*g-d*h, a*f+b*e+c*h-d*g,
            a*g-b*h+c*e+d*f, a*h+b*g-c*f+d*e)


def inv(q):
    a,b,c,d = q
    return scale(F(1,sum(t*t for t in q)), (a,-b,-c,-d))


def expand(pair):
    return tuple(a+b for a in ('jk' if pair[0]=='s' else pair[0])
                 for b in ('jk' if pair[1]=='s' else pair[1]))


@lru_cache(None)
def plan(n):
    """Return (probes, weight) pairs. At odd n only, weights give a parity check."""
    if type(n) is not int or n<1:
        raise ValueError('positive integer length required')
    if n==1:
        return (('',ONE),)
    if n%2==0:
        return tuple((x+p,Z) for p,_ in plan(n-1) for x in AX)
    trials = []
    for t,(p,h) in enumerate(plan(n-2)):
        if t==0:
            trials.extend((b+p,mul(g,h)) for b,g in zip(SEVEN,WEIGHT))
        else:
            weights = {b:Z for b in NINE}
            for b,g in zip(SEVEN,WEIGHT):
                for r in expand(b):
                    weights[r] = add(weights[r],mul(g,h))
            trials.extend((b+p,h_child) for b,h_child in weights.items())
    return tuple(trials)


def schedule(n):
    return tuple(p for p,_ in plan(n))


def exact_schedule(n,d):
    """Determine the entire through-d response using only depth-d queries.
    '1' leaves one gap shut. Exactly d non-'1' slots. For d<n-1 only ijk.
    """
    if type(d) is not int or type(n) is not int or not 0<=d<n:
        raise ValueError('expected 0 <= d < n')
    if d==n-1:
        yield from schedule(n)
        return
    if d==0:
        yield '1'*(n-1)
        return
    for p in exact_schedule(n-1,d-1):
        for x in AX:
            yield x+p
    # Supports of size d missing gap 1: read their remaining innovations.
    for opened in combinations(range(2,n),d):
        cuts = [0]+[i for i in range(1,n) if i not in opened]+[n]
        groups = []
        for k,(start,end) in enumerate(zip(cuts,cuts[1:])):
            length = end-start-1
            words = ['j'*a+'k'*(length-a) for a in range(length+1)]
            if start and end<n:
                words += ['i'+'j'*a+'k'*(length-1-a) for a in range(length)]
            groups.append(words)
        for blocks in product(*groups):
            yield '1'.join(blocks)


def value(word,probes):
    if len(word)!=len(probes)+1:
        raise ValueError('length mismatch')
    v = P[word[0]]
    for a,p in zip(word[1:],probes):
        v = mul(P[a],mul(P[p],v))
    return v


def encode(n,tensor):
    """Sparse word -> coefficient dictionary to list of four-component trials."""
    trials = schedule(n)
    out = [Z]*len(trials)
    for w,c in tensor.items():
        if len(w)!=n or not set(w)<=set(AX) or not isinstance(c,(int,F)):
            raise ValueError('use same-length ijk words and exact coefficients')
        for t,p in enumerate(trials):
            out[t] = add(out[t],scale(c,value(w,p)))
    return out


def peel(rows):
    """Invert f(p) = sum_a B_a p a. Rows ordered i,j,k."""
    out = []
    for a in AX:
        v = Z
        for p,q in zip(AX,rows):
            if a!=p:
                v = add(v,mul(q,mul(P[p],P[a])))
        out.append(scale(F(-1,2),v))
    return out


def pair(rows):
    """Return the nine quaternion coefficients C_ab in sum C_ab q b p a."""
    first = [peel([rows[p+q] for p in AX]) for q in AX]
    return [c for a in range(3) for c in peel([v[a] for v in first])]


def seed(rows):
    """Recover the pure C_ab from seven readouts using the real-part table."""
    full = {b:rows[b] for b in SEVEN[:5]}
    full.update(jk=Z, kk=rows['sk'], jj=rows['js'], ki=Z)
    # RHS of the 3 x 3 system is the negative initial scalar defect.
    d = [-4*c[0] for c in pair(full)]
    z0, zk = d[7], -d[3]
    zj = d[6]+zk
    z = (z0, 2*z0-d[0], zj, zk)
    w = (d[2]+zj, -d[1]-zj+zk, z0-d[4], -d[5])
    full.update(jk=z, kk=minus(rows['sk'],z), jj=minus(rows['js'],z), ki=w)
    result = pair(full)
    if any(c[0] for c in result):
        raise ValueError('inconsistent exact data: scalar parity check failed')
    return result


def _decode(n,rows):
    if n==1:
        if rows[0][0]:
            raise ValueError('expected imaginary value')
        return list(rows[0][1:])
    if n%2==0:
        parts = [peel(rows[k:k+3]) for k in range(0,len(rows),3)]
        return [c for col in zip(*parts) for c in _decode(n-1,col)]
    old = plan(n-2)
    total = [Z]*9
    rest = []
    for t in range(1,len(old)):
        start = 7+9*(t-1)
        known = pair(dict(zip(NINE,rows[start:start+9])))
        rest.append(known)
        total = [add(z,mul(old[t][1],c)) for z,c in zip(total,known)]
    # Form the seven responses of sum_t h_t C_t using measured data only.
    virtual = [mul(old[0][1],v) for v in rows[:7]]
    for t in range(1,len(old)):
        start = 7+9*(t-1)
        block = dict(zip(NINE,rows[start:start+9]))
        for j,b in enumerate(SEVEN):
            for p in expand(b):
                virtual[j] = add(virtual[j],mul(old[t][1],block[p]))
    known_sum = seed(dict(zip(SEVEN,virtual)))
    inverse = inv(old[0][1])
    first = [mul(inverse,minus(x,z)) for x,z in zip(known_sum,total)]
    return [v for col in zip(first,*rest) for v in _decode(n-2,col)]


def decode(n,values):
    """Ordered measured values -> sparse input dictionary. No rounding."""
    rows = tuple(tuple(q) for q in values)
    if len(rows)!=len(plan(n)) or any(len(q)!=4 or not all(
            isinstance(z,(int,F)) for z in q) for q in rows):
        raise ValueError('expected one exact 4-vector per trial')
    coeffs = _decode(n,rows)
    return {''.join(w):c for w,c in zip(product(AX,repeat=n),coeffs,strict=True) if c}


if __name__=='__main__':
    n = 5
    test = {'iikii':1,'iikjj':-1,'jjkii':-1,'jjkjj':1}
    measured = encode(n,test)
    answer = decode(n,measured)
    if answer!=test:
        raise ArithmeticError('round trip')
    print('length',n,'trials',len(measured),'reconstructed',answer)
