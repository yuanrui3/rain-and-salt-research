"""Two levels, fixed angular gains, exact synthetic lobe factors."""
from fractions import Fraction as F


def witness(t):
    x=tuple(F(1,2**j) for j in (1,2,3,4))
    a,b,d,e=F('.3'),F('.5'),F('.4'),F('.3')
    first=tuple(a+b*u for u in x)
    last=tuple(d+e*u for u in x)
    ratio=tuple(v/u for u,v in zip(first,last))
    def residual(z):
        return (z[2]-z[1])-t*(z[1]-z[0])
    slope=tuple(u*v for u,v in zip(x,ratio))
    old=-a*residual(ratio)/residual(slope)
    gain=tuple(obs/(a+old*u) for u,obs in zip(x,first))
    levels=tuple(v/g for g,v in zip(gain,last))
    new=(levels[1]-levels[0])/(t*t-t)
    diff=levels[0]-t*new
    for j in range(3):
        assert gain[j]*(a+x[j]*old)==first[j]
        assert gain[j]*(diff+t**(j+1)*new)==last[j]
    assert gain[3]*(a+x[3]*old)==first[3]
    miss=gain[3]*(diff+t**4*new)-last[3]
    peak=max(abs(g-1) for g in gain[:3])
    if t==F(1,2):
        assert (old,diff,new)==(b,d,e) and peak==miss==0
    print('t',t,'amplitudes',old,diff,new,'gains',gain[:3],
          'positive',min(old,diff,new,*gain)>0,'peak',float(peak),
          'within 5%,1%',peak<=F('.05'),peak<=F('.01'),'fourth',miss,float(miss))


if __name__=='__main__':
    assert __debug__
    witness(F(49,100))
    witness(F(51,100))
    witness(F(1,2))
