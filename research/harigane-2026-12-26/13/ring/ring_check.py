"""HARIGANE 13. Opposite seat experiment, Python 3.10+, standard library."""
from __future__ import annotations
import argparse
import cmath
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import ring12 as ring
import bounds12 as bi


def require(cond, msg):
    if not cond:
        raise ArithmeticError(msg)


def band(x):
    """Outward-rounded enclosure in integer multiples of 10^-18."""
    q = bi.S // 10**18
    return [x.l // q, bi.ceil(x.h, q)]


def inside(x, value):
    # Numerical agreement is a separate check, never the source of the bounds.
    return x.l/bi.S - 3e-13 <= value <= x.h/bi.S + 3e-13


def dot_ccw(z):
    """45-degree test unscaled: sin(theta) - cos(theta)."""
    return z[1] - z[0]


def interval_step(state):
    new, pre = [], []
    for i, z in enumerate(state):
        u = bi.add(z, bi.add(state[i-1], state[(i+1)%6]))
        f = bi.add(u, bi.mul(z, bi.rat(2)*bi.dot(z, u)))
        magnitude = bi.dot(f, f).root()
        pre.append(magnitude)
        new.append(bi.mul(f, magnitude.inv()))
    return new, pre


def axis_inputs():
    a = bi.rat(2).root().inv()
    return {"I": (bi.rat(1), bi.rat(0)), "J": (bi.rat(0), bi.rat(1)), "C": (a, a)}


D = axis_inputs()
E = {"I": 1+0j, "J": 1j, "C": (1+1j)/math.sqrt(2)}


def initial(label, axes):
    x = axes[label[-1]]
    if label.startswith("-"):
        x = -x if axes is E else (-x[0], -x[1])
    return [x, axes["I"], axes["I"], axes["C"], axes["J"], axes["J"]]


def pure_product(a, b, c):
    """Map x+iy to Hamilton xi + yj. Return the planar part of (a b) c."""
    scalar = -a.real*b.real - a.imag*b.imag
    k = a.real*b.imag - a.imag*b.real
    return complex(scalar*c.real-k*c.imag, scalar*c.imag+k*c.real)


def test_raw(state, out, pre):
    for i,z in enumerate(state):
        u = state[i-1]+z+state[(i+1)%6]
        y = -sum(pure_product(*p) for p in [(u,z,z),(z,u,z),(z,z,u)])
        direct = 2*u + z*z*u.conjugate()
        require(abs(y-direct) < 1e-13, "raw cubic mismatch")
        require(inside(pre[i],abs(y)), "raw scale mismatch")
        require(abs(y/abs(y)-out[i]) < 1e-13, "normalized step mismatch")


def execute(label, replaced):
    """Clone the same initial configuration. Clamp only t=1 relays to C replay."""
    floating = [initial(label, E)]
    exact = [initial(label, D)]
    frozen = ring.step(initial("C", E))
    ref = interval_step(initial("C", D))[0]
    for t in (1,2,3):
        new = list(ring.step(floating[-1]))
        it, pre = interval_step(exact[-1])
        test_raw(floating[-1], new, pre)
        if t == 1:
            for j in replaced:
                new[j] = frozen[j]
                it[j] = ref[j]
        for a,b in zip(it,new):
            require(inside(a[0],b.real) and inside(a[1],b.imag), "trajectory mismatch")
        exact.append(it)
        floating.append(new)
    def deg(z):
        return round(math.degrees(cmath.phase(z)),8)
    result = {
        "input":label, "replay_from_C_t1":list(replaced),
        "t2_relays_deg":[deg(floating[2][i]) for i in (2,4)],
        "seat3_deg":[deg(s[3]) for s in floating],
        "seat3_t3_y_minus_x":band(dot_ccw(exact[3][3])),
        "seat3_t3_raw_norm":band(pre[3]),
        "t2_relays_y_minus_x":[band(dot_ccw(exact[2][i])) for i in (2,4)],
    }
    return result


def distinct(a,b):
    return a[1] < b[0] or b[1] < a[0]


def calculate():
    jobs = [(x, r) for r in [(), (1,), (5,), (1,5)] for x in ["I","-I","J","-J","C","-C"]]
    runs = {key:execute(*key) for key in jobs}
    angle = lambda x,r: runs[x,r]["seat3_t3_y_minus_x"]
    # Each 1/-1, J/-J pair is destroyed by a different clamp. Exact coincidences
    # come from locality and symmetry (README); overlapping bounds alone do not prove them.
    for a,b,driver in [('I','-I',5),('J','-J',1)]:
        for r in [(), (1,), (5,), (1,5)]:
            require(distinct(angle(a,r),angle(b,r)) == (driver not in r), 'clamp response')
    a = runs["C",()]
    b = runs["-C",()]
    for x,y in zip(a["t2_relays_y_minus_x"], b["t2_relays_y_minus_x"]):
        require(distinct(x,y), 'missing relay contrast')
    require(distinct(a['seat3_t3_raw_norm'], b['seat3_t3_raw_norm']), 'lost raw difference')
    for r in [(), (1,), (5,), (1,5)]:
        require(distinct(angle("C",r),angle("-C",r)) == (len(r)==1), 'mirror response')
    require(angle("-C",(1,))[0]>0 and angle("-C",(5,))[1]<0, "clamp orientation")
    values = [angle(x,()) for x in ('I','-I','J','-J')]
    gap = min(max(x[0]-y[1], y[0]-x[1]) for j,x in enumerate(values) for y in values[:j])
    require(gap>10**14, "four-way discrimination margin")
    return dict(interval_unit="1e-18", degree_fields="approximate only",
                minimum_gap_lower_bound=gap,
                source_sha256={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
                               for f in ['ring12.py','bounds12.py']}, runs=list(runs.values()))


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    result=calculate()
    f=ROOT/'results.json'
    if args.write:
        f.write_bytes((json.dumps(result, indent=2)+'\n').encode('ascii'))
    saved=json.loads(f.read_text(encoding="ascii"))
    # Only display angles use platform-dependent atan2. Compare them to a printing tolerance.
    for a,b in zip(result['runs'],saved['runs'],strict=True):
        for name in ('t2_relays_deg','seat3_deg'):
            require(all(abs(u-v)<=2e-8 for u,v in zip(a[name],b[name],strict=True)),name)
            b[name]=a[name]
    require(saved==result,"certificate mismatch")
    print("PASS: 24 trajectories, 432 local updates, four-query minimum gap > 0.0001.")
