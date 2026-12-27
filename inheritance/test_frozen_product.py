"""Scalar repeat of the half-hour recurrence and a byte boundary control."""
from math import floor
from unittest.mock import patch
import numpy as np
import frozen_product as fp
from frozen_product import fs


def iterate(h,r,seconds,a,b,goal,rate):
    while seconds>0:
        dt = min(1800,seconds)/3600
        seconds -= 1800
        h += a*dt
        if h>=0:
            h /= 1+b*dt
            r = 0.
        else:
            r += min(rate*dt,1.)*(goal-r)
    return h,r


def codes(h,r):
    def smooth(scale):
        x = min(1.,max(0.,-h/scale))
        return 3*x*x-2*x**3
    return floor(255*smooth(1.25)+.5),floor(255*.85*r*smooth(1.6)+.5)


def controls():
    def trial(h,r,a,goal,rate,seconds,want):
        event = np.zeros((1,11))
        event[0,2] = seconds
        rates = tuple(np.array([v]) for v in (a,1.,goal,rate))
        with patch.object(fs,'rates',return_value=rates):
            out,use = fp.advance(np.array([[float(h),r]]),event)
        assert use.tolist()==[want]
        if want:
            ref = iterate(h,r,seconds,a,1.,goal,rate)
            np.testing.assert_allclose(out[0],ref,rtol=0,atol=1e-14)
            return out,np.array([ref])
    for h,a,t,want in [(0,-1,3600,False),(-1,1,3600,False),
                       (-1,2,3600,False),(1,-2,3600,False),
                       (-1,0,1800,False),(-1,0,1801,True)]:
        trial(h,.4,a,.7,.23,t,want)
    for seconds in (3600,4140):
        for rate in (.6,2.,3.):
            trial(-2,.7,0,.1,rate,seconds,True)
    out,ref = trial(-2,.05331282839933359,0,0.,.5,3600,True)
    assert [int(fs.surface.packed(q)[0,2]) for q in (ref,out)]==[6,7]


def audit():
    z,e,_ = fs.study.select(*fs.rollout.generate('train'))
    calls = []
    fp.run(lambda *row:calls.append(row))
    assert len(calls)==10
    work = np.zeros((2,328,5),int)
    collapsed = 0
    for t in (0,1):
        for i,(initial,events) in enumerate(zip(z,e,strict=True)):
            h,r = map(float,initial)
            suffix = events[3]
            lengths = [480,suffix[2]-480]
            if t:
                lengths.reverse()
            chunks = list(events[:3])
            for duration in lengths:
                chunk = suffix.copy()
                chunk[2] = duration
                chunks.append(chunk)
            for j,event in enumerate(chunks):
                prev,forcing,state,use,cost = calls[t*5+j]
                assert np.array_equal(event,forcing[i])
                assert max(abs(prev[i]-[h,r]))<=1e-10
                a,b,g,k = [float(v[0]) for v in fs.rates(event[None,:])]
                n = int(event[2])
                assert n==event[2]
                short = n>1800 and max(h,h+a*n/3600)<0
                assert short==use[i]
                collapsed += int(short)
                work[t,i,j] = 1 if short else (n+1799)//1800
                assert work[t,i,j]==cost[i]
                h,r = iterate(h,r,n,a,b,g,k)
                assert max(abs(state[i]-[h,r]))<=1e-10
                actual = fs.surface.packed(state[i:i+1])[0]
                assert (actual[0],actual[2])==codes(h,r)
    padded = sum(164*int(work[:,o::2,:].max(axis=1).sum()) for o in (0,1))
    assert (collapsed,work.sum(),padded)==(958,5722,11808)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    audit()
