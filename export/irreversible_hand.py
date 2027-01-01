"""Exact numerical landmarks for the two continuous depth arguments."""
from fractions import Fraction as F


def surplus(t):
    return (F(78,5)-F(56,5)*t)*t


def check():
    h=F(1,2)
    p=F(39,56)
    m=surplus(p)
    f=surplus(1)
    d=m-f
    assert F(128,5)-F(112,5)*p==10
    assert (surplus(h),m,f,d)==(5,F(1521,280),F(22,5),F(289,280))
    assert F(56,5)*(1-p)**2==d
    # Entries at peak and end, no trajectory sampling.
    for storage,target_peak,target_error in (
            (0,m,d),(d/2,F(2753,560),F(289,560)),(d,f,d)):
        y=m-storage
        assert y==target_peak
        assert max(m-y,y-f)==target_error
        assert 10*p+y+storage==m+10*p
        intake_end=F(72,5)-y
        assert 10*p<=intake_end<=10 and intake_end==10-(d-storage)
        assert y+intake_end==F(72,5)
        shared=5-storage
        assert 0<shared<=y
        # The alternative trajectory remains at 14.4 after the fork.
        flat=F(36,5)
        assert 5+F(22,5)*(1-h)==flat
        assert F(22,5)+4*storage<=F(72,5)
        detect=F(3,4)
        assert F(128,5)-F(112,5)*detect==F(44,5)<F(72,5)
        at_detect=5+F(22,5)*(detect-h)-storage
        assert at_detect==shared+F(11,10)
        assert at_detect+(F(22,5)+4*storage)*(1-detect)==flat
    assert m-d/2<5<m
    print('PASS peak, final, storage, relative loss and observed fork landmarks')


if __name__=='__main__':
    assert __debug__
    check()
