"""Constructed target changes. No study data."""
from fractions import Fraction as F
from itertools import product
from math import sqrt,dist
from random import Random
from target_radius import radii,display,interval,report


def vectors():
    # Two sites and two schedules. Move both sites toward the worse path's
    # schedule mean. Measure the resulting losses directly.
    rng = Random(431)
    count = 0
    for _ in range(1000):
        def point():
            return tuple(rng.uniform(-1,1) for _ in range(3))
        def sample(scale):
            return [[tuple(scale*t for t in p) for p in (point(),point())] for _ in range(2)]
        A = sample(0.25)
        B = sample(1.)
        if _%2==0:
            B[1] = [tuple(.9*x+.1*y for x,y in zip(p,q)) for p,q in zip(*B)]
        T = [point(),point()]
        def error(path,target):
            return sum(dist(p,target[i]) for row in path for i,p in enumerate(row))/4
        a,b = error(A,T),error(B,T)
        d = sqrt(sum(dist(p,q)**2 for p,q in zip(*B))/2)
        bounds = radii((a,a),(b,b),d)
        if bounds is None:
            continue
        count += 1
        safe,_,upper = bounds
        M = [[(x+y)/2 for x,y in zip(p,q)] for p,q in zip(*B)]
        for factor,radius,wins in [(upper/b,upper,False),(.99*safe/b,.99*safe,True)]:
            target = [[(1-factor)*x+factor*y for x,y in zip(p,q)] for p,q in zip(T,M)]
            assert sum(dist(p,q) for p,q in zip(T,target))/2<=radius+1e-12
            if wins:
                assert error(A,target)<error(B,target)
            else:
                assert error(A,target)>=error(B,target)-1e-12
    return count


def check():
    # One site, two schedules, arbitrary reference at zero by translation.
    verified = vectors()
    assert verified>100
    n = 0
    for x,y,u,v in product(range(-4,5),repeat=4):
        def loss(p,q,t):
            return (abs(p-t)+abs(q-t))/2
        a,b = loss(x,y,F(0)),loss(u,v,F(0))
        d = abs(v-u)
        result = radii((a,a),(b,b),d)
        if b-a<=d:
            assert result is None
            continue
        n += 1
        safe,end,upper = result
        assert 2*end==safe and upper<b
        t = upper*(u+v)/(2*b)
        assert abs(t)<=upper and loss(u,v,t)<=loss(x,y,t)
        for q in (safe,-safe):
            assert loss(x,y,q)<=loss(u,v,q)
            assert loss(x,y,q*F(99,100))<loss(u,v,q*F(99,100))
    # Identical losses 0.1 and 0.3, with tie distances 0.1 and 0.2.
    # Realize any of these contrasts with positive-z unit normals.
    def branch(r):
        h = float(r)/2
        z = sqrt(1-h*h)
        return ((h,0,z),(-h,0,z))
    def contrast(pair):
        return tuple(a-b for a,b in zip(*pair))
    for sign in (-1,1):
        p,q = F(sign,10),F(3,10)
        tie = (p+q)/2
        assert tie==(F(1,10) if sign<0 else F(1,5))
        for t in (F(0),tie,tie+F(1,100)):
            for r in (p,q,t):
                assert all(abs(dist(x,(0,0,0))-1)<1e-14 for x in branch(r))
                assert 0<=F(1,2)+r/2<=1 and 0<=F(1,2)-r/2<=1
            diff = dist(contrast(branch(p)),contrast(branch(t)))-dist(contrast(branch(q)),contrast(branch(t)))
            assert abs(diff-float(abs(p-t)-abs(q-t)))<1e-14
            assert diff<0 if t==0 else abs(diff)<1e-14 if t==tie else diff>0
    for x,y in product(range(-3,4),repeat=2):
        assert abs(x-y)<=abs(x)+abs(y)
        if x==-y:
            assert abs(x-y)==2*abs(x)
        if x==y:
            assert abs(x-y)==0
    assert display(F(1,3),False)=='333333.333' and display(F(1,3),True)=='333333.334'
    assert interval('0.00000000000000e+00')[0]==0
    rows = [f'errors 10 3600 {ch} {p} 0 0 {k}.000 {k}.000 0.000'
            for ch in ('rough','normal') for k,p in enumerate(('CC','CF','FC'))]
    assert len(list(report('\n'.join(rows))))==7
    for broken in (rows[1:],rows+rows[:1],[*rows[:-1],rows[-1]+'1'],
                   [*rows[:-1],rows[-1].replace('2.000','3.000',1)]):
        try:
            list(report('\n'.join(broken)))
        except ValueError:
            continue
        raise AssertionError('invalid archive accepted')
    print('PASS',verified,'certified two-site vector changes out of 1000')
    print('PASS 6561 schedule arrays,',n,'certified, vector witnesses and input checks')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
