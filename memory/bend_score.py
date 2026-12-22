"""Bound the continuous minimum for the frozen cylinder family."""
import numpy as np
from order_score import fit, ROOT


def score(u,o,mask,row):
    ids = np.flatnonzero(mask)%4
    x = np.array([uv[:,0]-.5 for uv in fit.base.trial.pairs.coordinates()])
    def outer(e):
        return np.einsum('nksi,nksj->sij',e,e)
    u,o = u[mask],o[mask]
    d = np.stack([outer(u[ids==j])-outer(o[ids==j]) for j in range(4)])
    d /= len(ids)*128
    vals = np.linalg.eigvalsh(d)
    spread = vals[...,2]-vals[...,0]
    allowance = (x*x*spread).sum()*(np.pi/256)**2/4
    b = np.linspace(-np.pi,np.pi,513)
    theta = b[:,None,None]*x
    r = np.zeros(theta.shape+(3,3))
    r[...,0,0] = r[...,2,2] = np.cos(theta)
    r[...,0,2] = np.sin(theta)
    r[...,2,0] = -r[...,0,2]
    r[...,1,1] = 1
    h = (r @ d @ r.swapaxes(-1,-2)).sum(axis=(1,2))
    v,q = np.linalg.eigh(h)
    np.testing.assert_allclose(v.sum(1),v[256].sum(),rtol=0,atol=1e-12)
    site = vals[...,0].sum()
    np.testing.assert_allclose([site,v[256,0],spread.sum()],
                               [float(row[k]) for k in (7,9,10)],atol=1e-12,rtol=0)
    j = v[:,0].argmin()
    def loss(e):
        rotated = np.einsum('nsij,nksj->nksi',r[j,ids],e)
        return np.mean((rotated @ q[j,:,0])**2)
    t = v[j,0]
    assert abs(loss(u)-loss(o)-t)<1e-12
    lo,hi = max(site,t-allowance)-1e-14,t+1e-14
    assert lo<=hi
    print(*row[:3],(j-256)*180/256,*[f'{z:.12e}' for z in (v[256,0],allowance,lo,hi)])


def run():
    archive = (ROOT/'memory/site.txt').read_text().splitlines()[1:]
    states = fit.base.inputs()
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        u,mask = fit.forecast(w,z,y,'uniform',8)
        o,_ = fit.forecast(w,z,y,'ordered',8)
        target = fit.response(fit.material(y,'reference')[...,:3])
        for mode in ('reference','neural'):
            errors = [fit.response(fit.material(p,mode)[...,:3])-target for p in (u,o)]
            for group in (mask,~mask,np.ones(512,bool)):
                row, = [s.split() for s in archive if s.split()[:3]==[str(step),mode,str(group.sum())]]
                score(*errors,group,row)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step mode nights degrees flat allowance lower upper')
    run()
