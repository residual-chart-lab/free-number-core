"""A nested address for colex-ranked shortest supports in a tensor power.

Read one requested insertion, without the ordinal integer, all blocks or the
other insertions. The separate whole-response option uses a rational orbit.
"""
from pathlib import Path
from fractions import Fraction
from collections import Counter
from itertools import product
import sys
import argparse
import json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from point import Index, ONE, mul, integer, rational
from ordinal import Ordinal, LimitError
from jump import encode, ENDS, OFF, example

PAIR={'jjk':1,'kii':-1}

def fraction(x):
    t=rational(x)
    if not 0<=t<1:
        raise ValueError('use an address in [0,1)')
    return t

def digit(B,m,j,t):
    """Zero-based local label in block j (one-based, from the left)."""
    integer(B,1)
    integer(m,1)
    if integer(j,1)>m:
        raise ValueError('block outside the tensor')
    t=fraction(t)
    v=t.denominator
    residue=t.numerator*pow(B,m-j,v)%v
    return B*residue//v

def unit_power(q,n):
    ans=ONE
    for _ in range(n%4):  # q is a signed Hamilton unit.
        ans=mul(ans,q)
    return ans

class PowerIndex:
    def __init__(self,index,m):
        self.m=integer(m,1)
        self.length=index.n
        self.local=Ordinal(index)
        self.d,self.B=self.local.count()
        if self.d is None:
            raise ValueError('zero block: no ranked supports')

    def read(self,k):
        return self.local.locate(k)['witness']

    def at(self,p,t):
        """p-th inserted probe in support floor(t B^m)+1, all counts one-based."""
        if integer(p,1)>self.d*self.m:
            raise ValueError('probe outside the selected support')
        t=fraction(t)
        j0,h=divmod(p-1,self.d)
        rank=digit(self.B,self.m,j0+1,t)+1
        w=self.read(rank)
        return dict(n=self.length*self.m,depth=self.d*self.m,
                    count_base=self.B,count_exponent=self.m,address=t,
                    probe=p,block=j0+1,local_rank=rank,within_block=h+1,
                    gap=self.length*j0+w['I'][h],axis=w['axes'][h],local_q=w['q'])

    def whole(self,t,limit=10000):
        """Separate option: factor the complete product by a rational cycle.

        Always returns an ordered product if the orbit fits. Signed axis and
        scale are reduced automatically when every local value is monomial.
        """
        t=fraction(t)
        u,v=t.numerator,t.denominator
        states={}
        seq=[]
        integer(limit,1)
        while u not in states and len(seq)<self.m:
            if len(seq)>=limit:
                raise LimitError('whole-response orbit limit; the point query is independent')
            states[u]=len(seq)
            a,u=divmod(self.B*u,v)
            seq.append(a+1)
        start=states.get(u,len(seq))
        head=seq[:start]
        cycle=seq[start:]
        reps,tail=divmod(self.m-start,len(cycle)) if cycle else (0,0)
        pieces=((head,1),(cycle,reps),(cycle[:tail],1))
        qs={k:self.read(k)['q'] for k in sorted(set(seq))}
        out=dict(ordered_factors=[(s,r) for s,r in pieces if s and r],values=qs)
        if any(sum(x!=0 for x in q)!=1 for q in qs.values()):
            return out
        scales=Counter()
        q=ONE
        for seq,reps in pieces:
            piece=ONE
            for k in seq:
                z=qs[k]
                a=next(abs(x) for x in z if x)
                if a!=1:
                    scales[a]+=reps
                # Most significant digit first = rightmost block first.
                piece=mul(piece,tuple(int(x/a) for x in z))
            q=mul(q,unit_power(piece,reps))
        return dict(out,unit=q,positive_powers=sorted(scales.items()))

def check(cond):
    if not cond:
        raise AssertionError('nested address mismatch')

def test():
    from verify import literal,subsets
    trials=0
    ranks=0
    for block,max_m in [(PAIR,3),(ENDS,2),({'iiii':1,'jjjj':-1},2),
                        (example('uneven'),2),(OFF,2)]:
        for m in range(1,max_m+1):
            T={'':1}
            for _ in range(m):
                T={a+b:x*y for a,x in T.items() for b,y in block.items()}
            power=PowerIndex(Index(block),m)
            n=power.length*m
            shortest=[]
            best=n
            # Enumerate the full small tensor, including seam insertions.
            for I in subsets(range(1,n)):
                if len(I)>best:
                    break
                for axes in product('ijk',repeat=len(I)):
                    trials+=1
                    q=literal(T,I,axes)
                    if any(q):
                        best=len(I)
                        shortest.append((I,''.join(axes),q))
                        break
            shortest.sort(key=lambda s:s[0][::-1])
            check(best==power.d*m and len(shortest)==power.B**m)
            for k,(I,axes,ref) in enumerate(shortest):
                for t in (Fraction(k,len(shortest)),Fraction(2*k+1,2*len(shortest))):
                    ranks+=1
                    for p,(x,a) in enumerate(zip(I,axes),1):
                        hit=power.at(p,t)
                        check((x,a)==(hit['gap'],hit['axis']))
                    z=power.whole(t)
                    scale=1
                    for a,b in z['positive_powers']:
                        scale*=a**b
                    check(ref==tuple(x*scale for x in z['unit']))
    comparisons=0
    for B in (1,2,3,5,10,17):
        for m in (1,2,5,13):
            for t in (Fraction(0),Fraction(1,7),Fraction(1,2),Fraction(4,5),Fraction(17,19)):
                r=int(t*B**m)
                for j in range(1,m+1):
                    check(digit(B,m,j,t)==r//(B**(j-1))%B)
                    comparisons+=1
    power=PowerIndex(Index(PAIR),10**12)
    t='1/7'
    p=power.at(5*10**11,t)
    check((p['gap'],p['axis'],p['local_q'])==(1499999999999,'i',(0,0,-2,0)))
    w=power.whole(t)
    check(w['unit']==(0,0,0,-1) and w['positive_powers']==[(2,10**12)])
    try:
        power.whole(t,limit=2)
    except LimitError:
        check(power.at(5*10**11,t)==p)
    else:
        raise AssertionError('missing orbit guard')
    mixed=PowerIndex(Index({'i':1,'j':1}),5)
    check(mixed.d==0 and mixed.B==1 and 'unit' not in mixed.whole(t))
    print('PASS nested address:',trials,'literal tests,',ranks,'addresses,',
          comparisons,'digit comparisons, giant signed product and limit')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--copies',type=int,default=10**12)
    parser.add_argument('--at',type=int,default=5*10**11)
    parser.add_argument('--address',default='1/7')
    parser.add_argument('--whole',action='store_true',help='also compute the ordered product')
    parser.add_argument('--test',action='store_true')
    opts=parser.parse_args()
    if opts.test:
        test()
        return
    try:
        power=PowerIndex(Index(PAIR),opts.copies)
        out=power.at(opts.at,opts.address)
        if opts.whole:
            try:
                out['whole']=power.whole(opts.address)
            except LimitError as e:
                out['whole']=dict(status='limit',detail=str(e))
        print(json.dumps(out,default=encode,indent=2))
    except (ValueError,ZeroDivisionError,LimitError) as e:
        parser.error(str(e))

if __name__=='__main__':
    main()
