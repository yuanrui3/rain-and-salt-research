"""Verify the endpoint weighting note using exact counts and invented errors."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path


def counts(n,one):
    # For fixed i and displacement k, there are n-|k| choices for y.
    return [sum(n-abs(k) for k in range(-i,n-i) if not one or abs(k)==1)
            for i in range(n)]


def distribution(freq):
    return [F(k,sum(freq)) for k in freq]


def bound(p,q):
    r = [b/a for a,b in zip(p,q,strict=True)]
    return max(r)/min(r)


def run():
    note = Path(__file__).with_name('Weights.md').read_text()
    for n in [*range(2,10),218]:
        for one in (True,False):
            f = counts(n,one)
            if one:
                assert f==[(n-1)*(1+(0<i<n-1)) for i in range(n)]
            else:
                assert f==[n*(n+1)//2+i*(n-1-i) for i in range(n)]
            if n<10:
                totals = [[0]*n for _ in range(4)]
                for row in product(range(n),repeat=4):
                    x,y,u,v = row
                    if x+v==y+u and (not one or abs(u-x)==1):
                        for j,code in enumerate(row):
                            totals[j][code] += 1
                assert totals==[f]*4
            else:
                shown = [f[0],f[1],f[108],f[217],sum(f)]
                assert ' | '.join(f'{x:,}' for x in shown) in note
    p,q = [distribution(counts(218,b)) for b in (False,True)]
    assert bound(p,q)==bound(q,p)==F(15914,8029)
    assert '15,914/8,029' in note
    assert (q[1]/p[1])/(q[0]/p[0])==bound(p,q)
    for law,win in zip(([F(1,218)]*218,p,q),'BBA',strict=True):
        a,b = law[0]/400,law[108]/625
        assert (a<b)==(win=='A') and a!=b
        assert f'| {float(a*10**6):.4f} | {float(b*10**6):.4f} | {win} |' in note
    for population,expected in [([(0,1,2,3),(1,0,3,2),(2,3,0,1),(3,2,1,0)],F(16,10000)),
                                ([(i,)*4 for i in range(4)],F(0))]:
        assert all(sorted(column)==list(range(4)) for column in zip(*population))
        assert all(x+v==y+u for x,y,u,v in population)
        assert sum(F(v*v-u*u-y*y+x*x,100)**2 for x,y,u,v in population)/4==expected
    # Rational unit rotations. Form the normals directly, without evaluating angles.
    for k in (4,10,100,10000):
        c,s = F(k*k-1,k*k+1),F(2*k,k*k+1)
        assert c*c+s*s==1 and 4*c*c>3
        x,z = 0,1
        distance = [F(0)]
        for _ in range(3):
            x,z = c*x+s*z,c*z-s*x
            assert x*x+z*z==1
            distance.append(x*x+(z-1)**2)
        gap = (distance[0]+distance[3])/2-distance[2]
        assert gap==(1-c)*(4*c*c-3)>0
    print('PASS exact counts, reweighting, equal marginals and unit rotations')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
