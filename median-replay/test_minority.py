from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from minority import Ambiguous,integrals,records

edges = [Q(0),Q(1,4),Q(1)]
samples = [Q(2*i+1,64) for i in range(32)]
table = records(edges)
count = 0
for ks in product(((0,),(1,),(0,1)),repeat=2):
    for a,b in product((1,2,3,5,6,7),(9,11,15,19,21,23,27,31)):
        cuts = [(Q(v,32),Q(v,32)) for v in (a,b)]
        steps = [[(k,0,1) for k in ks[0]],
                 [(k,int(k in ks[0]),int(k in ks[0])+1) for k in ks[1]]]
        actual,ambient,choices = integrals(edges,cuts,steps,2)
        def value(h,k):
            return sum(k in keys and h>x[0] for x,keys in zip(cuts,ks,strict=True))
        exact = defaultdict(Q)
        free = Q(0)
        for i,(end,mid) in enumerate(table):
            block = [x for x in samples if edges[i]<x<end]
            for k in (0,1):
                average = Q(sum(value(h,k) for h in block),len(block))
                for h in block:
                    u,v = value(h,k),value(mid,k)
                    if u!=v:
                        exact[u,v] += Q(1,32)
                    free += (u-average)**2/32
                if (i,k) in choices:
                    assert choices[i,k]==int(value(mid,k)==value(edges[i],k))
        assert exact==actual and free==sum(ambient.values())
        count += 1

for lo,hi in [(3,4),(4,4),(4,5),(3,5)]:
    try:
        integrals(edges,[(Q(lo,32),Q(hi,32))],[[(1,0,1)]],2)
    except Ambiguous as e:
        assert e.args[0][:2]==(0,1)
        continue
    raise AssertionError('Uncertain median accepted')
for cuts,steps in [
    ([(Q(1,32),Q(1,32)),(Q(3,32),Q(3,32))],[[(0,0,1)],[(0,1,2)]]),
    ([(Q(1,4),Q(1,4))],[[(0,0,1)]]),
    ([(Q(1,32),Q(1,32))],[[(1,1,1)]])]:
    try:
        integrals(edges,cuts,steps,2)
    except ValueError:
        continue
    raise AssertionError('Invalid switch accepted')
try:
    integrals(edges,[(Q(1,8),Q(1,8))],[[(1,0,1),(0,0,1)]],2)
except Ambiguous as exc:
    assert exc.args[0][:2]==(0,0)
else:
    raise AssertionError('Simultaneous ambiguous switch accepted')
print('PASS',count,'exact integrations, five ambiguities and three invalid histories')
