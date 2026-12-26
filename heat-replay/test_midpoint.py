from fractions import Fraction as Q
from itertools import product
from midpoint import losses

# Independent classification on equal-width atoms of a rational lattice.
def brute(rows):
    truth = [tuple(sum(k<x for k in cuts) for cuts in rows)
             for x in (Q(2*i+1,2) for i in range(8))]
    center = tuple(sum(k<4 for k in cuts) for cuts in rows)
    def cost(pred):
        return sum(x!=y for row in truth for x,y in zip(row,pred,strict=True))
    return cost(center),min(map(cost,product(*(range(len(c)+1) for c in rows))))


options = [()]+[(k,) for k in range(1,8)]+[(2,5),(3,5),(1,4,7)]
for rows in product(options,repeat=2):
    got = losses(0,8,rows)
    assert got==brute(rows)
    if all(len(c)<=1 for c in rows):
        simple = sum(min(k,8-k) for row in rows for k in row)
        assert got==(simple,simple)
assert losses(0,1,[[Q(49,100),Q(51,100)]])==(Q(98,100),Q(51,100))
assert losses(-3,1,[[],[-1],[-1]])==(4,4)
for bad in ([0],[8],[3,3],[4,3]):
    try:
        losses(0,8,[bad])
    except ValueError:
        continue
    raise AssertionError('Invalid threshold order accepted')
print('121 exact lattice problems, coincident timestamps and repeated changes passed')
