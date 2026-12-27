"""Independent scalar heat, packing and shading checks at the reset."""
from math import exp,log,floor
from pathlib import Path
import numpy as np
from patch_reset import trace,load_model
from test_patch_normal import scalar,smooth


def air(rate):
    return (85*rate+11.6)/12.36


def solution(x,v):
    k = .23+.12*air(v)
    b = (12.36+1.93)/(85*(4186/306)*.025)
    if x>v:
        return [(-x,1.),(v-x,exp(-k)),(v-x-2,exp(-k-.23))]
    t = 1-x/v
    h = v/b*(1-exp(-b*t))
    delay = log(1+b*h/2)/b
    assert 0<=delay<1
    return [(-x,1.),(h,0.),(-2*(1-delay),0.)]


def code(z):
    h,r = z
    return [floor(.5+255*smooth(-h/1.25)),floor(.5+216.75*r*smooth(-h/1.6))]


def appearance(basis,a,b):
    def shade(i):
        raw = basis[i]
        slopes = raw[:,:2]*.14
        v = np.column_stack((slopes,np.ones(len(raw))))
        v /= np.sqrt((v*v).sum(axis=1))[:,None]
        return v,np.trunc((v+1)*127.5+.5),np.trunc(255*(.09+.42*i/255+.16*raw[:,2])+.5)
    u,m,r = shade(a)
    v,n,s = shade(b)
    angle = np.arctan2(np.linalg.norm(np.cross(u,v),axis=1),(u*v).sum(axis=1))
    return [abs(r-s).max(),abs(m-n).max(),np.degrees(angle.max())]


def check():
    rows = iter(Path(__file__).with_name('patch-reset.txt').read_text().splitlines())
    model = load_model()
    bases = [[scalar(model,mode,p) for p in (100,0,142,251)] for mode in ('neural','reference')]
    def compare(row,expected):
        np.testing.assert_allclose(list(map(float,row)),expected,atol=1e-9,rtol=0)
    for v in (.98,1.,1.02):
        tie = solution(1.,v)
        for n in (1,60):
            measured = trace(v,n)
            np.testing.assert_allclose(measured[:,-1],tie,atol=1e-12,rtol=0)
            line = next(rows).split()
            assert line[0]=='switch'
            compare(line[1:],[v,n,air(v),air(-2),tie[1][0],int(tie[1][0]<0),tie[1][1],*code(tie[-1])])
            for i in range(7):
                eps = 10**(-i-2)
                z = np.array([solution(x,v) for x in (1-eps,1+eps)]).transpose(1,0,2)
                np.testing.assert_allclose(measured[:,[i,i+7]],z,atol=1e-12,rtol=0)
                packed = np.array([[code(x) for x in pair] for pair in z])
                gap = abs(packed[:,0]-packed[:,1])
                assert (packed[-1,:,0]==255).all()
                report = [i+2,*gap.ravel(),*(z[1,:,0]<0),*z[1,:,1]]
                for group in bases:
                    report.extend(np.max([appearance(w,*packed[-1,:,1]) for w in group],axis=0))
                compare(next(rows).split(),report)
    assert not list(rows)


if __name__=='__main__':
    check()
