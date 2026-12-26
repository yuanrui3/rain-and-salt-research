"""Check the link to probability scoring without using a simulated trace."""
from math import hypot,dist
from itertools import product
from cap_mean import orientation

a,b = (1.,0.,0.),(0.,1.,0.)
grid = [j/20 for j in range(21)]
for q in grid:
    w = orientation(a,b,q,2.)
    for vector,prob in [(a,q),(b,1-q)]:
        assert abs(dist(w,vector)**2-(2-2*prob/hypot(q,1-q)))<1e-14

flats = 0
for p,q in product(grid,repeat=2):
    for cap in (.8,1.,2.):
        def pair(t):
            w = orientation(a,b,t,cap)
            return dist(a,w)**2,dist(b,w)**2
        x,y = pair(q)
        u,v = pair(p)
        fp = -(p*u+(1-p)*v)
        fq = -(q*x+(1-q)*y)
        regret = p*x+(1-p)*y+fp
        assert regret>=-1e-14
        assert abs(regret-(fp-fq-(p-q)*(y-x)))<1e-14
        if p!=q and abs(regret)<1e-14:
            assert cap<2 and abs(x-u)+abs(y-v)<1e-13
            flats += 1
assert flats>0
print('PASS spherical score, binary regret and',flats,'distinct equal-loss reports')
