"""Tabulate the two shared post-action views from the verified visit archive."""
from collections import Counter
from math import isfinite
from pathlib import Path
from visit_figure import NAMES

HERE = Path(__file__).resolve().parent
MATERIALS = ('analytic','table','neural')
TIMES = {'Early':(2,3,8,14),'Late':(2,7,8,14)}


def number(v):
    assert isfinite(v) and v>=0
    return f'{v*1000:.5g}'


def read(lines):
    sizes,flags,views,gaps,halves = {},{},{},{},{}
    outcome = None
    for s in lines:
        row = s.split()
        if row[0]=='primary':
            assert outcome is None and len(row)==2
            outcome = row[1]
            continue
        label,m,mode,side,*data = row
        assert m in MATERIALS and mode in NAMES
        if label=='drift':
            key = m,mode,int(side)
            assert key not in gaps and key[2] in (2,8,14)
            u,v,g = map(float,data)
            assert 0<=min(u,v,g) and abs(u-v)-1e-14<=g<=u+v+1e-14
            gaps[key] = u,v,g
            continue
        assert side in TIMES
        key = m,mode,side
        if label=='bytes':
            assert key not in sizes and len(data)==2
            sizes[key] = tuple(map(int,data))
        elif label=='view':
            key += (int(data[0]),)
            assert key not in views and key[-1] in TIMES[side]
            e,d,c,r = map(float,data[1:-1])
            assert all(isfinite(x) and x>=0 for x in (e,d,c,r))
            assert abs(e*e-c*c-d*d/4)<2e-15
            views[key] = e,d,c,r,int(data[-1])
        elif label in ('terminal','half'):
            key += (int(data[0]),)
            assert key[-1] in (0,1)
            if label=='terminal':
                assert key not in flags and len(data)==3
                flags[key] = tuple(map(int,data[1:]))
            else:
                key += tuple(map(int,data[1:3]))
                assert key not in halves and len(data)==6
                halves[key] = data[3],int(data[4]),int(data[5])
        else:
            raise ValueError('unexpected line')
    assert (len(sizes),len(flags),len(views),len(gaps))==(24,48,96,36)
    assert outcome in ('pass','fail','unresolved')
    count = Counter(k[:4] for k in halves)
    failed = Counter(k[:4] for k,(_,x,y) in halves.items() if x!=y)
    assert all(flags[k]==(count[k],failed[k]) for k in flags)
    for (m,mode,t),(_,_,g) in gaps.items():
        a,b = (views[m,mode,s,t][1] for s in TIMES)
        assert abs(a-b)-1e-14<=g<=a+b+1e-14
    return sizes,flags,views,gaps,halves,outcome


def table(data):
    _,flags,views,gaps,_,_ = data
    yield '| Material | Rule | 8 s Early | 8 s Late | 8 s gap | 14 s Early | 14 s Late | 14 s gap |'
    yield '|---|---|---:|---:|---:|---:|---:|---:|'
    for m in MATERIALS:
        for mode in NAMES:
            row = [m,mode]
            for t in (8,14):
                any_failed = False
                for s in TIMES:
                    bad = t==14 and any(flags[m,mode,s,j][1] for j in (0,1))
                    row.append(number(views[m,mode,s,t][1])+('†' if bad else ''))
                    any_failed |= bad
                row.append(number(gaps[m,mode,t][2])+('†' if any_failed else ''))
            yield '| '+' | '.join(row)+' |'


if __name__=='__main__':
    print(*table(read((HERE/'visit.txt').read_text().splitlines())),sep='\n')
