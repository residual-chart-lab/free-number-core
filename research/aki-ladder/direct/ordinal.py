"""Uniform random access by ordinal among minimum supports of a sparse input.

The state is an equality partition, encoded by its surviving same-endpoint pairs.
This exact extension can have a large cost in the number of words. Explicit
limits protect time and memory. A limit error says nothing about detection.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
from math import lcm
from point import normal, integer, take, size


class LimitError(RuntimeError):
    pass


class Ordinal:
    def __init__(self,index,*,max_steps=200_000,max_states=50_000,max_work=2_000_000):
        self.index = index
        self.max_states = integer(max_states,1)
        self.max_work = integer(max_work,1)
        self.steps = 0
        self.peak = 1
        self.full = (1<<len(index.pairs))-1
        self.parts = []
        # Crossing a block boundary changes the simultaneous period.
        stops = sorted({min(t,index.n-1) for p in index.paths for t in p.ends})
        start = 0
        for stop in stops:
            if stop <= start:
                continue
            period = 1
            for p in index.paths:
                piece = bisect_left(p.ends,start+1)
                period = lcm(period,len(p.cycles[piece]))
                if period>=stop-start:
                    period=stop-start
                    break
            self.steps += period
            if self.steps>max_steps:
                raise LimitError("simultaneous period limit; use energy tickets or increase max_steps")
            table=defaultdict(list)
            for r in range(1,period+1):
                table[self.mask(start+r)].append(r)
            self.parts.append((start,stop,period,table))
            start=stop

    def mask(self,t):
        return sum(1<<k for k,(i,j,_,z) in enumerate(self.index.pairs)
                   if self.index.paths[i].at(t)==self.index.paths[j].at(t))

    def live(self,mask):
        return self.index.diag+sum(b for k,(_,_,b,_) in enumerate(self.index.pairs)
                                   if mask>>k&1)>0

    def types(self,scope):
        types=Counter()
        i=0
        for a,b in scope:
            while i<len(self.parts) and self.parts[i][1]<a:
                i+=1
            j=i
            while j<len(self.parts) and self.parts[j][0]<b:
                start,stop,p,table=self.parts[j]
                left=max(start,a-1)-start
                right=min(stop,b)-start
                q0,r0=divmod(left,p)
                q1,r1=divmod(right,p)
                for key,residues in table.items():
                    # Residues are 1..p, including the end of a full period.
                    r=bisect_left(residues,r1+1)-bisect_left(residues,r0+1)
                    weight=(q1-q0)*len(residues)+r
                    if weight:
                        types[key]+=weight
                j+=1
        return types

    def _best(self,scope,forced_mask):
        # (shortest size, number of shortest subsets) for each reached partition.
        states={forced_mask:(0,1)}
        used=0
        for mask,copies in self.types(scope).items():
            if mask&forced_mask==forced_mask:
                continue
            used+=len(states)
            if used>self.max_work:
                raise LimitError("partition merge work limit; no verdict")
            nxt=states.copy()
            for a,(cost,count) in states.items():
                b=a&mask
                if b==a:
                    continue
                alt=cost+1
                weight=count*copies
                if b not in nxt or nxt[b][0]>alt:
                    nxt[b]=(alt,weight)
                elif nxt[b][0]==alt:
                    nxt[b]=(alt,nxt[b][1]+weight)
            self.peak=max(self.peak,len(nxt))
            if len(nxt)>self.max_states:
                raise LimitError("partition state limit; no verdict")
            states=nxt
        best,count=None,0
        for mask,(cost,mult) in states.items():
            if (best is not None and cost>best) or not self.live(mask):
                continue
            if best is None or cost<best:
                best,count=cost,mult
            else:
                count+=mult
        return best,count

    def count(self,scope=None):
        return self._best(normal(self.index.n,scope),self.full)

    def locate(self,k=1,scope=None):
        """One-based k. Colexicographic order on all minimum supports."""
        original=integer(k,1)
        scope=normal(self.index.n,scope)
        d,count=self._best(scope,self.full)
        out=dict(scope=scope,n=self.index.n,count=count,pattern_steps=self.steps)
        if d is None:
            return dict(out,status="zero_on_scope")
        if k>count:
            raise ValueError(f"ordinal greater than exact support count {count}")
        calls=1
        end=size(scope)
        forced=()
        mask=self.full
        for r in range(d,0,-1):
            low,high=0,end
            ways=0
            while low+1<high:
                mid=(low+high)//2
                cost,amount=self._best(take(scope,mid),mask)
                calls+=1
                if cost is not None and cost<r:
                    raise ArithmeticError("a shorter support contradicts the certified depth")
                # A prefix can have solutions, but only at a larger depth.
                # Such solutions occupy no place in the current layer.
                if cost != r:
                    amount=0
                if amount>=k:
                    high=mid
                else:
                    low,ways=mid,amount
            k-=ways
            t=take(scope,high)[-1][1]
            forced=(t,)+forced
            mask&=self.mask(t)
            end=high-1
        w=self.index.witness(forced)
        if k!=1 or w is None or not self.live(mask):
            raise ArithmeticError("inconsistent rank")
        return dict(out,status="exact_depth",d=d,ordinal=original,witness=w,
                    peak_states=self.peak,count_calls=calls)
