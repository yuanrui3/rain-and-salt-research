"""Exhaust all subsets using separate design path and observer path envelopes."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from contact_slew_anchor import ROOT
from test_contact_slew_anchor import selected,sizes,targets,valid,limits


def mask(code):
    return 0 if code=='-' else sum(1<<(int(t)-2) for t in code.split(','))


def envelope(g,s,a,h,r):
    # Units are half a micrometre. First obtain simultaneous extreme
    # generating paths from the constraints at just the selected times.
    lower,upper = limits(g,s,20 if h is None else h,r)
    assert (lower==-upper).all()
    assert (upper>=0).all()
    if h is not None:
        assert np.all(upper[selected]<=2*h)
    delta = int(2*s)
    eps = int(2*a)
    readings = upper+eps
    # Construct realizable upper readings, then propagate observer limits.
    limit = 40-4*r
    obs = np.where(selected,readings+eps,limit).clip(max=limit)
    obs[:2] = min(limit,4*r)
    for t in range(1,13):
        if g=='reset' and t==6:
            continue
        obs[t] = np.minimum(obs[t],obs[t-1]+delta)
    for t in range(11,-1,-1):
        if g=='reset' and t==5:
            continue
        obs[t] = np.minimum(obs[t],obs[t+1]+delta)
    # Every candidate with any realizable reading is bounded above by
    # this path. The path itself is feasible with those upper readings.
    assert (obs>=upper).all() and (obs<=limit).all()
    assert np.all(abs(obs-readings)[selected]<=eps)
    for path in [upper,obs]:
        assert (path[:2]<=4*r).all()
        for t in range(1,13):
            if g!='reset' or t!=6:
                assert (abs(path[t]-path[t-1])<=delta).all()
    return -obs,obs


lines = (ROOT/'contact-slew-robust.txt').read_text().splitlines()
settings = product(['channel','reset'],[F(1,2),1,2,4],[0,F(1,2),1,2],[0,1,2,None])
for params,line in zip(settings,lines[1:],strict=True):
    g,s,a,h = params
    group,speed,err,band,count,n,best,zero,protected = line.split()
    assert [group,speed,err,band]==[g,str(s),str(a),'free' if h is None else str(h)]
    cache = {}
    common = np.ones(2048,dtype=bool)
    nominal = np.ones(2048,dtype=bool)
    successes = possible = 0
    for name,y,r,target in targets:
        if r not in cache:
            cache[r] = envelope(g,s,a,h,r),limits(g,s,a,r)
        ranges,centered = cache[r]
        ok = valid(y,r,target,ranges)
        ordinary = valid(y,r,target,centered)
        if ordinary.any():
            nominal &= ordinary
        if ok.any():
            common &= ok
            possible += 1
        if h is None:
            assert (ok==ok[0]).all()
        successes += int(ok[mask(zero)])
    assert nominal[mask(zero)] and sizes[mask(zero)]==sizes[nominal].min()
    assert possible==int(count) and successes==int(protected)
    assert common[mask(best)] and sizes[mask(best)]==int(n)==sizes[common].min()

# A true zero calibration at 9 and a reading of +1 can support an
# alternative with amplitude 11 at second 4. The centered reading cannot.
index = mask('9')
assert valid([0]*13,2,'never',limits('channel',1,1,2))[index]
offset = [min(4+max(0,t-1),2+abs(t-9)) for t in range(13)]
assert offset[9]==2 and offset[4]+4==11
assert all(abs(x-y)<=1 for x,y in zip(offset,offset[1:]))
assert not valid([0]*13,2,'never',envelope('channel',1,1,0,2))[index]

from contextlib import redirect_stdout
from io import StringIO
from contact_slew_robust import main as robust_report
with redirect_stdout(StringIO()) as stream:
    robust_report()
assert stream.getvalue().splitlines()==lines
