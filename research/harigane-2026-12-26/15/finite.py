"""A finite communication experiment: 96 marks per input, 6 per condition.
Python 3.10+, standard library. Independent integer prefix accumulator below.
"""
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from silver import (PAIRS,ID,S,T,J,B,K,add,neg,scale,eliminate,ORIGIN,ZERO,
                    read,rho,Q,ladder,require,Y)
from width import reader_rows
from bridge import mat
from wire import coords,pack,combine

WEIGHTS=(B,T,J,K)
PICKS=((1,2,3),(4,5,6),(7,6,8),(6,9,10))
LETTERS='BTJK'
BITS=tuple(product((1,-1),repeat=10))


def dual():
    # Select ten independent rows, invert over Q, and clear denominators.
    all_rows=reader_rows(WEIGHTS)
    chosen=[all_rows[j] for j in (0,1,2,3,4,5,6,8,10,11)]
    det=eliminate(chosen,[0]*10)[0]
    require(det,'independent rows')
    blocks=[]
    vectors=[]
    for i in range(10):
        v=eliminate(chosen,tuple(8*int(i==j) for j in range(10)))[1]
        seq=()
        for c,(x,y) in zip(v,PAIRS):
            if c:
                require(int(c)==c,'integral loops')
                z=scale(int(c),x)
                seq+=(z,y,neg(z),neg(y))
        vectors.append(tuple(map(int,v)))
        blocks.append(seq)
    return det,tuple(vectors),tuple(blocks)


DET,VECTORS,BLOCKS=dual()
PAD=tuple(x for w in (B,scale(3,J),J,scale(4,K)) for x in (w,neg(w)))


def history(bits):
    if len(bits)!=10 or any(x not in (-1,1) for x in bits):
        raise ValueError('need ten signs')
    return sum((h if bit==1 else h[::-1] for bit,h in zip(bits,BLOCKS)),())+PAD


def pair_seq(*xs):
    return tuple(z for x in xs for z in (x,neg(x)))


def moved(m,i,j):
    rest=3-i-j
    order=(i,j,rest)
    return mat(lambda a,b:m[order.index(a)][order.index(b)])


PROBES=(pair_seq(S,S,scale(2,S)),)+tuple(
    pair_seq(*(moved(m,i,j) for m in (add(B,T),S,S)))
    for i,j in ((0,1),(0,2),(1,2)))


def stream_int(seq):
    """Update 5 U, 10 area and 9 entries of 3Q directly from integer marks."""
    u=[0]*5
    v=[0]*10
    q3=[0]*9
    for m in seq:
        a,b,c=m[0]
        e,f=m[1][1:]
        g=m[2][2]
        # Doubled S,B coordinates handle the rotated diagonal probes.
        x=(a-e,-g,2*b,2*c,2*f)
        pair=0
        for i in range(5):
            for j in range(i+1,5):
                v[pair]+=u[i]*x[j]-u[j]*x[i]
                pair+=1
        u=[i+j for i,j in zip(u,x)]
        diag=(a*a+b*b+c*c,b*b+e*e+f*f,c*c+f*f+g*g)
        tr=sum(diag)
        d=3*(a*b+b*e+c*f)
        h=3*(a*c+b*f+c*g)
        k=3*(b*c+e*f+f*g)
        step=(3*diag[0]-tr,d,h,d,3*diag[1]-tr,k,h,k,3*diag[2]-tr)
        q3=[i+j for i,j in zip(q3,step)]
    require(all(c%2==0 for c in u) and all(c%4==0 for c in v),'final integrality')
    return tuple(c//2 for c in u),tuple(c//4 for c in v),tuple(q3)


def observe_all():
    views=[]
    p_old=[]
    for bits in BITS:
        hist=history(bits)
        u,v,w=stream_int(hist)
        require(len(hist)==96 and not any(u+w),'nonzero base')
        p_old.append(tuple(sum(a*b for a,b in zip(row,v)) for row in reader_rows((ID,))))
        out=[]
        for probe,L,indices in zip(PROBES,WEIGHTS,PICKS):
            up,vp,wp=stream_int(probe)
            require(not any(up+vp) and wp==sum(scale(12,L),()),'probe')
            # Each segment is closed, so the two states add.
            total3=tuple(i+j for i,j in zip(w,wp))
            finish=mat(lambda i,j:total3[3*i+j]//3)
            require(sum(scale(3,finish),())==total3,'fractional final condition')
            ans=combine(pack(v),coords(finish))
            expected=tuple(64*bits[i-1] for i in indices)
            require(ans==expected,'sign extraction')
            out.append(ans)
        views.append(tuple(out))
    return views,p_old


def partitions(items):
    if not items:
        yield ()
        return
    x=items[0]
    for p in partitions(items[1:]):
        yield ((x,),)+p
        for i in range(len(p)):
            yield p[:i]+((x,)+p[i],)+p[i+1:]


def check():
    for i,h in enumerate(BLOCKS):
        require(len(h)>0 and add(*h)==ZERO,'open block')
        for L,indices in zip(WEIGHTS,PICKS):
            expected=tuple(16*int(k==i+1) for k in indices)
            require(ladder(rho(h),L)==read(h,L)==expected,'dual basis')
    for p,L in zip(PROBES,WEIGHTS):
        require(Q(p)==scale(4,L) and add(*p)==ZERO and not rho(p),'channel')
    views,old=observe_all()
    require(len(set(views))==1024,'joint recovery')
    group_cost={}
    for mask in range(1,16):
        ids=tuple(i for i in range(4) if mask&(1<<i))
        count=len({tuple(v[i] for i in ids) for v in views})
        require(count==2**len(set().union(*(PICKS[i] for i in ids))),'group count')
        group_cost[''.join(LETTERS[i] for i in ids)]=count
    costs=[]
    for p in partitions(tuple(range(4))):
        key=[''.join(LETTERS[i] for i in ids) for ids in p]
        costs.append((len(key),key,max(group_cost[x] for x in key)))
    mins=[min(c for m,p,c in costs if m<=r) for r in range(1,5)]
    require(len(costs)==15 and mins==[1024,64,32,8],'communication bound')
    samples=[]
    for i in (0,16):
        h=history(BITS[i])
        require(Q(h)==ZERO and Y(h)==ORIGIN and read(h,ID)==old[i],'control read')
        samples.append(dict(bits=BITS[i],p=old[i],answers=views[i]))
    require(old[0]==old[16] and views[0][0]==views[16][0] and
            views[0][1]!=views[16][1],'flip 6')
    return dict(histories=len(views),conditions=4,checks=len(views)*4,
                determinant=DET,vectors=VECTORS,blocks=[len(h) for h in BLOCKS],
                samples=samples,subsets=group_cost,partitions=costs,
                min_replies=mins)


if __name__=='__main__':
    import json
    print(json.dumps(check(),default=str,indent=2))
