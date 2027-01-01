"""Offline CLI for point.py and ordinal.py. All input positions are 1-based."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from point import Index, normal
from ordinal import Ordinal, LimitError

ENDS={"iikii":1,"iikjj":-1,"jjkii":-1,"jjkjj":1}
ON={"kiiik":1,"kijjk":-1,"kjijk":-1,"kjjik":-1}
OFF={"iiikj":1,"iijik":1,"iikji":1,"ikjii":-1,"jikii":-1,"kjiii":-1}


def hidden(a=123456789012,b=555555555557,c=320987655432):
    if any(type(x) is not int or x<0 for x in (a,b,c)):
        raise ValueError('use nonnegative run lengths')
    return [([(x,r) for x,r in [('i',a),(u,2),('k',b),(v,2),('j',c)] if r],
             1 if u==v else -1) for u in 'ij' for v in 'ij']


def crowd(r=10**12):
    return [([(a,2*r),('k',1),(b,2*r)],1 if a==b else -1)
            for a in 'ij' for b in 'ij']


def example(name):
    return {"trillion":hidden(),"crowd":crowd(),"uneven":{"iiii":1,"iijj":1,"ijji":-2},
            "ends":ENDS,"on":ON,"off":OFF}[name]


def encode(x):
    if isinstance(x,Fraction):
        return x.numerator if x.denominator==1 else str(x)
    raise TypeError(type(x))


def intervals(s):
    if s is None or s=='all':
        return None
    if s in ('','none'):
        return ()
    out=[]
    for part in s.split(','):
        bounds=part.split('-')
        if len(bounds)>2:
            raise ValueError("use a,b or a-b,c-d")
        out.append((int(bounds[0]),int(bounds[-1])))
    return out


def run(args):
    if args.file:
        data=json.loads(args.file.read_text(encoding="utf8"))
        if not isinstance(data,dict) or "terms" not in data:
            raise ValueError("expected a JSON object with terms")
        index=Index(data['terms'],data.get('n'))
    elif args.runs is not None:
        index=Index(hidden(*args.runs))
    else:
        index=Index(example(args.example))
    scope=normal(index.n,intervals(args.scope))
    if args.support is not None:
        if args.ordinal is not None or args.ticket is not None or args.max_depth is not None or args.trace:
            raise ValueError("use search options separately from --support")
        support=normal(index.n,intervals(args.support))
        if any(not any(l<=a<=b<=r for l,r in scope) for a,b in support):
            raise ValueError("support outside scope")
        out=index.energy(support)
        if args.axes is not None:
            if sum(b-a+1 for a,b in support)!=len(args.axes):
                raise ValueError("one axis per position required")
            gaps=tuple(t for a,b in support for t in range(a,b+1))
            out['trial']=index.trial(gaps,args.axes,scope)
    elif args.axes is not None:
        raise ValueError("use --axes with --support")
    elif args.ordinal is not None:
        if args.max_depth is not None or args.trace:
            raise ValueError("use --max-depth and --trace only with moment search")
        out=Ordinal(index).locate(args.ordinal,scope)
    else:
        out=index.locate(scope,ticket=args.ticket if args.ticket is not None else 0,
                         max_depth=args.max_depth,trace=args.trace)
    out.update(n=index.n,index_comparisons=index.steps)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    src=p.add_mutually_exclusive_group()
    src.add_argument('--example',choices=['trillion','crowd','uneven','ends','on','off'],
                     default='trillion')
    src.add_argument('--file',type=Path,help='JSON object with terms and optional n')
    src.add_argument('--runs',nargs=3,type=int,metavar=('A','B','C'),help='custom hidden-gaps family')
    p.add_argument('--scope',help='allowed gaps: 1,4-7 or none or all (default)')
    p.add_argument('--support',help='test exactly these gaps, e.g. 2,3 or 1-5')
    p.add_argument('--axes',help='probe word, e.g. ij (for --support in increasing order)')
    select=p.add_mutually_exclusive_group()
    select.add_argument('--ordinal',type=int,help='one-based colex rank, equal weight per support')
    select.add_argument('--ticket',help='energy share in [0,1), e.g. 1/2')
    p.add_argument('--max-depth',type=int,help='optional partial search cap')
    p.add_argument('--trace',action='store_true',help='include position bisection decisions')
    try:
        print(json.dumps(run(p.parse_args()),indent=2,default=encode))
    except (LimitError,OSError,ValueError,TypeError,ZeroDivisionError) as exc:
        p.error(str(exc))


if __name__=="__main__":
    main()
