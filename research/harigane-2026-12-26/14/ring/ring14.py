"""HARIGANE 14: all twelve one-input questions on six unlabelled seats.
No imports outside the Python 3.10+ standard library. No file access.
Python -IB ring14.py
"""
from math import isqrt


def check(ok, *msg):
    if not ok:
        raise ArithmeticError(msg)


# Exact outward rounding on scaled integers. Avoid treating a small number as zero.
D = 10**55
WIDTH = D // 10**7


def ceildiv(n, d):
    return -((-n) // d)


class Box:
    def __init__(self, lo, hi):
        check(lo <= hi, 'bad endpoints')
        self.lo, self.hi = lo, hi

    def __add__(a, b):
        return Box(a.lo + b.lo, a.hi + b.hi)

    def __mul__(a, b):
        v = [x*y for x in (a.lo, a.hi) for y in (b.lo, b.hi)]
        return Box(min(v)//D, ceildiv(max(v), D))

    def inv_root(a):
        check(a.lo > 0, 'no nonzero input certificate')
        low, high = isqrt(a.lo*D), isqrt(a.hi*D)+1
        return Box(D*D//high, ceildiv(D*D, low))

    def sign(a):
        check(a.hi < 0 or a.lo > 0, 'unresolved sign')
        return -1 if a.hi < 0 else 1


ONE = Box(D,D)
TWO = ONE + ONE


def point(triple, radius):
    a,b,d = triple
    check(d > 0 and a*a+b*b == d*d, 'unit input')
    return tuple(Box(i*D//d-radius, ceildiv(i*D,d)+radius) for i in (a,b))


def add(a,b):
    return (a[0]+b[0],a[1]+b[1])


def mul(t,a):
    return (t*a[0],t*a[1])


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]


def update(left, z, right):
    u = add(z,add(left,right))
    v = add(u,mul(TWO*dot(z,u),z))
    return mul(dot(v,v).inv_root(),v)


def step(state):
    return tuple(update(state[j-1],z,state[(j+1)%6]) for j,z in enumerate(state))


def profile(state):
    """At j, vary j-1 (other fixed at j+1), and vary j+1 (other at j-1)."""
    edges = tuple((ONE+TWO*dot(z,state[(j+1)%6])).sign() for j,z in enumerate(state))
    counts = []
    for j,z in enumerate(state):
        count = 0
        for incoming in (-1,1):
            b = add(z,state[(j-incoming)%6])
            side = (dot(b,b)+Box(-D,-D)).sign()
            check(side == edges[(j if incoming == -1 else j-1)], 'edge duality')
            count += int(side < 0)
        counts.append(count)
    return tuple(i for i,s in enumerate(edges) if s<0), tuple(counts)


I, M = (1,0,1), (-1,0,1)
A = ((-15,8,17),(-8,-15,17),I,(-8,15,17),(-15,-8,17),M)
B = (I,(-99,20,101),(48,-55,73),(5,12,13),(48,-55,73),(21,20,29))
C = (I,(-28,45,53),(0,-1,1),(24,7,25),(-20,21,29),(-12,-35,37))


def replace1(a,z):
    return (a[0],z,*a[2:])


# Negative edge indices at t=0,1. The t=2 invariant region is checked below.
CASES = {
    'birth': (A, ((),(1,2))),
    'adjacent': (B, ((0,1),(1,2))),
    'adjacent +I': (replace1(B,I), ((),())),
    'adjacent -I': (replace1(B,M), ((0,1),(1,))),
    'opposite': (C, ((0,1),(3,4))),
    'opposite +I': (replace1(C,I), ((),(3,4))),
}


def evaluate(seeds, radius):
    a = tuple(point(z,radius) for z in seeds)
    states = a, step(a), step(step(a))
    result = tuple(map(profile,states))
    for j,z in enumerate(states[-1]):
        check(dot(z,states[-1][(j+1)%6]).lo>0,'failed invariant region')
    for t in range(2):
        for j,v in enumerate(result[t][1]):
            if v!=1:
                check(dot(states[t][j],states[t+1][j]).sign()==1-v,'turn sign')
    return result


def act(s,k,p):
    return tuple(s[(k+p*j)%6] for j in range(6))


def original(s):
    # Same complex update as HARIGANE 12. Floating-point cross-check only.
    def nxt(j,z):
        u = s[j-1] + z + s[(j+1)%6]
        a = 2*u+z*z*u.conjugate()
        return a/abs(a)
    return tuple(nxt(j,z) for j,z in enumerate(s))


def floats(seed):
    s = tuple(complex(a,b)/d for a,b,d in seed)
    return (s,original(s),original(original(s)))


def main():
    for name,(seed,expected) in CASES.items():
        result = evaluate(seed,WIDTH)
        check(tuple(e for e,_ in result)==(*expected,()),name)
        check(evaluate(seed,0)==result,name,'exact inputs')
        for state,(e,_) in zip(floats(seed),result):
            check(tuple(j for j,x in enumerate(state)
                        if abs(x+state[(j+1)%6]) < 1)==e,'complex cross-check')
        for p in (1,-1):
            for k in range(6):
                changed = evaluate(act(seed,k,p),WIDTH)
                for (e,v),(a,u) in zip(result,changed):
                    image = tuple(sorted((p*(i-k)-(p==-1))%6 for i in e))
                    check(image==a and act(v,k,p)==u,'dihedral covariance')
        print(name.ljust(15),' -> '.join(''.join(map(str,v)) for e,v in result))
    # Removing the initial seat 1 cannot alter the view at 4 after one step.
    a,b = floats(C),floats(replace1(C,I))
    check(a[1][3:6]==b[1][3:6] and a[2][4]==b[2][4],'causal cone')
    print('PASS ring14: 6 cases, 12 relabelings each, coordinate error <= 1e-7, acute tail.')


if __name__=='__main__':
    main()
