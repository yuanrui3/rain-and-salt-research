"""Panel witnesses and independent checks of the error bound."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from unittest.mock import patch
import numpy as np
import normal_field_boundary as b
import normal_field as n

assert __debug__
S=b.S
h=F(b.H,S)
assert h==F(1,4096)

def bounds(t):
    return F(t.lo,S),F(t.hi,S)

# Integrate on [-h/2,h/2]. The absolute value saturates the remainder.
assert bounds(b.panel(b.box(3),b.box(-7)))==(3*h,3*h)
D=b.Box(-b.H,b.H)
a,z=bounds(b.panel(b.box(0),D))
assert a < h**3/12 < z
assert bounds(b.panel(b.box(0),b.Box(-S,S)))==(-h*h/4,h*h/4)
assert bounds(b.gradient(b.Box(b.CAP-1,b.CAP+1),b.box(-1)))==(-1,0)
assert bounds(b.gradient(b.box(2),b.box(3)))==(0,0)
assert bounds(b.clip(b.Box(-2*S,2*S)))==(F(-3,2),F(3,2))
assert b.lower(b.Box(-S,S))==(0,0)
assert b.lower(b.box(h))==b.lower(b.box(-h))

pieces=list(b.edges())
assert len(pieces)==512 and len(set(pieces))==512
total=b.box(0)
for axis,sign,centre,fixed in pieces:
    # Unit curl via (-v/2,u/2). Tangential derivative vanishes.
    total+=sign*b.panel(b.box(F(fixed,2*S))*(2*axis-1),b.box(0))
assert bounds(total)==(F(1,1024),)*2

orig=b.integral
records={}
def traced(mode):
    pair=orig(mode)
    records[mode]=pair
    return pair

with patch.object(b,'integral',traced),redirect_stdout(StringIO()) as out:
    b.main()
assert out.getvalue()==(b.HERE/'normal-field-boundary.txt').read_text()
for mode in n.MODES:
    t,k=records[mode]
    lo,hi=bounds(t)
    assert lo>0 and k==0
    delta,angle=map(lambda i:F(i,S),b.lower(t))
    assert delta==lo*8 and angle>0
    m=F(21,100)
    assert angle**2*(1+m*m)*(1+(m+delta)**2)<=delta**2
    first,=[F(line.split()[-1]) for line in (b.HERE/'normal-field.txt').read_text().splitlines()
            if line.startswith('100 0.7 '+mode+' ')]
    assert lo<=first<=hi
    for axis,sign,centre,fixed in pieces[::128]:
        for x in (7*S//64,9*S//64):
            uv=b.coordinates(axis,x,fixed,0)
            points=np.array([[v.value.lo/S for v in uv]])
            actual=n.slopes(points,.7,100,mode)[0]
            estimated=b.raw(0,.7,mode,uv,b.MODEL)
            for y,v in zip(actual,estimated,strict=True):
                lower,upper=bounds(b.clip(v.value)*b.SCALE)
                assert float(lower)-1e-11<=y<=float(upper)+1e-11
