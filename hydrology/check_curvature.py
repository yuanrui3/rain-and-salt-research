"""Independent rational bounds for the scalar residual examples."""
from fractions import Fraction as F
from pathlib import Path


def check():
    assert __debug__
    # Endpoint values and the sole stationary point of 1-4v+3v^2.
    v = F(2,3)
    assert 6*v-4 == 0
    assert [(1-t)*(1-3*t) for t in (0,v,1)] == [1,-F(1,3),0]
    assert 2*3+18 == 24 and 3*18+54 == 108
    cases = ((0,0,2,0,1,F(1,6),F(1,6)),
             (-F(3,16),-F(3,16),2,F(1,4),F(3,4),F(1,48),F(1,6)),
             (-1,1,0,F(1,2),1,F(1,4),F(1,2)))
    for a,b,m,left,right,sharp,audit in cases:
        def arch(t):
            return a*(1-t)+b*t+F(m,2)*t*(1-t)
        assert arch(left)==0 and arch(right)==max(0,b)
        assert left < right and arch((left+right)*F(1,2)) > 0
        # Integrate by the exact three-point formula for quadratics.
        value = (right-left)*(arch(left)+4*arch(F(left+right,2))+arch(right))/6
        bare = (max(0,a)+max(0,b))*F(1,2)
        assert value==sharp and value<=audit==bare+F(m,12)
        if m:
            assert bare==0<value
    def accumulated(n):
        return 24*n*F(1,n)**3/12
    assert accumulated(32)==16*accumulated(128)
    assert '| 1/48 | 1/6 |' in Path(__file__).with_name('Curvature.md').read_text()
    print('PASS signs, arch integrals and refinement scaling')


if __name__ == '__main__':
    check()
