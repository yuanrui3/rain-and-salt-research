from decimal import Decimal,localcontext
from fractions import Fraction as Q
from intervals import classify,exponential,histogram,orders

with localcontext() as ctx:
    ctx.prec = 90
    for i in range(1,11):
        x = Q(i,10)
        lo,hi = exponential(x,18)
        a,b = exponential(x,32)
        ref = Q((Decimal(i)/10).exp())
        assert lo<a<ref<b<hi
assert exponential(0,8)==(1,1)
edges = [Q(1,2)]
cuts = [Q(1,8),Q(3,8),Q(7,8)]
assert orders([(c,c) for c in cuts],2)==[0,1,3]
assert classify(cuts[1],cuts,edges)==(1,0)
assert classify(edges[0],cuts,edges)==(2,1)
bounds = sorted([0,1,*edges,*cuts])
# Three changes in separate timestamps, so distance is the index difference.
def mismatch(h):
    i,j = classify(h,cuts,edges)
    return abs(i-classify(Q(2*j+1,4),cuts,edges)[0])
v = [mismatch((a+b)/2) for a,b in zip(bounds,bounds[1:])]
assert v==[1,0,1,0,1]
assert histogram(v,bounds)=={0:Q(5,8),1:Q(3,8)}
assert all(mismatch(b) in v[max(0,i-1):i+1] for i,b in enumerate(bounds))
for low,high in [(Q(1,4),Q(1,4)),(Q(2,5),Q(3,5)),(0,0),(1,1)]:
    try:
        orders([(low,high)],2)
    except ArithmeticError:
        continue
    raise AssertionError('Ambiguous edge or center accepted')
print('Taylor bounds, opposite ties, exact lengths and ambiguity checks passed')
