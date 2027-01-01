"""Cost-ordered right quaternion bases for exact tensor-train gap tests.

Python 3.10+, standard library only.  Each core is a rectangular array
[left bond][right bond] of (i,j,k) coefficients. Bond dimensions at the
boundaries are 1.  Words are processed left to right by left multiplication.
"""
from fractions import Fraction
from itertools import product
from random import Random
from collections.abc import Mapping

AX = "ijk"
Z = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
I, J, K = UNITS = ((0,1,0,0), (0,0,1,0), (0,0,0,1))
UNIT = dict(zip("1ijk", (ONE, *UNITS)))
ZERO3 = (0,0,0)


def rat(v):
    if type(v) not in (int, Fraction):
        raise TypeError("expected int or Fraction")
    return v


def add(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def mul(a,b):
    s,x,y,z = a
    t,u,v,w = b
    return (s*t-x*u-y*v-z*w, s*u+x*t+y*w-z*v,
            s*v+y*t+z*u-x*w, s*w+z*t+x*v-y*u)


def inv(q):
    norm = sum(a*a for a in q)
    return tuple(Fraction(a if i == 0 else -a, norm) for i,a in enumerate(q))


def unit3(a, c=1):
    return tuple(c*v for v in UNIT[a][1:])


def sparse(terms, n=None):
    """Translate a sparse real basis expansion to a TT. Accept duplicate words."""
    data = {}
    for word,c in (terms.items() if isinstance(terms,Mapping) else terms):
        if n is None:
            n = len(word)
        if not isinstance(word,str) or len(word)!=n or not set(word)<=set(AX):
            raise ValueError("expected equal-length i,j,k words")
        data[word] = data.get(word,0) + rat(c)
    if type(n) is not int or n<1:
        raise ValueError("provide positive length for an empty tensor")
    terms = [(w,c) for w,c in data.items() if c]
    if not terms:
        return (((ZERO3,),),)*n
    if n==1:
        return (( (tuple(data.get(a,0) for a in AX),), ),)
    first = (tuple(unit3(w[0],c) for w,c in terms),)
    last = tuple((unit3(w[-1]),) for w,c in terms)
    inner = tuple(tuple(tuple(unit3(w[t]) if a==b else ZERO3
                              for b in range(len(terms)))
                        for a,(w,c) in enumerate(terms))
                  for t in range(1,n-1))
    return first,*inner,last


def block4():
    """iiii - jjjj, written with internal ranks two."""
    i,j = unit3('i'),unit3('j')
    diag = ((i,ZERO3),(ZERO3,j))
    return (((i,unit3('j',-1)),), diag, diag, ((i,),(j,)))


def harmonic(n):
    """Real part of (i + t j)^tensor n, t a commuting square root of -1."""
    if type(n) is not int or n<1:
        raise ValueError("positive length required")
    i,j,m = unit3('i'),unit3('j'),unit3('j',-1)
    if n == 1:
        return (((i,),),)
    return (((i,j),),) + (((i,j),(m,i)),)*(n-2) + (((i,),(m,)),)


def check_cores(tt):
    if not tt:
        raise ValueError("empty train")
    r = 1
    for core in tt:
        if len(core)!=r or not core[0]:
            raise ValueError("bond dimensions")
        r = len(core[0])
        for row in core:
            if len(row)!=r:
                raise ValueError("non-rectangular core")
            for w in row:
                if len(w)!=3:
                    raise ValueError("each cell needs (i,j,k) coefficients")
                for x in w:
                    rat(x)
    if r!=1:
        raise ValueError("right boundary must be one")


def step(v, core):
    out = [Z]*len(core[0])
    for a,row in zip(v,core,strict=True):
        if a!=Z:
            for b,t in enumerate(row):
                if any(t):
                    out[b]=add(out[b],mul((0,*t),a))
    return tuple(out)


def check_subset(n, seq):
    seq = tuple(seq)
    seq = tuple(seq)
    if any(type(x) is not int or x<1 or x>=n for x in seq) or len(set(seq))!=len(seq):
        raise ValueError("distinct 1-based internal gaps required")
    return set(seq)


def response(tt, positions, axes):
    tt, positions, axes = tuple(tt), tuple(positions), tuple(axes)
    check_cores(tt)
    if (len(check_subset(len(tt),positions))!=len(axes) or
            not set(axes)<=set(AX)):
        raise ValueError("one i,j,k probe per gap")
    probes = dict(zip(positions,axes,strict=True))
    v = (ONE,)
    for pos,core in enumerate(tt,1):
        v = step(v,core)
        if pos in probes:
            v = tuple(mul(UNIT[probes[pos]],a) for a in v)
    return v[0]


def accept(echelon, v):
    """Right-linear elimination. Pivot rows are for tests only, not witnesses."""
    for j,row in echelon:
        a = v[j]
        if a!=Z:
            v = tuple(sub(x,mul(y,a)) for x,y in zip(v,row))
    for j,a in enumerate(v):
        if a!=Z:
            z = inv(a)
            echelon.append((j,tuple(mul(x,z) for x in v)))
            return True
    return False


def solve(tt, allowed=None, fixed=False):
    """Return one minimum-cardinality witness or a proof of vanishing.

    fixed=False searches all subsets of allowed. fixed=True uses exactly
    those gaps. Omitting allowed makes every gap available.
    """
    tt = tuple(tt)
    check_cores(tt)
    n = len(tt)
    scope = check_subset(n,range(1,n) if allowed is None else allowed)
    live = [(0,(ONE,),None)]
    tested = 0
    peak = 1
    for pos,core in enumerate(tt,1):
        choices = ("ijk" if fixed else "1ijk") if pos in scope else "1"
        candidates = []
        for cost,v,path in live:
            base = step(v,core)
            for x in choices:
                if x=='1':
                    candidates.append((cost,base,path))
                else:
                    u = tuple(mul(UNIT[x],q) for q in base)
                    candidates.append((cost+1,u,(pos,x,path)))
        echelon,live = [],[]
        tested += len(candidates)
        for row in sorted(candidates,key=lambda r:r[0]):
            if accept(echelon,row[1]):
                live.append(row)
        peak=max(peak,len(live))
        if not live:
            break
    ans = dict(status="zero_on_support" if fixed else "zero_on_scope",
               d=None,I=None,x=None,q=None,max_kept=peak,candidates=tested)
    if live:
        d,(q,),path=live[0]
        sites,axes=[],[]
        while path is not None:
            j,x,path=path
            sites.append(j)
            axes.append(x)
        ans.update(status="detected_on_support" if fixed else "exact_depth",
                   d=d,I=tuple(reversed(sites)),x=''.join(reversed(axes)),q=q)
    return ans


# Reference implementation: expand the ordinary real TT coefficients and
# compute products independently with the signed Hamilton multiplication table.
TABLE = ((1,2,3,4),(2,-1,4,-3),(3,-4,-1,2),(4,3,-2,-1))


def expand(tt):
    out={}
    for indices in product(range(3),repeat=len(tt)):
        a=(1,)
        for core,i in zip(tt,indices):
            a=tuple(sum(x*row[j][i] for x,row in zip(a,core))
                    for j in range(len(core[0])))
        if a[0]:
            out[''.join(AX[i] for i in indices)]=a[0]
    return out


def plain(terms, support, xs):
    out=[0]*4
    probes=dict(zip(support,xs,strict=True))
    for w,c in terms.items():
        q=1
        for t,a in enumerate(w,1):
            for x in a+probes.get(t,""):
                q=(1 if q>0 else -1)*TABLE[AX.index(x)+1][abs(q)-1]
        out[abs(q)-1]+= c if q>0 else -c
    return tuple(out)


def require(ok,msg):
    if not ok:
        raise ArithmeticError(msg)


def test():
    rng=Random(122631)
    counts=[0,0,0,0]
    def cross(tt):
        terms=expand(tt)
        n=len(tt)
        exact={}
        for axes in product("1ijk",repeat=n-1):
            pos=tuple(i for i,c in enumerate(axes,1) if c!='1')
            x=''.join(c for c in axes if c!='1')
            if plain(terms,pos,x)!=Z:
                exact[pos]=len(pos)
            counts[1]+=1
        counts[0]+=1
        for bits in product([0,1],repeat=n-1):
            scope=tuple(i for i,b in enumerate(bits,1) if b)
            for fixed in [True,False]:
                d=exact.get(scope) if fixed else min((l for p,l in exact.items()
                                      if set(p)<=set(scope)),default=None)
                row=solve(tt,scope,fixed)
                counts[2]+=1
                require(row["d"]==d,"wrong depth")
                if d is None:
                    require(row['status']==('zero_on_support' if fixed else 'zero_on_scope'),
                            "wrong zero certificate")
                    continue
                counts[3]+=1
                idx=row['I']
                require((idx==scope if fixed else set(idx)<=set(scope))
                        and len(idx)==d and row['q']!=Z,"wrong support")
                require(plain(terms,idx,row['x'])==row['q']==response(tt,idx,row['x']),
                        "wrong value or sign")
    for n in range(1,7):
        cross(harmonic(n))
        for trial in range(4):
            dims=[1]+[rng.randint(1,3) for _ in range(n-1)]+[1]
            def coef():
                c=rng.choice((0,0,0,1,-1,2,-2))
                return Fraction(c,3) if trial==0 else c
            tt=tuple(tuple(tuple(tuple(coef() for _ in AX) for b in range(r))
                            for a in range(l)) for l,r in zip(dims,dims[1:]))
            cross(tt)
    for t in [
        {'iikii':1,'iikjj':-1,'jjkii':-1,'jjkjj':1},
        {'kiiik':1,'kijjk':-1,'kjijk':-1,'kjjik':-1},
        {'iiikj':1,'iijik':1,'iikji':1,'ikjii':-1,'jikii':-1,'kjiii':-1},
        [('ij',1),('ij',-1)],{'i':1,'j':Fraction(2,3)}]:
        cross(sparse(t))
    cross(sparse({},n=3))
    cross(block4())
    print("PASS tensors, direct tests, solves, nonzero witnesses:",*counts)
    for m in (1,2,8,64):
        t=block4()*m
        u=solve(t)
        require(u['d']==m and u['max_kept']<=2 and
                all(a in (4*l+1,4*l+3) for l,a in enumerate(u['I'])) and
                response(t,u['I'],u['x'])==u['q'],"many supports")
        if m==64:
            print("PASS 2^64 minimum supports, d =",m,"candidates =",u['candidates'])
    for n in (1,2,7,64,256):
        t=harmonic(n)
        u=solve(t)
        require(u['d']==n-1 and u['max_kept']<=2 and
                response(t,u['I'],'i'*(n-1))==(0,(-2)**(n-1),0,0),"dense harmonic")
        if n==256:
            print("PASS 2^255 terms, d = 255, candidates =",u['candidates'])


def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--test',action="store_true")
    p.add_argument('--blocks',type=int,metavar="M",help="M copies of iiii-jjjj")
    p.add_argument('--harmonic',type=int,metavar="N",help="Re((i + t*j)^tensor N)")
    a=p.parse_args()
    if a.test:
        test()
    elif a.blocks or a.harmonic:
        if a.blocks is not None and a.blocks<1:
            p.error("at least one block")
        tt=block4()*a.blocks if a.blocks else harmonic(a.harmonic)
        print(solve(tt))
    else:
        p.print_help()


if __name__=="__main__":
    main()
