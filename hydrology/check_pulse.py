"""Interval check and independent moment calculation for the noon intervention."""
from fractions import Fraction as F
from decimal import Decimal as D, localcontext
from math import factorial
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_clock import moment
from check_dual import response, sub, mul, div


def decay(x):
    hi=sum((-x)**j/factorial(j) for j in range(13))
    return hi-x**13/factorial(13),hi


def check():
    assert __debug__
    m=response(12,(0,1,3,2))
    d=response(24,(0,2,-12,16))
    a=response(12,(0,1,2))
    b=response(24,(1,-6,8))
    lam=div(a[1],m[1])
    P=sub(a[0],mul(lam,m[0]))
    r,s=decay(F(1,4)),decay(F(1,70))
    c=sub(sub((1,1),r),mul((F(35,33),)*2,sub(s,r)))
    K=sub(sub(sub(b[2],a[2]),mul(lam,sub(d[2],m[2]))),mul(c,P))
    assert 0<lam[0] and 3+6*lam[1]<7
    assert F('.4858675')<P[0]<=P[1]<F('.4858685')
    assert F('-.000140620')<K[0]<=K[1]<F('-.000140619')
    penalty=div((-K[1],-K[0]),P)
    assert penalty[0]>F('.000289')
    cap=sub(c,penalty)
    assert F('.001348365')<cap[0]<=cap[1]<F('.001348375')
    eta=delta=F('.01')
    assert 7*delta+eta<F(1,2) and eta>=delta and 0<delta*P[1]<F('.01')
    assert -delta*K[1]/2>F('.00000070')
    # Second calculation by integration by parts. Only the afternoon
    # forcing contributes to K once the entering state is removed.
    # For remaining afternoon fraction s, A = 1-3s+2s² and g=s-3s²+2s³.
    def dot(poly,i):
        return sum(v*moment(12,k,i) for k,v in enumerate(poly))
    L=dot((0,1,2),1)/dot((0,1,3,2),1)
    exact=dot((1,-3,2),2)-L*dot((0,1,-3,2),2)
    assert K[0]<exact<K[1]
    # Reconstruct the two distinct targets using separate full-day moments.
    with localcontext() as ctx:
        ctx.prec=48
        R,S=(-D(1)/4).exp(),(-D(1)/70).exp()
        C=F(1-R-D(35)*(S-R)/33)
    def day(poly):
        return sum(v*moment(24,k,2) for k,v in enumerate(poly))
    H=day((1,))
    psoil=dot((0,1,2),0)-L*dot((0,1,3,2),0)
    pq=dot((0,1,2),2)-L*dot((0,1,3,2),2)
    end=day((1,-6,8))-L*day((0,2,-12,16))
    target_a=(F(1,2)-eta)*H-dot((F(1,2),),2)
    target_b=(F(1,2)+eta)*H-delta*end+C*delta*psoil-dot((F(1,2),),2)+delta*pq
    assert abs(target_b-target_a-(2*eta*H-delta*exact))<F(1,10**38)
    doc=Path(__file__).with_name('Pulse.md').read_text()
    assert all(t in doc for t in ('0.00000070','0.00134837','0.485868','0.000140619'))
    print('K',*map(float,K),'independent',float(exact))
    print('pulse mm',float(delta*psoil),'excess lower mm',float(-delta*exact/2))


if __name__=='__main__':
    check()
