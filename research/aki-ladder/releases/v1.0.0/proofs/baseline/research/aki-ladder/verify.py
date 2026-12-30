"""Direct matrix checks, support by support. Standard library Python >= 3.10.

python -IB verify.py [MAX_RANK_N=8] [MAX_FORMULA_N=50] [--write]
"""
import json
import sys
from pathlib import Path
from itertools import combinations, product
from math import comb

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import exact_ladder as direct
from ladder import formula, transfer, support_table


def require(test, label):
    if not test:
        raise ArithmeticError(label)


def ranks(n):
    """Incremental rational rank in weight spaces, grouped by probe position."""
    piv = [{} for _ in range(n+1)]
    result, supports = [], 0
    for d in range(n):
        subtotal = [0]*(n+1)
        for gaps in combinations(range(1,n),d):
            before = [len(p) for p in piv]
            for values in product('HEF', repeat=d):
                probes = ['I']*(n-1)
                for i,v in zip(gaps,values):
                    probes[i-1] = v
                for w,row in direct.rows(probes):
                    direct.insert(piv[w],row)
            gain = [len(p)-r for p,r in zip(piv,before)] + [0]
            copies = [a-b for a,b in zip(gain,gain[1:])]
            require(copies == support_table(n,gaps), ('support',n,gaps,copies))
            subtotal = [x+y for x,y in zip(subtotal,copies)]
            supports += 1
        result.append(subtotal)
    return result,supports


def dimension(n, d):
    m = n-d
    if m == 1:
        return 2*n+1
    return 4*sum(comb(m-2,j)*comb(2*m+d-j-1,d-j) for j in range(min(m-2,d)+1))


def verify(limit, top):
    if not 1 <= limit <= top:
        raise ValueError("need 1 <= MAX_RANK_N <= MAX_FORMULA_N")
    report = dict(direct_through=limit,transfer_through=top,
                  placements_checked=0,formula_cells=0,by_length={})
    for n, words in enumerate(transfer(top), 1):
        table = formula(n)
        require(table == words, ('word count',n))
        report['formula_cells'] += n*(n+1)
        if n <= limit:
            counted,supports = ranks(n)
            require(counted==table, ('rank',n))
            report['placements_checked'] += supports
        dims = []
        for d,row in enumerate(table):
            size = sum((2*s+1)*a for s,a in enumerate(row))
            require(dimension(n,d)==size, ('dimension',n,d))
            require(row[d+1]==comb(n-1,d), ('top of grade',n,d))
            for s,k in enumerate(row):
                present = s==n if d==n-1 else s<=d+1 and not (s==0 and n%2 and d==n-2)
                require((k>0)==present and k>=0, ('support pattern',n,d,s))
            dims.append(size)
        require(sum(dims)==3**n, ('total',n))
        if n>=3:
            require(sum(dims[:2])==12*n-16, ('depth one',n))
        if n <= limit:
            print('n =', n, '  dimensions', dims, flush=True)
            report['by_length'][str(n)] = dict(grade_dimensions=dims,spin_multiplicities=table)
    return report


if __name__ == '__main__':
    nums = [int(arg) for arg in sys.argv[1:] if arg!='--write']
    record = verify(nums[0] if nums else 8, nums[1] if len(nums)>1 else 50)
    dst = ROOT/'tables.json'
    if '--write' in sys.argv:
        dst.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    elif dst.exists() and record['direct_through']==8 and record['transfer_through']==50:
        require(json.loads(dst.read_text(encoding='utf-8'))==record, 'stored record')
    print('PASS',record['placements_checked'],'supports,',record['formula_cells'],'formula cells')
