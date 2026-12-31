"""Rational checks of the bands and strict inequalities in Domain.md."""
from fractions import Fraction as F
from pathlib import Path


def check():
    c,rho = F('59.4'),F('.95')
    init = F('135')*F('.9')-F('75.6')
    assert init==F('45.9')<c-12-rho
    assert 47*c/48>F('58.10')
    # Each row is a restriction on the first visible corner.
    for i,l,h,top in ((1,'56.50','58.10',F('58.10')),(7,'44.455','45.895',init)):
        lo,hi = F(l),F(h)
        assert c-2*i-rho<=lo<hi<=c-2*i+rho
        assert c-2*i-1<lo<hi<=top
        assert (hi-lo)/2*(1+F(23-i,48))>rho
        assert c-2*(i+1)+rho<c-2*i-1
    assert c-49>0
    assert '44.455,45.895' in Path(__file__).with_name('Domain.md').read_text()
    print('PASS initialization, committed range and weighted-width inequalities')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
