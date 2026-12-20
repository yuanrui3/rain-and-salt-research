"""Audit saved interpolation and scores using supporting lines and tight constraints."""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys

from test_centre import support

HERE = Path(__file__).resolve().parent
ANCHORS = (0,10,20,30,40)


def interval(token, rounded):
    units, fraction = token.split('.')
    value = Q(int(units+fraction.ljust(3,'0')))
    half = Q(10**(3-len(fraction)),2) if rounded else Q(0)
    return value-half,value+half


def expand(bands, keys, width):
    return {i:(a-width,b+width) if i in keys else (a,b) for i,(a,b) in bands.items()}


def tight(bands, convex):
    """Yield necessary equalities. Positive weights on every listed endpoint."""
    for a,b in combinations(sorted(bands),2):
        if bands[a][1] == bands[b][0]:
            yield (a,b)
    if convex:
        for a,b,c in combinations(sorted(bands),3):
            left = (bands[b][0]-bands[a][1])*(c-b)
            right = (bands[c][1]-bands[b][0])*(b-a)
            if left == right:
                yield (a,b,c)


def optimum(raw, moving, convex, width):
    assert width >= 0
    enlarged = expand(raw,moving,width)
    assert support(enlarged, convex) is not None
    if width == 0:
        return '-'
    # A smaller width would strictly violate this inequality.
    first = next(ids for ids in tight(enlarged,convex) if any(i in moving for i in ids))
    return ','.join(map(str,first))


def projection(saved,t,lo,hi,convex):
    assert lo <= hi
    for value,lower in [(lo,True),(hi,False)]:
        fixed = {**saved,t:(value,value)}
        assert support(fixed,convex) is not None
        # Reducing the queried upper bound or raising its lower bound
        # breaks a tight constraint, certifying the corresponding extreme.
        assert any((t in ids and (t != ids[1]) == lower) for ids in tight(fixed,convex))


def audit(case, raw, table, scores):
    name,precision,shape = case
    convex = shape == 'convex'
    rounded = precision == 'rounded'
    times = [1,5,15,25] + ([] if name=='HSM' else [35])
    assert sorted(raw) == sorted([*ANCHORS,*times])
    anchors = {i:interval(raw[i],rounded) for i in ANCHORS}
    ranges, values = {}, {}
    for t in times:
        row = next(table).split()
        assert len(row)==10 and row[:3] == list(case) and int(row[6]) == t
        if t == 1:
            frozen = row[3:6]
            d,r = map(Q,row[3:5])
            optimum(anchors,anchors,convex,d)
            saved = expand(anchors,anchors,d)
        assert row[3:6] == frozen
        lo,x,hi = map(Q,row[7:])
        projection(saved,t,lo,hi,convex)
        values[t],ranges[t] = x,(lo,hi)
    assert r == max(b-a for a,b in ranges.values())/2
    mids = {t:((a+b)/2,)*2 for t,(a,b) in ranges.items()}
    ok = support({**saved,**mids},convex) is not None
    assert frozen[-1] == ('yes' if ok else 'no')
    bands = {t:(b-r,a+r) for t,(a,b) in ranges.items()}
    centre = support({**saved,**bands},convex)
    assert centre and all(values[t] == centre[t] for t in times)
    if scores is None:
        return
    details = next(scores).split()
    assert details[:3] == list(case)
    p,j,e,diff,cost = map(Q,details[3:8])
    observed = {i:interval(raw[i],rounded) for i in times}
    target = expand(observed,times,d)
    assert details[8] == optimum({**saved,**target},times,convex,j)
    points,errors = [],[]
    for t,chunk in zip(times,details[9:],strict=True):
        when,x,y = map(Q,chunk.split(':'))
        assert t == when
        optimum({**saved,t:target[t]},[t],convex,x)
        a,b = target[t]
        assert y == abs(values[t]-min(b,max(a,values[t])))
        points.append(x)
        errors.append(y)
    assert p == max(points) and e == max(errors)
    assert diff == j-p >= 0 and cost == e-j >= 0 and cost <= r


def verify(lines,predictions,report=None):
    times = list(map(int,lines[0].split(',')[1:]))
    table = iter(predictions[1:])
    scores = None if report is None else iter(report[1:])
    for name,line in zip(('HSM','LKT','UAT'),lines[1:],strict=True):
        plot,*cells = line.split(',')
        assert name == plot
        raw = {k:v for k,v in zip(times,cells,strict=True) if v!='-'}
        for mode,shape in product(('rounded','printed'),('convex','monotone')):
            audit((name,mode,shape),raw,table,scores)
    assert next(table,None) is None
    assert scores is None or next(scores,None) is None


def verify_table(text,predictions,report):
    saved = {}
    for line in predictions[1:]:
        f = line.split()
        saved[tuple(f[:3])] = (Q(f[3]),Q(f[4]),f[5])
    assert {k for k,v in saved.items() if v[2]=='no'} == {
        ('UAT',mode,'convex') for mode in ('rounded','printed')}
    scores = {tuple(f[:3]):f[3:9] for f in map(str.split,report[1:])}
    seen = set()
    for row in text.splitlines():
        if not row.startswith(('| HSM','| LKT','| UAT')):
            continue
        name,shape,precision,*cells,witness = map(str.strip,row.strip('|').split('|'))
        key = name,precision.lower(),shape.lower()
        assert key not in seen
        seen.add(key)
        p,j,e,g,c,cert = scores[key]
        assert cert == witness and Q(g)==0 and Q(c)>0
        assert list(map(Q,cells)) == [*saved[key][:2],*map(Q,(p,j,g,e,c))]
    assert seen == set(saved) == set(scores) and len(seen)==12


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1:] not in ([], ['--predictions-only']):
        raise SystemExit('optional argument --predictions-only')
    source = (HERE.parent/'traffic'/'volumes.csv').read_text().splitlines()
    frozen = (HERE/'predictions.txt').read_text().splitlines()
    outcomes = None if len(sys.argv)>1 else (HERE/'scores.txt').read_text().splitlines()
    verify(source,frozen,outcomes)
    if outcomes is not None:
        verify_table((HERE/'Results.md').read_text(),frozen,outcomes)
    print('12 interpolation certificates verified' if outcomes is None else
          '12 interpolation and joint compatibility certificates verified')
