"""Directional squared-error gains for the two fixed eight-bit forecasts."""
import numpy as np
from order_score import ROOT, fit


def moment(errors):
    e = errors.reshape(-1,3)
    m = e.T@e/len(e)
    assert np.linalg.eigvalsh(m)[0]>=-1e-12
    return m


def run():
    states = fit.base.inputs()
    archive = np.loadtxt(ROOT/'memory/radius.txt',skiprows=1)
    scores = (ROOT/'forecast/results.txt').read_text().splitlines()
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        ref = fit.response(fit.material(y,'reference')[...,:3])
        models = ('uniform','ordered')
        (u,mask),(o,other) = [fit.forecast(w,z,y,m,8) for m in models]
        assert not other.any() and mask.sum()==121
        np.testing.assert_array_equal(np.flatnonzero(mask),archive[archive[:,0]==step,1])
        for mode in ('reference','neural'):
            predictions = [fit.response(fit.material(p,mode)[...,:3]) for p in (u,o)]
            matrices = []
            for name,p in zip(models,predictions):
                e = p-ref
                if mode=='neural':
                    row, = [r.split() for r in scores if r.split()[:2]==[str(step),name+'8']]
                    assert abs(np.linalg.norm(e,axis=-1).mean()-float(row[7]))<1e-10
                a,b,c = moment(e[mask]),moment(e[~mask]),moment(e)
                np.testing.assert_allclose((121*a+391*b)/512,c,atol=1e-12,rtol=0)
                matrices.append((a,b,c))
            for group,x,t in zip((mask,~mask,np.ones(512,bool)),*matrices):
                d = x-t
                values,q = np.linalg.eigh(d)
                def project(p):
                    delta = p[group]@q-ref[group]@q
                    return np.mean(delta**2,axis=(0,1,2))
                gains = project(predictions[0])-project(predictions[1])
                np.testing.assert_allclose(values,gains,atol=1e-12,rtol=0)
                print(step,mode,group.sum(),*[f'{v:.12e}' for v in (*values,np.trace(d))])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step mode nights minimum middle maximum trace')
    run()
