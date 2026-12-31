"""Terminal summaries for piecewise constant inputs in the continuous H1 regime."""
from math import exp,expm1
import numpy as np

A,B = 1/48,1/840
RATES = (0.,A,B)


def block(duration,rate):
    if not (np.isfinite(duration) and duration>=0 and 0<=rate<=1):
        raise ValueError('expected a finite duration and a rate in [0,1]')
    return duration,tuple(rate*(-expm1(-k*duration)/k if k else duration) for k in RATES)


def compose(left,right):
    t,x = left
    u,y = right
    return t+u,tuple(exp(-k*u)*a+b for k,a,b in zip(RATES,x,y))


def read(summary):
    t,(amount,ia,ib) = summary
    x = 12*exp(-A*t)+ia
    g = 65*exp(-B*t)+A/(A-B)*(12*exp(-B*t)+ib-x)
    return np.array([x,g,77+amount-x-g])


def quadrature(inputs):
    # Integrate unit-impulse fractions independently, including release.
    nodes,weights = np.polynomial.legendre.leggauss(32)
    t = 6*len(inputs)
    def impulse(age):
        soil = np.exp(-age/48)
        ground = (np.exp(-age/840)-soil)*35/33
        return np.array([soil,ground,1-soil-ground])
    answer = 12*impulse(t)+65*np.array([0.,exp(-t/840),-expm1(-t/840)])
    for i,u in enumerate(inputs):
        elapsed = t-6*i-3*(nodes+1)
        answer += 3*u*(impulse(elapsed)@weights)
    return answer


def check():
    r,s = exp(-6*A),exp(-6*B)
    v = np.array([1,-1-r-s,r+s+r*s,-r*s])
    paths = []
    for sign in (-1,1):
        inputs = .5+sign*v/8
        summary = block(0.,0.)
        states = []
        for j,u in enumerate(inputs,1):
            summary = compose(summary,block(6,u))
            y = read(summary)
            assert np.max(abs(y-quadrature(inputs[:j])))<1e-9
            states.append(y)
        paths.append(np.array(states))
    diff = paths[1]-paths[0]
    assert np.max(abs(diff[-1]))<1e-9
    assert abs(diff[0,0]-(1-r)/(4*A))<1e-9
    x,y,z = (block(6,u) for u in (.25,.75,.125))
    assert np.max(abs(read(compose(compose(x,y),z))-read(compose(x,compose(y,z)))))<1e-9
    assert compose(x,block(0.,0.))==compose(block(0.,0.),x)==x
    forward,reverse = compose(x,y)[1],compose(y,x)[1]
    assert forward[0]==reverse[0]
    for k,f,b in zip(RATES[1:],forward[1:],reverse[1:]):
        assert abs(f-b-.5*expm1(-6*k)**2/k)<1e-9
    print('PASS both histories at all four limits, order, identity and composition')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
