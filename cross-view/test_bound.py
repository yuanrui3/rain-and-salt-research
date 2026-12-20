"""Independent angle series, direct vector responses and continuous width checks."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
import numpy as np
from bound import ANGLES, N, S, geometry, terms, error, envelope


def cos_degrees(angle):
    pi = D('3.141592653589793238462643383279502884197169399375105820974944592307816406286')
    x = angle*pi/180
    term = value = D(1)
    for k in range(1,85):
        term *= -x*x/((2*k-1)*2*k)
        value += term
    return value


def check_geometry(key):
    # A zero-width interval (e.g. cos 60°) may differ from the truncated
    # series by a few digits near 10^-77. No change to the integer enclosure.
    tiny = D('1e-70')*S
    v,p = key
    co = cos_degrees
    light = co(60),D(0),co(30)
    view = co(90-v)*co(p),co(90-v)*co(90-p),co(v)
    raw = [a+b for a,b in zip(light,view)]
    length = sum(t*t for t in raw).sqrt()
    half = [a/length for a in raw]
    dot = sum(a*b for a,b in zip(half,view))
    vh = view[2]
    h = half[2]**2
    for (lo,hi),target in zip(geometry(key),(vh,h,(1-dot)**5)):
        assert lo-tiny<=S*target<=hi+tiny
    table,_ = terms(key)
    for k,(b0,b1,c0,c1) in enumerate(table):
        a = D(k)/N
        b = 1-(1-a)*h
        c = vh*(1+(1+a*(1/vh**2-1)).sqrt())
        assert b0-tiny<=S*b<=b1+tiny and c0-tiny<=S*c<=c1+tiny
    return tuple(map(float,view))


def direct(view,a,f):
    light = np.array([0.5,0.,np.sqrt(0.75)])
    eye = np.array(view)
    half = (light+eye)/np.linalg.norm(light+eye)
    def masking(v):
        return 2/(1+np.sqrt(1+a*(1-v*v)/(v*v)))
    # Walter et al. eqs. 33 and 34, using squared tangent.
    m = half[2]
    d = a/(np.pi*m**4*(a+(1-m*m)/m**2)**2)
    fresnel = f+(1-f)*(1-eye@half)**5
    u,v = light[2],eye[2]
    return d*masking(v)*masking(u)*fresnel/(4*u*v)


def numeric(i,j):
    # Independent floating point construction on the endpoint grid.
    def factors(key):
        zen,phi = np.deg2rad(key)
        a = np.linspace(0.,1.,2049)
        v = np.cos(zen)
        c = np.sqrt(.75)*v+.5*np.sin(zen)*np.cos(phi)
        h = (.5*np.sqrt(3)+v)**2/(2+2*c)
        d = 1/(1-(1-a)*h)**2
        smith = 2/(1+np.sqrt(1+a*np.tan(zen)**2))
        return d,smith/v,(1-np.sqrt((1+c)/2))**5
    di,mi,fi = factors(i)
    dj,mj,fj = factors(j)
    d,m,f = di/dj,mi/mj,max(fi/fj,1.)
    def bigger(t):
        return np.maximum(t[:-1],t[1:])
    return max(1.,np.max(d*m)*f),max(1.,np.max(bigger(d)*bigger(m))*f)


def tests():
    with localcontext() as ctx:
        ctx.prec = 80
        vectors = {i:check_geometry(i) for i in ANGLES}
    a = np.concatenate(((np.arange(N)+.5)/N,[1.,1.e-11]))
    f = np.array([0.,.02,.5,1.])[:,None]
    responses = {i:direct(v,a,f) for i,v in vectors.items()}
    count = 0
    for i,j in product(ANGLES,repeat=2):
        if i==j:
            assert envelope(i,i)==(S,S)
            assert error(i,i,F(3),F(2))==(F(1,5),)*2
        if i[0]==j[0]:
            continue
        lo,hi = envelope(i,j)
        assert S<=lo<=hi and envelope(j,i)[0]*lo>=S*S
        assert np.allclose([lo/S,hi/S],numeric(i,j),rtol=1.e-11,atol=1.e-12)
        assert np.all(responses[i] <= hi/S*responses[j]*(1+1.e-11))
        def mix(key):
            v = responses[key]
            return .3 + .13*v[1,::5].sum() + .2*v[3,1::7].sum()
        assert mix(i)/mix(j) <= hi/S*(1+1.e-12)
        assert error(i,j,F(1),F(1)) == (0,0)
        x = F(2*hi,S)
        assert error(i,j,x,F(1))[0] == F(1,3)
        assert error(i,j,x,F(1)) == error(i,j,x/10**49,F(1,10**49))
        count += 1
    assert count==294
    print('PASS 21 geometries, 43029 endpoints, 294 directed pairs and',count*a.size*f.size,'direct ratios')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
