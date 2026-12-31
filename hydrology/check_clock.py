"""Finite quadrature coefficient checks for the two forecast horizons."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_noise import exponential, polynomial
from noon import noon, magnitude


def estimates(hours, times, component):
    nodes = tuple(F(t,hours) for t in times)
    assert len(nodes)==len(set(nodes))==4 and min(nodes)>=0 and max(nodes)<=1
    weights = []
    for j in range(4):
        poly = polynomial(nodes,j)
        x,ex = exponential(poly,F(hours,48))
        y,ey = exponential(poly,F(hours,840))
        total,_ = exponential(poly,F(0))
        g,eg = (y-x)*35/33,(ey+ex)*35/33
        value,error = ((x,ex),(g,eg),(total-x-g,ex+eg))[component]
        weights.append((hours*value,hours*error))
    return weights


def moment(hours,k,component):
    # Independent integration by parts for s^k times exp(-a*s).
    def exp_moment(tau):
        a = D(hours)/tau
        end = (-a).exp()
        m = (1-end)/a
        for n in range(1,k+1):
            m = (n*m-end)/a
        return m
    with localcontext() as ctx:
        ctx.prec = 55
        x = exp_moment(48)
        g = (exp_moment(840)-x)*35/33
        q = D(1)/(k+1)-x-g
        return F(hours*(x,g,q)[component])


def check():
    assert __debug__
    rows = [s for s in Path(__file__).with_name('Clock.md').read_text().splitlines()
            if s.startswith(('| 12 |','| 24 |'))]
    assert len(rows)==6
    for h in (12,24):
        for i,name in enumerate(('soil','groundwater','release')):
            if h==12:
                times=(0,4,8,12)
            else:
                times=(0,12,18,24) if i==0 else (0,8,12,24)
            weights = estimates(h,times,i)
            horizon,label,clock,coeff = (x.strip() for x in rows.pop(0).strip('|').split('|'))
            assert int(horizon)==h and label.lower()==name
            assert tuple(map(int,clock.split(','))) == times
            rounded = tuple(F(x.strip()) for x in coeff.split(','))
            assert len(rounded)==4
            for (v,e),r in zip(weights,rounded):
                assert v>e and e<F(5,10**12)
                assert abs(v-r)+e < F(1,2*10**8)
            for k in range(4):
                formula = sum(w*F(h-t,h)**k for t,(w,_) in zip(times,weights))
                error = sum(e*F(h-t,h)**k for t,(_,e) in zip(times,weights))
                assert abs(formula-moment(h,k,i)) <= error+F(1,10**40)
            print(h,name,times,*(f'{float(w):.8f}' for w,_ in weights),
                  'max radius',float(max(e for _,e in weights)))
    for i in range(3):
        w = estimates(12,(0,6,9,12) if i==0 else (0,3,6,12),i)
        assert all(v>e for v,e in w)
    w = estimates(12,(0,4,8,12),0)
    low,high = sum(v-e for v,e in w),sum(v+e for v,e in w)
    for sign,target in ((1,'0.09987045'),(-1,'0.14778928')):
        lo,hi = noon(sign,11),noon(sign,12)
        assert lo < hi
        for x in (lo,hi):
            for gain in (low,high):
                assert abs(abs(x-90)/gain-F(target)) < F(1,2*10**8)
        if sign == 1:
            assert hi+F('.09')*high < 90 <= lo+F('.10')*low
        else:
            assert lo-F('.10')*high >= 90
        for z,n in ((F(1,6),5),(F(1,3),4)):
            assert magnitude(sign,z)==F(1,2)-sign*F(n,27)
    print('PASS both horizons, weights, moments, controls and cutoff margins')


if __name__=='__main__':
    check()
