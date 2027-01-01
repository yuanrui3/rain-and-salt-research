"""Follow-up, obtained after the three predetermined single-exponent checks."""
from fractions import Fraction as F


def check():
    x=[F(1,2**j) for j in range(1,6)]
    r=[(4+3*v)/(3+5*v) for v in x]
    def values(u):
        return [ratio*(F(3,10)+u*v) for v,ratio in zip(x,r)]
    def minor(u):
        h=values(u)
        return (h[2]-h[1])**2-(h[1]-h[0])*(h[3]-h[2])
    u=F(1408,4295)
    for z in (0,1,2):
        assert minor(z)==F(69579,103052776)*(z-F(1,2))*(z-u)
    t=F(22,53)
    h=values(u)
    w=(h[0]-h[1])/(t-t*t)
    v=h[0]-w*t
    assert 0<w<1 and 0<v<1
    g=[(3+5*xx)/(3+10*u*xx) for xx in x]
    for j in range(4):
        assert h[j]==v+w*t**(j+1)
        assert g[j]*(v+w*t**(j+1))==F(2,5)+F(3,10)*x[j]
    assert max(g)==g[0] and g[0]>F(105,100)
    miss=g[4]*(v+w*t**5)-(F(2,5)+F(3,10)*x[4])
    assert miss!=0
    print('old specular, new diffuse, new specular',u,v,w,
          'largest gain',g[0],float(g[0]),'fifth mismatch',miss,float(miss))


if __name__=='__main__':
    assert __debug__
    check()
