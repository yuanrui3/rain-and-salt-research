"""Exact finite certificate on the invented packet triples only."""
from fractions import Fraction as Q

K2 = Q(882, 10000)


def envelope(code):
    x = (Q(code)-Q('10.2'))/Q('229.5')
    assert 0 < x < 1
    return x*x*(3-2*x)/255


def ranking():
    a,b,c = map(envelope,(33,32,31))
    assert a>b>c>0
    r = (a-b)/(b-c)
    assert r>1
    # For normal angles compare tangents of the two positive increments.
    # The difference after clearing denominators is affine in squared slope.
    for t in (0,K2):
        assert (a-b)*(1+t*b*c) > (b-c)*(1+t*a*b)
    # Project the upper chord onto its tangent-plane direction. Its length
    # is at least k(a-b)/(1+k²a²)^(3/2), hence also this weaker rational bound.
    lower = r/(1+K2*a*a)**2
    # Upper bound the larger arc, and project the smaller chord.
    upper = r*(1+K2*b*b)**2
    assert 1<lower<r<upper
    # A lower target coefficient can destroy endpoint dominance.
    # Illustrative bounded coefficients only, no fitted outputs.
    assert Q('.42')*c > Q('.35')*a
    return r,lower,upper


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ratio,lo,hi=ranking()
    print('roughness response error ratio',ratio,float(ratio))
    print('nonzero-slope normal ratio enclosure',float(lo),float(hi))
    print('roughness endpoint error late / early',2+float(1/ratio))
