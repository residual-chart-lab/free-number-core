"""Find two cancelled insertions in a single closed window (HARIGANE 17).
No history or device internals are passed to decode(). Python 3.10+.
"""
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from digit import PowerIndex,PAIR
from point import Index
from bridge import S,B,T,J,K,ZERO,neg,add,scale,wedge,state,read,require
from seven import coords,join,render
from observe import clean

def twin(x):
    return x,neg(x)

SCAN=twin(add(S,B))+twin(add(S,neg(B)))+twin(scale(2,S))
EMPTY=coords(())

class Track:
    """m blocks, two slots per block, colex address t."""
    def __init__(self,m,t):
        if type(m)!=int or m<2 or isinstance(t,float) or not 0<=F(t)<1:
            raise ValueError('need m>=2, exact fraction in [0,1)')
        self.m,self.n,self.t=m,2*m,F(t)
        self.index=PowerIndex(Index(PAIR),m)
        require((self.index.d,self.index.B)==(1,2),'two supports')

    @lru_cache(1024)
    def bit(self,j):
        return self.index.at(j,self.t)['local_rank']-1

    def label(self,i):
        if not 1<=i<=self.n:
            raise ValueError('slot')
        return 2*((i-1)^self.bit((i+1)//2))+1-self.n

    def prefix(self,i):
        if not 0<=i<=self.n:
            raise ValueError('prefix length')
        return i*(i-self.n)+(2*self.bit((i+1)//2) if i%2 else 0)

    def interval(self,a,b):
        return self.prefix(b)-self.prefix(a)

    def find(self,h,w):
        # Set of starts. Only one endpoint from each pair can change a prefix.
        if h<1 or h>self.n:
            return []
        guess=(w//h+self.n-h)//2
        return [i for i in (guess-1,guess,guess+1) if
                0<=i<=self.n-h and self.interval(i,i+h)==w]

    def literal(self,a,b,tau):
        out=[]
        for i in range(self.n+1):
            if i==a: out.append(scale(tau,T))
            if i==b: out.append(scale(-tau,T))
            if i<self.n: out.append(add(S,scale(self.label(i+1),B)))
        return tuple(out)+(scale(-self.n,S),)

    def packet(self,a,b,tau):
        if not 0<=a<=b<=self.n or tau not in (1,-1,0):
            raise ValueError('interval or sign')
        h=b-a
        w=self.interval(a,b)
        n=self.n
        # Only this forward simulation needs the global digit count.
        alpha=n*(n*n-1)//3-4*ones(self.m,self.t)
        beta=F(n+n*n+2*tau*tau-n*(n*n-1),3)
        r=clean((k,v*c) for x,y,c in [(S,B,alpha),(S,T,-2*tau*h),(B,T,-2*tau*w)]
                for k,v in wedge(x,y).items())
        return ZERO,r,scale(beta,B)

def ones(m,t,limit=4096):
    # Sum of the first m binary digits, using the rational orbit when short.
    a,b=t.numerator,t.denominator
    seen={}
    count=i=0
    while i<m:
        if a in seen:
            j,k=seen[a]
            times=(m-i)//(i-j)
            if times:
                i+=times*(i-j)
                count+=times*(count-k)
                continue
        if len(seen)>=limit and a not in seen:
            raise OverflowError('full simulation orbit budget, decoder unaffected')
        seen[a]=(i,count)
        bit,a=divmod(2*a,b)
        count+=bit
        i+=1
    return count

def scan(g):
    ys=render(g,SCAN[:4])
    return tuple(ys[k] for k in (0,2,4))

def decode(track,before,after):
    """Reads only six vectors + the public track, no pulses, hidden states or times."""
    def valid(samples):
        return len(samples)==3 and all(len(row)==3 and all(type(x) in (int,F) for x in row) for row in samples)
    if not valid(before) or not valid(after):
        raise ValueError('two triples of exact vectors required')
    v=[tuple((after[j+1][k]-after[j][k])-(before[j+1][k]-before[j][k])
             for k in range(3)) for j in (0,1)]
    if any(a or b for a,b,c in v):
        return ('outside_model',)
    p,r=v[0][2],v[1][2]
    b=F(-3,32)*(p+r)
    c=F(1,32)*(p-r)
    if b==c==0:
        return ('zero_on_scope',)
    if not b:
        return ('outside_model',)
    tau=1 if b<0 else -1
    h,w=-b*tau/2,-c*tau/2
    if h.denominator!=1 or w.denominator!=1:
        return ('outside_model',)
    starts=track.find(int(h),int(w))
    if len(starts)!=1:
        return ('outside_model',)
    return ('candidate',tau,starts[0],starts[0]+int(h))

def check():
    require(coords(SCAN)==EMPTY,'return scan')
    hidden=(K,add(B,J),S,T)
    g=coords(hidden)
    base=scan(g)
    total=0
    for m,t in product(range(2,6),(0,F(1,7),F(2,3),F(1,2))):
        track=Track(m,t)
        n=2*m
        bits=(F(t)*2**m).__floor__()
        require(ones(m,F(t))==bits.bit_count(),'popcount')
        require(all(track.bit(j)==(bits>>(j-1))&1 for j in range(1,m+1)),'colex')
        for a in range(n):
            for b in range(a+1,n+1):
                for tau in (1,-1):
                    packet=track.packet(a,b,tau)
                    require(packet==coords(track.literal(a,b,tau)),'closed form')
                    before,after=base,scan(join(g,packet))
                    require(decode(track,before,after)==('candidate',tau,a,b),'window')
                    total+=1
        for h in ((),hidden):
            whole=h+SCAN+track.literal(1,n,-1)
            observed=[]
            for start in (h,whole):
                ys=[]
                for j in (0,2,4):
                    x=start+SCAN[:j]
                    ys.append(read(x,state(x)[2]))
                observed.append(ys)
            require(decode(track,*observed)==('candidate',-1,1,n),'literal independent read')
        for a,b,tau in ((0,0,1),(0,1,0)):
            require(decode(track,base,scan(join(g,track.packet(a,b,tau))))==('zero_on_scope',),'negative')
    # Same endpoint Y, different time. Same data for internal replay of the exact stream.
    track=Track(5,F(1,7))
    g1,g2=[track.packet(i,i+1,1) for i in (1,4)]
    require(scan(g1)[0]==scan(g2)[0] and scan(g1)!=scan(g2),'blind times')
    mismatch=scan(coords((S,T)))
    require(decode(track,scan(EMPTY),mismatch)[0]=='outside_model','unsupported')
    # Two adjacent exposures of width one have the same tested area as a single
    # exposure across both. Test statistics alone do not identify the event count.
    double=(T,S,neg(T),T,B,neg(T))
    single=(T,S,B,neg(T))
    require(coords(double)[:2]==coords(single)[:2] and coords(double)[2]!=coords(single)[2],'multiplicity')
    # A large, genuinely digit-dependent slot. No 2^m ordinal is generated.
    track=Track(10**12,F(1,7))
    j=5*10**11
    a,b=2*j-2,2*j-1
    after=scan(join(g,track.packet(a,b,-1)))
    ans=decode(track,base,after)
    require(ans==('candidate',-1,a,b),'large')
    wrong=decode(Track(track.m,0),base,after)
    require(wrong==('candidate',-1,a+1,b+1),'address matters')
    print('PASS window |',total,'short intervals with sign | 32 full matrix scans | hidden prefix')
    print('giant',ans,'slope',track.interval(a,b),'wrong address',wrong)
    return ans

if __name__=='__main__':
    check()
