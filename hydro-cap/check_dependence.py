"""Finite scalar checks of the two-hour calculation. No weather or engine calls."""
from fractions import Fraction as F
from pathlib import Path


def check():
    assert __debug__
    C=F(297,5)
    X=C-8
    # First two alternating partial sums enclose exp(-1/48).
    low=1-F(1,48)
    high=low+F(1,2*48**2)
    assert 0<low<high<1 and (1-low)*C<2 and X<low*C
    assert X>F(9,10)*135-F(378,5)
    assert high*X<C-2<low*C<high*C<low*X+8<C
    assert 8-(1-low)*C>1

    def losses(p):
        # Integrals between the 0, 8 and 16 mm atoms for each possible total.
        return tuple(8*((p-int(y==0))**2+(1-p-int(y<=8))**2) for y in (0,8,16))

    quarter=F(1,4)
    for q in (F(0),F(1,8),quarter,F(1,3),F(1,2)):
        dist=(q,1-2*q,q)
        value=2*dist[1]-1
        assert value==1-4*q
        for p in (F(0),quarter,F(1,2)):
            excess=sum(w*(a-b) for w,a,b in zip(dist,losses(p),losses(q)))
            assert excess==16*(p-q)**2
            regret=max(0,value)-int(p<quarter)*value
            assert 0<=regret<=1 and regret**2<=excess
            if p==quarter and q<quarter:
                assert regret**2==excess
    prose=Path(__file__).with_name('Dependence.md').read_text()
    assert '16(p−q)²' in prose and '1−4q' in prose
    print('PASS analytical water inequalities, total-depth score and action regret')


if __name__=='__main__':
    check()
