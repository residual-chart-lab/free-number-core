"""Literal Hamilton products vs both indexes. -IB verify.py [--write]."""
from fractions import Fraction as F
from itertools import product, combinations
from math import comb
from pathlib import Path
from random import Random
import sys
import json
ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT),str(ROOT/'span')]
from jump import ENDS, ON, OFF, crowd, example, hidden, encode
from point import Index, zero_ternary, normal
from ordinal import Ordinal, LimitError
import span
import skip

def check(condition, *msg):
    if not condition:
        raise AssertionError(msg)

def fails(f,error=ValueError):
    try:
        f()
    except error:
        return
    raise AssertionError("expected "+error.__name__)

def subsets(S):
    for d in range(len(S)+1):
        yield from combinations(S,d)

def intervals(I):
    return tuple((t,t) for t in I)

# A signed multiplication table acts on the current basis element.
# No XOR, pair counts, moment or path computations in this oracle.
TAB = {'i':(2,-1,4,-3),'j':(3,-4,-1,2),'k':(4,3,-2,-1)}
def literal(T,I,x):
    probes=dict(zip(I,x,strict=True))
    out=[0]*4
    for word,c in T.items():
        b=0
        for t,ch in enumerate(word,1):
            z=TAB[ch][b]
            b=abs(z)-1
            if z<0:
                c=-c
            if t in probes:
                z=TAB[probes[t]][b]
                b=abs(z)-1
                if z<0:
                    c=-c
        out[b]+=c
    return tuple(out)

def inputs():
    yield from (ENDS,ON,OFF)
    rng=Random(20261231)
    for n in range(1,7):
        words=[''.join(w) for w in product('ijk',repeat=n)]
        for k in range(12):
            yield {w:rng.choice([-2,-1,1,2])
                   for w in rng.sample(words,min(len(words),rng.randrange(1,12)))}

def sweep():
    nt=ns=nx=nm=nk=nc=nzero=0
    for T in inputs():
        nt+=1
        a=Index(T)
        o=Ordinal(a)
        n=a.n
        energy={}
        for I in subsets(range(1,n)):
            ns+=1
            good=None
            scope=intervals(I)
            e=0
            for axes in product('ijk',repeat=len(I)):
                nx+=1
                q=literal(T,I,axes)
                check(a.response(I,axes)==q,T,I,axes,q)
                e+=sum(v*v for v in q)
                if any(q) and good is None:
                    good=(''.join(axes),q)
            energy[I]=e
            row=a.energy(scope)
            check(row['E']==e and (row['status']=='detected_on_support')==bool(e),T,I,e)
            witness=a.witness(I)
            check((witness is None and good is None) or
                  (witness and (witness['axes'],witness['q'])==good),T,I,good)
            cuts=(0,)+I+(n,)
            h=sum(y-x>=2 for x,y in zip(cuts,cuts[1:]))
            check(row['h']==h and row['full_equals_joint_for_all']==(h<=1),I,h)
            alive=[J for J in subsets(I) if energy[J]]
            m=len(I)
            d0=len(alive[0]) if alive else None
            for d in range(m+1):
                nm+=1
                ref=sum(comb(m-len(J),d-len(J))*energy[J] for J in alive if len(J)<=d)
                got=a.M(d,scope)
                check(4**d*got==ref and bool(got)==(d0 is not None and d>=d0),T,I,d,got,ref)
            if nt<=3:
                tt=span.sparse(T)
                for fixed in (False,True):
                    test=span.solve(tt,I,fixed)
                    nc+=1
                    check(test['d']==((m if e else None) if fixed else d0),T,I,test)
                    if test['d'] is not None:
                        check(literal(T,test['I'],test['x'])==test['q'],T,I,test)
            mins=sorted((J for J in alive if len(J)==d0),key=lambda J:J[::-1])
            check(o.count(scope)==(d0,len(mins)),T,I,mins)
            if not mins:
                nzero+=1
                check(a.locate(scope)['status']==o.locate(1,scope)['status']=='zero_on_scope',T,I)
                continue
            total=sum(energy[J] for J in mins)
            running=0
            for k,J in enumerate(mins,1):
                nk+=1
                l=F(running,total)
                running+=energy[J]
                r=F(running,total)
                hit=a.locate(scope,ticket=l)
                rank=o.locate(k,scope)
                check(hit['ticket_interval']==(l,r) and hit['support_energy']==energy[J]
                      and hit['layer_energy']==total,T,I,J,l,r)
                check(hit['d']==rank['d']==d0 and hit['witness']==rank['witness']
                      and hit['witness']['I']==J,T,I,J,k)
    check((nt,ns,nx,nm)==(75,804,17148,2448),nt,ns,nx,nm)
    return dict(inputs=nt,supports=ns,axis_tuples=nx,moments=nm,
                ordinal_and_ticket=nk,zero_scopes=nzero,span_checks=nc)

def controls():
    # A restricted prefix may contain a longer solution. It has rank mass 0.
    t=Index({'iiii':1,'ijij':1,'jjjj':-1,'jiji':-1})
    o=Ordinal(t)
    check(o.count([(1,2)])==(2,1) and o.count()==(1,1)
          and o.locate(1)['witness']['I']==(3,),'prefix regression')
    t=Index(example('uneven'))
    check(Ordinal(t).locate(2)['witness']['I']==(3,) and
          t.locate(ticket='1/2')['witness']['I']==(2,),'uneven')
    a=Index(OFF)
    check(a.trial((1,4),'ii')['status']=='undetected' and
          a.trial((1,4),'ij')['status']=='upper_bound' and
          a.trial((1,4),'ij')['q']==(0,0,0,2) and
          a.energy(intervals((1,4)))['E']==16,'unseen')
    check(a.energy([(2,3)])['E']==0 and a.locate([(2,3)])['d']==1,'fixed vs joint')
    check(Index(ENDS).locate(max_depth=1)['status']=='undetected','depth cap')
    check(Index(ENDS).locate([(1,3)])['status']=='zero_on_scope','scope')
    check(Index({'iii':1}).trial((),'')['status']=='exact_depth','zero depth')
    check([Index({'iii':1}).M(i) for i in range(3)]==[1,2,1],'non-monotone value')
    for zero in (Index([],5),Index([('ijij','2/3'),([('ij',2)],'-2/3')])):
        check(zero.locate()['status']==Ordinal(zero).locate()['status']=='zero_on_scope','cancel')
    check(zero_ternary({10**12:9,10**12+2:-1}) and
          not zero_ternary({0:1,10**12:-1}),'sparse powers')
    check(Index([([('ij',10**12)],1)]).energy()['E']['base']==3,'large energy')
    tx=Index(json.loads((ROOT/'example.json').read_text())['terms'])
    check(tx.locate()['witness']['q']==(0,0,0,2),'rational')
    fails(lambda:Index({'i':1.0}))
    fails(lambda:Index({'i':1,'ii':1}))
    fails(lambda:t.locate(ticket=1))
    fails(lambda:t.response([2,1],'ij'))
    fails(lambda:t.response([1],'x'))
    fails(lambda:t.trial([1],'i',[(2,3)]))
    fails(lambda:Ordinal(t).locate(3))
    fails(lambda:Ordinal(t,max_steps=1),LimitError)
    fails(lambda:Ordinal(t,max_states=1).count(),LimitError)
    fails(lambda:Ordinal(t,max_work=1).count(),LimitError)
    return dict(prefix=o.locate(1),uneven_ordinal=Ordinal(t).locate(2),
                uneven_ticket=t.locate(ticket='1/2'),off_fixed=a.energy([(2,3)]),
                off_joint=a.locate([(2,3)]))

def long_cases():
    tests=0
    for n in [5,101,1001]:
        l=(n-5)//2
        for T in (ENDS,ON,OFF):
            raw={'i'*l+w+'j'*l:c for w,c in T.items()}
            compressed=[(([('i',l)] if l else [])+[(w,1)]+([('j',l)] if l else []),c)
                        for w,c in T.items()]
            a=Index(compressed)
            for J in subsets((1,2,3,4)):
                if len(J)>2:
                    continue
                I=tuple(l+t for t in J)
                e=0
                for axes in product('ijk',repeat=len(I)):
                    ref=literal(raw,I,axes)
                    check(a.response(I,axes)==ref,n,I,ref)
                    e+=sum(z*z for z in ref)
                    tests+=1
                check(e==a.energy(intervals(I))['E']==Index(T).energy(intervals(J))['E'],n,I,e)
    return tests

def huge():
    idx=Index(hidden())
    h=idx.locate(trace=True)
    w=h['witness']
    check(idx.steps==56 and h['search_histograms']==81 and h['d']==2 and
          w['I']==(123456789013,679012344572) and w['q']==(0,0,0,4)
          and Ordinal(idx).locate()['witness']==w,'hidden')
    v,p=skip.witness(skip.long_ends(123456789012,555555555557,320987655432))
    factors,nodes=p.factors()
    scale=1
    for x,t in factors.items():
        scale*=x**t
    check(p.cost==2 and skip.replay(p)==v and tuple(x*scale for x in v)==w['q']
          and tuple(p.kth(i) for i in (1,2))==tuple(zip(w['I'],w['axes'])),'second path')
    r=10**12
    idx2=Index(crowd(r))
    o=Ordinal(idx2)
    k=987654321098123456789013
    for rank in (1,2,r,r+1,k,r*r):
        hit=o.locate(rank)
        b,a=divmod(rank-1,r)
        check(hit['count']==r*r and hit['witness']['I']==(2*a+1,2*r+2*b+2)
              and hit['witness']['q']==(0,0,0,4)
              and idx2.locate(ticket=F(rank-1,r*r))['witness']==hit['witness'],'crowd',rank)
    return dict(hidden=h,hidden_comparisons=idx.steps,second_path_nodes=nodes,
                crowd=o.locate(k),crowd_comparisons=idx2.steps,all_open=idx2.energy())

def main():
    info=dict(sweep=sweep(),controls=controls(),padded_signed_trials=long_cases(),large=huge())
    target=ROOT/'witnesses.json'
    text=json.dumps(info,indent=2,default=encode,sort_keys=True)+'\n'
    if sys.argv[1:]==['--write']:
        target.write_text(text,encoding='utf-8',newline='\n')
    else:
        check(sys.argv[1:]==[],'usage: verify.py [--write]')
        check(text==target.read_text(encoding='utf-8'),'certificate mismatch')
    print('PASS',info['sweep'],'padded',info['padded_signed_trials'],'huge and controls OK')

if __name__=='__main__':
    main()
