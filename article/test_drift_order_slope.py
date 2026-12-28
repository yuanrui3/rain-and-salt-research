"""Rebuild the signed Gram matrix directly from schedule changes."""
from fractions import Fraction as F
from itertools import accumulate
from drift_order_slope import constants, bounds, increments, get_fields, GRID, HERE
from drift_order_steps import score

arms = get_fields(True)[2]
a,scale = increments(arms)
den = max(g.as_integer_ratio()[1] for arm in arms for row in arm for g,x in row)
assert scale == (2*255*den)**2
gram = [[0]*255 for _ in range(255)]
for polarity,arm in zip((-1,1),arms,strict=True):
    for row in arm:
        v = {}
        for t in range(1,256):
            we,de,wl,dl = (int(F(g)*den) if x>=t else 0 for g,x in row)
            delta = (wl-we)-(dl-de)
            if delta:
                v[t-1] = delta
        for i,u in v.items():
            for j,w in v.items():
                gram[i][j] += polarity*u*w
assert a == gram
c,l,b,q,d = constants(a)
assert score(arms,lambda x:F(x,255)) == F(c,scale)
assert sorted(d)==[-1]*127+[0]+[1]*127
sums = sorted(map(sum,gram))
assert l==2*(sum(sums[-127:])-sum(sums[:127]))
assert b==sum(abs(x) for row in gram for x in row)
assert constants([[1,0,0],[0,1,0],[0,0,1]])==(3,0,3,2,[1,0,-1])
assert bounds(3,0,3,2)==(9999,None)
safe,first = bounds(c,l,b,q)
assert GRID==10000 and (safe,first)==(1059,1222)
for k in range(GRID):
    r = F(k,GRID)
    assert (c>r*l+r*r*b)==(k<=safe)
    if k<=first:
        assert (c-r*l+r*r*q<0)==(k==first)
for k in (safe,safe+1,first-1,first):
    r = F(k,GRID)
    y = list(accumulate(((1+r*v)/255 for v in d),initial=F(0)))
    assert y[0]==0 and y[-1]==1 and all(x<z for x,z in zip(y,y[1:]))
    assert score(arms,y.__getitem__)==(c-r*l+r*r*q)/scale
assert (HERE/'drift-order-slope.txt').read_text().splitlines()==[
    f'ramp {float(F(c,scale)):.10e}',
    f'linear {float(F(l,c)):.8f} quadratic {float(F(b,c)):.8f}',
    'grid 10000 safe 1059 negative 1222']
