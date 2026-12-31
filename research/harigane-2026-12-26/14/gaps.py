"""HARIGANE 14. Exact replay at all gaps. Python >= 3.10, standard library."""
import sys, json, argparse
from fractions import Fraction as F
from itertools import combinations, product
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from bridge import (S,T,B,J,K,BASE,ZERO,ID,neg,add,q,d,scale,read,state,rho,
                    by_probes,rank,wedge,clean)
from observe import certificate

# Memoize elementary products only. Each list is still read by its ordered pairs.
q=lru_cache(None)(q)
d=lru_cache(None)(d)
def direct(h,l):
    return tuple(map(sum,zip(*(d(x,l,y) for x,y in combinations(h,2))))) if len(h)>1 else O

O=(0,0,0)
def test(ok,msg):
    if not ok:
        raise ArithmeticError(msg)

def vs(a,b):
    return tuple(x-y for x,y in zip(a,b))

def times(v):
    return tuple(2*x for x in v)

def coord(x):
    return (F(x[0][0]-x[1][1],2),-F(x[2][2],2),x[0][1],x[0][2],x[1][2])

def seq(xs):
    return [coord(x) for x in xs]

@lru_cache(None)
def output(h):
    """Direct recomputation from the raw list. Do not use the gap formula."""
    return direct(h,add(*(q(x) for x in h)))

def signature(h):
    u,_,l=state(h)
    return u,rho(h),l

def insert(h,i,x):
    return h[:i]+(x,)+h[i:]

def groups(vecs):
    bins={}
    for i,v in enumerate(vecs):
        bins.setdefault(v,[]).append(i)
    return sorted(bins.values())

def basis(xs):
    ret=[]
    for x in xs:
        if rank(seq(ret+[x]))>len(ret):
            ret.append(x)
    return ret

def linear_matrix(xs,follow):
    letters=tuple(dict.fromkeys(xs))
    e=basis(letters)
    Q=add(*(q(x) for x in xs))
    rows=[]
    for x in letters:
        ls=[add(Q,q(x))] if not follow else [q(y) for y in letters]
        for l in ls:
            rows.extend(zip(*(times(d(z,l,x)) for z in e)))
    return rows

def gap_table(h, full=False):
    """All n+1 physical positions, from before the first to after the last."""
    pre=[add(*h[:i]) for i in range(len(h)+1)]
    probes=tuple(dict.fromkeys(h))
    Q=add(*(q(x) for x in h))
    ys=[[output(insert(h,i,x)) for x in probes] for i in range(len(pre))]
    for i,p in enumerate(pre):
        for j,x in enumerate(probes):
            test(vs(ys[i][j],ys[0][j])==times(d(p,add(Q,q(x)),x)), 'gap law')
    immediate=groups(list(map(tuple,ys)))
    stable=groups([tuple(d(p,q(y),x) for x in probes for y in probes) for p in pre])
    dim=len(basis(probes))
    ranks=[rank(linear_matrix(h,f)) for f in (False,True)]
    if ranks[0]==dim:
        test(immediate==groups(pre),'immediate recovery')
    if ranks[1]==dim:
        test(stable==groups(pre),'stable recovery')
    data=dict(dim=dim,rank_now=ranks[0],rank_with_followup=ranks[1],
              same_sum=groups(pre),same_now=immediate,same_with_followup=stable)
    if full:
        test(all(y[:2]==O[:2] for row in ys for y in row),'planarity')
        data.update(probes=seq(probes),responses_k=[[y[2] for y in row] for row in ys])
    return data

def splits(h):
    """No endpoint or arc label provided. Each unordered pair of cyclic gaps once."""
    test(state(h)[0]==ZERO,'needs a closed record')
    rows=[]
    for i,j in combinations(range(len(h)),2):
        left,right=h[i:j],h[j:]+h[:i]
        if add(*left)!=ZERO:
            continue
        test(add(*right)==ZERO,'complement')
        a=read(left,state(right)[2])
        b=read(right,state(left)[2])
        test(a==by_probes(rho(left),state(right)[2]),'Ladder left')
        test(b==by_probes(rho(right),state(left)[2]),'Ladder right')
        both=output(left+right)
        test(both==output(h),'rotation')
        silent=output(left)==output(right)==both==O
        if silent:
            test(a==vs(O,b),'cancel')
            test(output(left[::-1]+right)==times(b) and output(left+right[::-1])==times(a),
                 'reverse reading')
        rows.append(dict(gaps=[i,j],pieces_silent=silent,a=a,b=b,active=silent and any(a)))
    return rows

def rotations(h,expected):
    # Start positions are arbitrary. Reversal exchanges the arcs and reverses them.
    for order in (1,-1):
        for i in range(len(h)):
            g=h[::order]
            g=g[i:]+g[:i]
            test(sum(r['active'] for r in splits(g))==expected,'cyclic or reversed')
            if order==1:
                test(signature(h)==signature(g),'cyclic state')
            data=gap_table(g)
            test(data['same_now']==data['same_sum'],'gap recovery')

def silent(h):
    return all(output(h[:i])==read(h[:i],ID)==O for i in range(len(h)+1))

def six():
    h=(S,add(B,neg(S)),neg(B),neg(T),add(T,neg(B)),B)
    test(silent(h),'six silent')
    test(len(set(h))==6,'distinct')
    rows=splits(h)
    test(len(rows)==1 and rows[0]['gaps']==[0,3] and rows[0]['a']==(0,0,-8)
         and rows[0]['b']==(0,0,8),'six only')
    rotations(h,1)
    ladder=[]
    for arc in (h[:3],h[3:]):
        c=certificate('arc',4,rho(arc).items())
        w=c['global_test']
        test(w['status']=='exact_depth' and w['d']==2 and w['witness']['J']==(1,3),
             'two internal slots')
        ladder.append(dict(trials=c['actual'],test=w))
    return dict(sequence=seq(h),gaps=gap_table(h,True),splits=rows,ladder=ladder)

def seven():
    runs=[]
    for s in (-1,1):
        h=(scale(-2,B),scale(s,B),scale(-s,B),add(B,neg(T)),T,add(B,neg(S)),S)
        rows=splits(h)
        test(silent(h),'seven silent')
        test([x['gaps'] for x in rows if x['active']]==([[2,5]] if s==1 else []),'role count')
        rotations(h,int(s==1))
        record=[]
        for n in range(1,8):
            seg=h[:n]
            result=gap_table(seg,True)
            if n<=5:
                test(result["rank_now"]==result["rank_with_followup"]==0,'commuting prefix')
            else:
                test(result["rank_now"]==result["rank_with_followup"]==3,'rank at six')
            if n>=4:
                result['ask_four_at_two']=output(insert(seg,2,h[3]))[2]
            record.append(result)
        test([rec['ask_four_at_two'] for rec in record[3:]]==
             ([0,0,F(-76,3),-40] if s==-1 else [0,0,F(20,3),-8]),'delayed')
        runs.append((h,dict(sign=s,sequence=seq(h),splits=rows,prefixes=record)))
    a,c=(r[0] for r in runs)
    test(sorted(a)==sorted(c),'multiset')
    for i in range(8):
        x,y=signature(a[:i]),signature(c[:i])
        test(x[1:]==y[1:] and (x[0]!=y[0])==(i==2),'only gap two')
    return [r[1] for r in runs]

def pairs(*args):
    return tuple(x for y in args for x in (y,neg(y)))

def forward(stream):
    """Two receivers in lockstep, no access to future marks or past copies."""
    def feed(s,x):
        u,r,l=s
        return add(u,x),clean((*r.items(),*wedge(u,x).items())),add(l,q(x))
    a=b=(ZERO,{},ZERO)
    keys=set()
    curve=[]
    for t,x in enumerate(stream,1):
        if t==1:
            prior=x
        if t==3:
            a=feed(a,prior)
        a,b=feed(a,x),feed(b,x)
        keys.add(x)
        if t==3:
            b=feed(b,prior)
        if t>=6:
            delta=vs(by_probes(b[1],b[2]),by_probes(a[1],a[2]))
            test(delta[:2]==(0,0),'axis')
            curve.append(delta[2])
    def last(s,x):
        _,r,l=feed(s,x)
        return by_probes(r,l)
    diff=[(coord(x),vs(last(b,x),last(a,x))[2]) for x in sorted(keys)]
    return a,b,curve,diff

def memory():
    h=pairs(T,B,S)
    pure=pairs(scale(2,B),scale(2,S),scale(2,add(S,T)))
    mixed=pairs(add(B,S),add(B,neg(S)),scale(2,S))
    records=[]
    for extra in (pure,mixed):
        g=h+extra
        test(signature(extra)==(ZERO,{},ZERO),'identity')
        test(signature(g)==signature(h),'same endpoint')
        test(silent(g),'silent controls')
        test(len(set(g))==12,'same distinct counts')
        # T already present by gap 2. Marked copies then see only the original stream.
        curve=[]
        for n in range(6,13):
            hist=g[:n]
            val=vs(output(insert(hist,3,T)),output(insert(hist,2,T)))
            curve.append(val[2])
        test(curve==([0]*7 if extra==pure else [0,16,32,16,0,0,0]),'live')
        test(signature(insert(g,3,T))==signature(insert(h,3,T)),'return 3')
        test(signature(insert(g,2,T))==signature(insert(h,2,T)),'return 2')
        probe=add(B,S)
        difference=vs(output(insert(g,3,T)+(probe,)),output(insert(g,2,T)+(probe,)))
        test(difference==(0,0,16),'free compound')
        table=gap_table(g)
        test(table['rank_now']==2 and table['rank_with_followup']==(2 if extra==pure else 3),'permission')
        test((probe in g)==(extra==mixed),'seen')
        a,b,live,options=forward(iter(g))
        test(live==curve and a==signature(insert(h,2,T)) and b==signature(insert(h,3,T)),
             'forward-only paths')
        test(any(delta for x,delta in options)==(extra==mixed),'permitted reread')
        traces=[]
        ordered=[]
        for i,x in enumerate(g):
            def answer_at(n,f=()):
                return vs(output(insert(g[:n],3,x)+f),output(insert(g[:n],2,x)+f))[2]
            traces.append([answer_at(n) for n in range(6,13)])
            ordered.append([answer_at(12,(y,)) for y in g])
            test(traces[-1][-1]==ordered[-1][i]==0,'single kind blind')
            test(ordered[-1]==[2*d(B,q(y),x)[2] for y in g],'all ordered trials')
        test(any(any(row) for row in ordered)==(extra==mixed),'full distinction')
        records.append(dict(sequence=seq(g),gaps=table,curve=curve,external_C=difference,
                            live_options=options,traces=traces,ordered=ordered))
    return records

def examples():
    # Independent sweeps, including families outside span(B,S,T).
    cases=[(B,S),(T,S),(B,S,T),(B,T,add(B,S)),(T,J),(J,K,S),BASE,(scale(0,T),)]
    checks=0
    for h in cases:
        table=gap_table(h)
        # Test one- and two-letter placements vs direct output with a suffix.
        i,j=0,1
        for x,y in product(h,repeat=2):
            for block,end in (((x,),(y,)),((x,y),(x,))):
                val=vs(output(h[:j]+block+h[j:]+end),output(h[:i]+block+h[i:]+end))
                L=state(h+block+end)[2]
                test(val==times(d(h[0],L,add(*block))),'block')
                checks+=1
    return checks

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    result=dict(coord='S B T J K',six=six(),seven=seven(),memory=memory(),checks=examples())
    doc=json.loads(json.dumps(result,default=lambda x:int(x) if x.denominator==1 else str(x)))
    path=ROOT/'gaps.json'
    if args.write:
        path.write_bytes((json.dumps(doc,indent=2)+'\n').encode('ascii'))
    test(json.loads(path.read_text(encoding='ascii'))==doc,'certificate mismatch')
    print('PASS: six / seven / memory, 40 cyclic-or-reversed scans,',result['checks'],'block checks.')

if __name__=='__main__':
    main()
