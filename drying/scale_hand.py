"""Independent exact minimax scaling at fixed synthetic exponents."""
from fractions import Fraction as F

def check(t,n):
    x=[F(1,2**j) for j in range(1,n+1)]
    a=[(3+5*f)/10 for f in x]
    b=[(4+3*f)/10 for f in x]
    ratio=[last/first for first,last in zip(a,b)]
    c=(-t,1+t,-1)
    offset=sum(w*y for w,y in zip(c,ratio))
    slope=sum(w*y*z for w,y,z in zip(c,ratio,x))
    u=-F(3,10)*offset/slope
    g=[first/(F(3,10)+u*z) for first,z in zip(a,x)]
    lo,hi=min(g),max(g)
    assert set((lo,hi))==set((g[0],g[-1]))
    k=(lo+hi)/2
    rad=(hi-lo)/(hi+lo)
    v=(b[1]/g[1]-t*b[0]/g[0])/(1-t)
    w=(b[0]/g[0]-v)/t
    assert all(0<k*amp<1 for amp in (F(3,10),u,v,w))
    assert hi/(1+rad)==k==lo/(1-rad)
    for j,z in enumerate(x):
        lamp=g[j]/k
        assert abs(lamp-1)<=rad
        assert lamp*k*(F(3,10)+u*z)==a[j]
        assert lamp*k*(v+w*t**(j+1))==b[j]
    print(t,n,'scale',k,'radius',rad,float(rad),'1%',rad<=F(1,100))

if __name__=='__main__':
    assert __debug__
    check(F(49,100),3)
    check(F(51,100),3)
    check(F(1,2),3)
    check(F(22,53),4)
