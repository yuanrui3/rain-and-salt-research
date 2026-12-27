"""Follow equality through the byte interface on paired synthetic schedules."""
from fractions import Fraction
from math import floor
from unittest.mock import patch
import numpy as np
import rounding_terms as rt

s = rt.prior.s
m = s.measure


def pack(q):
    def ease(x):
        u = min(1.,max(0.,x))
        return u*u*(3-2*u)
    def one(row):
        h,r = map(float,row)
        return floor(255*ease(-h/1.25)+.5),floor(255*.85*r*ease(-h/1.6)+.5)
    return np.array([[one(row) for row in sample] for sample in q])


def exact(sample):
    for vals in zip(*(cell.ravel() for cell in sample),strict=True):
        a,b,c,d = (Fraction(float(v)) for v in vals)
        if (c-a)!=(d-b):
            return False
    return True


def chain(code,x):
    inputs = (code[:,:2]!=code[:,2:]).sum(axis=1)
    diff = (x[:,:2]!=x[:,2:]).any(axis=(2,3)).sum(axis=1)
    delta = (x[:,2]-x[:,3])-(x[:,0]-x[:,1])
    equal = np.array([exact(sample) for sample in x])
    floating = (delta==0).all(axis=(1,2))
    unresolved = np.sqrt((delta**2).sum(axis=2).mean(axis=1))<=s.mix.TOL
    flags = np.column_stack(((inputs==0).all(axis=1),diff==0,equal,unresolved))
    assert not np.any(flags[:,:-1]&~flags[:,1:])
    return inputs,diff,flags,floating!=equal


def report():
    capture = m.measure()
    with patch.object(m,'measure',return_value=capture):
        keep = np.array([y[0] for y in s.ident.decisions()])
    assert keep.sum()==1
    ref,rc,_,cases = capture
    assert np.array_equal(pack(ref)[...,0],rc)
    for arm in ('main','both'):
        q,pc,frost,views = cases[arm]
        codes = pack(q)
        assert np.array_equal(codes[...,0],pc)
        assert np.array_equal(codes[...,1]/255.,frost)
        for mode,source in s.ident.CONFIGS:
            actual = codes.copy()
            if source=='reference':
                actual[...,0] = rc
            field,gate = views[mode,source]
            replay,g = m.render(actual[...,1]/255.,actual[...,0].astype(np.uint8),mode)
            assert np.array_equal(replay,field) and np.array_equal(g,gate)
            for name,col in rt.CHANNELS:
                inp,diff,flags,mismatch = chain(actual,field[...,col])
                print(arm,mode,source,name,*inp[keep][0],diff[keep][0],
                      *flags[keep][0,2:].astype(int),*flags.sum(axis=0),mismatch.sum())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
