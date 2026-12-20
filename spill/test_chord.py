"""Independent corner optimization and rational unit-normal inequalities."""
from fractions import Fraction as F
from itertools import combinations,product

from chord import product_bound,limits,CAP


def corners(t,D,rough):
    # Lines p=+/-1.5, q=+/-1.5 and p-q=+/-D*t.
    walls = [(s*a,s*b,v) for a,b,v in ((1,0,F(3,2)),(0,1,F(3,2)),(1,-1,D*t))
             for s in (-1,1)]
    best = 0
    for (a,b,c),(x,y,z) in combinations(walls,2):
        det = a*y-x*b
        if not det:
            continue
        p,q = (c*y-b*z)/det,(a*z-c*x)/det
        if any(j*p+k*q>rhs for j,k,rhs in walls):
            continue
        gap = p-(1-t)*q
        best = max(best,abs((42*t+16*gap)/100 if rough else gap))
    return best


def check_products():
    # At zero derivative both endpoints must share the correction.
    assert corners(F(1,2),F(0),False)==F(3,4)
    assert corners(F(1,2),F(0),True)==F(33,100)
    # Full separation at the clamp is feasible when D*t reaches 3.
    assert corners(F(1,2),F(6),False)==F(9,4)
    assert corners(F(1,2),F(6),True)==F(57,100)
    for d,D,rough in product((F(0),F(1,7),F(1,2)),map(F,(0,1,3,6,7,12,21,100)),(False,True)):
        bound = product_bound(d,D,rough)
        t = min(d,F(3)/D) if D else d
        candidates = {d*k/8 for k in range(9)}|{t}
        assert max(corners(v,D,rough) for v in candidates)==bound


def check_transition():
    # Rational inputs immediately to both sides of each saturation transition.
    for D in (F(7),F(12),F(100)):
        cut = 3/D
        step = F(1,1000)
        left,center,right = cut-step,cut,cut+step
        assert corners(left,D,False)<corners(center,D,False)
        assert corners(right,D,False)<corners(center,D,False)
        assert product_bound(right,D)==corners(center,D,False)
        assert corners(right,D,True)>corners(center,D,True)
        assert product_bound(right,D,True)==corners(right,D,True)


def check_normals():
    grid = list(product([F(n,100) for n in (-21,-6,0,6,21)],repeat=2))
    for (x,y),(u,v) in product(grid,repeat=2):
        dot = 1+x*u+y*v
        den = (1+x*x+y*y)*(1+u*u+v*v)
        distance = (x-u)**2+(y-v)**2
        bound = 4*distance/(4+distance)
        # Exact chord squared is 2-2*dot/sqrt(den). Both sides below are nonnegative.
        assert dot>0 and 0<=bound<=CAP<2
        assert 4*dot**2>=(2-bound)**2*den
        if (x,y)==(-u,-v) or (x,y)==(u,v):
            assert 4*dot**2==(2-bound)**2*den
        if distance:
            assert bound<distance
    assert limits(F(1,2),(F(0),)*3)['normal_linear']>limits(F(1,2),(F(0),)*3)['normal_chord']


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check_products()
    check_transition()
    check_normals()
    print('48 clamped products and 625 rational slope pairs checked')
