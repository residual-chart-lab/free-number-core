"""HARIGANE 01. Offline exact finite witnesses. Python 3.10+, stdlib."""
from itertools import combinations, permutations, product
from collections import Counter
from math import gcd
import json
from algebra import T as hamilton, D, st, mul, mv, rank, crossed

z=(0,0,0)
Z=(z,z,z)
S=st(1,-1,0,0,0)
T=st(0,0,1,0,0)
B=st(1,1,0,0,0)
U=st(0,0,0,1,0)
Y=st(0,1,0,0,0)
J=st(0,0,0,0,1)
I=((1,0,0),(0,1,0),(0,0,1))

def plus(a,b):
    return tuple(x+y for x,y in zip(a,b))
def sc(c,v):
    return tuple(c*x for x in v)
def scale(c,M):
    return tuple(sc(c,row) for row in M)
def add(A,B):
    return tuple(plus(x,y) for x,y in zip(A,B))
def d(A,B):
    M=mul(A,B)
    return tuple(-2*(M[i][j]-M[j][i]) for i,j in ((2,1),(0,2),(1,0)))
def read(C,p):
    return sc(-2,mv(C,p))
def join(left,right):
    A,p=left
    B,q=right
    return add(A,B),plus(plus(p,q),d(A,B))
def state(word):
    a=(Z,z)
    for m in word:
        a=join(a,(m,z))
    return a
def q3(word):
    # Three times the trace-free second moment
    M=Z
    for s in word:
        M=add(M,mul(s,s))
    return add(scale(3,M),scale(-sum(M[i][i] for i in D),I))
def widths(word):
    w=[d(x,y) for x,y in combinations(word,2)]
    r=[rank(w)]
    for _ in range(2):
        w=w+[mv(s,v) for s in word for v in w]
        r.append(rank(w))
    return r
def ray(v):
    # positive scaling only, retaining the sign
    g=gcd(*v)
    if g==0: raise ValueError('no direction')
    return tuple(x//g for x in v)
def orbit(word,n=6):
    q=q3(word)
    v=ray(state(word)[1])
    vs=[v]
    for _ in range(n):
        v=ray(read(q,v))
        vs.append(v)
    return vs
def weave(A,B,pattern):
    # Four quaternion letters, evaluated directly in reverse order.
    out=[0]*4
    for i,j,k,l in product(D,repeat=4):
        a,b=iter((i,j)),iter((k,l))
        seq=[next(a) if x=='S' else next(b) for x in pattern]
        r=1
        for x in reversed(seq):
            r=(1 if r>0 else -1)*hamilton[abs(r)-1][x+1]
        out[abs(r)-1]+=(1 if r>0 else -1)*A[i][j]*B[k][l]
    return tuple(out)
def loop(A,B):
    return A,B,scale(-1,A),scale(-1,B)

def test():
    basis=[st(*row) for row in ((1,0,0,0,0),(0,1,0,0,0),(0,0,1,0,0),
                                (0,0,0,1,0),(0,0,0,0,1))]
    words=sorted(set(''.join(w) for w in permutations('SSTT')))
    for a,b in product(basis,repeat=2):
        for w in words:
            actual=weave(a,b,w)
            expected={'STST':crossed(a,b),'TSTS':crossed(b,a)}.get(w,(0,0,0,0))
            assert actual==expected
        assert crossed(a,b)[1:]==d(a,b)
    for a,b,c in product(basis,repeat=3):
        assert state([a,b,c])==join(state([a]),state([b,c]))
        assert state(loop(a,b))==(Z,sc(2,d(a,b)))
    assert widths([S,T])==[1,1,1] and widths([S,T,B])==[1,1,1]
    assert widths([S,T,U])[-1]==3 and widths([S,B])==[0,0,0]
    assert widths([add(T,U),st(1,-2,0,0,0)])==[1,2,3]
    assert all(read(c,d(a,b))==z for a,b in combinations([S,T,B],2) for c in [a,b])
    assert read(B,d(S,T))==(0,0,16) and read(B,d(T,S))==(0,0,-16)
    pos=loop(S,T)
    neg=loop(T,S)
    flat=pos[:2]+pos[2:][::-1]
    assert state(flat)==(Z,z) and state(pos)==(Z,(0,0,8)) and state(neg)==(Z,(0,0,-8))
    assert state(pos+neg)==(Z,z) and state(neg+neg)==(Z,(0,0,-16))
    count=Counter()
    for w in permutations(pos):
        a,p=state(w)
        assert a==Z and p[:2]==(0,0) and q3(w)==scale(4,B)
        assert state(w[::-1])==(a,sc(-1,p))
        count[read(B,p)[2]]+=1
    assert count=={-32:4,0:16,32:4}
    # A local reversible read and a separate contact veto.
    def call(word,allowed):
        if not allowed: return []
        result=read(B,state(word)[1])
        return [result] if any(result) else []
    assert call(pos,True)==[(0,0,32)] and call(pos,False)==call(flat,True)==[]
    moving=loop(scale(2,S),scale(2,T))+loop(Y,J)
    assert state(moving)==(Z,(8,0,32))
    assert q3(moving)==scale(4,st(2,5,0,0,0))
    track=orbit(moving)
    assert track==[ray(((-2)**n,0,4*7**n)) for n in range(len(track))]
    assert orbit(moving[::-1])==[sc(-1,t) for t in track]
    # Cancellation of sum and crossed area can still leave the second moment.
    assert state((S,scale(-1,S)))==state([]) and q3((S,scale(-1,S)))!=Z
    fixed=pos+(S,scale(-1,S))
    alternating=pos+(B,scale(-1,B))
    assert state(fixed)==state(alternating)==state(pos)
    assert q3(fixed)==scale(6,B) and q3(alternating)==scale(-2,B)
    assert orbit(fixed)==[(0,0,1)]*7
    assert orbit(alternating)==[(0,0,(-1)**n) for n in range(7)]
    # Direct response using the sum of composed operators, no Q construction.
    for w in (fixed,alternating,moving):
        v=state(w)[1]
        for target in orbit(w):
            assert ray(v)==target
            accum=z
            for M in w:
                sq_norm=sum(a*a for row in M for a in row)
                accum=plus(accum,plus(sc(sq_norm,v), sc(-3,mv(M,mv(M,v)))))
            v=accum
    # Same present gate for + and -, distinguish them using a common future.
    assert bool(call(pos,True))==bool(call(neg,True))
    assert not call(pos+neg,True) and call(neg+neg,True)==[(0,0,-64)]
    future=(scale(-2,S),T)
    assert all(bool(call(pos+(x,),True))==bool(call(neg+(x,),True)) for x in basis)
    assert call(pos+future,True)==[] and call(neg+future,True)==[(0,0,-64)]
    return dict(weave_basis_tests=len(words)*25,associativity_basis_tests=125,
        example_weaves={w:weave(S,T,w) for w in words},
        order_counts_by_B_output_z=dict(sorted(count.items())),
        closed_words={k:dict(total=state(w)[0],p=state(w)[1],response=read(B,state(w)[1]),
                             three_Q=q3(w),widths=widths(w))
                       for k,w in [('positive',pos),('negative',neg),('backtrack',flat)]},
        future_binary_after_minus_two_S_then_T=[bool(call(w+future,True)) for w in (pos,neg)],
        equal_states_different_recurrence=[dict(state=state(w),three_Q=q3(w),rays=orbit(w))
                                            for w in (fixed,alternating)],
        internally_generated=dict(p=state(moving)[1],three_Q=q3(moving),
                                  signed_rays=track,reverse_history=orbit(moving[::-1])))
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    print(json.dumps(test(),indent=2))
