"""Invented pair tables, independent lamp ring, and separate failure modes."""
from math import hypot, sqrt
import numpy as np
from storage_score import decode,measure,decision


def tilt(t):
    return (t/hypot(1,t),0,1/hypot(1,t))


for fmt in 'SXU':
    h = .5/(127 if fmt=='U' else 508)
    if fmt!='S':
        h /= sqrt(1-h*h)
    table = np.tile(tilt(0),(3,4,2,1))
    table[0,0,0] = tilt(h/2)
    table[1,0,0] = tilt(h+1e-14)
    table[1,1,0] = tilt(h-1e-14)
    table[2,1,1] = table[2,3,1] = tilt(-.09)
    words,q = decode(table,fmt)
    assert words[1,0,0]==128*256+127 and words[1,1,0]==127*257
    metrics = measure(table,q)
    assert metrics[3:]==(1,1,6)
    z = sqrt((1.5+sqrt(.5))/3)
    r = sqrt(1-z*z)
    lamps = np.array([[r,0,z],[-r/2,r*sqrt(3)/2,z],[-r/2,-r*sqrt(3)/2,z]])
    def actual(data):
        shaded = np.einsum('ijkl,ml->ijkm',data,lamps)
        return np.einsum('ijkl,j->ikl',shaded,[1,-1,-1,1])
    signal,stored = actual(table),actual(q)
    for expected,values in zip(metrics[:3],(signal,stored,stored-signal),strict=True):
        assert abs(expected-np.sqrt(np.mean(values**2)))<1e-15
    reverse = measure(table[:,::-1],q[:,::-1])
    np.testing.assert_allclose(reverse,metrics,atol=1e-15,rtol=0)
    invalid = table.copy()
    invalid[0,0,0] = tilt(.211)
    try:
        decode(invalid,fmt)
    except AssertionError:
        pass
    else:
        raise AssertionError('Slope outside domain accepted')
assert decision((1,2,3),(2,4,1))[1]==('increase','increase',False,True)
assert decision((1,2,.1),(2,1,.1))[1]==('increase','decrease',True,True)
assert decision((1,1,1),(1,1,0))[1]==('tie','tie',False,True)
print('All three formats passed invented drift and independent lamp checks.')

from storage_audit import check,restore
for fmt in 'SXU':
    raw = measure(table,decode(table,fmt)[1])
    rms,counts = check(table,restore(table,fmt))
    np.testing.assert_allclose(rms,np.array(raw[:3])*1e6,rtol=0,atol=1e-9)
    assert tuple(counts)==raw[3:]
print('Independent synthetic decimal audit passed.')
