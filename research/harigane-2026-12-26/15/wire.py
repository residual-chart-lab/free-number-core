"""Identical ordinary maps; off-diagonal tests on a calibrated request/reply pair.
Python 3.10+. No dependencies. No external IO, all arithmetic exact.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from silver import (D,BASE,PAIRS,S,T,B,K,J,A,C,ZERO,ORIGIN,F,add,neg,scale,q,d,
                    sub,vsum,times,ladder,require,read,rho,Q,trace)


def coords(x):
    return F(x[0][0]-x[1][1],2),-F(x[2][2],2),x[0][1],x[0][2],x[1][2]


def wedge10(x,y):
    from itertools import combinations
    a,b=coords(x),coords(y)
    return tuple(a[i]*b[j]-a[j]*b[i] for i,j in combinations(range(5),2))


KERNEL=tuple(tuple(d(a,L,b) for a,b in PAIRS) for L in BASE)


def pack(r):
    """Five three-vectors: how this order would respond to five basis conditions."""
    return tuple(tuple(sum(c*v[i] for c,v in zip(r,col) if c) for i in D)
                 for col in KERNEL)


def weight(packet,condition):
    return tuple(times(c,x) for c,x in zip(condition,packet))


def combine(packet,condition):
    return vsum(*weight(packet,condition))


class Register:
    def __init__(self):
        self.u=ZERO
        self.r=(0,)*10
        self.l=(0,)*5

    def feed(self,x):
        self.r=vsum(self.r,wedge10(self.u,x))
        self.u=add(self.u,x)
        h=coords(q(x))
        self.l=vsum(self.l,h)
        return h


def packets(H):
    s=Register()
    orders,levels=[pack(s.r)],[s.l]
    for x in H:
        s.feed(x)
        orders.append(pack(s.r))
        levels.append(s.l)
    return orders,levels


def trial(data,t,s,u):
    """Query from u, reply built at s, decoded at t. No timing paradox."""
    orders,levels=data
    if not 0<=u<=s<=t<len(orders):
        raise ValueError('need 0 <= query <= reply <= decode <= n')
    # Same two ports and widths. One weights in the terminal, one in the supplier.
    request=levels[u]
    unweighted=orders[s]
    weighted=weight(orders[s],request)
    return combine(unweighted,levels[t]),vsum(*weighted)


def retain(bank,key,j,payload):
    """Newest independent original samples. Each suffix keeps its own span."""
    pivots={}
    result=[]
    for v,i,data in [(key,j,payload)]+bank:
        w=list(v)
        for k in sorted(pivots):
            if w[k]:
                w=sub(w,times(w[k],pivots[k]))
        k=next((k for k,x in enumerate(w) if x),None)
        if k is not None:
            pivots[k]=times(F(1,w[k]),w)
            result.append((v,i,data))
    return result


def scan(H):
    """Only the current state, two newest bases, and fixed-size witness records.
    Does not index H, change any mark or ask the physical system for a replay.
    """
    R,L=[],[]
    state=Register()
    high=[0,0]
    first=best=None
    for t,x in enumerate(H,1):
        old=state.l
        h=state.feed(x)
        L=retain(L,h,t,old)
        now=pack(state.r)
        candidates=[]
        for r,s,(p,old_y) in R:
            if any(combine(p,h)):
                candidates.append((t-s,'reply',s,s,combine(p,state.l),old_y))
                break
        for v,j,old_l in L:
            if any(combine(now,v)):
                candidates.append((t-j+1,'request',t,j-1,combine(now,state.l),combine(now,old_l)))
                break
        for lag,line,s,u,a,b in candidates:
            if a==b:
                # A later cancellation on the return wire can mask an earlier hit.
                require(best is not None and best['lag']<lag,'unexpected masking')
                continue
            w=dict(lag=lag,wire=line,t=t,s=s,u=u,local=a,remote=b)
            if first is None:
                first=w
            if best is None or lag<best['lag']:
                best=w
        R=retain(R,state.r,t,(now,combine(now,state.l)))
        high=[max(high[0],len(R)),max(high[1],len(L))]
    return dict(first=first,minimum=best,peak=high)


def family(m,sign=1):
    if not isinstance(m,int) or m<0 or sign not in (-1,1):
        raise ValueError("need m >= 0, sign +/-1")
    r=add(scale(2,S),B)
    z=neg(add(scale(3,S),scale(2,B)))
    yield from ((S,B,r,z) if sign==1 else (B,S,z,r))
    for j in range(2,m+2):
        yield scale(j,B)
        yield scale(-j,B)
    yield add(B,T)


def point(m,sign,s,t):
    """Direct evaluation K[s,t], not iterating over the m silent pairs."""
    if not isinstance(m,int) or m<0 or sign not in (-1,1):
        raise ValueError('invalid family')
    n=2*m+5
    if not 0<=s<=n or not 0<=t<=n:
        raise IndexError((s,t))
    # Evaluate the prefix states independently. The leading quartet is closed
    # with zero area; a partial pair in the middle cannot create any area.
    h=tuple(family(0,sign))
    a=rho(h[:min(s,4)])
    level=Q(h[:min(t,4)])
    r=max(0,min(t-4,2*m))
    p,odd=divmod(r,2)
    c=(p+1)*(p+2)*(2*p+3)//6-1
    level=add(level,scale(-2*c-odd*(p+2)**2,B))
    if t==n:
        level=add(level,q(h[4]))
    return ladder(a,level)


def demo():
    H=A+C
    packets6=packets(H)
    def line(t,s,u):
        return dict(t=t,s=s,u=u,values=trial(packets6,t,s,u))
    return dict(plain=trace(H),flip=scan(iter(H)),
                comparisons=[line(5,5,5),line(5,5,4),line(5,4,4),line(5,4,3)],
                distant=[dict(n=2*m+5,source=2,lag=2*m+3,
                              before=point(m,1,2,2*m+4),now=point(m,1,2,2*m+5),
                              reversed=point(m,-1,2,2*m+5)) for m in (0,10**12)])


if __name__=='__main__':
    import json
    print(json.dumps(demo(),default=str,indent=2))
