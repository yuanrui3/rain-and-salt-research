"""Conservative five-lamp separation under independent bounded relative errors."""
from fractions import Fraction as Q
from pathlib import Path
import runpy
import numpy as np
from ring_pair import root

CUTS = [Q(21,2),12,16,24,32,48]


def upper(low,high):
    # Round the maximum absolute slope upward and sqrt(10) downward.
    t = root(Q(1,99))[1]
    denom = root(Q(10))[0]
    assert 3+t<denom
    def term(a):
        u = (3+a)/denom
        power = u**low.numerator if low.denominator==1 else root(u**21)[1]
        assert low.denominator==1 or low==Q(21,2)
        return (4+3*a)*power/5
    c = (term(t)+term(-t))/2
    k = Q(99,100)**(high//2)
    assert high%2==0 and 0<c<Q(4,5)
    return (Q(6,25)+k*c/2)/(Q(3,10)+k/2)


def lower():
    return (Q(6,25)+Q(2,5)*Q(9,10)**2)/Q(4,5)


def sample(shader,lo,hi,limit,first):
    grid = np.array([(i/100,j*np.pi/36,float(p)) for i in range(11)
                     for j in range(10) for p in (lo,(lo+hi)/2,hi)])
    d,angle,p = grid.T
    n = np.stack((d*np.cos(angle),d*np.sin(angle),np.sqrt(1-d*d)),axis=1)
    lamps = np.array([[3,0,4],[-3,0,4],[0,3,4],[0,-3,4],[0,0,5]])/5
    half = lamps+lamps[-1]
    half /= np.linalg.norm(half,axis=1,keepdims=True)
    beam = n@lamps.T
    response = beam*(.3+.5*np.exp(p[:,None]*np.log(n@half.T)))
    raw = shader(np.column_stack([n,np.sqrt(2/(2+p))]))
    np.testing.assert_allclose(raw,response[:,:4],atol=1e-11,rtol=0)
    z = n[:,2]
    vertical = z*(.3+.5*z**p)
    np.testing.assert_allclose(vertical,response[:,4],atol=1e-11,rtol=0)
    ratio = raw.mean(axis=1)/vertical
    margin = float(limit)-ratio if first else ratio-float(limit)
    assert margin.min()>=-1e-11
    for gain in (.4,1.,3.):
        for e in (0,.01,.02,.05):
            for delta in (-e,e):
                seen = response*gain*(1+np.array([delta]*4+[-delta]))
                actual = seen[:,:4].mean(axis=1)/seen[:,4]
                np.testing.assert_allclose(actual,ratio*((1+delta)/(1-delta)),atol=1e-11,rtol=0)
    return len(ratio)


def report(shader):
    bounds = []
    total = 0
    for a,b in zip(CUTS,CUTS[1:]):
        u = upper(a,b)
        total += sample(shader,a,b,u,True)
        bounds.append(u)
        print('slab',a,b,'upper %.12f'%float(u))
    high,low = max(bounds),lower()
    total += sample(shader,Q(9,8),Q(32,9),low,False)
    print('grid rows',total)
    print('upper %.12f lower %.12f gap %.12f'%tuple(map(float,(high,low,low-high))))
    if low>high:
        s = root(low/high)[0]
        safe = (s-1)/(s+1)
        print('threshold lower %.12f'%float(safe))
    for pct in (1,2,5):
        f = Q(100+pct,100-pct)
        gap = low/f-high*f
        print('percent',pct,'certified',gap>0,'gap %.12f'%float(gap))


if __name__=='__main__':
    report(runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade'])
