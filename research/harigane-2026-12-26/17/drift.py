"""Schedule tests. Read only three Y vectors at the end of each closed window.
The model permits a background polynomial in the ordinal number of the trial.
"""
from pathlib import Path
from math import comb
from itertools import product
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import events,measure
from window import Track,decode,SCAN
from bridge import require,add,J,K,T,S,B
from seven import coords,join
from window import scan

def weights(k):
    if type(k)!=int or k<0:
        raise ValueError('polynomial degree bound')
    return tuple((-1)**(k+1-j)*comb(k+1,j) for j in range(k+2))

def contrast(track,arms,frames,k=1):
    """Each frame is [Y after G, after first scan pair, after two pairs].
    A shared input history is unnecessary, but *cumulative* area must
    first be differenced if windows have been concatenated.
    """
    w=weights(k)
    if len(frames)!=len(w) or len(arms)!=len(w) or any(s not in (-1,0,1) for s in arms):
        raise ValueError('one frame per arm and k+2 arms')
    denom=sum(t*u for t,u in zip(w,arms))
    if not denom:
        return ('unidentifiable_schedule',)
    if any(len(f)!=3 or any(len(row)!=3 or any(type(x) not in (int,F) for x in row)
                              for row in f) for f in frames):
        raise ValueError('exact scans required')
    frame=tuple(tuple(F(sum(t*f[i][j] for f,t in zip(frames,w)),denom)
                      for j in range(3)) for i in range(3))
    return decode(track,((0,0,0),)*3,frame)

def delta(f,g):
    return tuple(tuple(x-y for x,y in zip(a,b)) for a,b in zip(f,g))

def check():
    track=Track(4,F(1,7))
    rev=(1,3,-1)
    plus=(1,3,1)
    dummy=(1,1,1)
    natural_order=(1,0,-1)
    reordered=(0,1,-1)
    # Autonomous simulator: uses trial index only, two pairs on every trial.
    null=[events(track,[rev]*i+[dummy]*(2-i)) for i in range(3)]
    actual=[events(track,[rev,x]) for x in (plus,dummy,rev)]
    require(list(map(coords,null))==list(map(coords,actual)),'20-component collision')
    f=list(map(measure,null))
    require(contrast(track,natural_order,f)==('unidentifiable_schedule',),'blind order')
    require(contrast(track,reordered,f)==('zero_on_scope',),'autonomous')
    require(contrast(track,reordered,[f[1],f[0],f[2]])==('candidate',1,1,3),'active')
    # Across one continuous sequence. Read four scans, convert to three increments.
    start=coords((T,J,add(K,S),B))
    schedule=(dummy,plus,rev)
    seen=[scan(start)]
    for i,x in enumerate(schedule):
        win=events(track,[rev]*i+[dummy]*(2-i)+[x])
        start=join(join(start,coords(SCAN)),coords(win))
        seen.append(scan(start))
    frames=[delta(v,u) for u,v in zip(seen,seen[1:])]
    require(contrast(track,reordered,frames)==('candidate',1,1,3),'single forward sequence')
    n=0
    for k in range(7):
        w=weights(k)
        require(all(sum(a*i**j for i,a in enumerate(w))==0 for j in range(k+1)),'annihilator')
        best=0
        for arms in product((-1,0,1),repeat=k+2):
            if 0 not in arms:
                continue
            best=max(best,abs(sum(a*b for a,b in zip(w,arms))))
            n+=1
        require(best==2**(k+1)-1,'optimum with sham')
    print('PASS drift | identical full states in wrong order | 4 scans on one stream |',
          n,'schedules with sham through degree 6')

if __name__=='__main__':
    check()
