"""Trace a common freeze after a liquid phase error, retaining all endpoints."""
from fractions import Fraction as F
from collections import Counter
import numpy as np
import liquid_zero as z
from liquid_product import fs

CHECKS = (0,1,2,4,8,16,32,48)


def rational(state):
    h,x = state
    def curve(scale):
        t = max(0,min(1,-h/scale))
        return t*t*(3-2*t)
    return tuple(int(v*255+F(1,2)) for v in (curve(F(5,4)),F(17,20)*x*curve(F(8,5))))


def extend(initial,exact):
    h,x = initial
    states = [(h,x)]
    for _ in range(48):
        if exact:
            h -= F(1,2)
            assert h<0
            x += (F(3,4)-x)/4
        else:
            h,x = z.iterate(h,x,1800,-1.,2.,.75,.5)
        states.append((h,x))
    if exact:
        codes = [rational(v) for v in states]
    else:
        codes = fs.surface.packed(np.array(states))[:,[0,2]].tolist()
    return states,codes


def differences(left,right):
    gaps = [x[1]-y[1] for x,y in zip(left[0],right[0],strict=True)]
    assert all(abs(v-F(3,4)*u)<=1e-13 for u,v in zip(gaps,gaps[1:]))
    return tuple(tuple(i for i,(x,y) in enumerate(zip(left[1],right[1],strict=True))
                       if x[j]!=y[j]) for j in range(2))


def control():
    tiny = F(1,2**50)
    return extend((-tiny,F(3,16)),True),extend((tiny,F(0)),True)


def span(steps):
    if not steps:
        return None
    assert min(steps)>0
    return steps[0],steps[-1],tuple(t for t,p in zip(steps[1:],steps) if t>p+1)


def report():
    all_rows = []
    for _,_,actual,exact,old in z.cases():
        current = extend(actual,False)
        all_rows.append((differences(current,extend(old,False)),differences(current,extend(exact,True))))
    assert len(all_rows)==264
    for step in CHECKS:
        print('step',step,*(sum(step in row[j][k] for row in all_rows)
                            for j in (0,1) for k in (0,1)))
    for j,name in enumerate(('iterated','exact')):
        for k,field in enumerate(('coverage','frost')):
            print(name,field,dict(Counter(span(row[j][k]) for row in all_rows)))
    coverage,frost = differences(*control())
    print('control',coverage,frost,span(frost))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
