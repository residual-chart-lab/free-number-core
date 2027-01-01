"""Direct access to HARIGANE output for periodic histories, with optional insertion.

Usage: python -IB repeat.py --prefix H+ --period X,-X --step 2000000000001
       python -IB repeat.py --period S,T --step 1000000000000 --gap 2468 --insert S
       python -IB repeat.py --test
Rational arithmetic. Python 3.10+ standard library. No files, no network.
"""
import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
import json

# A mark has coordinates s,b,t,j,k in the symmetric traceless basis S,B,T,J,K.
D = range(5)
E = range(3)
PAIRS = tuple(combinations(D, 2))
BASIS = tuple(tuple(int(i == j) for i in D) for j in D)
S, B, T, J, K = BASIS
ZERO = (0,) * 5
O = (0,) * 3


def add(*vectors):
    return tuple(map(sum, zip(*vectors, strict=True)))


def scale(c, v):
    return tuple(c * x for x in v)


def neg(v):
    return scale(-1, v)


X, Z = add(B,T), add(B,neg(T))
HP, HM = (S,B,neg(S),neg(B)), (B,S,neg(B),neg(S))
NAMES = dict(zip("SBTJKXZ", (*BASIS,X,Z), strict=True))


def matrix(x):
    s,b,t,j,k = x
    return ((b+s,t,j),(t,b-s,k),(j,k,-2*b))


def q(x):
    """Coordinates of the traceless part of x squared."""
    s,b,t,j,k = x
    return (2*s*b + F(j*j-k*k, 2),
            F(2*(s*s+t*t)-j*j-k*k, 6) - b*b,
            2*b*t+j*k, (s-b)*j+t*k, (-s-b)*k+t*j)


def wedge(x, y):
    return tuple(x[i]*y[j] - x[j]*y[i] for i,j in PAIRS)


def response_term(x, w, y):
    a,l,b = matrix(x),matrix(w),matrix(y)
    m = [[sum(a[i][s]*l[s][t]*b[t][j] for s in E for t in E)
          for j in E] for i in E]
    return tuple(-2*(m[i][j]-m[j][i]) for i,j in ((2,1),(0,2),(1,0)))


# Coefficients on 5 weight directions and 10 exterior basis elements.
TABLE = tuple(tuple(response_term(BASIS[i],w,BASIS[j]) for i,j in PAIRS)
              for w in BASIS)


def read(area, weight):
    y = [0]*3
    for w,row in zip(weight,TABLE,strict=True):
        if w:
            for a,c in zip(area,row,strict=True):
                if a:
                    for i in E:
                        y[i] += a*w*c[i]
    return tuple(y)


@dataclass(frozen=True)
class State:
    u: tuple = ZERO
    area: tuple = (0,) * 10
    weight: tuple = ZERO

    def then(self, other):
        return State(add(self.u,other.u),
                     add(self.area,other.area,wedge(self.u,other.u)),
                     add(self.weight,other.weight))

    def power(self, n):
        if not isinstance(n,int) or n < 0:
            raise ValueError("cycle count must be a nonnegative integer")
        return State(scale(n,self.u),scale(n,self.area),scale(n,self.weight))

    def output(self):
        return read(self.area,self.weight)


def fold(marks):
    h = State()
    for x in marks:
        if len(x) != 5 or any(not isinstance(v,(int,F)) for v in x):
            raise ValueError("expected five rational coordinates")
        h = h.then(State(x,weight=q(x)))
    return h


def polynomial(h, p, suffix):
    """Monomial coefficients (a,b,c) of Y(H P^m suffix). States as input."""
    f = h.then(suffix)
    r = add(p.area,wedge(h.u,p.u),wedge(p.u,suffix.u))
    return f.output(), add(read(f.area,p.weight),read(r,f.weight)), read(r,p.weight)


def evaluate(coeff, m):
    a,b,c = coeff
    return add(a,scale(m,add(b,scale(m,c))))


def same_polynomial(f0, fr, shift):
    a,b,c = f0
    return fr == (evaluate(f0,shift),add(b,scale(2*shift,c)),c)


def make_index(prefix, period):
    """O(h+p) preprocessing. Store all within-period prefix states, including 0."""
    phases = [State()]
    for mark in period:
        phases.append(phases[-1].then(fold((mark,))))
    if len(phases) == 1:
        raise ValueError("empty period")
    return fold(prefix), tuple(phases)


def jump(index, step, gap=None, insert=()):
    """step and gap count marks after the prefix. gap=0 is just after the prefix."""
    h,phases = index
    p, size = phases[-1], len(phases)-1
    if not isinstance(step,int) or step < 0:
        raise ValueError("step must be a nonnegative integer")
    if (gap is None) != (not insert):
        raise ValueError("specify --gap and --insert together")
    if gap is not None and (not isinstance(gap,int) or not 0 <= gap <= step):
        raise ValueError("gap must be in 0..step")
    m,b = divmod(step,size)
    suffix = phases[b]
    coeff = polynomial(h,p,suffix)
    out = dict(period_length=size,step=step,cycles=m,offset=b,
               coefficients=coeff,Y=evaluate(coeff,m))
    if gap is not None:
        ins = fold(insert)
        r,a = divmod(gap,size)
        # Base case at gap zero. The difference for another gap uses only
        # the prefix SUM up to that gap, excluding H which cancels.
        base = polynomial(h.then(ins),p,suffix)
        w = add(h.weight,suffix.weight,ins.weight)
        def shift(u,v):
            return scale(2,read(wedge(u,ins.u),v))
        const = add(base[0],shift(phases[a].u,w))
        linear = add(base[1],shift(phases[a].u,p.weight))
        slope = shift(p.u,w)
        cross = shift(p.u,p.weight)
        value = add(evaluate((const,linear,base[2]),m),
                    scale(r,add(slope,scale(m,cross))))
        out.update(gap=gap,gap_cycles=r,gap_offset=a,
                   inserted_coefficients=(const,linear,base[2],slope,cross),
                   Y_inserted=value)
    return out


def raw(history):
    """Reference only. Expand every ordered pair and use all matrix entries.
    Does not use q(), wedge(), read(), State, or interpolation.
    """
    if not history:
        return O
    mats = [matrix(x) for x in history]
    squares = [[sum(x[i][t]*x[t][j] for x in mats for t in E) for j in E] for i in E]
    tr = sum(squares[i][i] for i in E)
    # Accumulate twice the antisymmetric order tensor before contraction.
    pairs = tuple(combinations(mats,2))
    y = []
    for i,j in ((2,1),(0,2),(1,0)):
        result = 0
        for u,v in product(E,repeat=2):
            weight = 3*squares[u][v] - (tr if u==v else 0)
            if weight:
                result += weight*sum(x[i][u]*z[v][j] - z[i][u]*x[v][j]
                                     for x,z in pairs)
        y.append(F(-2*result,3))
    return tuple(y)


def expand(period, n):
    m,b = divmod(n,len(period))
    return period*m + period[:b]


def require(ok, msg):
    if not ok:
        raise AssertionError(msg)


def test():
    count = 0
    k = (0,0,1)
    for sign,h in ((1,HP),(-1,HM)):
        for m in range(5):
            for tail in product((X,neg(X),Z,neg(Z)),repeat=m):
                c = sum(1 if y in (X,neg(X)) else -1 for y in tail)
                expected = scale(sign*16*c,k)
                require(raw(h+tail)==fold(h+tail).output()==expected, "signed tail")
                count += 1
    require(count==682, "tail count")
    print("PASS history: 682 signed tails, lengths 0..4.")
    count = 0
    for h in ((S,J,B),(S,T),(B,T,S,J)):
        for p in ((S,J,K),(S,T),(T,S,B),(S,neg(S))):
            index = make_index(h,p)
            for b in range(len(p)):
                first = [raw(h+p*m+p[:b]) for m in range(3)]
                for m in (3,5,16):
                    step = m*len(p)+b
                    y = raw(h+p*m+p[:b])
                    formula = tuple(a + m*(b1-a) + m*(m-1)//2*(c-2*b1+a)
                                    for a,b1,c in zip(*first,strict=True))
                    require(y==formula==jump(index,step)["Y"], "cycle extrapolation")
                    count += 1
    require(count==90, "offset count")
    print("PASS history: 90 fixed-offset extrapolations and 20-coordinate jumps.")
    rational = (F(2,3),F(-5,4),1,F(1,7),-1)
    count = 0
    for h,p in (((),(S,T)), (HM,(J,Z,T)), ((rational,S),(X,rational,K,J))):
        index = make_index(h,p)
        for n in range(10):
            stream = expand(p,n)
            for a in range(n+1):
                for ins in ((T,), (B,J), (X,neg(X))):
                    record = jump(index,n,a,ins)
                    y = raw(h+stream[:a]+ins+stream[a:])
                    require(record["Y_inserted"]==y,"two-position polynomial")
                    if not any(fold(ins).u):
                        require(y==raw(h+ins+stream),"sum-zero position")
                    count += 1
    require(count==495, "gap count")
    print("PASS history: 495 moving insertions, including rational and endpoint cases.")
    for prefix,period,expected in (((),(S,T),False), ((),(S,B),True),
                                   ((T,),(S,neg(S)),False), (HP,(X,neg(X)),True)):
        h,phases = make_index(prefix,period)
        even,odd = [polynomial(h,phases[-1],s) for s in phases[:2]]
        require(same_polynomial(even,odd,F(1,2))==expected,"parity criterion")
    for x,y in product((*BASIS,X,Z,rational),repeat=2):
        h,phases = make_index((T,J,X), (x,y))
        e,o = [polynomial(h,phases[-1],s) for s in phases[:2]]
        a,b = matrix(x),matrix(y)
        norm = sum(w*w for m in (a,b) for row in m for w in row)
        pxy = tuple(-2*sum(a[i][t]*b[t][j]-b[i][t]*a[t][j] for t in E)
                    for i,j in ((2,1),(0,2),(1,0)))
        require(add(e[2],neg(o[2]))==scale(F(norm,6),pxy),"leading coefficient")
    m = 10**12
    require(jump(make_index(HP,(X,neg(X))),2*m+1)["Y"]==scale(32*m+16,k),"large step")
    index = make_index((),(S,T))
    require(jump(index,2*m)["Y"]==scale(F(8*m*m,3),k),"large even")
    require(jump(index,2*m+1)["Y"]==O,"large odd")
    print("PASS history: 4 parity cases, 64 leading terms, jumps to 10^12 cycles.")


def parse(text):
    if text in ("H+","H-"):
        return HP if text=="H+" else HM
    if text=="":
        return ()
    result=[]
    for token in text.split(","):
        token=token.strip()
        name=token.lstrip("-")
        if name in NAMES and token in (name,"-"+name):
            result.append(NAMES[name] if token==name else neg(NAMES[name]))
        else:
            parts=token.split(":")
            if len(parts)!=5:
                raise ValueError("expected S,B,T,J,K,X,Z or s:b:t:j:k")
            result.append(tuple(F(p) for p in parts))
    return tuple(result)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test",action="store_true")
    ap.add_argument("--prefix",default="",help="H+, H- or a mark list")
    ap.add_argument("--period",help="nonempty comma-separated list, e.g. S,T")
    ap.add_argument("--step",type=int,help="number of marks after prefix")
    ap.add_argument("--gap",type=int,help="insert after this many period marks")
    ap.add_argument("--insert",default="",help="nonempty mark list")
    args = ap.parse_args()
    if args.test:
        test()
        return
    if args.period is None or args.step is None:
        ap.error("supply --period and --step or use --test")
    try:
        index=make_index(parse(args.prefix),parse(args.period))
        result=jump(index,args.step,args.gap,parse(args.insert))
    except (ValueError,ZeroDivisionError) as err:
        ap.error(str(err))
    # Strings for exact vector components, including large integers and fractions.
    print(json.dumps({k:list(map(str,v)) if k in ("Y","Y_inserted") else
                      [list(map(str,row)) for row in v] if k.endswith("coefficients") else v
                      for k,v in result.items()},indent=2))


if __name__=="__main__":
    main()
