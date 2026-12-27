"""Check distances from piecewise-linear breakpoints and adversarial errors."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import combinations_with_replacement,combinations,product
from yield_precision import distance,closest,stable


def answer(x,t,c):
    return min(c,sum(max(0,v-t) for v in x))


def knots(x,p,c):
    cuts = set(range(p+1))
    for j in range(p):
        y,z = answer(x,j,c+sum(x)),answer(x,j+1,c+sum(x))
        if y>=c>z:
            cuts.add(j+Q(y-c,y-z))
    return cuts


def gap(a,b,p,c):
    cuts = knots(a,p,c)|knots(b,p,c)
    return max(abs(answer(a,t,c)-answer(b,t,c)) for t in cuts)


def reject(f):
    try:
        f()
    except ValueError:
        return
    raise AssertionError('Unsafe reader accepted')


pairs = domains = runs = 0
for n,p in product(range(1,5),range(1,5)):
    words = list(combinations_with_replacement(range(p+1),n))
    for c in range(1,n*p+2):
        expected = distance(n,p,c)
        observed = None
        for a,b in combinations(words,2):
            d = gap(a,b,p,c)
            pairs += 1
            if d>0 and (observed is None or d<observed):
                observed = d
        assert observed==expected
        a,b = closest(n,p,c)
        assert gap(a,b,p,c)==expected
        for t in knots(a,p,c)|knots(b,p,c):
            left,right = answer(a,t,c),answer(b,t,c)
            midpoint = Q(left+right,2)
            assert max(abs(midpoint-left),abs(midpoint-right))<=expected/2
        reject(lambda:stable(n,p,c,expected/2,lambda t:0))
        domains += 1
        radius = expected*Q(499,1000)
        for x in words:
            for sign in (-1,1):
                pos = []
                def noisy(t):
                    pos.append(t)
                    return answer(x,t,c)+sign*radius*(1 if t%2==0 else -1)
                y = stable(n,p,c,radius,noisy)
                assert len(pos)<=p+2
                for t in knots(x,p,c)|{Q(3,7),Q(5,6)}:
                    assert y(t)==answer(x,t,c)
                runs += 1
assert distance(32,255,64)==Q(1,32)
assert distance(32,255,80000)==1
assert stable(0,10,1,2,None)(3)==0
reject(lambda:stable(4,3,2,Q(1,32),lambda t:Q(1,2)))
reject(lambda:stable(4,3,2,Q(1,32),lambda t:Q(1,3)))
print('PASS',domains,'domains,',pairs,'pair distances and',runs,'near-limit noisy reconstructions')


from yield_precision import whole
calls = 0
for n,p in product(range(1,5),range(1,5)):
    for c in range(1,n*p+2):
        for x in combinations_with_replacement(range(p+1),n):
            probes = []
            def rounded(t):
                probes.append(t)
                v = answer(x,t,c)
                assert (2*v)%2!=1
                return round(v)
            evaluate = whole(n,p,c,rounded)
            assert probes[:p+1]==list(range(p+1))
            assert len(probes)<=p+1+(n-1).bit_length()
            for t in knots(x,p,c)|{Q(4,5)}:
                assert evaluate(t)==answer(x,t,c)
            calls += 1
paths = set()
for k in range(1,33):
    x = (64,)+(1,)*(k-1)+(0,)*(32-k)
    observations = []
    def rounded(t):
        v = answer(x,t,64)
        assert 2*v%2!=1
        observations.append(round(v))
        return round(v)
    y = whole(32,255,64,rounded)
    assert observations[:256]==[max(64-i,0) for i in range(256)]
    assert set(observations[256:])<={63,64} and len(observations)==261
    paths.add(tuple(observations[256:]))
    assert y(Q(31,32))==63+Q(k,32)
assert len(paths)==32
print('PASS',calls,'rounded replay cases and all 32 branches of the five-query decision tree')


from yield_precision import least_grid,switches
from math import floor


def half_up(t):
    return floor(t+Q(1,2))


for n in range(2,43):
    works = []
    # Integer inequality at the first grid point reaching the half-unit.
    for q in range(1,2*n*(n-1)+1):
        bins = switches(n,q)
        for k,b in enumerate(bins,1):
            assert 2*k*(b-1)<q<=2*k*b
        works.append(len(set(bins))==n)
    assert works.index(True)+1==least_grid(n)
    assert len(works)-works[::-1].index(False)==2*(n-1)**2
assert least_grid(32)==1405 and least_grid(1)==1
doc = Path(__file__).with_name('YieldPrecision.md').read_text()
for q,distinct in [(32,7),(256,19),(1024,30),(1404,31),(1405,32),
                   (1408,32),(1409,31),(1922,31),(1923,32),(2048,32)]:
    assert doc.count(f'| {q:,} | {distinct} |')==1
    # Evaluate every point of each of the 32 candidate whole-readout curves.
    observed = {tuple(int(2*k*i>=q) for i in range(q+1)) for k in range(1,33)}
    assert len(observed)==len(set(switches(32,q)))==distinct
    if distinct!=32:
        reject(lambda:whole(32,255,64,lambda t:0,grid=q))
        continue
    for k in range(1,33):
        x = (64,)+(1,)*(k-1)+(0,)*(32-k)
        calls = []
        def measured(t):
            calls.append(t)
            assert (t*q)%1==0
            return half_up(answer(x,t,64))
        response = whole(32,255,64,measured,grid=q)
        assert response(Q(31,32))==63+Q(k,32)
        assert len(calls)==261
print('PASS first and last grid transitions through 42 ticks, ten complete grids and 128 adaptive decodes')
