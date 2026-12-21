"""Compare resolution-stable codes with order separation on the training prefix."""
from bisect import bisect_right
from fractions import Fraction as F
from pathlib import Path
import json
import math

from stable import count,greedy,solve
from stable_audit import audit,lower_bound

ROOT = Path(__file__).resolve().parents[1]


def load(root,n):
    nights = []
    endpoints = [[],[]]
    with (root/'finer.jsonl').open() as a,(root/'pairs.jsonl').open() as b:
        for i in range(n):
            arms = []
            for j in (0,1):
                x,y = json.loads(next(a)),json.loads(next(b))
                assert x[:2]==[i,'train'] and x[:4]==y[:4] and x[4][1]==y[4][1]
                initial,events = x[2:4]
                assert len(events)==3 and math.isfinite(initial)
                for event in events:
                    assert len(event)==6 and all(map(math.isfinite,event))
                    assert event[0]>0 and event[0]%60==0
                if j==0:
                    start = initial
                    wet,cold,end = events
                    assert wet[1]>0>cold[1] and wet[5]>0 and cold[5]==0
                else:
                    assert start==initial and events==[cold,wet,end]
                for row in (x,y):
                    assert len(row[4])==2 and all(len(z)==3 for z in row[4])
                    assert all(0<=u<=1 for z in row[4] for u in z)
                arms.append([x[4][0],y[4][0]])
            nights.append(tuple(tuple(z[0] for z in branch) for branch in arms))
            for step in (0,1):
                endpoints[step].append(tuple(branch[step][1:] for branch in arms))
    return nights,endpoints


def fmt(value):
    # Round to nearest, ties to even, with no binary approximation.
    k = round(value*10**12)
    return f'{k//10**12}.{k%10**12:012d}'


def score(nights,endpoints):
    sizes,direct,forced,cuts = solve(nights)
    assert audit(nights)==(sizes,direct,forced,len(cuts))
    assert len(endpoints)==2 and all(len(rows)==len(nights) for rows in endpoints)
    chain = forced-direct
    yield 'components',len(sizes),max(sizes),sum(sizes)
    yield 'nights',len(nights),len(direct),len(chain),len(forced),len(nights)-len(forced)
    yield 'stable',len(cuts),len(cuts)+1,len(cuts).bit_length(),int(not forced and len(cuts)<=31)
    separate = []
    for i in (0,1):
        windows = [tuple(sorted((a[i],b[i]))) for a,b in nights]
        separate.extend(windows)
        yield 'within',(2,10)[i],len(greedy(windows))
    raw = greedy(separate)
    yield 'union',len(raw)
    for name,encode in [
        ('constant',lambda z:0),
        ('uniform5',lambda z:min(31,int(z*32))),
        ('uniform8',lambda z:min(255,int(z*256))),
        ('union',lambda z:bisect_right(raw,z)),
        ('stable',lambda z:bisect_right(cuts,z))]:
        yield 'control',name,*count(nights,encode)
    for step,rows in zip((2,10),endpoints,strict=True):
        diff = lambda h: F(h[1])-F(h[0])
        def bound(group):
            value = sum((abs(diff(rows[i][0])-diff(rows[i][1])) for i in group),F())/(2*len(rows))
            assert value==lower_bound(rows,group)
            return value
        x,y,z = map(bound,(direct,chain,forced))
        assert x+y==z
        yield 'floor',step,fmt(x),fmt(y),fmt(z)


def report(root):
    data = list(score(*load(root,512)))
    assert [r[-1] for r in data if r[0] in ('within','union')]==[27,27,28]
    assert any(
        r[:2]==('control','union') and r[-2:]==(0,0) for r in data)
    return '\n'.join(' '.join(map(str,r)) for r in data)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report(ROOT))
