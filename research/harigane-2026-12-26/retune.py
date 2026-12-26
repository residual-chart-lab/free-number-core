"""Given eigenvalues and an orthonormal eigenframe, synthesize a cancelling pair.
Floating-point spot tests only. The exact argument is in note 04.
"""
from itertools import product
from math import atan2, cos, pi, sqrt
import json
from wire import I, S, T, Y, J, scale, add, mul, state, q3, d, loop, ray, read

def transpose(A):
    return tuple(zip(*A))

def diagonal_in(R,values):
    D=tuple(tuple(t if i==j else 0 for j in range(3)) for i,t in enumerate(values))
    return mul(mul(R,D),transpose(R))

def make_X(vals,frame):
    a,b,c=vals
    assert abs(a+b+c)<1e-10
    radius=sqrt(2*sum(t*t for t in vals)/3)
    phi=atan2((c-b)/sqrt(3),a)
    return diagonal_in(frame,[sqrt(radius)*cos(phi/2-2*pi*i/3) for i in range(3)])

def err(M):
    return max(abs(t) for row in M for t in row)

def audit():
    # Rational rotations about two different axes, plus one mixed frame
    P=scale(1/5,((3,0,4),(0,5,0),(-4,0,3)))
    R=scale(1/13,((13,0,0),(0,5,-12),(0,12,5)))
    worst=n=0
    for f in [I,P,R,mul(P,R)]:
        for a,b in product(range(-8,9),repeat=2):
            vals=(a,b,-a-b)
            desired=diagonal_in(f,vals)
            X=make_X(vals,f)
            w=(X,scale(-1,X))
            u,p=state(w)
            delta=scale(1/3,q3(w))
            worst=max(worst,err(u),max(map(abs,p)),abs(sum(X[i][i] for i in range(3))),
                      err(add(transpose(X),scale(-1,X))),err(add(delta,scale(-1,desired))))
            n+=1
    assert worst<1e-12
    history=loop(scale(2,S),scale(2,T))+loop(Y,J)
    assert ray(d(*history[:2]))==I[2] and ray(d(*history[4:6]))==I[0]
    X=make_X((-14/3,-17/3,31/3),I)
    after=history+(X,scale(-1,X))
    assert state(history)==state(after)
    goal=diagonal_in(I,(-2,1,1))
    assert err(add(scale(1/3,q3(after)),scale(-1,goal)))<1e-12
    def rollout(w):
        v=state(w)[1]
        M=q3(w)
        for _ in range(20):
            v=read(M,v)
            v=tuple(t/sqrt(sum(a*a for a in v)) for t in v)
        return v
    k,i=rollout(history),rollout(after)
    assert k[2]>.999999 and i[0]>.999999
    return dict(frames=4,trials=n,max_absolute_error=worst,
                steering=dict(initial_p=state(history)[1],X=X,original_at_20=k,retuned_at_20=i))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    print(json.dumps(audit(),indent=2))
