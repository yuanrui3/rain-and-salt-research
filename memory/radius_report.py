"""Check the archived feasible witnesses without calling the optimizer."""
from pathlib import Path
from math import fsum, sqrt
import numpy as np
from bound import prior, arrivals

root = Path(__file__).resolve().parent


def audit():
    rows = np.loadtxt(root/'radius.txt', skiprows=1)
    assert rows.shape == (242,8) and np.isfinite(rows).all()
    states = prior.inputs()
    lines = []
    for step in (2,10):
        data = rows[rows[:,0]==step]
        ids = [i for i,(x,y) in enumerate(arrivals(step))
               if min(255,int(x*256))==min(255,int(y*256))]
        assert len(ids)==121
        np.testing.assert_array_equal(data[:,1],ids)
        targets = states[step].copy()
        witness = targets.copy()
        witness[ids] = data[:,None,6:]
        assert np.all((witness>=0)&(witness<=1))
        def rough(f):
            return prior.trial.pairs.surface(f,np.arange(len(f)),'reference',None)[...,3]
        ref,alt = rough(targets),rough(witness)
        def delta(f,r,i,j):
            return [f[i,j,1]-f[i,j,0],*((r[i,j,1]-r[i,j,0])/8)]
        def distance(a,b):
            return sqrt(fsum((x-y)**2 for x,y in zip(a,b,strict=True)))
        for i,(_,_,base,lo,hi,n,u,v) in zip(ids,data,strict=True):
            a,b = [delta(targets,ref,i,j) for j in (0,1)]
            c = delta(witness,alt,i,0)
            half = distance(a,b)/2
            cost = max(distance(a,c),distance(b,c))
            assert abs(half-base)<1e-12
            assert abs(cost-half+1e-11-hi)<1e-12
            assert 0<=lo<=hi and 0<=n<=4096 and n==int(n)
            assert hi-lo<=1e-5+1e-14 or n==4096
        means = [fsum(data[:,j])/len(ids) for j in (2,3,4)]
        above = sum(data[:,3]>.0001)
        below = sum(data[:,4]<=.0001)
        assert below==121 and means[2]<=.0001 and max(data[:,5])<4096
        lines.append(f'| {step} s | ' + ' | '.join(f'{x:.10f}' for x in means)
                     + f' | {above} | {below} | {121-above-below} |')
    return '\n'.join(lines)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print(f"""# A strict but small cost for sharing one frost pair

**The proposed mean excess above 0.0001 is rejected.** In both replays, every colliding night has a feasible pair below the [specified threshold](RadiusPlan.md). This conclusion only needs the feasible upper bounds.

| Replay | Mean half separation | Mean excess lower | Mean excess upper | Above | At or below | Unresolved |
|---|---:|---:|---:|---:|---:|---:|
{audit()}

The first three numbers average over the 121 collisions in each replay of the same 512 synthetic training nights. The counts classify individual intervals against 0.0001. All intervals reached the requested width before the split limit. Half separation is the best worst-case error if a forecast can output an arbitrary joint response. Excess measures the additional error when it must give one parked and one idling frost value through the analytic material.

The [exact midpoint](ChordResults.md) is impossible in every case, yet an oracle can come close. The much larger half separation remains even for that oracle because the arrival byte merges the two histories. The oracle knows both targets and optimizes each night separately. A deployed predictor may do worse.

The [search](radius_score.py) archives [each feasible pair and bracket](radius.txt). This [reader](radius_report.py) reconstructs the distances with the original material and scalar summation. The lower bounds rely on the floating-point search. The threshold has no established visual meaning. No held-out nights, neural materials or player observations enter this comparison.""")
