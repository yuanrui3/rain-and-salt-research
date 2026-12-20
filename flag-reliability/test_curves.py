"""Synthetic paired error laws. No previous forecast or observed scores."""
from itertools import product
import numpy as np

from curves import GRID, curves, evaluate, direct, stats, questions


def test():
    rng = np.random.default_rng(8205)
    for n in range(1,8):
        x = rng.integers(0,10,(n,4))
        w = np.arange(1,n+1,dtype=float)
        w /= w.sum()
        coef = curves(x,w)
        for p in (0,.1,.25,.375,.5):
            got = evaluate(coef,p)[:,0]
            np.testing.assert_allclose(got,direct(x,w,p),rtol=0,atol=1e-12)
            values = []
            for choices in product((0,1),repeat=n):
                total = 0
                for (a,b,c,d),weight,paired in zip(x,w,choices,strict=True):
                    total += weight*((1-p)*a+p*d if paired else (1-2*p)*a+p*(b+c))
                values.append(total)
            np.testing.assert_allclose(got[3:],[min(values),max(values)],rtol=0,atol=1e-12)
    # Opposite signs cancel only if the dependence cannot vary by night.
    mix = curves([[0,1,1,0],[1,0,0,1]],[.5,.5])
    np.testing.assert_allclose(evaluate(mix,.5)[:,0],[.5,.5,.5,0,1])
    assert questions(evaluate(mix,GRID),.75)==((256,257),('none',0))
    additive = evaluate(curves([[0,1,1,2]],[1]),GRID)
    assert np.all(additive==2*GRID)
    assert stats(additive[0],.5)==(256,1,1)
    assert stats(additive[0],2)==('none',0,0)
    assert stats(additive[0],0)==(0,0,1)
    peaks = evaluate(curves([[1,2,2,0]],[1]),GRID)
    assert stats(peaks[1],1.3)[1]==2
    assert questions(peaks,1.3)[1]==(154,359)
    for x,w in [([[0]*4],[.9]),([[0,1,1]],[1]),([[0,-1,0,0]],[1]),
                ([[0]*4],[np.nan]),([[0]*4,[0]*4],[-1,2])]:
        try:
            curves(x,w)
        except ValueError:
            continue
        raise AssertionError('invalid data passed')
    print('PASS exhaustive pairing bounds, additive control, ties and ranking changes')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
