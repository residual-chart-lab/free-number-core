"""HARIGANE 14. Update the geometry of placement tests, without a mark archive."""
import sys, argparse, json
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from gaps import (S,B,T,J,K,BASE,ZERO,ID,add,neg,q,d,coord,signature,
                  silent,output,pairs,scale,test,vs)
from bridge import diag,edge,mul


def vec(x):
    return tuple(F(t) for t in x)


def mark(c):
    return add(*(scale(t,x) for t,x in zip(c,BASE,strict=True)))


def identity(n):
    return tuple(vec(i==j for j in range(n)) for i in range(n))


def rref(rows):
    rows=[list(vec(row)) for row in rows if any(row)]
    piv=[]
    if not rows:
        return (),()
    for j in range(len(rows[0])):
        i=len(piv)
        at=next((k for k in range(i,len(rows)) if rows[k][j]),None)
        if at is None:
            continue
        rows[i],rows[at]=rows[at],rows[i]
        s=rows[i][j]
        rows[i]=[x/s for x in rows[i]]
        for k in range(len(rows)):
            if k!=i and rows[k][j]:
                a=rows[k][j]
                rows[k]=[x-a*y for x,y in zip(rows[k],rows[i])]
        piv.append(j)
    return tuple(piv),tuple(map(tuple,rows[:len(piv)]))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def restrict(subspace, constraints):
    """Intersect a row-basis subspace with the kernel of linear measurements."""
    if not subspace:
        return ()
    p,rows=rref(tuple(dot(v,eq) for v in subspace) for eq in constraints)
    result=[]
    for j,row in enumerate(subspace):
        if j in p:
            continue
        result.append(tuple(x-sum(line[j]*subspace[i][k] for i,line in zip(p,rows))
                            for k,x in enumerate(row)))
    return rref(result)[1]


ALL=identity(5)


@lru_cache(None)
def equations(x,l):
    return tuple(zip(*(d(a,l,x) for a in BASE)))


@lru_cache(None)
def central(subspace,x):
    return restrict(subspace,equations(x,ID))


@lru_cache(None)
def line(x):
    if x==ZERO:
        return ()
    def tr(y):
        return sum(y[j][j] for j in range(3))
    xx=mul(x,x)
    if tr(xx)**3!=6*tr(mul(xx,x))**2:
        return ()
    return rref([coord(x)])[1]


def meet_tag(u,x):
    if x==ZERO:
        return u
    t=line(q(x))
    return t if u is None or u==t else ()


def update(code,x):
    """Compressed transition only. No access to old inputs or previous answers.

    code = (basis of invisible directions, tag). A nonempty tag denotes one
    of the three possible exceptional lines when the basis spans a plane.
    """
    n,tag=code
    if not n or x==ZERO:
        return code
    if len(n)==1:
        return (n,()) if q(x)!=ZERO and line(q(x))==n else ((),())
    if len(n)==5:
        prior=None
    elif len(n)==3:
        prior=ALL
        for c in n:
            prior=central(prior,mark(c))
        test(len(prior)==1,'unique axis')
    else:
        test(len(n)==2,'possible commuting dimensions')
        prior=tag
    nxt=central(n,x)
    u=meet_tag(prior,x)
    if len(nxt)==1:
        return (nxt,()) if u==nxt else ((),())
    return nxt,(u if len(nxt)==2 else ())


def direct(h):
    """Independent reference: all actually seen letter pairs, no classification."""
    return direct_set(frozenset(h))


@lru_cache(None)
def direct_set(pool):
    constraints=(row for x,y in product(pool,repeat=2) for row in equations(x,q(y)))
    return restrict(ALL,constraints)


def compute(h):
    code=(ALL,())
    for x in h:
        code=update(code,x)
    return code


def accepts(code,x):
    return len(rref(code[0]+(coord(x),))[1])==len(code[0])


def adjacent(h):
    """Old/new positions of the final gap tested by raw reinsertion, an exact
    difference of the with/without-followup readings for every seen pair."""
    return all(not any(d(h[-1],q(y),x)) for x,y in product(set(h),repeat=2))


def four():
    bs=tuple(diag(*(1 if j!=i else -2 for j in range(3))) for i in range(3))
    ij=((1,2),(0,2),(0,1))
    ss=tuple(diag(*(int(j==a)-int(j==b) for j in range(3))) for a,b in ij)
    ts=tuple(edge(a,b) for a,b in ij)
    blocks=[pairs(x,s,s,s) for x,s in zip(bs,ss)]
    histories=[a+a for a in blocks]+[blocks[0]+blocks[1]]
    ans=[]
    for n,h in enumerate(histories):
        test(len(h)==16 and signature(h)==(ZERO,{},ZERO) and silent(h),'equal end')
        start=compute(h)
        test(start[0]==direct(h)==ALL[:2],'equal present plane')
        row=[]
        for j,(t,b) in enumerate(zip(ts,bs)):
            hist=h+(t,b)
            step1=update(start,t)
            step2=update(step1,b)
            test(not accepts(start,t) and not adjacent(h+(t,)),'first cannot tell')
            v=accepts(step1,b)
            test(step2[0]==direct(hist) and v==adjacent(hist)==(j==n),'second splits')
            row.append(int(v))
        ans.append(dict(sequence=[coord(a) for a in h], plane=start[0],
                        exceptional=start[1],two_letter=row))
    test(len({compute(h) for h in histories})==4,'four codes')
    # For each no, find a measured difference using an actual seen pair.
    for i,h in enumerate(histories):
        for j,(x,z) in enumerate(zip(ts,bs)):
            if i==j:
                continue
            g=h+(x,z)
            a,b=next((a,b) for a,b in product(dict.fromkeys(g),repeat=2) if any(d(z,q(b),a)))
            left,right=g[:-1]+(a,z),g+(a,)
            y0=vs(output(right),output(left))
            y1=vs(output(right+(b,)),output(left+(b,)))
            test(vs(y1,y0)==tuple(2*t for t in d(z,q(b),a)),'direct observations')
            ans[i].setdefault('witnesses',[]).append(dict(axis=j+1,x=coord(a),
                    y=coord(b),no_tail=y0,tail=y1))
    return ans


def sweep():
    alphabet=(ZERO,B,S,T,J,add(B,S),diag(1,-2,1),add(S,K),add(T,J))
    seen=set()
    count=0
    def visit(h,code):
        nonlocal count
        ref=direct(h)
        test(code[0]==ref,'unexpected closure')
        seen.add(len(ref))
        count+=1
        if len(h)==4:
            return
        for x in alphabet:
            nxt=update(code,x)
            test(accepts(code,x)==accepts(nxt,x),'last gap identity')
            visit(h+(x,),nxt)
    visit((),(ALL,()))
    test(seen=={0,1,2,3,5},'all dimensions')
    return count


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    report=dict(axes='1,2,3',basis='S B T J K',examples=four(),words=sweep())
    obj=json.loads(json.dumps(report,default=lambda x:int(x) if x.denominator==1 else str(x)))
    dest=ROOT/'reader.json'
    if args.write:
        dest.write_bytes((json.dumps(obj,indent=2)+'\n').encode('ascii'))
    test(obj==json.loads(dest.read_text(encoding='ascii')),'reader.json mismatch')
    print('PASS reader: 4 distinct future profiles,',report['words'],'words including empty.')
