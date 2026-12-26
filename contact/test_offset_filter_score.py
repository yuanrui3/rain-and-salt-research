"""Invented constant and corner tilts for the equal-payload filter."""
from math import sqrt
import numpy as np
from offset_filter_score import codes,decision,score

# Binary64 rounds this rational below the exact half-step.
assert (1/1016).as_integer_ratio()[0]*1016 < (1/1016).as_integer_ratio()[1]
assert codes((1/1016,-1/1016,1.),'S')==(0.,0.)
assert codes((1/8,-1/8,1.),'S')==(64/508,-64/508)
assert codes((1/8,-1/8,1.),'X')==(64/508,-64/508)
assert codes((.125,-.125,1.),'U')==(16/127,-16/127)
n = np.tile([0.,0.,1.],(2,2,221,1))
inside = np.zeros(221,dtype=bool)
inside[0] = True
count,zero = score(n,inside)
assert count==1 and decision(zero)==(False,'tie')
assert all(row[:5]==(0.,)*5 for row in zero.values())
t = .0005
n[1,1,0] = (t,0,sqrt(1-t*t))
count,rows = score(n,inside)
assert count==1
b = (1.5+sqrt(.5))/3
a = (1-b)/2
total = 0
for w in (1/16,3/16,3/16,9/16):
    x,z = w*t,1-w+w*sqrt(1-t*t)
    r = sqrt(x*x+z*z)
    total += a*(x/r)**2+b*(z/r-1)**2
for signal,error,*rest in rows.values():
    assert abs(signal-sqrt(total/768))<1e-15 and abs(signal-error)<1e-15
assert decision(rows)==(False,'tie')
try:
    score(n,np.zeros_like(inside))
except AssertionError:
    pass
else:
    raise AssertionError('Missing stamp mask accepted')
n[1,1,0] = (1/8,-1/8,sqrt(31/32))
_,rows = score(n,inside)
for row in rows.values():
    assert row[2]>0 and row[3]>0 and abs(row[4])>1e-18
    assert abs(row[1]**2-row[2]**2-row[3]**2-row[4])<1e-18
assert decision({'S':(1,.2),'X':(1,.1),'U':(1,.5)})==(True,'X')
assert decision({'S':(1,.2),'X':(1,.3),'U':(1,.1)})==(False,'S')
print('Quarter-cell synthetic contrasts, masks, cross terms and decisions passed.')

from audit_offset_filter import audit
for fmt in 'SXU':
    np.testing.assert_allclose(audit(n,fmt),rows[fmt][:5],atol=1e-15,rtol=0)
print('Invented scalar audit passed.')
