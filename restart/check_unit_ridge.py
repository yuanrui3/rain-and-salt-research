"""Bound the accessible domain and check original angles independently."""
from decimal import Decimal as D,localcontext
from math import factorial
from fractions import Fraction as F
import unit_ridge as u

def upper_exp(x):
    # After term 41 the remaining ratios are at most x/42.
    assert 0<x<42
    tail=x**41/factorial(41)/(1-x/42)
    return sum(x**j/factorial(j) for j in range(41))+tail

def as_decimal(q):return D(q.numerator)/D(q.denominator)

def check():
    weights=[F(44,100),F(32,100),F(18,100),F(26,100)]
    assert sum(weights)==F(6,5)
    assert (F(14,100)*sum(weights))**2<u.BOUND
    lower=F(1,2500)
    assert 1/upper_exp(2*F(32,10)*sum(weights))>lower
    assert u.evaluate(u.numerator(u.BOUND),lower)[1]<0
    # The right slope threshold lies inside a common interval for all k.
    assert u.evaluate(u.numerator(u.BOUND),F(104,100))[1]<0
    assert u.evaluate(u.numerator(F(0)),F(108,100))[0]>0
    # The length bound alone does not establish that component clipping is inactive.
    assert F(138,100)*sum(weights)>F(3,2)
    # Bound each component separately using the actual four unit directions.
    # Wave vectors are scaled uniformly by ten to keep them integral.
    waves=[(31,17),(-19,57),(79,-23),(64,82)]
    caps=[(40,22),(15,31),(18,6),(22,21)]
    import ice
    assert waves==[tuple(row) for row in ice.WAVES*10]
    for w,(x,y),(cx,cy) in zip(weights,waves,caps,strict=True):
        assert (w*x)**2 < F(cx,100)**2*(x*x+y*y)
        assert (w*y)**2 < F(cy,100)**2*(x*x+y*y)
    assert list(map(sum,zip(*caps)))==[95,80]
    assert F(138,100)*F(95,100)<F(3,2)
    check_text(waves,weights,caps)
    with localcontext() as ctx:
        ctx.prec=65
        def gate(q,f):
            z=q*((2*f-1)*D('1.8')).exp()
            return f*(D('1.38')-D('.73')*((z-1)/(z+1))**2)
        def independent(q,s):
            a,b,c=[gate(q,D(f)) for f in ('.125','.625','.5')]
            def cosine(x,y):return (1+s*x*y)/((1+s*x*x)*(1+s*y*y)).sqrt()
            direct=cosine(a,b)-cosine(0,c)
            y=(c-(b-a))+s*a*b*c
            assert (direct>0)==(y>0)
            for v in [D('-1.35'),D('.45'),D(0)]:y*=(1+v.exp()*q)**2
            return y
        for s in (u.BOUND,F(1,100),F(1,10000)):
            poly=u.numerator(s)
            for lo,hi,d in [(F(0),F(1,2),-1),(F(1,2),F(2),1)]:
                x,y=u.isolate(poly,lo,hi,d)
                assert (y<lower if d<0 else F(104,100)<x<y<F(108,100))
                assert independent(as_decimal(x),as_decimal(s))*d<0<independent(as_decimal(y),as_decimal(s))*d
            for q in [F(1,100000),lower,F(1,2),F(1),F(21,20),F(2),F(100)]:
                a,b=u.evaluate(poly,q)
                assert as_decimal(a)<independent(as_decimal(q),as_decimal(s))<as_decimal(b)
    print('PASS domain, six brackets, direct cosines, 21 polynomial checks')
def check_text(waves,weights,caps):
    from pathlib import Path
    text=Path(__file__).with_name('UnitRidge.md').read_text()
    for (x,y),w,(cx,cy) in zip(waves,weights,caps,strict=True):
        row=f'| ({x/10:.1f}, {y/10:.1f}) | {float(w):.2f} | {cx/100:.2f} | {cy/100:.2f} |'
        assert row.replace('-','−') in text
    for item in ['q ≤ 1.04','q ≥ 1.08','0 < s ≤ 49/1058','(0, 1/2500)',
                 '0.65 + 4.22 z + 0.65 z²','+  −  −  +  +  +  +','A flat site always ties.']:
        assert item in text
if __name__=='__main__':check()
