"""Forward-only experiment. The observer receives Y. An external audit sees the state."""
import argparse
import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import context as c
from bridge import BASE,S,T,B,J,K,neg,scale,add,d,q,mat
from replay import invert,reconstruct


def turn(x,n,s):
    return mat(lambda i,j:s[i]*s[j]*x[(i+n)%3][(j+n)%3])


def compensation(question):
    # Inverse of the question as a future-response class, not array deletion.
    for x in reversed(question):
        yield neg(x)
    for x in question:
        for n in range(3):
            for a,b in product((1,-1),repeat=2):
                if n==0 and a==b==1:
                    continue
                y=turn(x,n,(a,b,a*b))
                yield y
                yield neg(y)


def step(u,r,l,x):
    # Antisymmetric order coordinates in the basis of W(a,b), a before b.
    v,w=c.coords(u),c.coords(x)
    a=[v[i]*w[j]-w[i]*v[j] for i in range(5) for j in range(i+1,5)]
    return add(u,x),tuple(y+z for y,z in zip(r,a)),add(l,q(x))


def score(r,l):
    cols=[d(a,l,b) for a,b in c.ORDER]
    return tuple(sum(y*z[i] for y,z in zip(r,cols)) for i in range(3))


class Stream:
    def __init__(self,h):
        self.current=(c.b.ZERO,(0,)*10,c.b.ZERO)
        self.length=0
        self.push(h)
        self.log=[]

    def push(self,marks):
        for m in marks:
            self.current=step(*self.current,m)
            self.length+=1

    def output(self):
        return score(*self.current[1:])

    def ask(self,question):
        start=self.length
        self.push(question)
        y=self.output()
        self.push(compensation(question))
        self.log.append(dict(start=start,read=start+len(question),after=self.length,
                             question=[c.coords(x) for x in question],Y=y))
        return y


def audit_stream(h):
    stream=Stream(iter(h))
    original=c.stats(h)  # Auditor only. Never used to reset or select any question.
    def audit():
        u,r,l=stream.current
        c.check((u,c.order(r),l)==original,'not returned')
    audit()
    def ask(k):
        value=stream.ask(k)
        c.check(value==c.Y(h+k),'fresh copy disagrees')
        audit()
        return value
    return stream,ask


def read20(base,ask,partners,inv):
    rhs=sum((c.lin((1,ask(k)),(-1,base)) for k in partners),())
    seq=reconstruct(rhs,inv)
    r,w=c.order(seq[:10]),c.matrix(seq[10:])
    t,u=c.adaptive_tail(w,r,lambda a:ask((a,)))
    return (u,r,w),t


def run():
    h,g=c.loop(S),c.loop(T)
    ordered,ask=audit_stream(h)
    # Even though Y is zero after the first question, its Q effect need not be.
    c.check(c.Y(h)==c.Y(h+g)==c.ZERO,'silent test')
    naive=c.Y(h+g+g[::-1])
    first=ask(g)
    second=ask(g[::-1])
    c.check(first==c.ZERO and second==(0,0,64) and naive==second,'contrast')
    # A mere reversal can mimic this answer. A third question unmasks it.
    probe=(add(B,S),)
    simple=c.Y(h+g+g[::-1]+probe)
    restored=ask(g[::-1]+probe)
    c.check(simple==(0,0,64) and restored==(0,0,80),'one more mark')
    partners=tuple(c.triple(x) for x in c.X5)
    inv=invert([row for k in partners for row in c.joint_rows(k)])[1]
    examples=[]
    for start in ((),h,g,h+g,(S,T,J,K,B),(T,J,B,T,neg(S),J,K),*partners):
        stream,ask=audit_stream(start)
        y0=stream.output()
        found,t=read20(y0,ask,partners,inv)
        c.check(found==c.stats(start) and stream.length-len(start)==408,'walk')
        examples.append(dict(initial=list(map(c.coords,start)),baseline=y0,
                             adaptive_t=t,log=stream.log))
    return dict(contrast=ordered.log,without_reset=naive,
                drifted_third=simple,walks=examples,marks_per_walk=408)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    opts=ap.parse_args()
    obj=json.loads(json.dumps(run(),default=str))
    f=ROOT/'walk.json'
    if opts.write:
        f.write_bytes((json.dumps(obj,indent=2)+'\n').encode('ascii'))
    c.check(obj==json.loads(f.read_text(encoding='ascii')),'walk.json mismatch')
    print('PASS forward-only: 11 histories, 7 questions and 408 appended marks per history; reversal control.')
