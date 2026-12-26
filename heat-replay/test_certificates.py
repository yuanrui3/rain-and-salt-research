"""Cross-check delay factorization with direct inverse-time series."""
from fractions import Fraction as Q
from bounds import bracket_map
from intervals import exponential,orders
from itertools import product


for a,b in ((Q(1,3),Q(1,2)),(Q(7,8),Q(3,8))):
    mapped = bracket_map(a,b,28,28)
    for t,d,j in product((10,100,3600,7200),(1,2,5,7),(2,7,60)):
        delay = Q(t*d,8)
        uncertainty = Q(1,10**j)
        ds = (delay-uncertainty,delay+uncertainty)
        l,h = mapped(t,ds)
        for z in ds:
            lo,hi = exponential(b*(t-z)/3600,45)
            assert l<=a*(lo-1)/b<=a*(hi-1)/b<=h
        assert h-l<=2*a*uncertainty*3/3600+Q(1,10**26)

# A safe center can still have an enclosure that straddles an edge.
for levels in (1,3,5,256):
    for i in range(2*levels+1):
        edge = Q(i,2*levels)
        for dx in (Q(-1,10**20),Q(0),Q(1,10**20)):
            interval = min(edge,edge+dx),max(edge,edge+dx)
            try:
                orders([interval],levels)
            except ArithmeticError:
                continue
            raise AssertionError('Endpoint contact was not rejected')
print('96 inverse-time comparisons and every invented edge contact passed')
