"""Fixed fitted endpoints, analytic targets and two material readouts."""
import numpy as np
from order_score import ROOT, fit, vector


def rows(path):
    return [s.split() for s in (ROOT/path).read_text().splitlines()]


def worst(x):
    return np.linalg.norm(x,axis=-1).max(axis=1)


def run():
    states = fit.base.inputs()
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        ref = fit.response(vector(y))
        old, = [r for r in rows('memory/order.txt') if r[0]==str(step)]
        results = []
        for j,mode in enumerate(('uniform','ordered')):
            pred,same = fit.forecast(w,z,y,mode,8)
            if j==0:
                mask = same.copy()
                assert mask.sum()==121
            analytic = fit.response(vector(pred))
            neural = analytic.copy()
            neural[...,1:] = fit.response(fit.material(pred,'neural')[...,3])/8
            prior, = [r for r in rows('forecast/results.txt') if r[:2]==[str(step),mode+'8']]
            assert abs(8*np.abs((neural-ref)[...,1:]).mean()-float(prior[6]))<1e-10
            a,n,b = worst(analytic-ref),worst(neural-ref),worst(neural-analytic)
            assert np.all(abs(n-a)<=b+1e-12)
            for ix,v in zip((1,5,7),(a[mask],a[~mask],a)):
                assert abs(v.mean()-float(old[ix+j]))<1e-9
            results.append((a,n,b))
        (a,n,b),(c,m,d) = results
        lower = a-c-b-d
        observed = n-m
        assert np.all(lower<=observed+1e-12)
        assert np.all(observed[lower>1e-10]>1e-10)
        values = np.column_stack((a-c,b,d,lower,observed))
        assert np.isfinite(values).all()
        np.testing.assert_allclose(values.sum(0),values[mask].sum(0)+values[~mask].sum(0),
                                   atol=1e-11,rtol=0)
        for ids in (mask,~mask,np.ones(512,bool)):
            print(step,ids.sum(),*[f'{v:.9f}' for v in values[ids].mean(0)],
                  (lower[ids]>1e-10).sum(),(observed[ids]>1e-10).sum())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step nights analytic uniform_budget ordered_budget lower neural guaranteed observed')
    run()
