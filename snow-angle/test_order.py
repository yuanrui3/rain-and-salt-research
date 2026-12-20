"""Exact interval checks on synthetic sweeps, plus analytic and vector GGX."""
from fractions import Fraction as F
from itertools import combinations, product
from math import cos, sin, radians, sqrt, pi, fsum, isclose
from order import score, fit


def test_case(rows,order,relative):
    r,witnesses = score(rows,order,relative)
    y = [F(v) for _,v in rows]
    trial = fit(rows,order,relative,r)
    assert trial is not None
    assert all(abs(p-q)<=(q if relative else 1)*r for p,q in zip(trial,y))
    if order!='decreasing':
        assert trial==sorted(trial)
    if order!='increasing':
        assert trial==sorted(trial,reverse=True)
    if r==0:
        assert not witnesses
        return
    lower = [v-(v*r if relative else r) for v in y]
    upper = [v+(v*r if relative else r) for v in y]
    tight = []
    for i,j in combinations(range(len(y)),2):
        inc = lower[i]==upper[j] and order!='decreasing'
        dec = lower[j]==upper[i] and order!='increasing'
        if inc or dec:
            tight.append((rows[i][0],rows[j][0]))
    assert witnesses==tight and tight
    assert fit(rows,order,relative,r*F(999999,1000000)) is None


def interval_checks():
    positions = [0,30,90,150,180]  # deliberately incomplete
    count = 0
    for x in product(('0.00001','0.8','1.1'),repeat=len(positions)):
        rows = list(zip(positions,x))
        for order,relative in product(('constant','increasing','decreasing'),(False,True)):
            test_case(rows,order,relative)
            r,w = score(rows,order,relative)
            bigger = [(p,17*F(v)) for p,v in rows]
            assert score(bigger,order,relative)==(r if relative else 17*r,w)
            count += 1
    assert score([(0,'1.05'),(30,'0.95')],'increasing',True)==(F(1,20),[(0,30)])
    for rows in ([(0,1),(0,2)],[(180,1),(0,2)],[(0,1),(190,1)],
                 [(0,1),(30,0)],[(0,-1),(30,1)],[(0,1)]):
        try:
            score(rows,'increasing',True)
        except ValueError:
            continue
        raise AssertionError(rows)
    return count


def dot(x,y):
    return fsum(a*b for a,b in zip(x,y))


def vectors(i,v,p):
    light = (sin(i),0.,cos(i))
    eye = (sin(v)*cos(p),sin(v)*sin(p),cos(v))
    s = [x+y for x,y in zip(light,eye)]
    h = [x/sqrt(dot(s,s)) for x in s]
    nh,vh = h[2],dot(eye,h)
    c = cos(i)*cos(v)+sin(i)*sin(v)*cos(p)
    assert isclose(nh,(cos(i)+cos(v))/sqrt(2+2*c),abs_tol=1e-13,rel_tol=0)
    assert isclose(vh,sqrt((1+c)/2),abs_tol=1e-13,rel_tol=0)
    assert isclose(dot(eye,light),c,abs_tol=1e-13,rel_tol=0)
    return nh,vh


def response(i,v,p,alpha,f0):
    nh,vh = vectors(i,v,p)
    a2 = alpha*alpha
    d = a2/(pi*(1+(a2-1)*nh*nh)**2)
    f = f0+(1-f0)*(1-vh)**5
    def smith(u):
        return 2*cos(u)/(cos(u)+sqrt(cos(u)**2+a2*sin(u)**2))
    return .1+d*f*smith(i)*smith(v)/(4*cos(i)*cos(v))


def angle_checks():
    count = 0
    for iz,vz,alpha,f0 in product((0,30,60),(0,30,45,60,70),(.05,.2,.6,1.),(0,.04,1.)):
        i,v = radians(iz),radians(vz)
        seq = [response(i,v,radians(p),alpha,f0) for p in range(181)]
        assert all(a<=b+1e-11 for a,b in zip(seq,seq[1:]))
        if not iz or not vz or (alpha==1 and f0==1):
            assert max(seq)-min(seq)<1e-11
        count += 1
    return count


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('PASS',interval_checks(),'exact sweep checks and',angle_checks(),'GGX sweeps')
