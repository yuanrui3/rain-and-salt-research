"""Joint displacement bound and an optional replay on six lamp records."""
import io
import itertools
import math
from pathlib import Path
import sys
import numpy as np
from geometry import certify, unit, smallest, EPS, RADII
from light_check import IDS, source, report


def center(x):
    return x-x.mean(0)


def op(x):
    return np.linalg.norm(x,ord=2)


def norm_check(rows):
    value = op(center(rows))
    gram = sum(np.outer(x-y,x-y) for x,y in itertools.combinations(rows,2))/len(rows)
    alternate = math.sqrt(max(0.,np.linalg.eigvalsh(gram)[-1]))
    assert abs(value-alternate)<1e-12
    return value


def bounds(points):
    _,s,old = certify(points)
    rays = unit(points)
    lengths = np.linalg.norm(points,axis=1)
    rho = lengths.min()/lengths
    slopes = norm_check(rho[:,None])+norm_check(rho[:,None]*rays)
    values = []
    for e in RADII:
        b = e*slopes + math.sqrt(5)*e*e/(4*(1-e))
        lower = max(0.,s-b)/(2*(1+e))
        values.append((lower,b))
    assert values[0][0] == old[0,1]
    return old[:,1],np.array(values)


def trials():
    lamps = np.array([[1.,1.,1.],[2,-1,0],[-.5,1,2],[-1,2,-2],[0,-1,1]])
    t = np.arange(5)*math.tau/5
    ring = np.column_stack((np.sin(t),np.cos(t),np.full(5,.6)))
    grid = unit(np.array([v for v in itertools.product((-1.,0.,1.),repeat=3) if any(v)]))
    count = 0
    for layout in (lamps,ring):
        _,base = bounds(layout)
        for scale in (1.,1e-4,1e4):
            points = layout*scale
            _,values = bounds(points)
            np.testing.assert_allclose(values,base,rtol=0,atol=1e-12)
            q = np.eye(5)-np.ones((5,5))/5
            u = unit(points)
            d = np.linalg.norm(points,axis=1)
            r = min(d)
            rho = r/d
            for e,(lower,b) in zip(RADII,values,strict=True):
                for z in e*grid:
                    a = points-r*z
                    g = np.linalg.norm(a,axis=1)/d
                    proj = u@z
                    eta = rho**2*(z@z-proj**2)/(g+1-rho*proj)
                    assert eta.min()>=-1e-13 and eta.max()<=e**2/(2*(1-e))+1e-13
                    assert np.max(abs(g-(1-rho*proj+eta)))<1e-12
                    lights = unit(a)
                    views = np.vstack((grid[::4],unit(-lights+[1e-6,0.,0.])))
                    for v in views:
                        sums = lights+v
                        mag = np.linalg.norm(sums,axis=1)
                        if min(mag)<1e-14:
                            continue
                        h = unit(sums)
                        left = q@((g*mag)[:,None]*h)
                        right = q@(u-np.outer(rho,z)+np.outer(g,v))
                        assert np.max(abs(left-right))<1e-12
                        assert op(left-q@u)<=b+1e-12 and smallest(h)+1e-12>=lower
                        count += 1
    print('PASS common displacement checks',count)


def compare(points):
    from contextlib import redirect_stdout
    text = io.StringIO()
    with redirect_stdout(text):
        report(IDS,points)
    previous = Path(__file__).with_name('geometry.txt').read_text().splitlines()[1:]
    current = text.getvalue().splitlines()
    assert len(previous)==len(current)==7 and current[0]==previous[0]
    for a,b in zip(current[1:],previous[1:],strict=True):
        x,y = a.split(),b.split()
        assert x[0]==y[0] and x[-1]==y[-1]
        np.testing.assert_allclose(list(map(float,x[1:-1])),list(map(float,y[1:-1])),
                                   rtol=0,atol=1.01e-10)
    print('excluded old0 new0 old1 new1 old5 new5')
    entries = []
    for k,key in enumerate(IDS):
        old,values = bounds(np.delete(points,k,axis=0))
        pairs = np.column_stack((old,values[:,0]))
        entries.append(pairs)
        print(key,*(f'{x:.10f}' for x in pairs.ravel()))
    print('radius positive_old positive_new lower tied higher')
    for e,block in zip(RADII,np.stack(entries,axis=1),strict=True):
        delta = block[:,1]-block[:,0]
        print(e,*(block>EPS).sum(axis=0),(delta < -EPS).sum(),
              (abs(delta)<=EPS).sum(),(delta>EPS).sum())


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    trials()
    if sys.argv[1:] == ['--source']:
        compare(source(sys.stdin.buffer.read(1800001)))
    elif sys.argv[1:]:
        raise SystemExit('use --source with the original specification on stdin')
