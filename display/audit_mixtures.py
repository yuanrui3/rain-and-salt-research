"""Recompute published mixture bounds from angular illumination and signed minors."""
import numpy as np
from itertools import combinations
from pathlib import Path
from audit_balanced import study, forecast, trial, field

HERE = Path(__file__).parent


def branch_images(mat):
    # Recover each of the four expressions using the alternate incidence angles.
    angles = [(i,0) for i in (-65,-43,-27,-8,15,25,37,50)]
    angles += [(18,90),(38,-90),(65,47),(43,160)]
    theta,phi = np.radians(angles).T
    x,y,z,r = np.moveaxis(mat,-1,0)[...,None]
    side = x*np.cos(phi)+y*np.sin(phi)
    mu = np.maximum(0,z*np.cos(theta)+side*np.sin(theta))
    half = np.maximum(0,z*np.cos(theta/2)+side*np.sin(theta/2))
    return mu*(.3+.5*np.power(half,2*(1-r*r)/(r*r)))


def maximum(a,b):
    bound = np.max(abs(a)-abs(b),axis=-1)
    for i,j in combinations(range(a.shape[-1]),2):
        x,y = b[...,i],b[...,j]
        ok = np.sign(x)*np.sign(y)<0
        alt = abs(a[...,i]*y-a[...,j]*x)
        bound[ok] = np.maximum(bound[ok],alt[ok]/(abs(x[ok])+abs(y[ok])))
    # An upper bound follows independently if both affine systems are feasible.
    for s in (-1,1):
        rhs = s*a-bound[...,None]-1e-12
        cuts = np.divide(rhs,b,out=np.zeros_like(rhs),where=b!=0)
        lo = np.max(np.where(b>0,cuts,-1.),axis=-1)
        hi = np.min(np.where(b<0,cuts,1.),axis=-1)
        assert np.all(np.maximum(lo,-1.)<=np.minimum(hi,1.))
        assert np.all(rhs[b==0]<=0)
    return np.mean(bound)


def audit():
    replay = study.base.inputs()
    table = trial.fit(*trial.training())
    lines = (HERE/'mixtures.txt').read_text().splitlines()[1:]
    seen = set()
    for step in (2,10):
        y = replay[step]
        target = study.material(y,'reference')
        raw, images = field(target), branch_images(target)
        results = {}
        for model,z in dict(forecast(step,y),Replay=y).items():
            for name,surf in [('analytic',study.material(z,'reference')),
                              ('table',trial.table_surface(z,study.IDS,table)),
                              ('neural',study.material(z,'neural'))]:
                delta = field(surf)-raw
                err = branch_images(surf)-images
                for group,sl in [('outside',slice(8,12)),('plane',slice(0,8))]:
                    e = err[...,sl]
                    C = (e.max(axis=-1)-e.min(axis=-1)).sum()/(512*64)
                    results[group,model,name] = delta[...,sl],C
        for row in lines:
            f = row.split()
            s,g,family,key = f[:4]
            if int(s)!=step:
                continue
            keys = [(g,'Combined',key),(g,'WeatherFlag',key)] if family=='forecast' else [
                    (g,key,'table'),(g,key,'neural')]
            (a,c),(b,d) = [results[k] for k in keys]
            raw_gap = np.mean(abs(a)-abs(b))
            lo,hi = -maximum(b,a), maximum(a,b)
            assert lo < -1e-10 < 1e-10 < hi and abs(raw_gap)>1e-10
            np.testing.assert_allclose([raw_gap,lo,hi,c+d,0],list(map(float,f[4:9])),
                                       rtol=0,atol=1e-12)
            assert f[-1]=='reversed'
            seen.add(tuple(f[:4]))
    assert len(seen)==len(lines)==24
    print('PASS 24 cells with angular lighting, 120 numeric fields and local dual feasibility')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit()
