"""Stand-alone check of HARIGANE 13. Python >=3.10. No imports from the study."""
import hashlib
import json
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHA = {'context': '01303a8198eb77f440c805cebfa99f0bbf3354cd974ddd759f98d79de1fbdca6',
       'walk': '53dae715af1cd716fcb8a1d7a048c4f29ade8d225199c3f6ae36a6443af605e5'}


def require(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def load(name):
    data = (ROOT / (name + '.json')).read_bytes()
    require(hashlib.sha256(data).hexdigest() == SHA[name], name + '.json SHA-256')
    return json.loads(data)


def rat(values):
    return tuple(map(F, values))


def plus(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def times(k,v):
    return tuple(k*x for x in v)


def minus(a,b):
    return plus(a,times(-1,b))


# Flattened 3x3 matrices in row-major order. No stored order coefficients.
def make(coord):
    s,b,t,j,k = coord
    return (s+b,t,j,t,b-s,k,j,k,-2*b)


def coords(x):
    return ((x[0]-x[4])*F(1,2), -x[8]*F(1,2), x[1],x[2],x[5])


def unit(n,i):
    return tuple(int(k==i) for k in range(n))


D = range(3)
ZERO = (0,)*9
EYE = (1,0,0,0,1,0,0,0,1)
E = tuple(make(unit(5,i)) for i in range(5))
S,B,T,J,K = E
PAIRS = tuple(combinations(range(5),2))
START = ZERO,(0,)*81,ZERO
Z3 = (0,0,0)


def q(a):
    aa = tuple(sum(a[3*i+k]*a[3*j+k] for k in D) for i in D for j in D)
    return minus(aa,times(sum(aa[::4])*F(1,3),EYE))


def wedge(a,b):
    # Twice the antisymmetrized tensor. Its contraction with L is aLb-bLa.
    return tuple(x*w-y*z for x,y in zip(a,b) for z,w in zip(a,b))


def append(marks,seed=START):
    u,omega,l = seed
    for x in marks:
        omega = plus(omega,wedge(u,x))
        u = plus(u,x)
        l = plus(l,q(x))
    return u,omega,l


def score(sig):
    _,omega,l = sig
    at = ((2,1),(0,2),(1,0))
    return tuple(-2*sum(omega[9*(3*i+a)+3*b+j]*l[3*a+b] for a in D for b in D)
                 for i,j in at)


def pack(rq,u=ZERO):
    omega = START[1]
    for c,(a,b) in zip(rq[:10],PAIRS,strict=True):
        if c:
            omega = plus(omega,times(c,wedge(E[a],E[b])))
    return u,omega,make(rq[10:])


def bareiss(matrix,rhs=None):
    """Integer fraction-free elimination, optional back substitution."""
    n = len(matrix)
    require(all(len(row)==n for row in matrix),'not square')
    v = [list(map(F,row)) for row in matrix]
    if rhs is not None:
        for row,b in zip(v,rhs,strict=True):
            row.append(F(b))
    scale = 1
    for i,row in enumerate(v):
        m = lcm(*(x.denominator for x in row))
        v[i] = [int(x*m) for x in row]
        scale *= m
    sign = last = 1
    for j in range(n):
        k = next((i for i in range(j,n) if v[i][j]),None)
        if k is None:
            require(rhs is None,'singular solve')
            return F(0),()
        if k!=j:
            v[j],v[k] = v[k],v[j]
            sign *= -1
        pivot = v[j][j]
        for i in range(j+1,n):
            for h in range(j+1,len(v[i])):
                v[i][h],rest = divmod(pivot*v[i][h]-v[i][j]*v[j][h],last)
                require(rest==0,'non-exact division')
            v[i][j] = 0
        last = pivot
    x = []
    if rhs is not None:
        for i in range(n-1,-1,-1):
            r = v[i]
            x.insert(0,F(r[n]-sum(y*z for y,z in zip(r[i+1:n],x)),r[i]))
    return F(sign*last,scale),tuple(x)


def triangle(x):
    y = q(x)
    return x,y,times(-1,plus(x,y))


FIVE = tuple(map(triangle,(K,S,minus(J,K),minus(B,J),T)))
TWO = (S,plus(plus(T,J),K))


def matrix15():
    for k in FIVE:
        require(append(k)[0]==ZERO and score(append(k))==Z3,'not silent')
    # Numerically tabulate each column by actually feeding all three marks.
    cols = []
    for j in range(15):
        seed = pack(unit(15,j))
        cols.append(sum((minus(score(append(k,seed)),score(seed)) for k in FIVE),()))
    return tuple(zip(*cols))


def urows(vectors,l):
    return tuple(zip(*(sum((score((ZERO,wedge(a,x),l)) for x in vectors),())
                       for a in E)))


def adapt(known):
    # Use the first five rows. Independent of the first 5 responses except Q.
    for t in range(1,7):
        x,y = (times(t,m) for m in TWO)
        rows = urows([x],plus(known,q(x))) + urows([y],plus(known,q(y)))
        if bareiss(rows[:5])[0]:
            return t,(x,y),rows
    raise ArithmeticError('no admissible scale')


def recover(matrix,base,request):
    diff = sum((minus(request(k),base) for k in FIVE),())
    rq = bareiss(matrix,diff)[1]
    seed = pack(rq)
    require(score(seed)==base,'baseline drift')
    t,marks,rows = adapt(seed[2])
    right = sum((minus(request((x,)),score(append([x],seed))) for x in marks),())
    u = bareiss(rows[:5],right[:5])[1]
    require(sum(a*b for a,b in zip(u,rows[-1]))==right[-1],'sixth row')
    return t,pack(rq,make(u))


def answer(h):
    return score(append(h))


def history(x):
    y = plus(x,B)
    return (x,B,times(-1,x),times(-1,B),y,times(-1,y))


H,G = history(S),history(T)


def cut(left,right):
    # Observational route (no decomposition of the latent state).
    def mixed(a,b):
        return minus(minus(answer(a+b),answer(a)),answer(b))
    forward = mixed(left,right)
    reflected = mixed(left[::-1],right)
    a = times(F(1,2),plus(forward,times(-1,reflected)))
    b = times(F(1,2),plus(forward,reflected))
    # Compare with separate contractions.
    _,x,l = append(left)
    _,y,m = append(right)
    require(a==score((ZERO,x,m)) and b==score((ZERO,y,l)),'cut factors')
    require(answer(left)==answer(right)==answer(left+right)==Z3,'cut baseline')
    return a,b


def old(h):
    return score((ZERO,append(h)[1],EYE))


def block(x,sign=1):
    return tuple(times(sign,m) for m in (x,minus(B,x),times(-1,B)))


def silent():
    # A signed six-mark control. Verify the spatial swap using the induced
    # action on the S,T,B subspace, including the global sign change.
    p,r = block(S),block(T,-1)
    u = p+r
    require([append(u[:i])[0] for i in range(7)] ==
            [ZERO,S,B,ZERO,times(-1,T),times(-1,B),ZERO],'prefix sums')
    for x,y in zip(u,r+p):
        a,b,c,j,k = coords(x)
        require(j==k==0 and make((-c,-b,-a,0,0))==y,'signed swap')
    require(cut(p,r)==((0,0,-8),(0,0,8)),'signed six')
    require(answer(p[::-1]+r)==(0,0,16) and answer(p+r[::-1])==(0,0,-16),'signed reverse')
    # Same terminal state and all endpoint records, different internal cut.
    h = p+block(T)+block(times(-1,T))
    g = p+p+block(times(-1,S))
    want = ZERO,wedge(S,B),plus(times(-2,S),times(-4,B))
    require(append(h)==append(g)==want,'terminal')
    require(cut(h[:6],h[6:])==((0,0,8),(0,0,-8)) and
            cut(g[:6],g[6:])==(Z3,Z3),'cut 6')
    for v in (h,g):
        for i in range(len(v)):
            for n in (1,2):
                require(old(v[i:i+n])==answer(v[i:i+n])==Z3,'short window')
    require(old(h[1:4])==(0,0,-4) and answer(h[1:4])==(0,0,F(16,3)),'window')
    require(old(g[1:4])==answer(g[1:4])==Z3,'window control')
    # Realize an independent signed profile at the three interior cuts.
    profile = rat([0,1,-7,15,0])
    xs = [plus(times(F(1,4),S),times((b-a)/8,T)) for a,b in zip(profile,profile[1:])]
    example = sum(map(block,xs),())
    for v in (u,h,g,example):
        for i in range(len(v)+1):
            for part in (v[:i],v[i:]):
                require(old(part)==answer(part)==Z3,'not silent')
    for v in (h,g,example):
        m = len(v)//3
        for k in range(1,m):
            a,b = cut(v[:3*k],v[3*k:])
            total = Z3
            for i in range(k):
                for j in range(k,m):
                    total = plus(total,old(v[3*i+1:3*j+1]))
            require(a==times(2,total) and b==times(-1,a),'two-ended read')
            if v==example:
                require(a==(0,0,profile[k]),'profile')
    print('PASS signed 6, silent 9 vs 9, minimal 3-mark window, profile (1,-7,15)')


def cancel(question):
    # Sign flip, time reversal, then the eleven non-identity rotations in pairs.
    for m in reversed(question):
        yield times(-1,m)
    for m in question:
        for shift in D:
            for a,b in product([1,-1],repeat=2):
                if (shift,a,b)==(0,1,1):
                    continue
                h = (a,b,a*b)
                z = tuple(h[i]*h[j]*m[3*((i+shift)%3)+(j+shift)%3] for i in D for j in D)
                yield z
                yield times(-1,z)


def walk(matrix,h,record=None):
    # The request function itself has no original state or recorded answers.
    sig = append(h)
    start = len(h)
    log = []
    checks = []

    def request(k):
        nonlocal sig,start
        sig = append(k,sig)
        val = score(sig)
        replay = tuple(cancel(k))
        sig = append(replay,sig)
        end = start+len(k)+len(replay)
        log.append((start,start+len(k),end,k,val))
        checks.append(sig)
        start = end
        return val

    base = score(sig)
    t,decoded = recover(matrix,base,request)
    target = append(h)
    require(decoded==target and len(log)==7 and start==len(h)+408,'walk recovery')
    require(all(s==target for s in checks),'failed return')
    require(all(answer(h+x[3])==x[4] for x in log),'copy mismatch')
    if record is not None:
        require(t==record['adaptive_t'] and rat(record['baseline'])==base,'record baseline or t')
        for entry,want in zip(log,record['log'],strict=True):
            expected = (want['start'],want['read'],want['after'],
                        tuple(make(rat(q0)) for q0 in want['question']),rat(want['Y']))
            require(entry==expected,'walk record mismatch')
    return t


def main():
    cx,w = load('context'),load('walk')
    m = matrix15()
    require(m==tuple(map(rat,cx['matrix'])),'15x15 entries')
    det = bareiss(m)[0]
    require(det==F(cx['determinant']) and det,'det15')
    u = urows(TWO,EYE)
    require(u==tuple(map(rat,cx['sum_matrix'])) and bareiss(u[:5])[0]==384,'sum minor')
    print('PASS 225 entries, det',det,'prefix ranks 3,6,9,12,15; U minor 384')
    require(len(cx['tests'])==30,'context count')
    for case in cx['tests']:
        h = tuple(make(rat(s)) for s in case['history'])
        t,decoded = recover(m,answer(h),lambda k:answer(h+k))
        expected = pack(rat(case['rho']+case['Q']),make(rat(case['U'])))
        require(decoded==append(h)==expected and t==case['adaptive_t'],'context recovery')
    print('PASS adaptive recovery of 30 states')
    one,two = cut(H,G+H),cut(H+G,H)
    require(one==((0,0,32),(0,0,-32)) and two==one[::-1],'HGH split')
    print('PASS H|GH and HG|H: (32,-32) and (-32,32) on k; baseline 0')
    inputs = ((),H,G,H+G,(S,T,J,K,B),(T,J,B,T,times(-1,S),J,K))+FIVE
    require(w['marks_per_walk']==408,'walk size')
    for h,record in zip(inputs,w['walks'],strict=True):
        require(tuple(make(rat(s)) for s in record['initial'])==h,'initial marks')
        require(walk(m,h,record)==1,'unexpected t')
    print('PASS 11 x 408 new marks, 77 answers and full returns, all t=1')
    probe = (times(F(1,3),B),)*3
    require(append(probe)[2]==times(-1,q(S)),'singular test case')
    require(walk(m,probe)==2,'did not change t')
    print('PASS additional B/3 triple: t=1 singular; t=2 recovered, 408 marks')
    silent()


if __name__=='__main__':
    main()
