"""Verify the noisy-reference construction without any captured samples."""
from fractions import Fraction as F
from math import cos, exp, pi, radians, sin
from pathlib import Path
from random import Random

from phase import critical
from raw_reference import Reading, decide, diagonal, gap


def exact_witnesses():
    # For f=1/2000 the two feasible quotient sets are inside disks
    # with radii 1+f*(t+1)/(1-f). Even the larger radius is below 1.022.
    f = F(1,2000)
    assert 41**2+F(9,5)**2<42**2
    assert 4*(1+f*43/(1-f))**2<1+F(9,5)**2
    # At f=1/1000 the midpoint and both radial perturbations are in both
    # sets. Compare squared distances against a rational lower bound.
    for scale in (F(9999,10000),F(1),F(10001,10000)):
        x,y = scale*F(81,2),scale*F(9,10)
        assert x>40
        for u,v in ((40,0),(41,F(9,5))):
            assert (x-u)**2+(y-v)**2<(1+40*F(1,1000))**2


def signs():
    for f,want in [(0,'increase'),(.0005,'increase'),(.001,'tie possible')]:
        a,b = Reading(40,1,1,f),Reading(41+1.8j,1,1,f)
        assert decide(a,b,0)==want and decide(a,b,pi)=='tie possible'
        assert decide(b,a,0)==('decrease' if want=='increase' else want)
        if f==0:
            assert abs(gap(a,b)-diagonal(a,b)-4*critical())<1e-12
            assert decide(a,b,4*critical())=='boundary'
            assert decide(a,b,4*radians(.02))=='increase'
            assert decide(a,b,4*radians(.025))=='tie possible'
        if f==.001:
            for scale in (.9999,1,1.0001):
                q = scale*(40.5+.9j)
                assert a.permits(q) and b.permits(q)
    a,b = Reading(1,1,0,0),Reading(-1,1,0,0)
    assert decide(a,b,0)=='inconsistent'
    assert decide(a,b,pi)=='boundary'
    assert decide(a,a,.5)=='tie possible'
    assert decide(a,Reading(2,1,0,0),.5)=='increase'
    for invalid in ((0,1,0,0),(1,1,.8,.8),(1,1,-.1,0),(1,.1,.01,.1)):
        try:
            Reading(*invalid)
        except ValueError:
            continue
        raise AssertionError('invalid disk accepted')


def geometry():
    # Evaluate the raw disk separation directly at both phase boundaries,
    # then on either side. Compare the scalar maximum against a dense grid.
    rng = Random(72)
    count = 0
    def sample():
        t,r = rng.uniform(.5,2),rng.uniform(.5,2)
        u,v = rng.uniform(-pi,pi),rng.uniform(-pi,pi)
        return Reading(t*complex(cos(u),sin(u)),r*complex(cos(v),sin(v)),
                       rng.uniform(.1,.5)*t,rng.uniform(.1,.5)*r)
    for _ in range(100):
        a,b = sample(),sample()
        phase = a.target/a.reference
        phase /= abs(phase)
        l,h = a.interval()
        for j in range(1,10):
            x = l+(h-l)*j/10
            w = a.width(x)
            for side in (-1,1):
                def q(angle):
                    return exp(x)*phase*complex(cos(angle),side*sin(angle))
                assert abs(abs(a.target-q(w)*a.reference)-a.e-exp(x)*a.f)<1e-12
                assert a.permits(q(w-1e-5)) and not a.permits(q(w+1e-5))
        c,d = b.interval()
        peak = diagonal(a,b)
        if max(l,c)>min(h,d):
            assert peak is None
            continue
        count += 1
        start,end = max(l,c),min(h,d)
        grid = [start+(end-start)*i/1000 for i in range(1,1000)]+[start,end]
        candidate = max(a.width(x)+b.width(x) for x in grid)
        assert -1e-12<=peak-candidate<1e-4
    assert count>0


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    exact_witnesses()
    signs()
    geometry()
    here = Path(__file__).resolve().parent
    if (here.parent/'SUPPLEMENT.md').is_file():
        article = (here.parent/'SUPPLEMENT.md').read_text()
    else:
        article = (here.parent/'Supplement.md').read_text()
    proof = (here/'RawReference.md').read_text()
    assert '0.05% preserve the increase' in article and '0.1% both signs and a tie' in article
    assert '0.05%.' in proof and '0.1%.' in proof and '1.0001' in proof
    print('Raw disks, exact witnesses, prior threshold and 100 constructed geometry checks passed')
