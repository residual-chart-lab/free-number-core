"""Checks for FOLLOWUP.md: the audit task, controls and signed support families."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import literal, check, subsets
from digit import PowerIndex
from ordinal import Ordinal
from point import Index


def concat(*terms):
    a={"":1}
    for t in terms:
        a={u+v:x*y for u,x in a.items() for v,y in t.items()}
    return a


def combine(*terms):
    a=Counter()
    for t in terms:
        a.update(t)
    return {w:c for w,c in a.items() if c}


def explicit(t,gaps):
    # Independent of the rank and digit formulas. Include the empty trial.
    best=None
    answers=[]
    for J in subsets(gaps):
        if best is not None and len(J)>best:
            break
        for axes in product("ijk",repeat=len(J)):
            value=literal(t,J,axes)
            if any(value):
                best=len(J)
                answers.append((J,"".join(axes),value))
                break
    return sorted(answers,key=lambda a:a[0][::-1])


def compare(t,gaps,want):
    check(explicit(t,gaps)==want,t,gaps,want)
    o=Ordinal(Index(t))
    scope=[(g,g) for g in gaps]
    check(o.count(scope)==(len(want[0][0]),len(want)),t,want)
    for k,row in enumerate(want,1):
        w=o.locate(k,scope)["witness"]
        check((w["I"],w["axes"],w["q"])==row,t,k,w,row)


def controls():
    S={"ii":1,"jj":-1}
    i,j,k=({"i":1},{"j":1},{"k":1})
    A=combine(concat(S,i,i),concat(i,i,S))
    B=combine(concat(S,i,i),concat(i,S,i))
    C=combine(concat(S,i,i),concat(j,S,j))
    for t,g,sign in ((A,3,1),(B,2,1),(C,2,-1)):
        compare(t,(1,2,3),[((1,),"i",(0,2,0,0)),((g,),"i",(0,2*sign,0,0))])
        hit=PowerIndex(Index(t),1).at(1,"1/2")
        check(hit["gap"]==g and hit["local_q"]==(0,2*sign,0,0),hit)
    t=combine(concat(S,S,i),concat(i,i,i,S))
    compare(t,(1,2,3,4),[((4,),"i",(-2,0,0,0))])
    compare(t,(1,2,3),[((1,3),"ii",(0,-4,0,0))])
    print("PASS address controls A/B/C and restricted prefix")
    T=combine(concat(S,S,i),concat(S,j,S),concat(k,S,S))
    compare(T,(1,2,3,4),[((1,3),"ii",(0,-4,0,0)),((1,4),"ii",(0,0,4,0)),
                       ((2,4),"ii",(0,0,0,-4))])
    L=10**12
    o=PowerIndex(Index(T),L+1)
    check((o.d,o.B)==(2,3),o.d,o.B)
    for p,g,q in [(L+2,2500000000003,(0,-4,0,0)),(L+3,2500000000007,(0,0,0,-4))]:
        hit=o.at(p,"5/21")
        check((hit["gap"],hit["axis"],hit["local_q"])==(g,"i",q),hit)
    z=o.whole("5/21")
    check(z["unit"]==(1,0,0,0) and z["positive_powers"]==[(4,L+1)],z)
    print("PASS 5/21, both probe positions, whole signed product")


def block(r):
    return {"".join(w):(-1)**(w.count("j")//2) for w in product("ij",repeat=r)
            if w.count("j")%2==0}


def atom(n,J):
    boundaries=[0]+[g for g in range(1,n) if g not in J]+[n]
    return concat(*(block(b-a) for a,b in zip(boundaries,boundaries[1:])))


def expected(n,d,sign):
    c=sign*(-2)**d*(-1)**((n-d)//2)
    return (0,c,0,0) if (n-d)%2 else (c,0,0,0)


def families():
    checks=cases=0
    for n in range(2,7):
        G=tuple(range(1,n))
        for J in subsets(G):
            a=atom(n,J)
            d=len(J)
            for I in subsets(G):
                if set(J)<=set(I):
                    continue
                for x in product("ijk",repeat=len(I)):
                    check(not any(literal(a,I,x)),n,J,I,x)
                    checks+=1
            check(literal(a,J,"i"*d)==expected(n,d,1),n,J)
        if n>5:
            continue
        for d in range(1,n):
            layer=list(combinations(G,d))
            for marks in product((-1,0,1),repeat=len(layer)):
                if not any(marks):
                    continue
                active=[(J,c) for J,c in zip(layer,marks) if c]
                t=combine(*({w:x*c for w,x in atom(n,J).items()} for J,c in active))
                want=[(J,"i"*d,expected(n,d,c)) for J,c in sorted(active,key=lambda v:v[0][::-1])]
                compare(t,G,want)
                cases+=1
    print("PASS individual vanishing checks",checks,"and signed families",cases)


def mixed():
    cases=0
    for n in range(2,6):
        G=tuple(range(1,n))
        sets=list(subsets(G))
        atoms={J:atom(n,J) for J in sets}
        for family in subsets(sets):
            if len({len(J) for J in family})<2:
                continue
            if any(set(i)<set(j) for i,j in combinations(family,2)):
                continue
            t=combine(*(atoms[J] for J in family))
            minima=[]
            for I in sets:
                if any(set(J)<=set(I) for J in minima):
                    continue
                if any(any(literal(t,I,x)) for x in product("ijk",repeat=len(I))):
                    minima.append(I)
            check(tuple(minima)==family,n,family,minima)
            cases+=1
    print("PASS mixed-depth antichains",cases)


if __name__=="__main__":
    controls()
    families()
    mixed()
