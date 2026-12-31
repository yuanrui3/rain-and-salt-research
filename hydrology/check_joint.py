"""Small rational enclosures for the conserved three-output continuation."""
from pathlib import Path
import sys
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dual import div, response, sub, determinant, mul

zero=(F(0),)*2
one=(F(1),)*2


def add(*xs):
    return tuple(map(sum,zip(*xs)))


def rest(*xs):
    return sub(one,add(*xs))


def check():
    assert __debug__
    m=response(12,(0,1,3,2))
    d=response(24,(0,2,-12,16))
    card=[(response(12,p),response(24,q)) for p,q in (
        ((1,3,2),(0,-2,8)),((0,-4,-4),(0,8,-16)),((0,1,2),(1,-6,8)))]
    a,b=card[2]
    assert m[0][0]>m[1][1]>0 and m[1][0]>m[2][1]>0
    assert d[2][0]>m[2][1]
    # With both row and column sums one, exchange only adjacent pairs.
    x=div(sub(d[0],m[1]),sub(m[0],m[1]))
    t=div(sub(d[2],m[2]),sub(m[1],m[2]))
    balanced=((x,rest(x),zero),(rest(x),sub(x,t),t),(zero,t,rest(t)))
    # Preserve all release. Equality in the two-row dual bound.
    r,s=sub(d[2],m[2]),sub(b[2],a[2])
    den=determinant(a[0],a[1],m[0],m[1])
    u=div(determinant(s,a[1],r,m[1]),den)
    v=div(determinant(a[0],s,m[0],r),den)
    assert u[0]>0 and v[0]>0 and den[0]>0
    locked=((x,rest(x),zero),(rest(x,u),sub(x,v),zero),(u,v,one))
    # No upstream movement.
    h,k=div(d[0],m[0]),div(r,m[1])
    forward=((h,zero,zero),(rest(h),rest(k),zero),(zero,k,one))

    def tight(interval,target):
        assert interval[0] <= target <= interval[1] and interval[1]-interval[0]<F(1,10**8)

    def dot(row,y):
        return add(*(mul(w,z) for w,z in zip(row,y)))

    doc=Path(__file__).with_name('Joint.md').read_text()
    for label,W,active in (('1.00000000',balanced,0),('1.01689014',locked,2),
                           ('1.19673484',forward,1)):
        for col in zip(*W):
            assert all(v[0]>=0 for v in col)
            tight(add(*col),1)
        for row,target in zip(W,d):
            tight(sub(dot(row,m),target),0)
        gains=[add(*row) for row in W]
        if W is balanced:
            for gain in gains:
                tight(gain,1)
        else:
            assert all(i==active or g[1]<gains[active][0] for i,g in enumerate(gains))
        lo,hi=gains[active]
        assert F(label)-F(1,200000000)<lo<=hi<F(label)+F(1,200000000)
        assert label in doc
        positive=[]
        for j,(morning,whole) in enumerate(card):
            direct=[sub(y,dot(row,morning)) for y,row in zip(whole,W)]
            tight(add(*direct),(2,8,2)[j])
            for i,value in enumerate(direct):
                if W is locked and j==i==2:
                    # Exactly zero by Cramer's rule for u and v.
                    tight(value,0)
                else:
                    assert value[0]>0
                    positive.append(value[0])
        print(label,'gain bounds',float(lo),float(hi),'least positive direct exceeds',
              float(min(positive)-F(1,10**10)))


if __name__=='__main__':
    check()
