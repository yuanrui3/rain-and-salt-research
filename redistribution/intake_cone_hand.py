"""Hand cases in hourly excess depth units."""
from fractions import Fraction as F


def accepts(u,v,r):
    spare=r-F(u+v,2)
    w=max(0,F(u,2)-r,F(v,2)-r)
    return r>=0 and spare>=0 and w*w<=r*spare


if __name__=='__main__':
    assert __debug__
    for x,y,z in [(-3,-3,0),(-1,0,0),(0,0,0),(0,4,2),(3,3,3),
                  (4,6,5),(-10,18,F(81,14)),(F(-34,5),F(78,5),F(1521,280))]:
        for u,v in ((x,y),(y,x)):
            assert accepts(u,v,z) and not accepts(u,v,z-F(1,10**9))
            assert accepts(u,v,z+1)
            assert accepts(7*u,7*v,7*z)
    print('PASS flat, touching, crossing, scale, strict undershoot and reversed endpoints')
