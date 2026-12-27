"""Strict and closed transfer endpoints."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import shared_mass as s


def check():
    start = [F(1)]*5
    for gains,want in [
            ((0,0,0,1,2),(1,1,True)),
            ((0,0,0,1,1),(1,1,True)),
            ((0,1,0,1,2),None),
            ((2,0,0,2,2),None),
            ((0,1,0,2,2),(F(1,2),1,False)),
            ((0,0,3,4,5),(F(1,4),F(1,3),False)),
            ((0,0,0,0,1),None),
            ((0,0,0,-1,1),None),
            ((0,0,0,F(1,2),1),None),
            ((-1,-2,-3,2,3),(F(1,2),1,True))]:
        result = s.interval(start,gains,F(1))
        assert result==want
        s.probe(start,gains,F(1),result)
    assert sum(n*(n-1) for n in (45,42,39,38))==6590
    out = StringIO()
    with redirect_stdout(out):
        s.report()
    text = Path(__file__).with_name('SharedMass.md').read_text()
    assert out.getvalue() in text
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
