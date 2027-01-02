"""A channel test with a completely invisible natural endpoint.
The observers receive scans. The generating labels are held out.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from window import Track,SCAN,EMPTY,scan,decode
from bridge import require,add,scale,neg,S,B,T,K,J,read,state
from seven import coords,join,inv,run,C,decode as twenty
from port import SIGNS

def events(track,pulses):
    """Independent direct generator, any number of (possibly overlapping) pairs."""
    slots=[[] for _ in range(track.n+1)]
    for a,b,tau in pulses:
        slots[a].append(scale(tau,T))
        slots[b].append(scale(-tau,T))
    out=[]
    for i,s in enumerate(slots):
        out.extend(s)
        if i<track.n:
            out.append(add(S,scale(track.label(i+1),B)))
    return tuple(out)+(scale(-track.n,S),)

def raw(h):
    return read(h,state(h)[2])

def measure(h):
    return tuple(raw(h+SCAN[:j]) for j in (0,2,4))

def mix(x,y,den):
    return tuple(tuple(F(a-b,den) for a,b in zip(v,w)) for v,w in zip(x,y))

def compare(track,sham,natural,flipped):
    # No coordinates, history labels or event list available to the decoder.
    z=((0,0,0),)*3
    single=decode(track,sham,natural)
    double=decode(track,z,mix(natural,flipped,2))
    inverse=decode(track,flipped,sham)
    if not single==double==inverse:
        return ('inconsistent_contrasts',)
    return single

def tri_test():
    # Arbitrary ternary port. d in +/-1, natural message in {-1,0,+1}.
    alphabet=(-1,0,1)
    cells=tuple(product(SIGNS,alphabet))
    n=passes=0
    masks=set()
    for values in product(alphabet,repeat=8):
        m=dict(zip(SIGNS,values))
        g=dict(zip(cells,values[2:]))
        ok=tuple(g[d,c if c!=d else m[d]]==c for d,c in cells)
        expect=all(m[d]==d and g[d,c]==c for d,c in cells)
        require(all(ok)==expect,'ternary routing')
        masks.add(ok)
        passes+=all(ok)
        n+=1
    require(len(masks)==64 and passes==1,'one cell can fail alone')
    return n

def check():
    track=Track(4,F(1,7))
    u=(1,3,1)
    rev=(1,3,-1)
    dummy=(1,1,1)
    # The nominal external input cancels the host; neither source is silent.
    nat=events(track,[rev,u])
    sham=events(track,[rev,dummy])
    flip=events(track,[rev,rev])
    fake=events(track,[dummy,dummy])
    require(coords(nat)==coords(fake) and nat!=fake,'identical endpoints, different histories')
    require(raw(nat)==(0,0,0) and raw(sham)[2]==-F(6848,3),'effect')
    base=scan(EMPTY)
    require(decode(track,base,measure(nat))==('zero_on_scope',),'invisible')
    require(compare(track,measure(sham),measure(nat),measure(flip))==('candidate',1,1,3),'unmask')
    # Two different assignments of causal roles with the very same realized sequences.
    # If the host learns the arm, it can issue the would-be external sequence internally.
    for c in (u,dummy,rev):
        official=events(track,[rev,c])
        leaked=events(track,[(1,3,-1),c])
        require(official==leaked,'leaked treatment')
    # Read the whole twenty-dimensional state on either side of a window.
    prefix=(J,add(B,K),S,T)
    g=coords(prefix)
    y,t=run(g)
    before=twenty(y,t)
    afterprobe=join(g,coords(C+t))
    moved=join(afterprobe,coords(sham))
    z,r=run(moved)
    found=join(inv(join(before,coords(C+t))),twenty(z,r))
    require(found==coords(sham),'two seven-mark passes')
    # Background can contain many internal pulses. Only its projected sum must match.
    bg=[(0,3,-1),(2,8,1),(1,6,-1)]
    def at(p):
        return scan(join(g,coords(events(track,bg+[p]))))
    ref=at(dummy)
    n=0
    for a in range(8):
        for b in range(a+1,9):
            for s in SIGNS:
                require(compare(track,ref,at((a,b,s)),at((a,b,-s)))==
                        ('candidate',s,a,b),'overlap')
                n+=1
    require(compare(track,measure(sham),measure(nat),measure(sham))[0]=='inconsistent_contrasts','sham failed')
    # A ternary boundary on a blank track. Use the terminal Y sign, measured before any scan.
    for d,c in product(SIGNS,(-1,0,1)):
        val=raw(events(track,[(1,3,c) if c else dummy]))[2]
        require((val>0)-(val<0)==c,'signed raw read')
    print('PASS source |',n,'overlaps |',tri_test(),'ternary systems | two seven-mark passes')
    print('natural, sham, reversed:',*[str(raw(h)[2]) for h in (nat,sham,flip)])
    print('external event inferred:',compare(track,measure(sham),measure(nat),measure(flip)))

if __name__=='__main__':
    check()
