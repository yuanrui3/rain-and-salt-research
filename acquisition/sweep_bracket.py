"""Conditional calibration with four slot images and no central measurement."""
import numpy as np
import sweep_robust as robust
import sweep_transfer as transfer
from sweep_curvature import SIGNS


def box(slots):
    assert slots.shape==(4,4,4,16)
    x,y,z,w = slots.transpose(1,0,2,3)
    mean = (x+y+z+w)/4
    even = (x-y-z+w)/4
    odd = (-x+3*y-3*z+w)/20
    a = b = 0.
    for v,q in ((even,5/14),(odd,15/14)):
        h = 3*((5/6)**2+q*q)/13
        total = v.sum(axis=0)**2
        squares = (v*v).sum(axis=0)
        a += h*np.mean(2*total+squares)/4
        b += h*np.mean(squares-total)/2
    signed = SIGNS[:,None,None]
    coeff = (5/91)*signed*(signed*even).sum(axis=0)
    mid = (y+z)/2
    b += np.sum(coeff*(mid-mean))/64
    spread = np.sum(abs(coeff*(y-z)))/128
    return a,b-spread,b+spread


def curves(a,b):
    k = robust.K
    return np.array([[a+3*k,b,0.],[a+9*k,b-6*k,0.]])


def calibrate(slots):
    a,lo,hi = box(slots)
    endpoints = np.vstack([curves(a,b) for b in (lo,hi)])
    def bound(x):
        return transfer.regret(endpoints,x)
    left,right = 0.,1/3
    for _ in range(85):
        x = (2*left+right)/3
        y = (left+2*right)/3
        if bound(x)<bound(y):
            right = y
        else:
            left = x
    choice = (left+right)/2
    return choice,bound(choice)


def report(check=None):
    for mode in ('reference','neural'):
        for byte in (False,True):
            print(mode,'byte' if byte else 'continuous')
            counts = [0]*3
            for k in range(2,15):
                data = transfer.images(k,mode,byte)
                slots = data[:,1:].copy()
                choice,upper = calibrate(slots)
                a,lo,hi = box(slots)
                actual = robust.model(data)
                target = data[:,0]
                y,z = slots[:,1],slots[:,2]
                outside = np.count_nonzero((target<np.minimum(y,z)-1e-12)|
                                           (target>np.maximum(y,z)+1e-12))
                b = actual[0,1]
                risk = transfer.regret(actual,choice)
                fixed = transfer.regret(actual,robust.FIXED)
                if check:
                    check(data,choice,upper,risk,fixed)
                if k!=8:
                    counts[0 if risk<fixed-1e-16 else 2 if risk>fixed+1e-16 else 1] += 1
                print(k,outside,int(b<lo-1e-17 or b>hi+1e-17),int(risk>upper+1e-17),
                      *(format(v,'.9g') for v in (choice,upper,risk,fixed)))
            print('win-tie-loss',*counts)


if __name__=='__main__':
    report()
