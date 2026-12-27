"""Cross-check by radial intersections in the original slope coordinates."""
from fractions import Fraction as F
from math import sqrt, sin, cos, pi, fsum
from pathlib import Path
from cap_area import fraction,bracket,mixed,ellipse,moment


def polar(form,n):
    a,b,c,d,e,f = map(float,form)
    assert f>0
    def mass(k):
        t = (k+.5)*2*pi/n
        x,y = cos(t),sin(t)
        A = -(a*x*x+2*b*x*y+c*y*y)
        B = d*x+e*y
        r = (B+sqrt(B*B+A*f))/A
        assert 0<r<1
        return 1-1/sqrt(1+r*r)
    return fsum(mass(k) for k in range(n))/n/(1-1/sqrt(2))


def fixtures():
    assert moment(2,2,1,1)==F(1,24)
    for r in (F(1,10),F(1,4),F(1,3)):
        disk = (-1,0,-1,0,0,r*r)
        exact = (1-1/sqrt(1+float(r*r)))/(1-1/sqrt(2))
        lo,hi = map(float,fraction(disk))
        assert lo-1e-15<=exact<=hi+1e-15
    form = (-3,1,-2,F(1,9),F(-1,8),F(1,80))
    lo,hi = fraction(form)
    assert fraction((-2,1,-3,F(-1,8),F(1,9),F(1,80)))==(lo,hi)
    assert float(lo)-1e-14<polar(form,4096)<float(hi)+1e-14
    for bad in ((1,0,1,0,0,1),(-1,1,-1,0,0,1),(-1,0,-1,0,0,0),(-1,0,-1,0,0,1)):
        try:
            ellipse(bad)
        except ValueError:
            continue
        raise AssertionError("unsafe island accepted")


def check():
    fixtures()
    root = Path(__file__).resolve().parents[1]
    note = (root/'normal-geometry/CapArea.md').read_text()
    short = (root/'article/ShortPaper.md').read_text()
    assert "1.70966525% and 1.70966527%" in note
    assert "1.71% of the solid angle" in short
    for form in mixed():
        lo,hi = bracket(form)
        a,b,c,d,e,f = form
        assert bracket((c,b,a,e,d,f))==bracket((a,-b,c,-d,e,f))==(lo,hi)
        assert F("0.0170966525")<lo<hi<F("0.0170966527")
        assert F("0.01705")<lo<hi<F("0.01715")
        for n in (256,2048):
            assert lo<polar(form,n)<hi
    # Both original lighting reconstructions must support the text.
    archive = (root/'normal-geometry/lamp.txt').read_text().splitlines()
    for path in ("projection","bisectors"):
        for subset,kind,expected in (("all","byte",("58.53","69.08")),
                                     ("omit30","continuous",("30.13","29.95"))):
            for arm,v in zip(("main","both"),expected):
                row, = [s.split() for s in archive if s.split()[:4]==[path,subset,kind,arm]]
                assert format(float(row[6])*1e6,".2f")==v
            assert " to ".join(expected)+" millionths" in short
    print("PASS high-lamp area bounds, independent radial check and short-paper lighting values")


if __name__=='__main__':
    check()
