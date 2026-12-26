from decimal import Decimal,localcontext
from fractions import Fraction as Q
from trace_enclosure import decay,smooth,invert

with localcontext() as ctx:
    ctx.prec = 85
    for k in range(1,11):
        x = Q(k,10)
        ref = Q((-Decimal(k)/10).exp())
        a,b = decay(x,20)
        c,d = decay(x,26)
        assert a<c<ref<d<b
assert decay(Q(0))==(1,1)
assert smooth(-1)==0 and smooth(2)==1 and smooth(Q(1,2))==Q(1,2)
eps = Q(1,10**25)
assert invert(lambda x:x-3,2,eps) is None
for t in (0,1,2):
    assert invert(lambda x:x-t,2,eps)==(t,t)
l,h = invert(lambda x:x*x-2,2,eps)
assert l*l<2<h*h and h-l<=eps
print('Alternating bounds, smoothstep and rational root isolation passed')
