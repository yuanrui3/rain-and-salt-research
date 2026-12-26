"""Feasibility of a shared early-to-late offset. See CompatibilityPlan.md."""
from pathlib import Path
import sys
from compatibility import code, compatible


def tally(records, reverse=False, singled=30):
    counts = [0]*8
    changes = 0
    special = None
    for i,row in enumerate(records):
        x,y = row[:2],row[2:]
        if reverse:
            x,y = y,x
        a,b = map(code,x)
        c,d = map(code,y)
        ok = compatible(x,(c,d))
        changes += int(a!=c)+int(b!=d)
        drift = (c-d)-(a-b)
        if i == singled:
            special = ('yes' if ok else 'no',drift**2)
        for j,value in enumerate((1,int((a,b)!=(c,d)),int(drift!=0),drift**2)):
            counts[2*j] += value
            counts[2*j+1] += value*ok
        assert (a,b)!=(c,d) or ok
    assert special is not None
    return changes, counts, special


def inputs():
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root/'penalties'),str(root)]
    import stages
    import numpy as np
    _,scores,images = stages.pairs.predictions()
    prior = stages.pairs.collect(scores,images)
    records = {}
    for (name,q,_,_),image in zip(scores,images[1:]):
        if name not in ('main','both'):
            continue
        assert name not in records
        data = stages.pipeline(q,image)
        stages.score(data,np.arange(164),prior,name)
        t = np.minimum(np.maximum(0.,-q[...,0])/1.6,1.)
        frost = .85*q[...,1]*t*t*(3.-2.*t)
        rows = (255*frost).reshape(164,4).tolist()
        codes = np.array([list(map(code,row)) for row in rows])
        assert np.all(codes[...,None]/255 == image[1].reshape(164,4,16))
        records[name] = rows
    return records


def report():
    records = inputs()
    print('# Compatibility with one offset across histories\n')
    print('Each column shows the compatible amount divided by the total for that subset. '
          'The energy column uses sums of squared byte contrast drift. '
          'The last two columns describe pair 30. See the [protocol](CompatibilityPlan.md).\n')
    print('| Weight | Direction | All pairs | Any change | Nonzero drift | Energy | Compatible 30 | Energy 30 |')
    print('|---|---|---:|---:|---:|---:|---|---:|')
    for name,expected in [('main',(57,23)),('both',(67,34))]:
        for reverse,label in [(False,'forward'),(True,'reverse')]:
            changed,c,special = tally(records[name],reverse)
            assert (changed,c[6]) == expected and c[0] == 164 and special[1] == 1
            ratios = ' | '.join(f'{c[j+1]}/{c[j]}' for j in range(0,8,2))
            print(f'| {name} | {label} | {ratios} | {special[0]} | {special[1]} |')
            if name == 'both' and not reverse:
                decision = 'unresolved' if not c[4] else 'met' if 2*c[5]>c[4] else 'missed'
    print()
    print(f'The forward strict majority criterion at the higher weight was {decision}. '
          'Compatibility only shows that some offset could produce both target codes. '
          'The two simulated continuous shifts could still differ.')
    print()
    print('Run `python scope/compatibility_score.py` from the repository root.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
