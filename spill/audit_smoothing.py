"""Post hoc check at two fixed witnesses, with rational replay of both frost paths."""
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

from audit_hinge import reconstruct

WIDTH = F(1,10000)
A,B = F(18,100),F(66,100)
BOUND = (B-A)*WIDTH


def exceeds(x,y,d):
    """Strict sqrt(x) - sqrt(y) > d using rational comparisons only."""
    assert min(x,y,d)>=0
    slack = x-y-d*d
    return slack>0 and slack*slack>4*d*d*y


def ramp(x):
    if x<=-WIDTH:
        return F(0)
    if x>=WIDTH:
        return x
    return (x+WIDTH)**2/(4*WIDTH)


def replay(data,t):
    sharp = soft = F(0)
    active = 0
    f,_,m = data
    assert f.shape==m.shape==(164,4)
    for row,weights in zip(f,m,strict=True):
        y,z = [],[]
        for val,weight in zip(row,weights,strict=True):
            u,w = F(float(val)),F(float(weight))
            assert 0<=u<=1 and 0<=w<=1
            y.append(F(9,100)+w*(A*u+(B-A)*max(0,u-t)))
            z.append(F(9,100)+w*(A*u+(B-A)*ramp(u-t)))
            assert 0<=z[-1]-y[-1]<=BOUND/4
            active += int(z[-1]!=y[-1])
        raw = (y[2]-y[0])-(y[3]-y[1])
        changed = (z[2]-z[0])-(z[3]-z[1])
        assert abs(raw-changed)<=BOUND/2
        sharp += raw**2
        soft += changed**2
    return sharp/len(f),soft/len(f),active


def check(inputs,lines):
    # Recover the original full-precision examples with the projection audit.
    # Use those same two parameters in both paths. No search on smoothed scores.
    _,records = reconstruct(inputs,'all',0,0)
    assert BOUND==F(48,10**6)
    for j,(gap,k,t) in enumerate(records['either'][2]):
        row = lines[18+j].split()
        assert row[:4]==['all','continuous','either',('min','max')[j]]
        assert k==B/A-1 and WIDTH<t<1-WIDTH
        assert abs(t-F(row[6]))<F(1,10**14)
        for path in (0,1):
            x,smx,n = replay(inputs['main'][path],t)
            y,smy,m = replay(inputs['both'][path],t)
            assert n+m>0
            if path==0:
                assert y-x==gap*A*A
            assert abs(sqrt(y)-sqrt(x)-float(row[-1]))<1e-12
            if j==0:
                assert exceeds(x,y,BOUND) and smx>smy
            else:
                assert exceeds(y,x,BOUND) and smy>smx


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from ranking_inputs import recover
    for x,y,d in ((3,1,2),(7,3,4),(4,0,4),(0,0,0)):
        assert not exceeds(F(x*x),F(y*y),F(d))
        assert exceeds(F(x*x)+F(1,10**35),F(y*y),F(d))
        assert not exceeds(F(y*y),F(x*x),F(d))
    assert ramp(-WIDTH)==0 and ramp(WIDTH)==WIDTH and ramp(0)==WIDTH/4
    check(recover(),Path(__file__).with_name('hinge.txt').read_text().splitlines())
    print('Both smooth witnesses retain their signs on both arithmetic paths')
