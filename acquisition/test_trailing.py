"""Invented conditions only, including an exact cancellation."""
import numpy as np
from trailing import decision,integrate,scores
from trailing_check import clip,simpson
from report_trailing import report


def test():
    def raw(t):
        assert -120<=t<=0
        return np.array([1.,t,t*t,t**3])
    def packed(t):
        assert -120<=t<=0
        return np.full(4,1. if t< -30 else 2.)
    events = [-120,-30,-30,0,10,60]
    for h in (0,15,30,60,90,120):
        b,c = integrate(h,events,raw,packed)
        expected = 2 if h<=30 else 1+30/h
        for v in (c,simpson(raw,h)):
            np.testing.assert_allclose(v,[1,-h/2,h*h/3,-h**3/4],atol=1e-10,rtol=1e-13)
        for v in (b,clip(packed,h,[-120,-30,0])):
            np.testing.assert_allclose(v,expected,rtol=0,atol=1e-14)
    zero,one = np.zeros(64),np.ones(64)
    cancel = scores(zero,one,zero)
    matched = scores(one,one,zero)
    assert cancel==(0,1,1,-2) and matched==(1,0,1,0)
    assert decision(matched,cancel)==('lower','higher','reversal')
    assert decision(cancel,cancel)==('tie','tie','no_reversal')
    assert decision((0,0),(1e-10,1))==('tie','higher','no_reversal')
    lines = ['material seconds endpoint camera temporal twice_product']
    for name in ('reference','neural'):
        lines.extend([name+' 0 1 1 0 0',name+' 90 1 0 1 0',name+' 120 0 1 1 -2',
                      name+' 120_vs_90 lower higher reversal'])
    text = '\n'.join(lines)
    assert '0.00000 | 1000.00000 | 1000.00000 | -2000000.0000000' in report(text)
    for before,after in (('-2','2'),('lower','higher'),('90 ','60 ')):
        try:
            report(text.replace(before,after,1))
        except AssertionError:
            continue
        raise AssertionError('invalid report accepted')
    for bad in (lambda:scores(zero[:-1],one,zero),lambda:scores(one,zero+np.nan,zero),
                lambda:integrate(-1,events,raw,packed),lambda:integrate(121,events,raw,packed)):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError('invalid trailing exposure accepted')


if __name__=='__main__':
    test()
    print('PASS trailing time support, integration, cancellation and ties')
