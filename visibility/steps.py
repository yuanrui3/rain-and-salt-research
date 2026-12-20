"""Evaluate two reflected single steps on frozen rational inputs."""
from fractions import Fraction as Q
from inputs import frost


def interval(h, a, b, x, y):
    if a < 0:
        if -a*x <= h < -a*y:
            return 'first'
        if -a*y <= h < -a*(x+y+b*x*y):
            return 'second'
    return 'outside'


def exact(h, r, a, b, d, k, x, y):
    if not all(isinstance(w,Q) for w in (h,r,a,b,d,k,x,y)):
        raise ValueError('freeze all inputs as rational values')
    if not (0 < x < y and 0 < b and k >= 0 and 0 <= d <= 1
            and 0 <= r <= 1 and (h < 0 or r == 0)):
        raise ValueError('invalid reflected step')

    def pair(heat,rime,times):
        for t in times:
            heat += a*t
            if heat < 0:
                rime += (d-rime)*min(k*t,Q(1))
            else:
                heat /= 1+b*t
                rime = Q(0)
        depth = max(-heat,Q(0))
        return heat,depth,rime,frost(depth,rime)

    early = pair(h,r,(x,y))
    late = pair(h,r,(y,x))
    # The closed form is for early minus late heat and rime.
    # For depth only, converting from heat reverses the sign.
    band = interval(h,a,b,x,y)
    du,dv = min(k*x,Q(1)),min(k*y,Q(1))
    if band=='first':
        dh,dr = -b*x*(h+a*x)/(1+b*x),-d*du*(1-dv)
    elif band=='second':
        dh,dr = (h+a*(x+y+b*x*y))*(1/(1+b*x)-1/(1+b*y)),d*(dv-du)
    else:
        # Heat may change even when both endpoints are liquid.
        dh,dr = Q(0),Q(0)
    assert (late[1]-early[1],late[2]-early[2])==(dh,-dr)
    return band,early,late
