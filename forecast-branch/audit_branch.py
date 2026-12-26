"""Check each transition by directly evaluating interior heats and both endpoints."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]/'normal-geometry'))
from effective_trace_audit import lookup


def precise(constants,heat,time,c):
    def dec(q):
        return D(q.numerator)/D(q.denominator)
    def ramp(x):
        u = min(D(1),x)
        return u*u*(3-2*u)
    with localcontext() as ctx:
        ctx.prec = 90
        a,b,d = map(dec,constants)
        delay = (1+b*dec(heat)/a).ln()/b
        age = max(D(0),D(time)/3600-delay)
        if c==0:
            value = ramp(a*age/D('1.25'))
        else:
            value = D('.85')*d*(1-(-D('.23')*age).exp())*ramp(a*age/D('1.6'))
        shifted = value*255+D('.5')
        if abs(shifted-shifted.to_integral_value())<D('1e-70'):
            raise ArithmeticError('Decimal check too close to half byte')
        return int(shifted)


def pack(constants,times,heats):
    a,b,d = map(float,constants)
    delay = np.log1p(b*np.array(heats,dtype=float)/a)/b
    age = np.maximum(0,np.array(times)[None,:]/3600-delay[:,None])
    def ramp(x):
        t = np.minimum(x,1.)
        return (3-2*t)*t**2
    frost = -.85*d*np.expm1(-.23*age)*ramp(a*age/1.6)
    raw = 255*np.stack([ramp(a*age/1.25),frost],axis=2)
    packed = np.floor(raw+.5).astype(np.int32)
    near = np.argwhere(np.abs(raw-np.floor(raw)-.5)<1e-9)
    for i,k,c in near.tolist():
        packed[i,k,c] = precise(constants,heats[i],times[k],c)
    return packed,len(near)


def audit(constants,times,groups,intervals,changes,batch=128):
    assert len(groups)==len(intervals)==len(changes)
    assert 2<=batch<=128
    reps = [(l+h)/2 for l,h in zip([Q(0)]+[hi for lo,hi in intervals],
                                   [lo for lo,hi in intervals]+[Q(1)],strict=True)]
    table = lookup()
    end,near = pack(constants,times,[Q(0),Q(1)])
    prior = end[0]
    for start in range(0,len(reps),batch):
        current,n = pack(constants,times,reps[start:start+batch])
        near += n
        block = np.concatenate((prior[None],current))
        prior = current[-1]
        labels = table[block[:,:,0]*256+block[:,:,1]]
        actual = block[:-1]-block[1:]
        predicted = np.zeros_like(actual)
        visible = np.zeros_like(labels[1:],dtype=bool)
        for offset in range(len(current)):
            i = start+offset-1
            if i<0:
                continue
            for k,c,j in groups[i][2]:
                assert block[offset,k,c]==j+1 and block[offset+1,k,c]==j
                predicted[offset,k,c] += 1
            for k in changes[i]:
                visible[offset,k] = True
        np.testing.assert_array_equal(actual,predicted)
        np.testing.assert_array_equal(labels[:-1]!=labels[1:],visible)
    np.testing.assert_array_equal(prior,end[1])
    return near
