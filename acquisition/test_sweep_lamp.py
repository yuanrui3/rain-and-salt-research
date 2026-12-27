"""Enumerate the cube and balanced slice using directly indexed lamp vectors."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import numpy as np
from test_sweep_balance import direct
import sweep_lamp as model


def test():
    corners = list(product((-1,1),repeat=4))
    sets = {'common':[s for s in corners if len(set(s))==1],
            'balanced':[s for s in corners if sum(s)==0],'free':corners}
    assert list(map(len,sets.values()))==[2,6,16]
    # Averaging the four deviations first would predict a zero residual.
    offsets = np.array([.05,.05,-.05,-.05])
    assert np.mean(offsets)==0
    np.testing.assert_allclose(np.linalg.norm((.5+offsets)-(.5-offsets))/2,.1)
    for mode in ('reference','neural'):
        x,y,ref = direct(mode)
        u,v,matched = model.errors(mode)
        for a,b in ((x,u),(y,v)):
            np.testing.assert_allclose(a.reshape(4,16)*8,b.T,atol=1e-14,rtol=0)
        assert abs(matched-ref)<1e-14
        u0,v0,r0 = model.errors(mode,True)
        assert not np.any(u0) and not np.any(v0) and r0==0
        a,l,q = model.terms(u,v)
        assert q>0 and np.count_nonzero(l>0)==np.count_nonzero(l<0)==2
        m = np.linalg.norm((x+y)/2)
        assert abs(m*m-a)<1e-20
        answers = {}
        for name,*row in model.rows(u,v,matched):
            slopes = np.repeat(np.array(sets[name]),16,axis=1)
            def worst(r):
                weights = .5+r*slopes
                return np.linalg.norm(weights*x+(1-weights)*y,axis=1).max()
            def radius(target):
                lo,hi = 0.,.5
                for _ in range(52):
                    mid = (lo+hi)/2
                    if worst(mid)>target:
                        hi = mid
                    else:
                        lo = mid
                return lo
            expect = [worst(.002),worst(.05),radius(2*m),radius(ref)]
            np.testing.assert_allclose(row,expect,rtol=0,atol=2e-14)
            answers[name] = expect
        assert answers['balanced']==answers['free']


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    out = StringIO()
    with redirect_stdout(out):
        model.report()
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepLamp.md').read_text()
