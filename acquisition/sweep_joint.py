"""Contrast variance under per-branch affine timing constraints."""
from fractions import Fraction as F
import numpy as np
import sweep_noise as noise
from sweep_repair import designs,weights,old

MIX = (F(0),F(1,4),F(1,3))


def coefficients(lam):
    k = noise.slopes()[2][1]
    return 1+(1+3*lam**2)*k,(1-3*lam)**2*k


def table(d):
    # axes: ratio, affected branch, dropped sweep, branch, sweep, lamp
    h = weights(d)-.25
    opposite = -np.outer(old.SIGNS,old.SIGNS)
    np.fill_diagonal(opposite,0)
    coeff = np.eye(4)[None]+np.array(MIX,float)[:,None,None]*opposite
    return .25+np.einsum('lab,drj->ladbrj',coeff,h)


def scores(data,d,w):
    images = (data[:,1:]-data[:,:1])[:,np.asarray(d),np.arange(4),:]
    diff = np.einsum('ladbrj,b,brji->ladji',w,old.SIGNS,images)
    return np.mean(diff*diff,axis=(-2,-1))


def report(check=None):
    params = [coefficients(l) for l in MIX]
    for l,(a,b) in zip(MIX,params):
        print('lambda',l,a,b)
    prepared = [(d,table(d)) for _,d in designs()]
    for mode in ('reference','neural'):
        for byte in (False,True):
            for scale in (1.,.5,.25):
                data = old.images(mode,byte,scale)
                values = np.array([scores(data,d,w) for d,w in prepared])
                avg = values.mean(axis=(0,2,3))
                peak = np.sqrt(values.max(axis=(0,2,3)))
                _,common,base = noise.intercepts(data)
                assert abs(avg[0]-float(base))<1e-18
                def expected(i,u):
                    a,b = params[i]
                    return avg[i]+float(a*u+b)*1e-8
                gaps = [expected(1,1)-expected(0,1),expected(2,0)-expected(0,0),
                        expected(2,0)-float(common)]
                if check:
                    check(data,values,avg,peak,gaps)
                print(mode,'byte' if byte else 'continuous',scale,
                      *(format(v,'.9g') for v in [*avg,*peak,*gaps]))


if __name__=='__main__':
    report()
