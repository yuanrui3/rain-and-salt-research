from pathlib import Path
from statistics import mean,median

root=Path(__file__).resolve().parent
doc=(root/'BoundaryRefine.md').read_text()
lines=(root/'foot-boundary-refine.txt').read_text().splitlines()[1:]
assert __debug__ and len(lines)==3
for m,name in enumerate(('All endpoints','Unequal film','Unequal film, then retained')):
    row=lines[m].split()
    assert row[:2]==[str(m),'0']
    histogram=dict(tuple(map(int,part.split(':'))) for part in row[-1].split(','))
    assert set(histogram)=={2,3} and sum(histogram.values())==201
    costs=[]
    for n,count in histogram.items():
        price=[332*n,166+130*n,166+96*n][m]
        costs.extend([price]*count)
    expected=[min(costs),median(costs),mean(costs),max(costs),mean(costs)-166*bool(m)]
    assert all(abs(a-float(b))<1e-6 for a,b in zip(expected,row[2:7],strict=True))
    assert list(map(int,row[7:10]))==[sum(c<996 for c in costs),costs.count(996),sum(c>996 for c in costs)]
    values=[name,str(min(costs)),str(median(costs)),f'{expected[2]:.2f}',str(max(costs)),
            f'{expected[4]:.2f}',f'{histogram[2]} / {histogram[3]}']
    assert '| '+' | '.join(values)+' |' in doc
assert row[10]=='358' and '358 additional bits in 198 phases and 454 in three' in doc
assert '](BoundaryRefine.md)' in (root/'BoundaryBounds.md').read_text()
