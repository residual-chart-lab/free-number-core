"""Dimension of the smallest exact common reply for a family of conditions."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from silver import (BASE,PAIRS,AXES,S,B,T,J,K,D,rank,pcols,ladder,wedge,require,
                    d,neg,add,scale,q,F,ORIGIN,eliminate)
from bridge import mat,mul
from itertools import combinations

ROT=tuple(mat(lambda i,j: int((i-j)%3==1)-int((j-i)%3==1)
              if i!=a and j!=a else 0) for a in D)


def comm(a,b):
    return add(mul(a,b),neg(mul(b,a)))


def reader_rows(weights):
    return [row for L in weights for row in zip(*pcols(L))]


def width(weights):
    return rank(reader_rows(weights))


def basis_reply(weights):
    """A minimal linear packet, indices of the rows retained, and all decoders."""
    raw=reader_rows(weights)
    basis=[]
    chosen=[]
    for i,row in enumerate(raw):
        if rank(basis+[row])>len(basis):
            chosen.append(i)
            basis.append(row)
    decoder=[]
    for r in raw:
        if not basis:
            decoder.append(())
            continue
        c=eliminate(list(zip(*basis)),r)[1]
        require(c is not None,'a response row was lost')
        rebuilt=tuple(sum(x*u for x,u in zip(c,col)) for col in zip(*basis))
        require(rebuilt==r,'decode')
        decoder.append(c)
    return dict(width=len(basis),rows=chosen,reply=basis,decoder=decoder)


def check():
    for a,b in PAIRS:
        for w in BASE:
            require(d(a,w,b)==ladder(wedge(a,b),w),'ladder mismatch')
            require(sum(d(a,comm(R,w),b)[i] for i,R in enumerate(ROT))==0,
                    'commutator identity')
    rel=tuple(sum((sum(comm(R,w),()) for R in ROT),()) for w in BASE)
    require(rank(rel)==5,'kernel rank')
    minor=[tuple(F(x,2) for x in row) for row in reader_rows(BASE)[:10]]
    det,_=eliminate(minor,[0]*10)
    require(det==128,'minor')
    examples={'S':3,'JK':5,'SB':6,'TJK':7,'STJ':8,'SBT':9,'STJK':9,
              'BTJK':10,'SBTJK':10}
    table={}
    for name,n in examples.items():
        L=tuple(BASE['SBTJK'.index(x)] for x in name)
        cert=basis_reply(L)
        require(cert['width']==n,'width')
        table[name]=cert['width']
    require(d(S,S,B)==ORIGIN and d(S,T,B)==(0,0,4),'selector')
    return dict(ranks=table,det=det,minor=minor,ladder_checks=50,commutator_checks=50,
                packet_JK=basis_reply((J,K)))


if __name__=='__main__':
    import json
    print(json.dumps(check(),default=str,indent=2))
