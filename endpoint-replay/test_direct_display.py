from direct_display import prepare
from fractions import Fraction as Q
from itertools import combinations,product

cases = 0
for keys in product((0,1,2),repeat=5):
    for ticks in combinations(range(1,12,2),5):
        events = [(Q(t,12),Q(t,12),[key]) for key,t in zip(keys,ticks,strict=True)]
        for m in (3,6):
            best = None
            for r in range(m):
                for cuts in combinations(range(1,m),r):
                    bounds = (0,*cuts,m)
                    groups = [[key for x,y,(key,) in events if l<x*m<h] for l,h in zip(bounds,bounds[1:])]
                    if all(len(set(g))==len(g) for g in groups):
                        best = r
                        break
                if best is not None:
                    break
            result = prepare(events,m)
            assert best==(None if result is None else len(result))
            cases += 1
print('PASS',cases,'independent forward/reverse packing checks')
from direct_display import validate
from test_display_report import report,peaks,common
design = ('fits',(2,4,{2:3,3:4,4:5}))
text = report(design,peaks,common)
validate(text,('fits',(2,design[1][2])))
for altered in [('fits',(3,design[1][2])),('fits',(2,{2:4,3:4,4:5})),('capacity',50000),('collision',None)]:
    try:
        validate(text,altered)
    except AssertionError:
        continue
    raise AssertionError('Contradictory storage outcomes accepted')
