"""Check tied order sets against exhaustive feasible counts, including zero slots."""
from itertools import product
from random import Random
from sweep_slack import feasible, ROOT

rng = Random(433)
for n in range(1,7):
    all_counts = {tuple(a.count(j) for j in range(4)) for a in product(range(4),repeat=n)}
    for width in (0,1,3,10**22):
        rows = [[rng.randint(-width,width) for _ in range(4)] for i in range(n)]
        for extreme in (min,max):
            target = sum(extreme(row) for row in rows)
            allowed = {tuple(a.count(j) for j in range(4)) for a in product(range(4),repeat=n)
                       if sum(row[j] for row,j in zip(rows,a,strict=True))==target}
            assert {q for q in all_counts if feasible(rows,q,extreme)}==allowed

doc = (ROOT/'SweepSlack.md').read_text()
lines = (ROOT/'sweep-slack.txt').read_text().splitlines()[2:]
assert len(lines)==12
for line in lines:
    p,arm,loss,*v = line.split()
    counts = list(map(int,v[:4]))
    assert sum(counts)==int(v[4])
    assert all(0<=x<=n for x,n in zip(counts,[45,42,39,38],strict=True))
    assert v[-1]=='0' and any(n-x>n//4 for x,n in zip(counts,[45,42,39,38],strict=True))
    l,h,b = map(int,v[-4:-1])
    assert max(0,l+h-48)<=b<=min(l,h)<=48
    if p=='byte' and loss=='squared_drift':
        assert b==48 and f'| {arm} | {sum(counts)} of 164 | 48 of 48 |' in doc
    if (p,arm,loss)==('byte','coarse','error'):
        assert (l,h,b)==(0,0,0)
    if (p,arm,loss)==('raw','scaled','error'):
        assert (l,h,b)==(36,36,24)
