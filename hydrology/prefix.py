"""Additional H1 audit. Reuse the original four training functions only."""
import numpy as np
from hydro import TRAIN,fit,predict,series,rain,SENSORS


def check():
    a = (.5,.5,.5,0.)
    c = (.5,.25,1.,0.)
    b_sensors = .5+.5*np.maximum(0.,2*SENSORS-1)**2
    assert np.array_equal(rain(c,SENSORS),b_sensors)
    assert np.array_equal(rain(a,SENSORS)[:2],b_sensors[:2])
    y = series(a)[11,0]
    z = series(c)[11,0]
    d = y-z
    assert .5*np.exp(-.25)<d<.5
    weights = fit(TRAIN,True)
    u,v = [predict(weights,case,True)[11,0] for case in (a,c)]
    errors = abs(u-y),abs(v-y),abs(v-z)
    assert errors[0]+abs(v-u)+errors[2]>=d-1e-10
    assert max(errors[1:])>=d/2-1e-10
    print('exact noon separation (mm)',d)
    print('signed noon revision B-A (mm)',v-u)
    print('absolute noon errors A B C (mm)',*errors)
    print('prefix response exceeds tolerance',abs(v-u)>1e-7)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
