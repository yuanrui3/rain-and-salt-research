"""Weight the two schedule errors without changing the timing drift."""
from fractions import Fraction as F
from math import fsum, sqrt
from unittest.mock import patch
import numpy as np
import accuracy_transfer as prior
from storm_interval import TOL, calculate

EPS = F(TOL)


def eligibility(rows, drift):
    # Each row contains late and early advantages in the requested direction.
    low, high = F(0), F(1)
    for late, early in rows:
        if late == early:
            if late <= EPS:
                return (False,)*6
        elif early > late:
            low = max(low,(EPS-late)/(early-late))
        else:
            high = min(high,(EPS-late)/(early-late))
    def passes(p):
        return drift and all((1-p)*x + p*y > EPS for x,y in rows)
    late, mean, early = map(passes,[0,F(1,2),1])
    some = drift and low < high
    return late, mean, early, late and early, some, some and not (late or early)


def oracle(rows, drift):
    points = {F(0),F(1)}
    for a,b in rows:
        if a != b:
            p = (EPS-a)/(b-a)
            if 0 < p < 1:
                points.add(p)
    grid = sorted(points)
    points.update((x+y)/2 for x,y in zip(grid,grid[1:]))
    points.add(F(1,2))
    good = {p for p in points if drift and
            min(a + (b-a)*p for a,b in rows)>EPS}
    return (0 in good,F(1,2) in good,1 in good,{0,1}<=good,
            bool(good),bool(good) and not good.intersection({0,1}))


def material(p,t):
    diff = (p[:,::2]-p[:,1::2])-(t[:,::2]-t[:,1::2])
    errors = np.linalg.norm(diff,axis=-1).mean(axis=2)
    for i,(u,v) in enumerate(zip(p.tolist(),t.tolist(),strict=True)):
        for slot,s in enumerate((0,2)):
            values = []
            for j in range(16):
                parts = []
                for c in range(p.shape[-1]):
                    wet = u[s][j][c]-v[s][j][c]
                    dry = u[s+1][j][c]-v[s+1][j][c]
                    parts.append((wet-dry)**2)
                values.append(sqrt(fsum(parts)))
            assert abs(errors[i,slot]-fsum(values)/16)<=1e-12
    return errors


def report():
    capture = prior.measure.measure()
    with patch.object(prior.measure,'measure',return_value=capture) as replay:
        groups,counts = prior.replay()
        replay.assert_called_once_with()
    assert list(prior.report(groups,counts)) == (prior.HERE/'accuracy_transfer.txt').read_text().splitlines()
    ref,_,target,cases = capture
    keep = {k for k,label in groups['neural','reference'].items() if label=='LLHHHH'}
    assert len(keep)==5
    yield 'material coverage late equal early every some interior_only every_original'
    for config,g in groups.items():
        def errors(model):
            q,_,_,fields = cases[model]
            field = fields[config][0]
            ice = calculate(q,ref[:,:2])[:,3:5]
            r,n = [material(field[...,sl],target[...,sl])
                   for sl in (slice(3,4),slice(0,3))]
            return np.stack((-ice,r,n),axis=1)
        gains = errors('both')-errors('main')
        assert gains.shape==(164,3,2)
        decisions = {}
        failed = np.zeros((2,3),dtype=int)
        for i,(k,label) in enumerate(g.items()):
            assert k[0]==i
            rows = [(F(float(b)),F(float(a))) for a,b in gains[i]]
            drift = label[0]=='L' and label[2:4]=='HH'
            for row,j,desired in zip(rows,[1,4,5],'LHH',strict=True):
                x = sum(row)/2
                assert (x>EPS)==(label[j]==desired)
                assert (abs(x)<=EPS)==(label[j]=='T')
            d = eligibility(rows,drift)
            assert d==oracle(rows,drift)
            assert d[1]==(label=='LLHHHH')
            assert not d[3] or d[1]
            decisions[k]=d
            if k in keep:
                failed += np.array([[r[t]<=EPS for r in rows] for t in (0,1)],dtype=int)
        totals = [sum(col) for col in zip(*decisions.values(),strict=True)]
        totals.append(sum(decisions[k][3] for k in keep))
        yield ' '.join((*config,*map(str,totals)))
        for name,row in zip(('late','early'),failed,strict=True):
            yield ' '.join(('failed_original',name,*map(str,row)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(*report(),sep=chr(10))
