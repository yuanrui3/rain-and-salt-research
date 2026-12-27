"""Independent weighted measurements and scalar minimization."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
from test_sweep_joint import oracle
import sweep_robust as m


def minimize(fn):
    l,r = 0.,1/3
    for _ in range(80):
        x,y = (2*l+r)/3,(l+2*r)/3
        if fn(x)<=fn(y):
            r = y
        else:
            l = x
    return (l+r)/2


def check(data,coeff,values):
    t = np.array([0.,.25,1/3,.137])
    observed = []
    target = data[2,0]-data[3,0]-data[0,0]+data[1,0]
    for _,d in m.j.designs():
        frames = np.stack([np.stack([data[:,k+1,j] for j,k in enumerate(row)],axis=1)
                           for row in d],axis=1)
        sol = oracle(d)
        weights = np.concatenate([sol,sol[:1]+3*t[-1]*(sol[2:]-sol[:1])])
        signed = weights*np.array([-1,1,1,-1])[None,None,None,:,None,None]
        y = np.einsum('ladbkj,bkji->ladji',signed,frames)-target
        mse = (y*y).mean(axis=(-2,-1))
        noise = np.stack([(signed**2).sum(axis=(3,4)),(signed.sum(axis=3)**2).sum(axis=3)])
        observed.append(mse+1e-8*noise.mean(axis=-1))
    risks = np.array(observed)
    mat = np.vander(t,3)
    curves = np.einsum('lb,nebjk->neljk',mat @ np.linalg.inv(mat[:3]),risks[:,:,:3])
    np.testing.assert_allclose(curves,risks,atol=1e-18,rtol=1e-9)
    empirical = risks.mean(axis=(0,3,4))
    np.testing.assert_allclose(coeff @ mat.T,empirical,atol=1e-18,rtol=1e-9)
    a,b,c = np.linalg.solve(mat[:3],empirical[:,:3].T)
    grid = np.linspace(0,1,101)
    def mix(v):
        return v[0]+grid*(v[1]-v[0])
    def cost(x):
        return mix(a)*x*x+mix(b)*x
    opts = [minimize(lambda x:cost(x)[i]) for i in range(len(grid))]
    def regret(x):
        return max(cost(x)-cost(np.array(opts)))
    best = minimize(regret)
    np.testing.assert_allclose([opts[0],opts[-1],best],values[:3],atol=3e-8,rtol=0)
    np.testing.assert_allclose([regret(x) for x in (m.FIXED,.25,best)],values[3:],atol=1e-18,rtol=0)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    def worst(x):
        return max(3*x**2,(1-3*x)**2)
    assert abs(minimize(worst)-m.FIXED)<1e-12
    assert worst(m.FIXED)<worst(.25)
    out = StringIO()
    with redirect_stdout(out):
        m.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepRobust.md').read_text()
