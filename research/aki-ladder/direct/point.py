"""Point access for sparse quaternion words, Python 3.10+, standard library.

Each input term is (word, rational coefficient). A word is a string over ijk,
or a sequence of (motif, positive repeat count). Gaps are numbered from 1.
All internal scalars are exact. No expansion of repeated words is needed.
"""
from array import array
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as F
from math import comb, gcd, lcm

AXES = "1ijk"
ONE = (1, 0, 0, 0)
ZERO = (0, 0, 0, 0)


def integer(n, low=0):
    if type(n) is not int or n < low:
        raise ValueError(f"expected integer >= {low}")
    return n


def rational(x):
    if type(x) not in (F, int, str):
        raise ValueError("use integers or rational strings, not floating point")
    return F(x)


def mul(x, y):
    a,b,c,d = x
    e,f,g,h = y
    return (a*e-b*f-c*g-d*h, a*f+b*e+c*h-d*g,
            a*g-b*h+c*e+d*f, a*h+b*g-c*f+d*e)


def unit(label):
    return tuple(int(i == label) for i in range(4))


def colour(q):
    return next(i for i,x in enumerate(q) if x)


def chi(axis, s):
    return -1 if axis and s and axis != s else 1


def primitive(q):
    scale = lcm(*(F(x).denominator for x in q))
    ints = tuple(int(x*scale) for x in q)
    g = gcd(*ints)
    return tuple(x//g for x in ints) if g else None


def blocks(word):
    raw = ((word,1),) if isinstance(word,str) else tuple(word)
    if not raw:
        raise ValueError("empty word")
    parts = []
    for motif,k in raw:
        integer(k,1)
        if not isinstance(motif,str) or not motif or set(motif)-set("ijk"):
            raise ValueError("a motif must be a nonempty string over ijk")
        if parts and parts[-1][0] == motif:
            k += parts.pop()[1]
        parts.append((motif,k))
    return tuple(parts)


class Path:
    """One word. Each segment stores a periodic sequence of prefix colours."""
    def __init__(self, parts):
        self.ends, self.cycles = [], []
        length = 0
        q = ONE
        for motif,k in parts:
            z = ONE
            pre = []
            for a in motif:
                z = mul(unit(AXES.index(a)),z)
                pre.append(colour(z) ^ colour(q))
            # If the colour changes in one round, the second round cancels it.
            if colour(z) and k > 1:
                pre += [s ^ colour(z) for s in pre]
            self.cycles.append(bytes(pre))
            length += len(motif)*k
            self.ends.append(length)
            for _ in range(k%4):
                q = mul(z,q)
        self.n = length
        self.g = colour(q)
        self.sign = q[self.g]

    def at(self,t):
        if t == 0:
            return 0
        i = bisect_left(self.ends,t)
        a = self.cycles[i]
        start = self.ends[i-1] if i else 0
        return a[(t-start-1) % len(a)]


class Matches:
    """Rank index of equal prefix colours for two unrelated blockings."""
    def __init__(self,u,v):
        self.ends, self.totals, self.ranks = [], [0], []
        i = j = pos = 0
        self.steps = 0
        while pos < u.n-1:
            stop = min(u.ends[i],v.ends[j],u.n-1)
            a,b = u.cycles[i],v.cycles[j]
            start_a = u.ends[i-1] if i else 0
            start_b = v.ends[j-1] if j else 0
            width = stop-pos
            m = min(width,lcm(len(a),len(b)))
            self.steps += m
            acc = array('Q',[0])
            for t in range(pos,pos+m):
                same = a[(t-start_a)%len(a)] == b[(t-start_b)%len(b)]
                acc.append(acc[-1]+same)
            z,r = divmod(width,m)
            self.totals.append(self.totals[-1]+z*acc[-1]+acc[r])
            self.ranks.append(acc)
            self.ends.append(stop)
            if stop == u.ends[i]:
                i += 1
            if stop == v.ends[j]:
                j += 1
            pos = stop

    def prefix(self,t):
        if t == 0:
            return 0
        a = bisect_left(self.ends,t)
        x = self.ranks[a]
        n = t-(self.ends[a-1] if a else 0)
        z,r = divmod(n,len(x)-1)
        return self.totals[a]+z*x[-1]+x[r]

    def count(self,scope):
        return sum(self.prefix(b)-self.prefix(a-1) for a,b in scope)


def normal(n, intervals):
    """Sorted, disjoint, closed integer intervals of allowed gaps."""
    if intervals is None:
        return ((1,n-1),) if n>1 else ()
    ans = []
    for a,b in sorted((integer(l,1),integer(r,1)) for l,r in intervals):
        if a>b or b>=n:
            raise ValueError(f"outside gap range 1..{n-1}")
        if ans and a<=ans[-1][1]+1:
            a0,b0 = ans.pop()
            ans.append((a0,max(b,b0)))
        else:
            ans.append((a,b))
    return tuple(ans)


def size(scope):
    return sum(b-a+1 for a,b in scope)


def take(scope,k):
    """First k members of an interval list, never enumerating the members."""
    ans = []
    for a,b in scope:
        if not k:
            break
        use = min(k,b-a+1)
        ans.append((a,a+use-1))
        k -= use
    if k:
        raise ValueError("prefix too long")
    return tuple(ans)


def h_blocks(n,scope):
    # Number of runs of omitted gaps = number of blocks of length >= 2.
    prev = 0
    h = 0
    for a,b in scope:
        h += a>prev+1
        prev = b
    return h+int(prev<n-1)


def moment(hist,d):
    """Use small d here. The first detectable layer has d <= log2(s)."""
    integer(d)
    return sum(b*comb(a,d) for a,b in hist.items() if a>=d)


def energy_terms(hist,m):
    return {a:(-b if (m-a)%2 else b) for a,b in hist.items() if b}


def zero_ternary(terms):
    """Exact zero of sum c[e]*3**e without forming the large powers.

    The integer carry entering e must be divisible by 3**(next-e). At most
    log_3(abs(carry)) exact divisions matter, regardless of the exponent gap.
    """
    prev = carry = 0
    for e,b in sorted(terms.items()):
        if carry:
            gap = e-prev
            if gap>=abs(carry).bit_length():
                return False
            carry,r = divmod(carry,3**gap)
            if r:
                return False
        carry += b
        prev = e
    return carry==0


class Index:
    def __init__(self,terms,n=None):
        if n is not None:
            integer(n,1)
        entries = Counter()
        for w,c in (terms.items() if isinstance(terms,dict) else terms):
            parts = blocks(w)
            length = sum(len(a)*k for a,k in parts)
            if n is not None and n!=length:
                raise ValueError("all words must have the same length")
            n = length
            entries[parts] += rational(c)
        if n is None:
            raise ValueError("empty input needs n")
        self.n = n
        data = [(Path(w),c) for w,c in entries.items() if c]
        self.paths = [p for p,c in data]
        self.s = len(data)
        self.den = lcm(*(c.denominator for p,c in data))
        self.b = [p.sign*int(c*self.den) for p,c in data]
        # Ordered cross terms are grouped as twice the upper triangle.
        self.diag = sum(x*x for x in self.b)
        self.pairs = [(i,j,2*self.b[i]*self.b[j],Matches(p,r))
                      for i,p in enumerate(self.paths)
                      for j,r in enumerate(self.paths) if i<j and p.g==r.g]
        self.steps = sum(z.steps for _,_,_,z in self.pairs)

    def histogram(self,scope=None,*,forced=(),signs=None):
        """Integer histogram; divide by den^2 for the actual coefficients.

        forced points require equality of the two paths at all those points.
        signs may supply conditional probe signs for the fixed-support solver.
        """
        scope = normal(self.n,scope)
        h = Counter({size(scope):self.diag})
        for i,j,b,z in self.pairs:
            if any(self.paths[i].at(t)!=self.paths[j].at(t) for t in forced):
                continue
            if signs is not None:
                b *= signs[i]*signs[j]
            h[z.count(scope)] += b
        return {a:b for a,b in h.items() if b}

    def M(self,d,scope=None):
        return F(moment(self.histogram(scope),d),self.den**2)

    def energy(self,scope=None):
        """Query exactly the open positions, not the family of subsets."""
        scope = normal(self.n,scope)
        m = size(scope)
        terms = energy_terms(self.histogram(scope),m)
        iszero = zero_ternary(terms)
        h = h_blocks(self.n,scope)
        out = dict(scope=scope,count=m,h=h,full_equals_joint_for_all=(h<=1),
                   status="zero_on_support" if iszero else "detected_on_support")
        # Limit only printed expansion. The zero predicate is exact at all lengths.
        if iszero or max(terms,default=0)<=2048:
            out["E"] = F(0) if iszero else F(sum(b*3**e for e,b in terms.items()),self.den**2)
        else:
            out["E"] = dict(base=3,denominator=self.den**2,
                            exponent_coefficient=sorted(terms.items()))
        return out

    def positions(self,I):
        gaps = tuple(integer(t,1) for t in I)
        if gaps!=tuple(sorted(set(gaps))) or any(t>=self.n for t in gaps):
            raise ValueError("use distinct, increasing internal gaps")
        return gaps

    def response(self,I,axes):
        """Exact signed 1,i,j,k output. Axes are labels or pure rational triples."""
        I = self.positions(I)
        axes = tuple(axes)
        if len(I)!=len(axes):
            raise ValueError("one probe per gap required")
        probes = []
        for x in axes:
            if isinstance(x,str):
                if x not in ("i","j","k"):
                    raise ValueError("invalid axis")
                probes.append(unit(AXES.index(x))[1:])
            else:
                if len(x)!=3:
                    raise ValueError("expected a pure rational triple")
                probes.append(tuple(map(rational,x)))
        ans = [0]*4
        for p,b in zip(self.paths,self.b):
            v = ONE
            for t,probe in zip(I,probes):
                s = p.at(t)
                v = mul((0,*(chi(a,s)*c for a,c in enumerate(probe,1))),v)
            u = mul(unit(p.g),v)
            for j in range(4):
                ans[j] += b*u[j]
        return tuple(F(x)/self.den for x in ans)

    def witness(self,I):
        """First nonzero basis tuple in i,j,k order for this fixed support."""
        I = self.positions(I)
        spans = normal(self.n,((t,t) for t in I))
        if self.energy(spans)["status"]=="zero_on_support":
            return None
        signs = [1]*self.s
        axes = []
        for t in I:
            a,r = spans[0]
            spans = spans[1:] if a==r else ((a+1,r),)+spans[1:]
            for x in (1,2,3):
                new = [sgn*chi(x,p.at(t)) for sgn,p in zip(signs,self.paths)]
                terms = energy_terms(self.histogram(spans,signs=new),size(spans))
                if not zero_ternary(terms):
                    signs = new
                    axes.append(AXES[x])
                    break
            else:
                raise ArithmeticError("conditional energy vanished")
        axes = "".join(axes)
        q = self.response(I,axes)
        if not any(q):
            raise ArithmeticError("nonzero certificate returned zero")
        return dict(I=I,axes=axes,q=q,primitive=primitive(q))

    def trial(self,I,axes,scope=None):
        """A single trial is never used to rule out unspecified probes."""
        I = self.positions(I)
        if not isinstance(axes,str):
            axes = tuple(axes)
        scope = normal(self.n,scope)
        if any(not any(a<=t<=b for a,b in scope) for t in I):
            raise ValueError("trial outside scope")
        q = self.response(I,axes)
        if any(q):
            status = "upper_bound" if I else "exact_depth"
        else:
            status = "undetected" if scope else "zero_on_scope"
        out = dict(status=status,scope=scope,I=I,axes=axes,q=q,primitive=primitive(q))
        if any(q):
            out['d'] = len(I)
        return out

    def locate(self,scope=None,*,ticket=0,max_depth=None,trace=False):
        """Find one minimum support by its share of the first layer's energy.

        Ticket is a rational in [0,1). Order supports by their largest gap,
        then second largest, etc. Counts do not refer to the number of trials.
        """
        scope = normal(self.n,scope)
        m = size(scope)
        ticket = rational(ticket)
        if not 0<=ticket<1:
            raise ValueError("ticket must be in [0,1)")
        cap = min(m,max(0,self.s.bit_length()-1))
        limit = cap if max_depth is None else min(cap,integer(max_depth))
        h = self.histogram(scope)
        checked = {}
        def M(d):
            if d not in checked:
                checked[d] = moment(h,d)
                if checked[d]<0:
                    raise ArithmeticError("negative binomial moment")
            return checked[d]
        out = dict(n=self.n,terms=self.s,scope=scope,depth_cap=cap,den2=self.den**2,
                   depth_histogram=sorted(h.items()),search_histograms=1)
        if not M(limit):
            out.update(status="zero_on_scope" if limit==cap else "undetected",
                       zero_through=limit,checks=sorted(checked.items()))
            return out
        lo,hi = -1,limit
        while hi-lo>1:
            mid = (lo+hi)//2
            if M(mid):
                hi = mid
            else:
                lo = mid
        d = hi
        total = M(d)
        offset = ticket*total
        start = 0
        forced = ()
        end = m
        log = []
        subtotal = total
        for remaining in range(d,0,-1):
            low,high = 0,end
            base,top = 0,subtotal
            while low+1<high:
                mid = (low+high)//2
                hist = self.histogram(take(scope,mid),forced=forced)
                out['search_histograms']+=1
                acc = moment(hist,remaining)
                if not base<=acc<=top:
                    raise ArithmeticError("nonmonotone support prefix")
                if trace:
                    log.append((remaining,mid,acc))
                if offset<acc:
                    high,top = mid,acc
                else:
                    low,base = mid,acc
            start += base
            offset -= base
            subtotal = top-base
            t = take(scope,high)[-1][1]
            forced = (t,)+forced
            end = high-1
        w = self.witness(forced)
        if w is None or not (0<=offset<subtotal):
            raise ArithmeticError("incorrect quantile")
        out.update(status="exact_depth",d=d,checks=sorted(checked.items()),witness=w,
                   layer_energy=F(4**d*total,self.den**2),ticket=ticket,
                   ticket_interval=(F(start,total),F(start+subtotal,total)),
                   support_energy=F(4**d*subtotal,self.den**2))
        if trace:
            out['bisection']=log
        return out
