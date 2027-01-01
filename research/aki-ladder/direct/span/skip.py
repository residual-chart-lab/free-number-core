"""Power repeated TT segments without expanding words, probes or witnesses.

Each retained segment map is a quaternion matrix divided by a positive
rational. Internal linear dependence is tested over the reals. The exact
magnitude remains in the witness as a product of factors with multiplicities.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd,lcm
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from span import (UNIT,Z,add,mul,rat,require,block4,harmonic,sparse,solve,response)


@dataclass(frozen=True,eq=False)
class PathNode:
    length: int
    cost: int
    scale: Fraction
    left: object = None
    right: object = None
    core: tuple = ()
    label: str = ""

    def at(self,t):
        """Letter's following probe, 1-based. '1' means no insertion."""
        if t<1 or t>self.length:
            raise IndexError(t)
        p=self
        while not p.label:
            if t<=p.left.length:
                p=p.left
            else:
                t-=p.left.length
                p=p.right
        return p.label

    def kth(self,k):
        """Position and direction of the k-th inserted probe, 1-based."""
        if k<1 or k>self.cost:
            raise IndexError(k)
        p=self
        offset=0
        while not p.label:
            if k<=p.left.cost:
                p=p.left
            else:
                k-=p.left.cost
                offset+=p.left.length
                p=p.right
        return offset+1,p.label

    def factors(self):
        """Visit a shared subexpression once, not once per use."""
        stack,seen=[self],set()
        while stack:
            p=stack.pop()
            if p in seen:
                continue
            seen.add(p)
            if not p.label:
                stack.extend((p.left,p.right))
        counts={self:1}
        factors={}
        # Each child is strictly shorter than its parents.
        for p in sorted(seen,key=lambda p:-p.length):
            count=counts[p]
            if p.scale != 1:
                factors[p.scale]=factors.get(p.scale,0)+count
            if not p.label:
                for sub in (p.left,p.right):
                    counts[sub]=counts.get(sub,0)+count
        return factors,len(seen)


@dataclass(frozen=True)
class Segment:
    rows: int
    cols: int
    length: int
    choices: tuple  # sorted pairs (normalized matrix, PathNode)


def apply(core,x):
    return tuple(tuple(mul(UNIT[x],(0,*cell)) for cell in row) for row in core)


def compose(a,b):
    """Row = incoming bond, column = outgoing. Apply a first, then b."""
    out=[]
    for row in a:
        col=[Z]*len(b[0])
        for q,brow in zip(row,b,strict=True):
            if q!=Z:
                for j,w in enumerate(brow):
                    if w!=Z:
                        col[j]=add(col[j],mul(w,q))
        out.append(tuple(col))
    return tuple(out)


def normal(matrix):
    flat=[v for row in matrix for q in row for v in q]
    den=lcm(*(v.denominator for v in flat))
    num=[v.numerator*(den//v.denominator) for v in flat]
    g=gcd(*num)
    if not g:
        return None
    vec=tuple(v//g for v in num)
    it=iter(vec)
    norm=tuple(tuple(tuple(next(it) for _ in range(4)) for q in row)
               for row in matrix)
    return vec,norm,Fraction(g,den)


def reduce_choices(rows,cols,n,candidates):
    echelon=[]
    kept=[]
    for cost,raw,link in sorted(candidates,key=lambda c:c[0]):
        data=normal(raw)
        if data is None:
            continue
        v,norm,s=data
        for j,u in echelon:
            if v[j]:
                v=tuple(u[j]*x-v[j]*y for x,y in zip(v,u))
                g=gcd(*v)
                if g>1:
                    v=tuple(x//g for x in v)
        for j,x in enumerate(v):
            if x:
                echelon.append((j,v))
                kept.append((norm,PathNode(n,cost,s,**link)))
                break
        if len(kept)==4*rows*cols:
            break
    return Segment(rows,cols,n,tuple(kept))


def one(core,options="1ijk"):
    """One letter with its following gap. At the last letter use options='1'."""
    c=tuple(tuple(tuple(rat(a) for a in cell) for cell in row) for row in core)
    if (not c or not c[0] or any(len(r)!=len(c[0]) for r in c)
        or any(len(v)!=3 for r in c for v in r)):
        raise ValueError("nonempty rectangular core of triples required")
    if not options or not set(options)<=set(UNIT):
        raise ValueError("probe choices must be a nonempty subset of 1ijk")
    data=((int(x!='1'),apply(c,x),dict(core=c,label=x)) for x in options)
    return reduce_choices(len(c),len(c[0]),1,data)


def chain(*segments):
    if not segments:
        raise ValueError("need a segment")
    a=segments[0]
    for b in segments[1:]:
        if a.cols!=b.rows:
            raise ValueError("bond mismatch")
        data=((p.cost+q.cost,compose(x,y),dict(left=p,right=q))
              for x,p in a.choices for y,q in b.choices)
        a=reduce_choices(a.rows,b.cols,a.length+b.length,data)
    return a


def power(block,count):
    if (type(count) is not int or count<1 or block.rows!=block.cols):
        raise ValueError("square segment and a positive integer required")
    acc=None
    while count:
        if count&1:
            acc=block if acc is None else chain(acc,block)
        count//=2
        if count:
            block=chain(block,block)
    return acc


def witness(seg):
    """Return (signed primitive four-vector, compressed witness) or None.

    Use only a closed segment with the final following gap forced to '1'.
    """
    if (seg.rows,seg.cols)!=(1,1):
        raise ValueError("boundary bonds must both be 1")
    if not seg.choices:
        return None
    matrix,path=seg.choices[0]
    if path.at(path.length)!='1':
        raise ValueError("last gap must be closed")
    return matrix[0][0],path


def replay(path):
    """Check scaling and cost using the stored derivation, without expanding it."""
    memo={}
    def visit(p):
        if p in memo:
            return memo[p]
        if p.label:
            cost=int(p.label!='1')
            length=1
            raw=apply(p.core,p.label)
        else:
            cost=p.left.cost+p.right.cost
            length=p.left.length+p.right.length
            raw=compose(visit(p.left),visit(p.right))
        vec,matrix,s=normal(raw)
        require((cost,length,s)==(p.cost,p.length,p.scale),"node summary")
        memo[p]=matrix
        return matrix
    return visit(path)[0][0]


def harmonic_jump(n):
    if n<3:
        raise ValueError("demo uses n>=3")
    first,middle,last=harmonic(3)
    return chain(one(first),power(one(middle),n-2),one(last,'1'))


def blocks_jump(m):
    if m<2:
        raise ValueError("demo uses m>=2")
    cores=block4()
    head=chain(*(one(c) for c in cores[:-1]))
    block=chain(head,one(cores[-1]))
    return chain(power(block,m-1),head,one(cores[-1],'1'))


def long_ends(a,b,c):
    if min(a,b,c)<1:
        raise ValueError("three positive run lengths required")
    def letters(ch,n):
        return power(one(sparse({ch:1})[0]),n)
    t=chain(*(one(q) for q in sparse({'ii':1,'jj':-1})))
    middle=chain(letters('i',a),t,letters('k',b),t)
    if c>1:
        middle=chain(middle,letters('j',c-1))
    return chain(middle,one(sparse({'j':1})[0],'1'))


def small_test():
    rng=Random(314159)
    calls=0
    for n in range(1,8):
        for trial in range(6):
            dims=[1]+[rng.randint(1,2) for _ in range(n-1)]+[1]
            tt=tuple(tuple(tuple(tuple(Fraction(rng.randint(-1,1),rng.randint(1,3))
                                      for _ in range(3)) for _ in range(b))
                            for _ in range(a)) for a,b in zip(dims,dims[1:]))
            scope=[i for i in range(1,n) if rng.randrange(3)]
            for fixed in (True,False):
                opts='ijk' if fixed else '1ijk'
                segs=[one(q,opts if i in scope else '1') for i,q in enumerate(tt,1)]
                while len(segs)>1:
                    z=rng.randrange(len(segs)-1)
                    segs[z:z+2]=[chain(*segs[z:z+2])]
                calls+=1
                w=witness(segs[0])
                ref=solve(tt,scope,fixed)
                require((w is None)==(ref['d'] is None),"zero")
                if w is None:
                    continue
                vec,p=w
                require((n,ref['d'],vec)==(p.length,p.cost,replay(p)),"depth")
                positions=tuple(t for t in range(1,n) if p.at(t)!='1')
                require(len(positions)==p.cost and set(positions)<=set(scope)
                        and (not fixed or set(positions)==set(scope)),"scope")
                xs=''.join(p.at(t) for t in positions)
                require(all(p.kth(k+1)==(t,xs[k]) for k,t in enumerate(positions)),"select")
                factors,_=p.factors()
                scale=1
                for num,count in factors.items():
                    scale*=num**count
                require(response(tt,positions,xs)==tuple(scale*z for z in vec),"signed value")
    print("PASS segment joins vs TT:",calls,"rational solves")


def large_test():
    n=10**12+5
    for name,seg,d in [
        ("trillion",long_ends(123456789012,555555555557,320987655432),2),
        ("harmonic",harmonic_jump(n),n-1),
        ("blocks",blocks_jump(10**12),10**12)]:
        v,p=witness(seg)
        f,count=p.factors()
        require(replay(p)==v and p.cost==d and p.at(p.length)=='1',"DAG witness")
        if name=="trillion":
            require(p.length==n and p.kth(1)[0]==123456789013 and
                    p.kth(2)[0]==679012344572,"long gap positions")
        elif name=="blocks":
            require(p.length==4*d,"length")
            for rank in (1,d//2,d):
                j,x=p.kth(rank)
                require(j in (4*rank-3,4*rank-1) and x in 'ij',"block")
        else:
            require(p.kth(1)[0]==1 and p.kth(d)[0]==d,"harmonic")
        require(len([a for a in v if a])==1 and sum(map(abs,v))==1,"axis")
        log2=0
        for x,t in f.items():
            a,b=x.numerator,x.denominator
            require((a&(a-1))==(b&(b-1))==0,"powers of two")
            log2+=t*(a.bit_length()-b.bit_length())
        require(log2==d,"scale")
        print("PASS",name,"n",p.length,"depth",d,"DAG nodes",count,
              "first",p.kth(1),"last",p.kth(d),"value",v,"* 2^",log2)


if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--test',action='store_true')
    if ap.parse_args().test:
        small_test()
        large_test()
    else:
        ap.print_help()
