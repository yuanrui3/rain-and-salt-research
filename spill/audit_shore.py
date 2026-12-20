"""Check reported groups and maximizing pairs from separate enumeration and scalar shading."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb, fsum, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from trampling.check_readout import sample


def independent():
    # Choose the two positive positions, then the two negative positions.
    profiles = {}
    for wet in combinations(range(6),2):
        for dry in combinations([i for i in range(6) if i not in wet],2):
            code = tuple(2 if i in wet else -2 if i in dry else 0 for i in range(6))
            v = high = spill = 0
            levels = []
            for q in code:
                v += q
                if v > 4:
                    spill += v-4
                v = min(4,max(0,v))
                high = max(high,v)
                levels.append(v)
            # Inputs sum to zero. The unmet demand follows from conservation.
            key = v,spill,v+spill,high
            last = [next((j for j,x in enumerate(reversed(levels)) if 8*x >= h),None)
                    for h in range(1,32,2)]
            values = tuple(F(0) if t is None else F(1,2**t) for t in last)
            profiles[code] = key,values,len(set(last)-{None})
    assert len(profiles) == comb(6,2)*comb(4,2)
    return profiles


def numbers(text):
    return tuple(map(int,text.split(',')))


def audit(lines):
    data = independent()
    pairs = [(a,b) for a,b in combinations(sorted(data),2) if data[a][0]==data[b][0]]
    counts = Counter(key for key,_,_ in data.values())
    changes = {p:max(abs(i-j) for i,j in zip(data[p[0]][1],data[p[1]][1],strict=True))
               for p in pairs}
    rows = iter(lines)
    assert next(rows) == 'final spill unmet peak histories profiles pairs changed fraction'
    for key,size in sorted(counts.items()):
        populations = Counter(x for k,x,_ in data.values() if k==key)
        total = comb(size,2)
        changed = total-sum(comb(n,2) for n in populations.values())
        tokens = next(rows).split()
        assert tuple(map(int,tokens[:-1])) == (*key,size,len(populations),total,changed)
        assert tokens[-1] == (str(F(changed,total)) if total else 'undefined')
    assert next(rows) == 'histories groups nonsingletons profiles pairs'
    assert list(map(int,next(rows).split())) == [
        len(data),len(counts),len(counts)-sum(v==1 for v in counts.values()),
        len({x for _,x,_ in data.values()}),len(pairs)]
    assert next(rows) == 'schedule_checks max_records max_absolute_error'
    assert list(map(int,next(rows).split())) == [32*len(data),max(n for _,_,n in data.values()),0]
    assert next(rows) == 'changed fraction max_difference first_pair'
    count,frac,gap,a,b = next(rows).split()
    changed = sum(v!=0 for v in changes.values())
    assert int(count) == changed and F(frac) == F(changed,len(pairs))
    assert F(gap) == max(changes.values())
    assert (numbers(a),numbers(b)) == min(p for p,v in changes.items() if v==F(gap))
    assert next(rows) == 'material channel above_tolerance maximum half_maximum first_pair'
    for mode in ('reference','neural'):
        field = {code:[sample(mode=='neural',(2*(i//4)+1)/8,(2*(i%4)+1)/8,float(x))
                       for i,x in enumerate(values)] for code,(_,values,_) in data.items()}
        for channel,axes in [('roughness',(3,)),('normal',(0,1,2))]:
            method,name,n,high,half,x,y = next(rows).split()
            assert (method,name)==(mode,channel)
            d = {(a,b):sqrt(fsum((field[a][j][k]-field[b][j][k])**2
                                 for j in range(16) for k in axes)/16) for a,b in pairs}
            top = max(d.values())
            assert int(n) == sum(v>1e-12 for v in d.values())
            assert abs(float(high)-top)<=1e-12 and abs(float(half)-top/2)<=1e-12
            assert (numbers(x),numbers(y)) == min(p for p,v in d.items() if v>=top-1e-12)
    assert next(rows,None) is None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit((HERE/'shore.txt').read_text().splitlines())
    print('Ledger groups, moisture, four material rows and witnesses verified')
