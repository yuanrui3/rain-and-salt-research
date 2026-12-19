"""Independent scalar replay for the fixed training subset."""
import math
import numpy as np


def clip(x):
    return min(max(float(x),0.),1.)


def cubic(x):
    a = clip(x)
    return (3.-2.*a)*a*a


def propagate(z, event, site):
    h, r = map(float, z)
    x, seconds, air, water, sun, cloud, wind, rain, humidity, frost = map(float, event)
    assert seconds > 0 and seconds % 2 == 0
    sun = max(sun,0.)
    night = 1.-cubic(6*sun)
    rainwater = max(0.,rain)*cubic(.5*air+.5)
    effective = max(wind,0.)*(.12+.88*(x+site-x*site))
    transfer = 11.+.34*effective+1.16*rainwater
    mix = .57+2.15*x+.34*effective+.9*rainwater
    radiation = 224.*sun*(1.-.72*clip(cloud))-20.*night*(1.-.84*clip(cloud))
    flux = (transfer*air + mix*max(water,0.) + radiation)*2./306000.
    damping = 1.+(transfer+mix)*2./(4186000.*(.025+.255*x*x))
    goal = clip(clip(humidity*.01)*night*cubic(-air/3)+.4*(rain-rainwater)+frost)
    fraction = min((.23+.8*sun+.22*rainwater+.12*max(air,0.))/1800., 1.)
    for _ in range(int(seconds)//2):
        h += flux
        if h >= 0:
            h /= damping
            r = 0.
        else:
            r = (1.-fraction)*r+fraction*goal
    return h, r


def verify(start, pre, post, sites, stepped, pred, scores):
    count = 0
    for storm in (0,31,64,95):
        for site in (0,15):
            for order, tail in enumerate(((0,1,2),(1,0,2))):
                z = start[storm,0]
                for event in [*pre[:,storm], *(post[i][storm] for i in tail)]:
                    z = propagate(z,event,float(sites[storm,site]))
                np.testing.assert_allclose(stepped[storm,site,order],z,rtol=0,atol=1e-10)
                count += 1
    for n, (p, t) in enumerate(zip(pred,stepped)):
        rows = [[max(-float(a[0]),0.)-max(-float(b[0]),0.) for a,b in zip(x,y)]
                for x,y in zip(p,t)]
        mae = math.fsum(abs(v) for row in rows for v in row)/(2*len(rows))
        contrast = math.fsum(abs(a-b) for a,b in rows)/len(rows)
        np.testing.assert_allclose(scores[n,:2],(mae,contrast),rtol=0,atol=1e-13)
    return count
