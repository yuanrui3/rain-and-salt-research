"""Constructed checks only. No storm replay."""
import numpy as np
from response_error import paired_error


def fixtures():
    def expect(p,t,value):
        x,y = paired_error(p,t)
        for a in (x,y):
            np.testing.assert_allclose(a,value,rtol=0,atol=1e-14)
    t = np.zeros((2,4,16,1))
    # Common offsets may differ by schedule.
    p=t.copy()
    p[:,:2]=3
    p[:,2:]=-4
    expect(p,t,0)
    # Opposite residuals, closed sites included in the denominator.
    p[0,0,0]=4
    p[0,2,0]=-5
    expect(p,t,[1/16,0])
    q=np.arange(t.size).reshape(t.shape)/128
    expect(p+q,q,[1/16,0])
    ix=[1,0,3,2]
    expect((p+q)[:,ix],q[:,ix],[1/16,0])
    # Reversing both components of one contrast preserves its length.
    n=np.zeros((1,4,16,3))
    n[:,0,0]=[.6,.8,0]
    n[:,2,0]=[-.6,-.8,0]
    expect(-n,n,2/16)
    expect(n,n,0)
    for bad in (t[:,:3], t[:,:,:0], np.repeat(t,2,axis=-1),t+np.nan,t[0]):
        try:
            paired_error(bad,bad)
        except ValueError:
            continue
        raise AssertionError('bad input accepted')
    print('PASS six response fixtures and five input faults')


if __name__=='__main__':
    fixtures()
