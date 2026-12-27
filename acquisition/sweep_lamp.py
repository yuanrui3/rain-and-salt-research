"""Lamp-dependent mixing of crossed measurements, continuous frost only."""
import math
import numpy as np
import study


def errors(mode,reset=False):
    z = study.observations()
    model = study.load_model()
    material = np.array([study.evaluate(study.UV,.85*v,0,1,model,mode)
                         for v in z.flat]).reshape(*z.shape,16,4)
    clocks = (study.CLOCKS[0],)*3 if reset else study.CLOCKS
    y = study.measure(study.shade(material),clocks)
    d = y[:,:,0]-y[:,:,1]
    target = d[1,0]-d[0,0]
    def err(one,four):
        return d[1,four]-d[0,one]-target
    return err(1,2),err(2,1),min(study.rms(err(k,k)) for k in (1,2))


def terms(x,y):
    assert x.shape==y.shape==(16,4)
    m = (x+y)/2
    v = x-y
    return np.mean(m*m),np.sum(2*m*v,axis=0)/64,np.mean(v*v)


def maxima(linear):
    ordered = sorted(linear)
    return [abs(sum(linear)),sum(ordered[2:])-sum(ordered[:2]),sum(abs(linear))]


def rows(x,y,ref):
    a,l,q = terms(x,y)
    assert 0<a<ref*ref and q>0
    for name,b in zip(('common','balanced','free'),maxima(l)):
        def worst(r):
            return math.sqrt(a+b*r+q*r*r)
        def radius(t):
            z = t*t-a
            return min(.5,2*z/(b+math.sqrt(b*b+4*q*z)))
        yield name,worst(.002),worst(.05),radius(2*math.sqrt(a)),radius(ref)


def report():
    for mode in ('reference','neural'):
        x,y,ref = errors(mode)
        for name,*values in rows(x,y,ref):
            print(mode,name,*(format(v,'.12g') for v in values))


if __name__=='__main__':
    report()
