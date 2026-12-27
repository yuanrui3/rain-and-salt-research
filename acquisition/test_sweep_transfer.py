"""Independent constrained weights, frame assignment and endpoint minima."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
from test_sweep_joint import oracle
from test_sweep_robust import minimize
import sweep_transfer as m


def check(data,weights,scores):
    target = data[2,0]-data[3,0]-data[0,0]+data[1,0]
    # Rebuild mean endpoint curves through three constrained solutions.
    costs = []
    for _,d in m.model.j.designs():
        slots = np.zeros((4,4,4,16))
        for read,assign in enumerate(d):
            for time in range(4):
                lamp = assign.index(time)
                slots[:,read,lamp] = data[:,1+time,lamp]
        w = oracle(d)
        signed = w*np.array([-1,1,1,-1])[None,None,None,:,None,None]
        error = np.einsum('ladbkj,bkji->ladji',signed,slots)-target
        mse = np.mean(error**2,axis=(1,2,3,4))
        private = (w*w).sum(axis=(3,4)).mean(axis=(1,2,3))
        shared = (signed.sum(axis=3)**2).sum(axis=3).mean(axis=(1,2,3))
        costs.append(mse+1e-8*np.array([private,shared]))
    levels = np.mean(costs,axis=0)
    lows = []
    for row in levels:
        y0,y1,y2 = row
        def f(x):
            return (12*(x-.25)*(x-1/3)*y0-48*x*(x-1/3)*y1+36*x*(x-.25)*y2)
        best = min(f(0),f(1/3),f(minimize(f)))
        lows.append([f(x)-best for x in weights])
    expected = np.max(lows,axis=0)
    np.testing.assert_allclose(scores,expected,rtol=0,atol=1e-17)
    assert all(int(scores[0]-y>m.TOL)-int(scores[0]-y< -m.TOL)==
               int(expected[0]-v>m.TOL)-int(expected[0]-v< -m.TOL)
               for y,v in zip(scores[1:],expected[1:]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out = StringIO()
    with redirect_stdout(out):
        m.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepTransfer.md').read_text()
