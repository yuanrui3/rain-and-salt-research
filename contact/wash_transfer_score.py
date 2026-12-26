"""Replay fixed film events using integer transfers and two independent references."""
from itertools import product
from pathlib import Path
import sys
from wash_transfer import add, halve

TIMES = (2,3,7,8,10,12,13,14,16)
PARTS = (1,2,4,8)
GRID = tuple(product(range(-8,9),range(-6,7)))


def balanced(steps):
    if not steps:
        return add(255,0)
    if len(steps)==1:
        return steps[0]
    m = len(steps)//2
    return balanced(steps[:m]).then(balanced(steps[m:]))


def archive(x,y,first,hit,end):
    events = [(3,'wash'),(7,'stamp')] if first else [(3,'stamp'),(7,'wash')]
    events.extend((i,'dry') for i in range(9,end+1))
    events.extend([(14,'clear'),(16,'evict')])
    steps = []
    flag = False
    for tick,event in sorted(events,key=lambda item:item[0]):
        if tick>end:
            break
        if event=='wash' and x<=0:
            steps.append(halve(255))
        if event=='stamp' and hit:
            flag = True
            if 4*x*x+9*y*y<=144:
                steps.append(add(255,8))
        if event=='dry':
            steps.append(add(255,-1))
        if event=='clear':
            steps.append(add(255,-255))
        if event=='evict':
            flag = False
    result = add(255,0)
    for step in steps:
        result = result.then(step)
    return result,balanced(steps),flag


def scalar(x,y,first,hit,end):
    if end>=14:
        return 0.
    washed = x<=0 and end>=(3 if first else 7)
    initial = (.25 if y>=0 else 0.)*(.5 if washed else 1.)
    stamped = hit and end>=(7 if first else 3) and (x/6)**2+(y/4)**2<=1
    dose = (.25 if washed and not first else .5) if stamped else 0.
    return max(0.,initial+dose-max(0,end-8)/16)


def discrete(x,y,first,hit,end,v):
    # Independent chronological integer arithmetic, without transfer objects.
    if end>=14:
        return 0
    if first and x<=0 and end>=3:
        v //= 2
    if hit and end>=(7 if first else 3) and 16*x*x+36*y*y<=576:
        v = min(255,v+8)
    if not first and x<=0 and end>=7:
        v //= 2
    return max(0,v-max(0,end-8))


def collect():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'footprint'))
    import replay
    assert tuple(map(tuple,replay.XY))==GRID
    stats = {}
    def check(key,a,b,where):
        row = stats.setdefault(key,[0,0,0,None])
        row[0] += 1
        if a!=b:
            row[1] += 1
            row[2] = max(row[2],abs(a-b))
            if row[3] is None:
                row[3] = where
    for first,end in product((False,True),TIMES):
        z,ref,vector = {},{},{}
        for hit in (False,True):
            flags = set()
            for x,y in GRID:
                key = first,end,hit,x,y
                a,b,flag = archive(x,y,first,hit,end)
                flags.add(flag)
                check('Composition records',int(a!=b),0,key)
                for v in range(256):
                    check('Discrete depths (units)',a(v),discrete(x,y,first,hit,end,v),(*key,v))
                depth = a(4 if y>=0 else 0)/16
                z[hit,x,y] = depth
                ref[hit,x,y] = scalar(x,y,first,hit,end)
                check('Scalar depths (mm)',depth,ref[hit,x,y],key)
                if end>=7:
                    check('Original scalar helper (mm)',depth,replay.scalar(x,y,first,hit,end),key)
            assert len(flags)==1
            for parts in PARTS:
                values,record = replay.replay(first,hit,end,parts)
                assert len(values)==len(GRID)
                check('Record flags',int(next(iter(flags))),int(record),(first,end,hit,parts))
                for (x,y),value in zip(GRID,values):
                    vector[parts,hit,x,y] = float(value)
                    check('Vector depths (mm)',z[hit,x,y],float(value),(first,end,hit,parts,x,y))
        for x,y in GRID:
            contrast = z[True,x,y]-z[False,x,y]
            check('Scalar contrasts (mm)',contrast,ref[True,x,y]-ref[False,x,y],(first,end,x,y))
            for parts in PARTS:
                check('Vector contrasts (mm)',contrast,vector[parts,True,x,y]-vector[parts,False,x,y],
                      (first,end,parts,x,y))
    for v in range(256):
        check('Single wash control (mm)',halve(255)(v)/16,v/32,(v,))
    return stats


def report(stats):
    print('# Integer archive replay of the synthetic film\n')
    print('The [protocol](WashTransferPlan.md) compares both event orders, both stamp '
          'branches and nine endpoints. One integer unit is 1/16 mm. The last row '
          'is a separate rounding control. Record discrepancies are binary.\n')
    print('| Comparison | Checked | Unequal | Largest error | First mismatch |')
    print('|---|---:|---:|---:|---|')
    for name,(n,bad,error,where) in stats.items():
        print(f'| {name} | {n} | {bad} | {error:.6f} | {where or "—"} |')
    ok = all(not stats[k][1] for k in ('Scalar depths (mm)','Vector depths (mm)','Original scalar helper (mm)'))
    verdict = 'met' if ok else 'missed'
    print(f'\nThe archive {verdict} the prescribed initial-depth comparison. '
          'The control reports the first mismatching integer input. '
          'The discrete sweep tests integer arithmetic only.\n')
    print('See the [seven-second discrepancy](WashTransferFailure.md). Run '
          '`python contact/wash_transfer_score.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
