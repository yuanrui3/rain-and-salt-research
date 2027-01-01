"""Dimensionless contrast identities on invented values. No fit or archive."""
from fractions import Fraction as F


def dot(x,y):
    assert len(x)==len(y)
    return sum(a*b for a,b in zip(x,y))


def det(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])-b[0]*(a[1]*c[2]-a[2]*c[1])
            +c[0]*(a[1]*b[2]-a[2]*b[1]))


def check():
    d=(1,1,1)
    a=(F(1,8),F(1,4),F(1,2))
    g=tuple(t*k/2 for t,k in zip(a,(-3,-2,-1))) # derivative divided by ln 2
    q=(2,-3,1)
    assert dot(q,d)==dot(q,a)==0 and dot(q,g)==F(1,8)
    assert det(d,a,g)==F(1,64)
    norm2=dot(d,d)*dot(a,a)-dot(d,a)**2
    assert det(d,a,g)**2/norm2==F(1,896)
    assert 64*dot(q,q)==896
    # A general fixed positive covariance in normalized units.
    # C = diag(1,2,3) + 4*11^T. Compute the dual contrast in two ways.
    basis=((1,0,0),(0,1,0),(0,0,1))
    weights=tuple(det(d,a,e)/det(d,a,g) for e in basis)
    assert weights==(16,-24,8)
    assert dot(weights,(16,-48,24))+4*sum(weights)**2==1600
    n=15
    common=F(1)+F(1,n)
    assert common==(2*n+n*(n-1))*F(1,n*n)
    assert common/(F(2,n))==8
    assert 2+2-2*1==2
    # Signed changes checked directly from four ordered levels, before any residual.
    recorded=((11,8,9,12), (17,20,21,19))
    for (p0,y0,p1,y1),(dp,dy,err) in zip(recorded,((-2,4,-6),(4,-1,5))):
        assert (p1-p0,y1-y0)==(dp,dy)
        assert (p1-y1)-(p0-y0)==dp-dy==err
        assert (dp+2,dy+2)!=(dp,dy) and (dp+2)-(dy+2)==err
    assert 21-19-(11-8)==-1
    print('PASS three-light contrast, two noise models, shared reference and signed controls')


if __name__=='__main__':
    assert __debug__
    check()
