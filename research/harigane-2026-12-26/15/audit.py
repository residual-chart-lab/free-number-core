"""Recreate the report, independently enumerate delays, and run all local checks."""
import sys
import json
from pathlib import Path
from itertools import permutations,product
from random import Random
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from silver import (F,S,B,T,J,K,BASE,ZERO,ORIGIN,rank,require,Y,rho,Q,read,
                    add,neg,scale,profile,rows,target,recover,trace,A,C,eliminate,
                    ladder,wedge,d,q,inspect)
from wire import (coords,packets,trial,combine,scan,point,family,vsum,wedge10,sub,
                  pack,weight)
import width
import adaptive
import finite


def circular(c,i):
    return c[i:]+c[:i]


def closed(*v):
    return v+(neg(add(*v)),)


def audit_pass():
    a_alt=closed(neg(S),add(B,S))
    for h,sgn in ((A,1),(a_alt,-1)):
        require(all(inspect((h+C)[:i])[1]==ORIGIN for i in range(7)),'p prefix')
        require(trace(h+C)==[ORIGIN]*6,'Y prefix')
        require(read(h,Q(C))==(0,0,-8*sgn) and read(C,Q(h))==(0,0,8*sgn),'swap')
    results=[]
    for j in range(3):
        c=circular(C,j)
        o=trace(A+c)
        require([y[2] for y in o]==[[0]*6,[0,0,0,-8,0,0],[0,0,0,0,8,0]][j],'six')
        require(inspect(A+c)==inspect(A+C),'same state')
        r=recover(c,o[2],o[3:])
        require(r['both']==(j!=0),'three-way visibility')
        if j:
            require(r['a']==(0,0,-8) and r['b']==(0,0,8),'directions')
        results.append(dict(Y=o,**r))
    a1,c1=circular(A,1),circular(C,1)
    require(trace(a1+c1)[3]==(0,0,-8) and trace(c1+a1)[3]==(0,0,8),'order swap')
    for h in (a1+c1,c1+a1):
        require(inspect(h)==inspect(A+C),'pooled')
    samples=[closed(S,J),closed(S,K,add(S,J)),closed(S,B,K,add(S,J))]
    minors=[]
    for n,c in enumerate(samples,3):
        m=rows(c)
        arr=m+target(c) if n<5 else m
        chosen=(1,2,3,4,5,6,7,8,10,11,13,15) if n==3 else tuple(range(1,16))
        square=[[r[i-1] for i in chosen] for r in arr]
        det=eliminate(square,[0]*len(arr))[0]
        require(det==F(2**{3:16,4:24,5:25}[n],27),'generic witness')
        minors.append(dict(n=n,columns=chosen,det=det,matrix=square,**profile(c)))
    c=samples[-1]
    for h in [(),A,C,A+C,a_alt]+[closed(x,z) for x,z in permutations(BASE,2)]:
        r=recover(c,Y(h),trace(h+c)[len(h):])
        p=packets(h)
        expected=tuple(vsum(*[wedge10(add(*h[:i]),x) for i,x in enumerate(h)])) if h else (0,)*10
        require(r['state15']==expected+coords(Q(h)),'single-pass state')
        require(r['a']==read(h,Q(c)) and r['b']==read(c,Q(h)),'both channels')
    choices=(ZERO,*BASE,neg(B),neg(T),add(S,J),add(T,B),add(B,K),scale(2,J))
    counts={0:0,2:0,3:0}
    for x,z in product(choices,repeat=2):
        c=(x,neg(add(x,z)),z)
        ok=0
        for j in range(3):
            b=circular(c,j)
            weights=[sum(q(m),()) for m in b]
            predicted=rank(weights)==rank([weights[0],weights[2]])
            require(profile(b)['both']==predicted,'balanced triple criterion')
            ok+=int(predicted)
        counts[ok]+=1
    return dict(six=results,three_to_five=minors,triples_by_valid_rotations=counts,
                recovered=25)


def exhaustive(H,full=True):
    """Naive time table. Compare independent raw matrix sums on selected samples."""
    n=len(H)
    a=packets(H)
    R,L=a
    tab=[[combine(r,l) for l in L] for r in R]
    if full:
        ref=[[read(H[:s],Q(H[:t])) for t in range(n+1)] for s in range(n+1)]
        require(tab==ref,'matrix vs packets')
    expected_first=best=None
    runs=0
    for t in range(n+1):
        for s in range(t+1):
            for u in range(s+1):
                l,r=tab[s][t],tab[s][u]
                if full:
                    require((l,r)==trial(a,t,s,u),'packet evaluation')
                    # Echo-only supplier returns 10 coordinates plus 5 query fields.
                    area=(0,)*10
                    for i,x in enumerate(H[:s]):
                        area=vsum(area,wedge10(add(*H[:i]),x))
                    packet=area+L[u]
                    require(combine(pack(packet[:10]),packet[10:])==r,'echo')
                if l!=r:
                    lag=max(t-s,s-u)
                    if expected_first is None:
                        expected_first=t
                    if best is None or lag<best:
                        best=lag
                runs+=1
    got=scan(iter(H))
    require((got['first'] or {}).get('t')==expected_first,'first intervention')
    require((got['minimum'] or {}).get('lag')==best,'shortest intervention')
    for w in (got['minimum'],got['first']):
        if w:
            t,s,u=w['t'],w['s'],w['u']
            require(s==t or s==u,'one wire')
            require((w['local'],w['remote'])==trial(a,t,s,u),'observed certificate')
            require(w['local']!=w['remote'] and w['lag']==t-u,'bad lag')
    return runs


def audit_wire():
    h=A+C
    a=packets(h)
    zero=ORIGIN
    require(trial(a,5,5,4)==(zero,(0,0,8)),'request')
    require(trial(a,5,4,4)==((0,0,-8),zero),'reply')
    table=[]
    for s in range(7):
        vals=[]
        for t in range(7):
            y=ladder(rho(h[:s]),Q(h[:t]))
            require(y==read(h[:s],Q(h[:t]))==combine(a[0][s],a[1][t]),'table')
            vals.append(y)
        table.append(vals)
    require(scan(A)['first'] is None and rho(A),'nontrivial blind history')
    runs=hist=indep=0
    for seq in [(),A,C,A+C,C+A,circular(A,1)+circular(C,1),closed(S,J),
                (S,S,B,J,K,B,T),tuple(family(1)),tuple(family(1,-1))]:
        runs+=exhaustive(seq)
        hist+=1
        indep+=1
    alphabet=(S,B,add(T,B))
    for n in range(7):
        for seq in product(alphabet,repeat=n):
            runs+=exhaustive(seq,False)
            hist+=1
    rng=Random(1501)
    for n in range(1,18):
        seq=tuple(add(*(scale(rng.randint(-2,2),x) for x in BASE)) for i in range(n))
        runs+=exhaustive(seq,False)
        hist+=1
    distances=[]
    for m in (0,1,2,5,10**12):
        n=2*m+5
        for sign in (1,-1):
            require(point(m,sign,2,n)==(0,0,8*sign),'far point')
            for s,t in [(1,n),(2,n-1),(3,n),(n,n),(n,2),(0,n)]:
                require(point(m,sign,s,t)==ORIGIN,'off point')
            if m<=5:
                seq=tuple(family(m,sign))
                require(len(set(seq))==len(seq) and ZERO not in seq,'distinct')
                require(inspect(seq)==inspect(tuple(family(m,-sign))),'endpoints')
                for s,t in product(range(n+1),repeat=2):
                    require(read(seq[:s],Q(seq[:t]))==point(m,sign,s,t),'direct point')
                require(scan(seq)['minimum']['lag']==n-2,'arbitrary lag')
        distances.append(dict(n=n,min_lag=n-2,positive=point(m,1,2,n),
                              negative=point(m,-1,2,n)))
    return dict(ordinary=trace(h),table=table,scan=scan(h),histories=hist,triples=runs,
                raw_checks=indep,delayed_samples=distances)


def main():
    import subprocess
    results=dict(wire=audit_wire(),width=width.check(),finite=finite.check(),passage=audit_pass(),
                 adaptive=adaptive.run())
    subprocess.run([sys.executable,'-IB',str(ROOT/'ring.py')],check=True,cwd=ROOT,
                   stdout=subprocess.PIPE)
    results['ring']='ring.py completed'
    report=json.dumps(results,ensure_ascii=True,sort_keys=True,indent=2,default=str)+'\n'
    if sys.argv[1:]==['--write']:
        (ROOT/'results.json').write_bytes(report.encode('ascii'))
    elif sys.argv[1:]:
        raise SystemExit('use --write to regenerate results.json, or no args to check')
    else:
        require((ROOT/'results.json').read_text(encoding='ascii')==report,'results differ')
    w=results['wire']
    print('PASS |',w['histories'],'histories |',w['triples'],'timing triples | '
          'widths, 4096 finite cases, tomography, triples, adaptive examples, six-seat ring')


if __name__=='__main__':
    main()
