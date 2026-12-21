"""Exact temperature slope bounds conditional on a binary observation history."""
from fractions import Fraction as F
from itertools import combinations
from math import inf
from pathlib import Path
import sys

from measure import HERE,read
from floor_fit import boxes,GRID


def requirements(rows,temp):
    if not rows or len(rows)!=len(temp) or any(len(r)!=3 or any(a>b for a,b in r) for r in rows):
        raise ValueError('three valid intervals and one temperature per observation required')
    pairs = []
    for i,j in combinations(range(len(rows)),2):
        distance = abs(temp[i]-temp[j])
        gaps = [max(0,a-d,c-b) for (a,b),(c,d) in zip(rows[i],rows[j])]
        gap = max(gaps)
        if gap:
            pairs.append((F(gap,distance) if distance else inf,i,j,gaps.index(gap)))
    return sorted(pairs,reverse=True)


def verify(rows,temp,flag,limit,witness):
    """Sweep sorted temperatures forward, then construct an assignment backward."""
    assert len(rows)==len(temp)==len(flag)
    if limit>0:
        i,j,k = witness
        assert i!=j and flag[i]==flag[j]
        a,b = rows[i][k]
        c,d = rows[j][k]
        gap = max(a,c)-min(b,d)
        dx = abs(temp[i]-temp[j])
        assert gap>0 and ((dx==0 and limit==inf) or (dx>0 and gap==limit*dx))
    order = sorted(range(len(temp)),key=temp.__getitem__)
    if limit==inf:
        # Infinity must also be necessary after intersecting tied groups.
        seen = {}
        for i in order:
            key = (flag[i],temp[i])
            if key in seen:
                seen[key] = [(max(a,c),min(b,d)) for (a,b),(c,d) in zip(seen[key],rows[i])]
            else:
                seen[key] = rows[i]
        assert any(a>b for group in seen.values() for a,b in group)
        return
    assert 0<=limit<inf
    for label in set(flag):
        indices = [i for i in order if flag[i]==label]
        for k in range(3):
            saved = []
            for i in indices:
                lo,hi = rows[i][k]
                if saved:
                    prev,a,b = saved[-1]
                    delta = limit*(temp[i]-temp[prev])
                    lo,hi = max(lo,a-delta),min(hi,b+delta)
                assert lo<=hi
                saved.append((i,lo,hi))
            value = saved[-1][1]
            prev = saved[-1][0]
            for i,lo,hi in reversed(saved):
                x = min(hi,max(lo,value))
                a,b = rows[i][k]
                assert a<=x<=b and abs(x-value)<=limit*(temp[prev]-temp[i])
                value,prev = x,i


def score(rows,temp,flags):
    pairs = requirements(rows,temp)
    def minimum(flag):
        for r,i,j,k in pairs:
            if flag[i]==flag[j]:
                verify(rows,temp,flag,r,(i,j,k))
                return r
        verify(rows,temp,flag,F(0),None)
        return F(0)
    same = minimum([0]*len(rows))
    shifts = [minimum(flags[j:]+flags[:j]) for j in range(len(flags))]
    assert all(r<=same for r in shifts)
    proper = shifts[0]
    other = shifts[1:]
    counts = (sum(x<proper for x in other),sum(x==proper for x in other),
              sum(x>proper for x in other))
    assert sum(counts)==len(rows)-1
    return same,proper,*counts


def study(rows,temperatures):
    if len(rows)!=len(temperatures) or len(rows)<2:
        raise ValueError('one initial observation and at least one later visit required')
    flags = [int(t>s) for s,t in zip(temperatures,temperatures[1:])]
    return flags.count(0),flags.count(1),*score(rows[1:],temperatures[1:],flags)


def run(source):
    files = (HERE/'inputs.txt').read_text().splitlines()
    floors = {r[0]:F(int(r[3]),GRID) for r in (s.split() for s in
              (HERE/'floors.txt').read_text().splitlines()[1:]) if r[1]=='floor'}
    assert len(files)==len(floors)==6
    print('file allowance nonrise rise temperature flagged below equal above')
    for line in files:
        digest,name = line.split()
        path = source/name
        data = read(path,digest)
        temp = [F(r.split()[1]) for r in path.read_text(encoding='latin1').splitlines()[1:]]
        for tag,e in [('common',F(1,50)),('first',floors[name])]:
            result = study(boxes(data,'floor',e),temp)
            print(name,tag,*result)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Enable assertions and supply the six version 1 files')
    run(Path(sys.argv[1]))
