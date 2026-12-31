"""HARIGANE 13. Python >=3.10, stdlib. Compare saved results without rewriting."""
import argparse
import cmath
from fractions import Fraction as F
from itertools import product
import json
from math import degrees, sqrt
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT/'replay'), str(ROOT/'ring')]
import observe as L
import optimal as K
import ring12 as R


def check(ok, why):
    if not ok:
        raise ArithmeticError(why)


def close(x, y, why):
    check(abs(x-y) < 1e-10, (why, x, y))


def angle(x):
    return round(degrees(cmath.phase(x)), 8)


def triple(z, u):
    """Negative sum over the three positions of u. Real rational coordinates."""
    Z, U = ({x:b for x,b in zip('ij',pair) if b} for pair in (z,u))
    return L.clean((w,-c) for parts in ((Z,Z,U),(Z,U,Z),(U,Z,Z))
                   for w,c in L.tensor(*parts).items())


def diff(t, v):
    return L.clean(list(t.items())+[(w,-c) for w,c in v.items()])


def exact_tensors():
    # Coordinates (a,b) here denote a + i b sqrt(7). Strip sqrt(7) before L.
    main = [triple((F(-3,4),F(s,4)), (F(5,4),F(s,4))) for s in (1,-1)]
    dt = diff(*main)
    check(all(w.count('j')%2 for w in dt), "even terms")
    dt = {w:x*7**(w.count('j')//2) for w,x in dt.items()}
    check(dt == {'iij':F(21,32),'iji':F(21,32),'jii':F(21,32),'jjj':F(-21,32)}, "trace")
    # The control uses ordinary rational Cartesian coordinates.
    neg = diff(triple((0,1),(1,0)), triple((0,-1),(1,0)))
    check(not neg, "local zero")
    return dt, neg


def certs():
    dt, neg = exact_tensors()
    specs = [('L-shallow', dt, dict(depth=1), 7, 'undetected'),
             ('L-left', dt, dict(allowed=(1,)), 4, 'zero_on_scope'),
             ('L-right', dt, dict(allowed=(2,)), 4, 'zero_on_scope'),
             ('L-only-ii', dt, dict(selected=[(1,2)],budget=1), 1, 'upper_bound'),
             ('L-first', dt, dict(budget=8), 8, 'exact_depth'),
             ('L-full', dt, {}, 16, 'exact_depth'),
             ('L-control', neg, {}, 16, 'zero_on_scope')]
    rec = []
    for name, tensor, kw, n, status in specs:
        c = L.certificate(name,3,tensor.items(),**kw)
        g, a = c['global_test'], c['allowed_test']
        check(c['actual']==n and a['status']==status, name)
        check(g['status']==('undetected' if 'allowed' in kw else status),name)
        if 'd' in g:
            check(g['d']==2 and g['witness']['q']==['0','0','21/8','0'],name)
        c['scale'] = 'sqrt(7)' if tensor else '1'
        rec.append(c)
    # Seven composite rows: read with L, recover with a separate ladder decoder.
    rows = []
    for p in K.schedule(3):
        expanded = [L.response(dt,(1,2),q) for q in K.expand(p)]
        rows.append(tuple(map(sum,zip(*expanded))))
    check(rows==K.encode(3,dt) and K.decode(3,rows)==dt, "seven recovery")
    return dict(certificates=rec, D=dict(scale="sqrt(7)", probes=K.schedule(3),
                rows=rows, recovered=dt, virtual_recombination=True))


# Exact complex pairs, multiplication in Q[i sqrt(m)].
def add(*zs):
    return tuple(map(sum,zip(*zs)))


def mul(a,b,m=7):
    x,y=a
    u,v=b
    return x*u-m*y*v, x*v+y*u


def bar(z):
    return z[0],-z[1]


def raw(z,u,m=7):
    return add(u,u,mul(mul(z,z,m),bar(u),m))


def algebra():
    # Verify the exact common answer, h and crossed questions.
    table = {}
    for s in (1,-1):
        z = F(-3,4),F(s,4)
        u = add(z,(2,0))
        v = raw(z,u)
        h = mul(mul(z,z),u)
        check(v==(2,0) and h==(F(13,16),F(-7*s,16)), "main baseline")
        line = []
        for t in (1,-1):
            d = F(-5,8),F(-t,8)
            b = add((2,0),d)
            check(mul(b,bar(b))==(2,0), "realizable")
            q = raw(z,add(u,d))
            check(q==((1,0) if t==s else (F(11,32),F(-15*t,32))), "crossed")
            line.append(q)
        table['A' if s==1 else 'B'] = dict(v=v,h=h,Q=line)
    # Contrast L against direct planar multiplication, rational unit circle.
    count=0
    for k in range(-8,9):
        t=F(k,5)
        z=(1-t*t)/(1+t*t), 2*t/(1+t*t)
        for u in product((F(-2,3),F(0),F(3,5)),repeat=2):
            if not any(u):
                continue
            T=triple(z,u)
            v=raw(z,u,1)
            q=(0,*v,0)
            check(L.response(T)==q, 'raw')
            for p in 'ijk':
                check(L.response(T,(1,),p)==K.mul(K.P[p],q), 'slot 1')
                check(L.response(T,(2,),p)==K.mul(q,K.P[p]), 'slot 2')
            h=mul(mul(z,z,1),u,1)
            for p,r in product('ij',repeat=2):
                a,b=( (1,0) if e=='i' else (0,1) for e in (p,r) )
                x,y=mul(h,bar(mul(a,b,1)),1)
                check(L.response(T,(1,2),p+r)==(0,-3*x,-3*y,0),'two slots')
            check(K.decode(3,K.encode(3,T))==T,'recovered triple')
            count+=1
    return dict(field='(x,y) denotes x + i*y*sqrt(7)', Q=table, rational_cases=count)


def state(case, s):
    if case=='main':
        return (complex(-3,s*sqrt(7))/4,1,1,1,1,1)
    return (s*1j,1,1,1,1,-s*1j)


def seat(z, b):
    """Realize a desired sum b by two unit neighbors. Only seat 0 is read."""
    check(0<abs(b)<=2+1e-12,'inadmissible sum')
    off=1j*b/abs(b)*sqrt(max(0,1-abs(b)**2/4))
    x,y=b/2+off,b/2-off
    close(abs(x),1,'unit x')
    close(abs(y),1,'unit y')
    return R.step((z,x,1,1,1,y))[0]


def dot(a,b):
    return (a.conjugate()*b).real


def det(a,b):
    return (a.conjugate()*b).imag


def decode_directions(r, answers, t):
    """No access to z, u, raw gain, history labels or the fresh answers Q."""
    n=1j*r
    d=r+2*n
    a,b,c=answers
    # 2*alpha*a - beta*b = r, a,b unit rays.
    alpha=det(r,b)/(2*det(a,b))
    beta=det(r,a)/det(a,b)
    close(2*alpha*a-beta*b,r,'first ray relation')
    md=(r-alpha*a)/t
    gamma=(1-t*dot(r,md))/dot(d,c)
    check(min(alpha,beta,gamma)>0,'ray orientation')
    mr=(r-gamma*c)/t
    mn=(md-mr)/2
    close(dot(n,mr),dot(r,mn),'symmetric')
    gain=4/(dot(r,mr)+dot(n,mn))
    axis=(gain*mr-2*r)*r
    return gain,axis


def ask(case,s):
    st=state(case,s)
    z=st[0]
    b=st[1]+st[-1]
    u=b+z
    r=R.step(st)[0]
    v=2*u+z*z*u.conjugate()
    t=1/8
    d=r*(1+2j)
    rays=[seat(z,b+delta) for delta in (-t*d,-2*t*d,-t*r)]
    gain,a=decode_directions(r,rays,t)
    close(gain,abs(v),'gain')
    close(a,z*z,'axis')
    close((2*r-a*r.conjugate())*gain/3,u,'sum')
    check(any(abs(x-r)>0.01 for x in rays),'constant tape')
    fresh=[]
    if case=='main':
        for label in (1,-1):
            delta=complex(-5,-label*sqrt(7))/8
            y=seat(z,b+delta)
            pred=R.unit(gain*r+2*delta+a*delta.conjugate())
            close(y,pred,'predicted')
            expect=1 if label==s else R.unit(complex(11,-15*label*sqrt(7)))
            close(y,expect,'fresh')
            fresh.append(dict(observed=angle(y),predicted=angle(pred),same_as_base=label==s))
    return dict(label='A' if s==1 else 'B', B0=angle(r), B1_B2_B3=list(map(angle,rays)),
                gain=round(gain,8),axis_squared_deg=angle(a), Q=fresh)


def paths(case):
    before=[state(case,s) for s in (1,-1)]
    after=[R.step(x) for x in before]
    for s,y in zip((1,-1),after):
        close(y[0],1,'no local difference')
        if case=='main':
            close(y[1],complex(15,s*sqrt(7))/sqrt(232),'arm')
            close(y[-1],y[1],'arm')
        else:
            close(y[1],complex(6,s)/sqrt(37),'arm')
            close(y[-1],1,'arm')
    target=(R.unit(complex(3*(sqrt(232)+30),2*sqrt(7))) if case=='main'
            else R.unit(complex(3*(2*sqrt(37)+6),1)))
    # At t1 either exchange between runs or replace both by the same A tape.
    runs={}
    for mode in ('exchange','tape'):
        for mask in ((),(1,),(5,),(1,5)):
            outs=[]
            for j,y in enumerate(after):
                other=after[1-j if mode=='exchange' else 0]
                changed=tuple(other[k] if k in mask else val for k,val in enumerate(y))
                val=R.step(changed)[0]
                sign=1-2*j
                signs=[(1 if mode=='tape' else -sign) if k in mask else sign for k in (1,5)]
                net=sum(signs) if case=='main' else signs[0]
                close(val,1 if net==0 else target if net>0 else target.conjugate(),'P')
                outs.append(angle(val))
            runs[mode+'-'+(''.join(map(str,mask)) or 'live')]=outs
    return runs


def one_line():
    d=1+2j
    params=[(d/sqrt(5),(13-4j)/20,3/4),(1j*d/sqrt(5),(7+4j)/60,1/4)]
    rows=[]
    for z,u,lam in params:
        close(2*u+z*z*u.conjugate(),lam,'parallel baseline')
        close((2*d+z*z*d.conjugate())/lam,4*d,'parallel family')
        rows.append([seat(z,u-z-h/8) for h in (0,d,2*d,1)])
    for i in range(3):
        close(rows[0][i],rows[1][i],'equal on one line')
    check(abs(rows[0][3]-rows[1][3])>1,'separated')
    return [list(map(angle,row)) for row in rows]


def run():
    out=dict(cert=certs(),algebra=algebra(),one_line=one_line())
    for case in ('main','control'):
        out[case]=dict(questions=[ask(case,s) for s in (1,-1)],paths=paths(case))
    return out


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true',help='refresh main certificate only')
    options=ap.parse_args()
    data=json.loads(json.dumps(run(),default=str))
    dest=ROOT/'results.json'
    if options.write:
        dest.write_bytes((json.dumps(data,indent=2)+'\n').encode('ascii'))
    check(data==json.loads(dest.read_text(encoding='ascii')),'results.json mismatch')
    print('PASS L/D/Q/B/P: depth 2, seven-row recovery, 136 rational cases, native probes and relay swaps.')
    for sub in ('context.py','fixed.py','walk.py','ring/ring_check.py','replay/replay.py'):
        subprocess.run([sys.executable,'-IB',str(ROOT/sub)],check=True)
