"""Independent interpolation of arm means and verification of the archived witnesses."""
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

from test_ranking import independent


def square(data,subset,tag):
    frost = data[int(tag=='byte')]
    coverage = data[2]
    # Evaluate three affine corrections using exact input ratios and direct cell differences.
    ys = []
    for k in (F(-1,2),F(0),F(1)):
        total = 0
        count = 0
        for row,(f,m) in enumerate(zip(frost,coverage,strict=True)):
            if row==30 and subset=='omit30':
                continue
            v = [F.from_float(float(a)) for a in f]
            u = [F.from_float(float(a)) for a in m]
            z = [h*x*(1+k*x) for h,x in zip(u,v,strict=True)]
            total += ((z[2]-z[3])-(z[0]-z[1]))**2
            count += 1
        assert count==(164 if subset=='all' else 163)
        ys.append(total/count)
    low,mid,high = ys
    slope = ((high-mid)-4*(low-mid))/3
    return mid,slope,high-mid-slope


def evaluate(p,k):
    return sum(v*k**j for j,v in enumerate(p))


def limits(poly,lo):
    # For quadratics the extremal interior point is the midpoint of two
    # equal-height arguments. Use it only when boundary slopes straddle zero.
    hi = F(8,3)
    ks = [lo,hi]
    _,b,c = poly
    if (b+2*c*lo)*(b+2*c*hi)<0:
        mirror = -(b+c*lo)/c
        ks.append((mirror+lo)/2)
    values = [evaluate(poly,k) for k in ks]
    return [(v,min(x for x in ks if evaluate(poly,x)==v)) for v in (min(values),max(values))]


def near(got,want):
    assert abs(float(got)-float(want))<=1e-18+1e-12*abs(float(want))


def verify(inputs,lines,*,check_published_root=False):
    assert len(lines)==26
    assert lines[0]=='subset input class primary alternate decision q0 q1 q2'
    assert lines[9]=='subset input class end Q k A B main_rms both_rms delta_rms'
    pos = 0
    for subset in ('all','omit30'):
        for tag in ('continuous','byte'):
            arms = [[square(inputs[a][j],subset,tag) for a in ('main','both')] for j in range(2)]
            coeffs = [tuple(b-a for a,b in zip(l,r,strict=True)) for l,r in arms]
            if check_published_root and subset=='omit30' and tag=='continuous':
                # Descriptive root bracket added after the signed extrema were known.
                for p in coeffs:
                    assert p[2]>0 and evaluate(p,F(-8,11))<0
                    assert evaluate(p,F(9149,10000))<0<evaluate(p,F(9150,10000))
            for name,minimum in [('monotone',F(-1,2)),('full',F(-8,11))]:
                x,y = [independent(q,minimum) for q in coeffs]
                row = lines[1+pos].split()
                assert row[:6]==[subset,tag,name,x,y,x if x==y else 'sensitive']
                for v,w in zip(row[6:],coeffs[0],strict=True):
                    near(v,w)
                for j,(v,k) in enumerate(limits(coeffs[0],minimum)):
                    fields = lines[10+2*pos+j].split()
                    assert fields[:4]==[subset,tag,name,('min','max')[j]]
                    a = F(33,50) if k<0 else F(9,50)
                    b = (1+k)*a
                    lhs,rhs = [sqrt(a*a*evaluate(p,k)) for p in arms[0]]
                    for actual,reference in zip(fields[4:],(v,k,a,b,lhs,rhs,rhs-lhs),strict=True):
                        near(actual,reference)
                pos += 1


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from ranking_inputs import recover
    verify(recover(),Path(__file__).with_name('ranking.txt').read_text().splitlines(),check_published_root=True)
    print('All coefficients, exact decisions and 16 ranking witnesses verified')
