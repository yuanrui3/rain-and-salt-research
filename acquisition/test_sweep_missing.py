"""Direct branch sums after explicit deletion and synthetic controls."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import sweep_missing as q


def check(data,cases):
    indexes = Counter()
    target = data[2,0]-data[3,0]-data[0,0]+data[1,0]
    for label,design in q.designs():
        a,c = cases[label][indexes[label]]
        indexes[label] += 1
        obs = np.zeros((4,4,4,16))
        for r,perm in enumerate(design):
            for t in range(4):
                j = perm.index(t)
                obs[r,:,j] = data[:,t+1,j]
        intact = obs.mean(axis=0)
        def error(arr):
            one = arr[0]-arr[1]
            four = arr[2]-arr[3]
            return np.linalg.norm(four-one-target)/8
        for r in range(4):
            subset = np.delete(obs,r,axis=0).mean(axis=0)
            assert abs(error(subset)-c[r])<1e-13
            for b in range(4):
                mixed = intact.copy()
                mixed[b] = subset[b]
                assert abs(error(mixed)-a[b,r])<1e-13
    assert indexes==dict(covered=12,repeat=12,other=54)


def controls():
    data = np.zeros((4,5,4,16))
    data[:,1:] = np.array([-3.,-1.,1.,3.])[None,:,None,None]
    design = next(q.designs())[1]
    a,c = q.scores(data,design)
    assert np.all(c==0) and np.all(a>0)
    # Only branch zero varies. Losing a read from branch one costs nothing
    # until the corresponding branch-zero reading is also discarded.
    data[1:] = 0
    a,c = q.scores(data,design)
    assert np.all(a[1]==0) and np.all(c>0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    out = StringIO()
    with redirect_stdout(out):
        q.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepMissing.md').read_text()
