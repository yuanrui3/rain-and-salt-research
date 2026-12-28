"""Check the schedule extrema against the original endpoint-error calculation."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import product
from math import fsum
from unittest.mock import patch
import numpy as np
import schedule_oracle as so

assert __debug__ and sha256((so.HERE/'ScheduleOraclePlan.md').read_bytes()).hexdigest()==so.PLAN
study = so.replay.study
prior = study.score
independent = {}
def observe(name,*args):
    result = prior(name,*args)
    if name in (*so.FITS,'coarse'):
        independent[name] = np.stack([result[0][key] for key in so.FIELDS])
    return result

with patch.object(study,'score',observe):
    data = so.collect()
saved = (so.HERE.parent/'penalties'/'weather.txt').read_text().splitlines()
means = {(r[1],r[2]):list(map(float,r[3:])) for r in map(str.split,saved)
         if r[:1]==['errors'] and r[1] in data}
for name,d in data.items():
    np.testing.assert_allclose(d,independent[name],rtol=0,atol=1e-12)
    for i,key in enumerate(so.FIELDS):
        for j,time in enumerate(['early','late','average']):
            expected = means[name,time][study.COLUMNS.index(key)]
            assert abs((d[i,:,j].mean() if j<2 else d[i].mean())-expected)<=1e-9
for d in independent['coarse'][2:]:
    assert np.array_equal(d[:,0],d[:,1])
lines = (so.HERE/'schedule-oracle.txt').read_text().splitlines()
assert len(lines)==30
for i,key in enumerate(so.FIELDS):
    b = independent['coarse'][i]
    for j,name in enumerate(so.FITS):
        a = independent[name][i]
        row = lines[1+6*i+j].split()
        assert row[:2]==[key,name]
        gaps = [min(u[x]-v[y] for x,y in product(range(2),repeat=2))
                for u,v in zip(a,b,strict=True)]
        common = min(fsum(a[:,h]-b[:,h]) for h in range(2))
        paired = fsum(min(u-v) for u,v in zip(a,b,strict=True))
        totals = [common,paired,fsum(gaps),fsum(map(min,a)),fsum(map(max,b))]
        np.testing.assert_allclose(np.array(totals)/164,list(map(float,row[2:7])),rtol=0,atol=1e-14)
        def sign(x):
            return (1 if x>1e-9 else -1 if x < -1e-9 else 0)
        assert list(map(sign,np.array(totals[:3])/164))==list(map(sign,map(float,row[2:5])))
        assert [list(map(sign,gaps)).count(t) for t in [-1,0,1]]==list(map(int,row[7:]))
    winners,values = [],[]
    for k in range(164):
        best,j,t = min((data[n][i,k,h],j,h) for j,n in enumerate(so.FITS) for h in range(2))
        winners.append(j)
        alt = min(independent[n][i,k,h] for n in so.FITS for h in range(2))
        assert abs(alt-best)<1e-12
        values.append(alt-max(b[k]))
    row = lines[26+i].split()
    assert row[0]==key and abs(fsum(values)/164-float(row[1]))<1e-14
    assert list(map(int,row[2:]))==[winners.count(j) for j in range(6)]
# Same schedule gap is 0 for both choices. The two per-pair gaps are
# -1 and -1. Independent choices lower both to -2.
a = np.array([[1.,4.],[4.,1.]])
b = np.array([[2.,3.],[3.,2.]])
assert so.compare(a,b)[0][:3]==(0.,-1.,-2.)
