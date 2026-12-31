"""Exact future-context tests on finite real STF words. No external packages."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import argparse
import json
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'replay'))
import bridge as b
import replay as rp
from bridge import S,B,T,J,K,ID,BASE,add,scale,neg,d,q,read,state,rho,rank
from observe import certificate,clean

ORDER=tuple(combinations(BASE,2))
ZERO=(0,0,0)
X5=(K,S,add(J,neg(K)),add(B,neg(J)),T)
X2=(S,add(T,J,K))


def check(ok,msg):
    if not ok:
        raise ArithmeticError(msg)


def lin(*pairs):
    return tuple(sum(c*v[i] for c,v in pairs) for i in range(3))


def triple(x):
    y=q(x)
    return x,y,neg(add(x,y))


def loop(x):
    return b.loop(x,B)+(add(B,x),neg(add(B,x)))


def coords(x):
    return ((x[0][0]-x[1][1])*F(1,2),-x[2][2]*F(1,2),x[0][1],x[0][2],x[1][2])


def matrix(c):
    return add(*(scale(y,x) for x,y in zip(BASE,c,strict=True)))


def order(c):
    return clean((w,a*t) for a,(x,y) in zip(c,ORDER,strict=True)
                 for w,t in b.wedge(x,y).items())


def join(a,c):
    u,r,l=a
    v,s,m=c
    return add(u,v), clean((k,t) for part in (r,s,b.wedge(u,v)) for k,t in part.items()), add(l,m)


def stats(h):
    u,_,l=state(h)
    return u,rho(h),l


def Y(h):
    # The observed value uses only the full concatenated history.
    return read(h,state(h)[2])


def interaction(h,k):
    return lin((1,Y(h+k)),(-1,Y(h)),(-1,Y(k)))


def joint_rows(k):
    u,p,l=state(k)
    check(u==b.ZERO and p==Y(k)==ZERO,'partner not silent')
    cols=[d(a,l,c) for a,c in ORDER]+[read(k,x) for x in BASE]
    return list(zip(*cols))


def det7(mat):
    # Modular cross-check via elimination with no rational inverse.
    rows=[[F(x).numerator*pow(F(x).denominator,-1,7)%7 for x in row] for row in mat]
    value=1
    for i in range(len(rows)):
        j=next(k for k in range(i,len(rows)) if rows[k][i])
        if i!=j:
            rows[i],rows[j]=rows[j],rows[i]
            value=-value
        value=value*rows[i][i]%7
        for k in range(i+1,len(rows)):
            c=rows[k][i]*pow(rows[i][i],-1,7)
            rows[k]=[(a-c*b0)%7 for a,b0 in zip(rows[k],rows[i])]
    return value


def recover(baseline, five, singles, inv15, inv5):
    """No direct access to history or its state. Inputs are ten observed 3-vectors."""
    rhs=sum((lin((1,v),(-1,baseline)) for v in five),())
    x=rp.reconstruct(rhs,inv15)
    r,l=order(x[:10]),matrix(x[10:])
    check(b.by_probes(r,l)==baseline,'baseline prediction')
    dots=()
    for a,(v1,v2) in zip(X2,singles,strict=True):
        known=b.by_probes(r,q(a))
        f1=lin((1,v1),(-1,baseline),(-1,known))
        f2=lin((1,v2),(-1,baseline),(-4,known))
        aa=b.mul(a,a)
        tr=sum(aa[i][i] for i in range(3))
        dots+=lin((F(1,tr),f2),(-F(2,tr),f1))
    u=matrix(rp.reconstruct(dots[:5],inv5))
    check(dots==sum((d(u,ID,a) for a in X2),()),'sixth consistency')
    return (u,r,l),x


def adaptive_tail(w,r,answer):
    """Select t using recovered Q alone. Only two new calls reach the seat."""
    for t in range(1,7):
        xs=[scale(t,x) for x in X2]
        weights=[add(w,q(x)) for x in xs]
        rows=[row for x,l in zip(xs,weights) for row in zip(*(d(a,l,x) for a in BASE))]
        if rank(rows[:5])==5:
            vals=[answer(x) for x in xs]
            rhs=sum((lin((1,v),(-1,b.by_probes(r,l))) for v,l in zip(vals,weights)),())
            return t, matrix(rp.reconstruct(rhs[:5],rp.invert(rows[:5])[1]))
    raise ArithmeticError('degree-five minor')


def test_reversal():
    h,k=loop(S),loop(T)
    records=[]
    for l in (h,k):
        u,p,w=state(l)
        check(u==b.ZERO and p==Y(l)==ZERO,'self leakage')
        cert=certificate('order',4,rho(l).items())
        g=cert['global_test']
        check(g['status']=='exact_depth' and g['d']==2 and g['witness']['J']==(1,3),'support')
        check(all(not any(map(F,row['q'])) or {1,3}<=set(row['J']) for row in cert['data']),'partial')
        records.append(dict(Q=w,actual=cert['actual'],test=g))
    grid=[]
    for a in (1,-1):
        for c in (1,-1):
            left,right=h[::a],k[::c]
            v=interaction(left,right)
            l=b.by_probes(rho(left),state(right)[2])
            r=b.by_probes(rho(right),state(left)[2])
            check(l==(0,0,32*a) and r==(0,0,-32*c),'two influences')
            check(v==Y(right+left)==(0,0,32*(a-c)),'reversal')
            grid.append(dict(H=a,K=c,from_H_order=l,from_K_order=r,Y=v))
    return dict(local=records,grid=grid)


def run():
    partners=tuple(map(triple,X5))
    m=sum((joint_rows(k) for k in partners),[])
    ranks=[rank(m[:i]) for i in range(3,16,3)]
    det,inv=rp.invert(m)
    check(ranks==[3,6,9,12,15] and det==F(-697674487562240,129140163)
          and det7(m)==3,'five probes')
    m5=[row for x in X2 for row in zip(*(d(a,ID,x) for a in BASE))]
    det5,inv5=rp.invert(m5[:5])
    check(det5==384,'linear sum recovery')
    # Cases include all ten order coordinates, variable Q and open sums.
    h,k=loop(S),loop(T)
    pool=[(),h,k,h+k,h[::-1]+k]+list(partners)
    pool.extend((x,y,neg(add(x,y))) for x,y in ORDER)
    pool.extend((a,) for a in BASE)
    pool.extend((a,S,T,J,K,B,neg(a),T) for a in BASE)
    targets=[(),(T,),(J,B),h,k,partners[2]]
    signatures=[stats(t) for t in targets]
    trials=[]
    for H in pool:
        y=Y(H)
        five=[Y(H+l) for l in partners]
        singles=[(Y(H+(x,)),Y(H+(scale(2,x),))) for x in X2]
        (u,r,w),x=recover(y,five,singles,inv,inv5)
        check((u,r,w)==stats(H),'state recovery')
        t,u2=adaptive_tail(w,r,lambda a:Y(H+(a,)))
        check(u==u2, 'adaptive recovery')
        for target,sig in zip(targets,signatures):
            future=join((u,r,w),sig)
            check(future==stats(H+target),'product')
            check(b.by_probes(future[1],future[2])==Y(H+target),'prediction')
        trials.append(dict(history=list(map(coords,H)),baseline=y,five=five,
                           singles=singles,adaptive_t=t,U=coords(u),rho=x[:10],Q=x[10:]))
    # Force one singular choice and verify the adaptive rule really skips it.
    rejection,u2=adaptive_tail(neg(q(S)),{},lambda x: d(B,add(neg(q(S)),q(x)),x))
    check(rejection>1 and u2==B,'exceptional scale')
    return dict(order=[''.join(p) for p in combinations('SBTJK',2)],basis=list('SBTJK'),
                X5=list(map(coords,X5)),X2=list(map(coords,X2)),ranks=ranks,matrix=m,
                determinant=det,det_mod_7=det7(m),sum_matrix=m5,minor=det5,
                exceptional_scale=rejection,reversal=test_reversal(),tests=trials,
                future_tests=len(trials)*len(targets))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    opts=ap.parse_args()
    result=run()
    obj=json.loads(json.dumps(result,default=str))
    path=ROOT/'context.json'
    if opts.write:
        path.write_bytes((json.dumps(obj,indent=2)+'\n').encode('ascii'))
    check(obj==json.loads(path.read_text(encoding='ascii')),'context.json mismatch')
    print('PASS context: 15+5 coordinates, 30 reconstructions, 180 future predictions and 4 reversals.')
