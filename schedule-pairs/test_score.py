"""Known answers and injected errors, with no pond data."""
from fractions import Fraction as Q
from unittest.mock import patch

import numpy as np

from pair_audit import verify
from score import differences, replay, score, witness


def reject(error, fn, *args):
    try:
        fn(*args)
    except error:
        return
    raise AssertionError('fault passed')


def constructed():
    reference = np.full((4,2,1,1), 2.)
    left = np.tile([3.,3.,1.,1.], (4,1))[:,:,None,None]
    right = np.tile([2.5,2.,2.5,2.], (4,1))[:,:,None,None]
    c,u = score(left, reference)
    d,v = score(right, reference)
    assert (c == [0,0,2,2]).all() and (u == [0,2,1]).all()
    assert (d == .5).all() and (v == .5).all()
    gaps, (initial,loss,reverse) = differences(u,v)
    assert gaps == (-Q(1,2),Q(3,2),Q(1,2))
    assert (initial,loss,reverse) == (-1,(0,),(0,1))
    assert witness(c,d,loss,initial,False).split()[0] == '1'
    assert witness(c,d,reverse,initial,True).split()[0] == '2'
    assert witness(c,c,None,0,False) == 'no_preference'
    assert witness(d,c,None,1,True) == 'unreachable'
    reject(ArithmeticError,witness,c,d,loss,initial,True)
    reject(ArithmeticError,witness,c,d,(0,1,2),initial,False)
    for bad in ((0,0),(4,),(-1,)):
        reject(ValueError,replay,c,bad)
    # Confirm the subtraction takes place after conversion to exact fractions.
    x = np.ones((1,3))
    y = np.full((1,3),2.**-60)
    assert differences(x,y)[0][0] == 1-Q(1,2**60)


def channels():
    # Nonzero reference, unequal cell losses, a single swapped schedule.
    p = np.array([1.,3.,6.,7.]).reshape(1,4,1,1)
    r = np.array([2.,1.]).reshape(1,2,1,1)
    cells, errors = score(p,r)
    assert (cells==[3,2,7,2]).all() and (errors==[2.5,4.5,3.5]).all()
    assert (score(p[:,[2,1,0,3]],r)[1] == errors[:,[1,0,2]]).all()
    assert (score(p[:,[1,0,3,2]],r[:,::-1])[1] == errors).all()
    for data in (p.astype('f'), p[:,:3], p[:,:,:0], p*np.nan, p[0]):
        reject(ValueError, score, data, r)
    with patch('score.PAIRS', ((0,1),(0,1),(0,3),(2,1))):
        reject(ArithmeticError, score, np.zeros_like(p), np.zeros_like(r))

    # Two vectors that cancel plus a zero site. Norm before site averaging.
    vec = np.zeros((1,4,3,3))
    vec[0,0,:2] = [[3,4,0],[-3,-4,0]]
    zero = vec[:,:2]*0
    c,m = score(vec,zero)
    assert (c == [10/3,0,10/3,0]).all() and (m == 5/3).all()
    exact = vec[:,[0,2,0,2]]
    lengths = np.linalg.norm(exact,axis=-1)
    verify(vec,zero,exact,lengths,c)
    for bad in ((-exact,lengths,c), (exact,lengths*2,c), (exact,lengths,c[:,::-1])):
        reject(ArithmeticError,verify,vec,zero,*bad)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    constructed()
    channels()
    print('PASS switching witnesses, signed invariance, site norms and injected faults')
