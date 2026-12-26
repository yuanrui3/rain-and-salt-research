"""Invented slope controls only. Exercise both sides of the decision."""
from math import sqrt
import numpy as np
from offset_slope_score import score,checked,success

inside = np.array([True,False])
for b in (8,11,12):
    m = (1<<(b-1))-1
    pole = (0.,0.,1.)
    n = np.tile(pole,(2,2,2,1))
    zero,words = score(n,inside,b)
    assert not success(zero) and zero[1:4]==(0,0,0)
    assert (words==m*2**b+m).all()
    # All four branches nearly halfway to the next code. Their error
    # vectors add with the same sign in the paired contrast.
    h = (1-1e-8)/(8*m)
    z = 1/sqrt(1+2*h*h)
    for i,j in np.ndindex(2,2):
        t = h*z if i==j else -h*z
        n[i,j,0] = (t,t,z)
    result,words = score(n,inside,b)
    assert not success(result) and result[2]==0 and result[1]==result[3]
    assert 0.99999*result[4] < result[5] < result[4]
    assert abs(result[5]-4*sqrt(2)*h*z)<1e-15
    assert (words==m*2**b+m).all()
    n[:] = pole
    n[1,1,0] = np.array([1,-2,4*m])/sqrt(5+16*m*m)
    good,codes = score(n,inside,b)
    assert success(good) and good[3]<1e-15
    assert codes[1,1,0]==(m+1)*2**b+m-2
    assert checked((-1,1,8*m),b)[0]==(m-1)*2**b+m+1
    try:
        score(n,~inside,b)
    except AssertionError:
        pass
    else:
        raise AssertionError('Mask violation accepted')
print('Slope score checks passed at all widths, including near-bound cancellation.')
