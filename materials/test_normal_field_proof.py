"""Check the fixed-point arithmetic, differential and sign certificate."""
from contextlib import redirect_stdout
from decimal import Decimal, localcontext
from fractions import Fraction as F
from io import StringIO
from itertools import product
import numpy as np
import normal_field_proof as p
import normal_field as n

def contains(a,x):
    return a.lo<=F(x)*p.S<=a.hi

def interval(a,b):
    return p.Box(p.box(a).lo,p.box(b).hi)

def subset(a,b):
    return b.lo<=a.lo<=a.hi<=b.hi

def independent(x):
    # Direct 120-digit series at x, without range reduction or angle doubling.
    with localcontext() as ctx:
        ctx.prec=120
        x=Decimal(x.numerator)/Decimal(x.denominator)
        s,c=Decimal(0),Decimal(0)
        term=Decimal(1)
        for k in range(300):
            if k%2:
                s+=term
            else:
                c+=term
            term*=x/(k+1)
            if k%2:
                term=-term
        h=((2*x).exp()-1)/((2*x).exp()+1)
        return s,c,h

assert __debug__
vals=[F(-7,3),F(-1,9),F(0),F(1,13),F(5,4)]
for a,b in product(vals,repeat=2):
    if a>b:
        continue
    A=interval(a,b)
    for c,d in product(vals,repeat=2):
        if c>d:
            continue
        B=interval(c,d)
        for x,y in product((a,b),(c,d)):
            assert contains(A+B,x+y) and contains(A-B,x-y) and contains(A*B,x*y)
            if c>0:
                assert contains(A/B,x/y)
for x in [F(-32),F(-31,3),F(-1,5),F(0),F(1,17),F(55,7),F(29),F(32)]:
    a=p.box(x)
    for b,y in zip((*p.trig(a),p.hyper(a)),independent(x),strict=True):
        assert contains(b,y),(x,b,y)
for bad in [lambda:p.hyper(p.box(33)),lambda:p.trig(p.box(-33)),
            lambda:p.box(1)/interval(-1,1)]:
    try:
        bad()
    except AssertionError:
        continue
    raise AssertionError('invalid domain passed')

r=p.S>>24
u,v=p.variables(r)
assert p.curl(2*u+v,u+6*v)==p.box(0)
assert p.curl(v*(-.5),u*.5)==p.box(1)
for mode in n.MODES:
    a=p.evaluate(0,.7,mode)
    b=p.evaluate(r,.7,mode)
    assert all(subset(x,y) for x,y in zip(a,b,strict=True))
    assert b[2].lo>0
    assert p.evaluate(r,0.,mode)[2]==p.box(0)
    uv=.125+2.**-24*np.array([(0,0),*product((-1,1),repeat=2)])
    curls=n.differential(uv,.7,100,mode)
    xy=n.slopes(uv,.7,100,mode)/(-.14*.7)
    for i,row in enumerate(np.column_stack([xy,curls])):
        for x,t in zip(row,a if i==0 else b,strict=True):
            assert t.lo/p.S-1e-11<=x<=t.hi/p.S+1e-11
with redirect_stdout(StringIO()) as buf:
    p.main()
assert buf.getvalue()==(p.HERE/'normal-field-proof.txt').read_text()
