"""Construct extremal images from direct signed weight vectors."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from functools import lru_cache
import inspect
import numpy as np
import sweep_bracket as q
from test_sweep_joint import oracle
from test_sweep_robust import minimize


@lru_cache(None)
def operators():
    first,last = [],[]
    for _,d in q.robust.j.designs():
        signed = oracle(d)*np.array([-1,1,1,-1])[None,None,None,:,None,None]
        # Reindex sweeps into chronological slots per lamp.
        table = np.zeros_like(signed)
        for i,order in enumerate(d):
            for j,t in enumerate(order):
                table[:,:,:,:,t,j] += signed[:,:,:,:,i,j]
        first.append(table[0])
        last.append(table[2])
    return np.array(first).reshape(-1,4,4,4),np.array(last).reshape(-1,4,4,4)


def check(data,choice,bound,risk,fixed):
    first,last = operators()
    slots = data[:,1:]
    def apply(weights):
        return np.einsum('nbtj,btji->nji',weights,slots)
    start = apply(first)
    slope = apply((last-first)*3)
    deriv = -2*slope.mean(axis=0)[None]*np.array([-1,1,1,-1])[:,None,None]
    low = np.minimum(data[:,2],data[:,3])
    high = np.maximum(data[:,2],data[:,3])
    minimum = np.where(deriv>=0,low,high)
    maximum = np.where(deriv>=0,high,low)
    def b(target):
        y = target[1]+target[2]-target[0]-target[3]
        return 2*np.mean((start-y)*slope)
    a = np.mean(slope*slope)
    small,big = b(minimum),b(maximum)
    np.testing.assert_allclose([a,small,big],q.box(slots),atol=1e-17,rtol=0)
    def objective(bs):
        rows = []
        for lin in bs:
            for t in (0,.2,.5,.8,1):
                def cost(x):
                    return (a*x*x+lin*x+q.robust.K*((1-t)*3*x*x+t*(1-3*x)**2))
                best = min(cost(0),cost(1/3),cost(minimize(cost)))
                rows.append((a+q.robust.K*(3+6*t),lin-6*t*q.robust.K,t*q.robust.K-best))
        return lambda x:max((u*x+v)*x+w for u,v,w in rows)
    upper = objective([small,b(.4*minimum+.6*maximum),big])
    truth = objective([b(data[:,0])])
    assert abs(minimize(upper)-choice)<1e-7
    np.testing.assert_allclose([upper(choice),truth(choice),truth(q.robust.FIXED)],
                               [bound,risk,fixed],atol=1e-17,rtol=0)


def toy():
    assert list(inspect.signature(q.calibrate).parameters)==['slots']
    d = np.zeros((4,5,4,16))
    d[0,1:] = np.array([1.,0.,0.,1.])[:,None,None]
    c = q.calibrate(d[:,1:].copy())
    _,lo,hi = q.box(d[:,1:])
    assert lo==hi
    d[0,0] = 1
    assert q.calibrate(d[:,1:].copy())==c
    assert abs(q.robust.model(d)[0,1]-lo)>.01


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    toy()
    out = StringIO()
    with redirect_stdout(out):
        q.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepBracket.md').read_text()
