"""One-percent history distinction across all sixteen training instances."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from ring_sites import signals
from ring_subset import LIMIT

HERE = Path(__file__).resolve().parent
ALL = tuple(range(16))
GROUPS = (ALL,(9,),*(tuple(k for k in ALL if k!=i) for i in ALL))


def common(rows):
    x = [[F(float(v)) for v in row.ravel()] for row in rows]
    gains = [F(1)]*6
    for _ in range(5):
        high = [max(a*b for a,b in zip(col,gains)) for col in zip(*x)]
        gains = [max(g,max(t/u for t,u in zip(high,row))/LIMIT) for row,g in zip(x,gains)]
    for col in zip(*x):
        vals = [a*b for a,b in zip(col,gains)]
        if max(vals)>LIMIT*min(vals):
            return False
    return True


def build(study,model,rime,instance):
    data = []
    for j in range(2):
        family = []
        for r in rime[:,j]:
            for mode in ('reference','neural'):
                def render(uv):
                    mat = study['evaluate'](uv,.85*r,instance,1,model,mode)
                    return signals(study,mat)
                row = render(study['UV'])
                np.testing.assert_allclose(row,render(study['UV'][::-1])[::-1],atol=1e-11,rtol=0)
                family.append(row)
        data.append(np.array(family))
    return np.array(data)


def compare(a,b):
    ratios = [[F(float(x))/F(float(y)) for x,y in zip(u,v)] for u,v in zip(a,b)]
    lower,upper = list(map(min,ratios)),list(map(max,ratios))
    logs = np.log(a)-np.log(b)
    lo,hi = logs.min(axis=1),logs.max(axis=1)
    results = []
    for group in GROUPS:
        exact = max(upper[k] for k in group)>LIMIT**2*min(lower[k] for k in group)
        score = np.tanh((max(hi[k] for k in group)-min(lo[k] for k in group))/4)
        assert exact==(score>.01)
        results.append(score)
    return results


def report():
    study = runpy.run_path(str(HERE.parent/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    prior = (HERE/'ring-order.txt').read_text().splitlines()
    print('instance lamps full omit9 only9 commonAB commonBA indispensable')
    totals = {m:[] for m in (4,5)}
    for instance in ALL:
        y = build(study,model,rime,instance)
        prev = None
        for m in (4,5):
            a,b = y[:,:,:,:m]
            pairs = np.array([compare(x,z) for x,z in product(a,b)])
            assert pairs.shape==(36,18)
            assert np.all(pairs[:,0:1]>=pairs-1e-11)
            assert np.all(np.delete(pairs[:,2:],9,axis=1)>=pairs[:,1:2]-1e-11)
            if prev is not None:
                assert np.all(pairs>=prev-1e-11)
            prev = pairs
            mins = pairs.min(axis=0)
            full,omit,one = mins[[0,11,1]]
            if instance==0:
                old, = [float(s.split()[3]) for s in prior if s.startswith(f'{m} free-both ')]
                assert abs(old-full)<1e-11
            shared = [common(x) for x in (a,b)]
            required = (full>.01)&(mins[2:]<=.01)
            indices = ','.join(map(str,np.flatnonzero(required))) or '-'
            print(instance,m,*(f'{x:.10f}' for x in (full,omit,one)),*map(int,shared),indices)
            totals[m].append([full>.01,omit>.01,one>.01,*shared,*required])
    for m,rows in totals.items():
        print('other',m,*np.sum(rows[1:],axis=0))


if __name__=='__main__':
    report()
