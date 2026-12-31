"""Rational enclosures of integrals of cubic cardinal polynomials."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import factorial
from pathlib import Path

early,late = F(1,4),F(3,4)
soil,drain = F(1,2),F(1,35)


def polynomial(nodes, j):
    # In remaining time s = 1-z.
    a = [F(1)]
    for k,t in enumerate(nodes):
        if k == j:
            continue
        den = nodes[j]-t
        b = [F(0)]*(len(a)+1)
        for i,c in enumerate(a):
            b[i] += (1-t)*c/den
            b[i+1] -= c/den
        a = b
    for i,t in enumerate(nodes):
        assert sum(c*(1-t)**k for k,c in enumerate(a)) == (i==j)
    return a


def exponential(poly, rate):
    # The alternating Taylor partial sums through degree 12 and 13
    # enclose each power moment, before multiplication by its coefficient.
    value = error = F(0)
    for k,c in enumerate(poly):
        value += c*sum((-rate)**i/(factorial(i)*(k+i+1)) for i in range(13))
        error += abs(c)*rate**13/(factorial(13)*(k+14))
    return value,error


def response(poly):
    x, ex = exponential(poly,soil)
    t, et = exponential(poly,drain)
    total, _ = exponential(poly,F(0))
    g,eg = (t-x)*35/33,(et+ex)*35/33
    return [(24*a,24*b) for a,b in ((x,ex),(g,eg),(total-x-g,ex+eg))]


def check():
    assert __debug__
    rounded = (
        ('2.59876064','11.28721287','3.33168312','1.66887171'),
        ('0.97179013','2.19862363','0.25021294','1.64255457'),
        ('0.01223130','0.01085594','0.00088601','0.02631714'))
    # Independent text order includes explicit zeros in unused quarters.
    table = Path(__file__).with_name('Noise.md').read_text().splitlines()
    for i,label in enumerate(('Soil','Groundwater','Release')):
        x,y,z,extra = rounded[i]
        values = (x,'0',y,extra,z) if i==0 else (x,extra,y,'0',z)
        assert '| '+' | '.join((label,*values))+' |' in table
    diff = (1,-4,6,-4,1)
    assert all(sum(c*F(j,4)**k for j,c in enumerate(diff))==0 for k in range(4))
    assert sum(c*(-1)**j for j,c in enumerate(diff))==16
    # Check the illustrative error limits by two routes. Decimal here
    # checks the closed form, rational series certify the rounding.
    with localcontext() as ctx:
        ctx.prec = 40
        def constant(k):
            return k*(1-(-Decimal(24)/k).exp())
        x = constant(48)
        g = (constant(840)-x)*35/33
        direct = (x,g,24-x-g)
    example = ('0.18886528','0.05063181','0.00050290')
    for (w,e),target,label in zip(response([F(1)]),direct,example):
        assert abs(w-F(target)) <= e+F(1,10**35)
        assert abs(w/100-F(label))+e/100 < F(1,2*10**8)
        assert any(label+' mm' in line for line in table)
    totals = [F(0)]*5
    for i,name in enumerate(('soil','groundwater','release')):
        nodes = (F(0),F(1,2),F(1),late if i==0 else early)
        weights = [response(polynomial(nodes,j))[i] for j in range(4)]
        assert sum(w for w,e in weights)==response([F(1)])[i][0]
        for j,(w,e) in enumerate(weights):
            assert w > e and e < F(4,10**12)
            assert abs(w-F(rounded[i][j]))+e < F(1,2*10**8)
            totals[j if j < 3 else 3+int(i==0)] += w
        print(name,*(f'{float(w):.8f}' for w,e in weights),
              'max radius',float(max(e for w,e in weights)))

    assert totals[3] == totals[4] and totals[0] == totals[2]
    for k in range(4):
        assert sum(w*z**k for w,z in zip(totals,(F(0),F(1,2),F(1),early,late))) == F(24,k+1)
    # g(1-s) = s-3s²+2s³
    signal = response([F(0),F(1),F(-3),F(2)])
    assert signal[0][0] > signal[0][1]
    assert all(w < -e for w,e in signal[1:])
    assert sum(w for w,e in signal) == 0
    print('PASS signs, rounding, summed quadrature and cubic sensitivity')


if __name__=='__main__':
    check()
