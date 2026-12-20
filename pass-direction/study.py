"""Reproduce exact pooled, last-direction and independent direction fits."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

from offset import solve
from test_offset import verify

BASE = Path(__file__).resolve().parent.parent/'traffic'
sys.path.insert(0,str(BASE))
from measure import discrepancy, interval, read

HEADER = ('plot precision schedule shape n pooled direction split even odd '
          'pooled_minus_direction direction_minus_split b_low b_high witnesses')


def observations(series,precision,schedule):
    return [(t,*interval(series[t],precision=='rounded'),t%2) for t in sorted(series)
            if t or schedule=='baseline']


def compare(data,convex):
    def fixed(rows):
        return discrepancy({t:(F(lo),F(hi)) for t,lo,hi,_ in rows},convex)[0]
    pooled = fixed(data)
    even,odd = [fixed([r for r in data if r[-1]==p]) for p in (0,1)]
    split = max(even,odd)
    d,lo,hi,w = solve(data,convex)
    assert lo is not None and hi is not None
    assert (d,lo,hi)==verify(data,convex)
    assert 0<=split<=d<=pooled
    assert (lo<=0<=hi)==(pooled==d)
    witness = '|'.join(','.join(map(str,t)) if t else '-' for t in w)
    return pooled,d,split,even,odd,pooled-d,d-split,lo,hi,witness


def previous():
    table = {}
    for line in (BASE/'results.txt').read_text().splitlines()[1:]:
        if line.startswith('hidden '):
            continue
        plot,mode,grid,shape,n,d,_ = line.split()
        table[plot,mode,grid,shape] = (int(n),F(d))
    assert len(table)==36
    return table


def study():
    old = previous()
    records = {}
    report = [HEADER]
    for name,series in read():
        for mode,schedule,shape in product(('rounded','printed'),('positive','baseline'),
                                           ('monotone','convex')):
            data = observations(series,mode,schedule)
            row = compare(data,shape=='convex')
            if schedule=='baseline':
                assert (len(data),row[0])==old[name,mode,'all',shape]
                for p,grid in enumerate(('ten','odd')):
                    assert (sum(t%2==p for t in series),row[3+p])==old[name,mode,grid,shape]
            key = name,mode,schedule,shape
            records[key] = row
            report.append(' '.join(map(str,(*key,len(data),*row))))
    assert len(records)==24
    for (s,m,t,k),row in records.items():
        for other in ((s,'printed',t,k),(s,m,'baseline',k),(s,m,t,'convex')):
            assert all(a<=b for a,b in zip(row[:5],records[other][:5]))
    return '\n'.join(report)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(study(),end='')
