"""Closed form physics, scalar images and independent summaries for WindowPlan."""
from functools import lru_cache
from itertools import product
from math import exp,fsum,sqrt
import numpy as np
from trailing_check import simpson,clip
import verify


def state(k,i,t):
    """Evaluate the full prefix and common period from durations in hours."""
    a,b = k/8,2-k/8
    rain = exp(-.87*b)
    cold = exp(-.23*a)
    r = .25*rain*cold + .9*(1-cold)*(rain if i%2==0 else 1)
    loss = .55*2/3
    fraction = (1-loss) if i<2 else (1-loss/4)**4
    final = (t+120)/3600
    heat = -12 + (-86*a + 134*b + 67*(2/3+final))/85
    assert heat< -1.6
    return heat,r*fraction*exp(-.55*final)


def packed(k,i,t):
    return round(255*.85*state(k,i,t)[1])


def boundaries(k):
    points = []
    for i in range(4):
        for j in range(packed(k,i,0),packed(k,i,-120)):
            left,right = -120.,0.
            for _ in range(54):
                mid = (left+right)/2
                if packed(k,i,mid)>j:
                    left = mid
                else:
                    right = mid
            points.append(((left+right)/2,i,j))
    return sorted(points)


@lru_cache(maxsize=1024)
def scalar_row(f,mode):
    values = []
    for uv in product((.125,.375,.625,.875),repeat=2):
        x,y,z,r = verify.material(uv,f,mode)
        for side in (x,-x,y,-y):
            spec = max(0.,(side+3*z)/sqrt(10))**(2/r**2-2)
            values.append(max(0.,(3*side+4*z)/5)*(.3+.5*spec))
    return values


def fields(k,mode,h,bounds):
    def image(t,byte=False):
        return np.array([scalar_row(packed(k,i,t)/255 if byte else .85*state(k,i,t)[1],mode)
                         for i in range(4)])
    return clip(lambda t:image(t,True),h,bounds),simpson(image,h),image(0)


def verify_scores(e,values):
    primary,pool,*energies = values
    expected = sqrt(fsum(((c-a)-(d-b))**2 for a,b,c,d in e.T)/64)
    direct = sqrt(fsum(float(v)**2 for v in e.flat)/256)
    parts = [fsum(fn(a,b,c,d)**2 for a,b,c,d in e.T)/1024 for fn in
             (lambda a,b,c,d:(a+c)+(b+d),lambda a,b,c,d:(a+c)-(b+d),
              lambda a,b,c,d:(c-a)+(d-b),lambda a,b,c,d:(c-a)-(d-b))]
    np.testing.assert_allclose([primary,pool,*energies],[expected,direct,*parts],
                               atol=1e-10,rtol=0,equal_nan=False)
    assert abs(sum(energies)-direct**2)<=1e-14
    return expected,direct


def audit_direction(oracle,actual):
    for t in ('close','matching'):
        for i in (0,1):
            start,stop = [oracle[h,t][i] for h in (90,120)]
            old,new = [actual[h,t][i] for h in (90,120)]
            if abs(start-stop)<=1e-10:
                assert abs(new-old)<=1e-10
            elif start>stop:
                assert old-new>1e-10
            else:
                assert new-old>1e-10
