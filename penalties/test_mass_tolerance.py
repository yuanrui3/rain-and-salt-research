"""Exact equalities on the RMS threshold and published columns."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import mass_tolerance as m


def verify():
    for base in (F(0),F(1,8),F(2)):
        for factor in (0,F(1,2),1,F(1001,1000),2):
            a,b = base**2,(base+factor*m.TOL)**2
            assert m.measure(a,b)[0]==('T' if factor<=1 else 'H')
            assert m.measure(b,a)[0]==('T' if factor<=1 else 'L')
    out = StringIO()
    with redirect_stdout(out):
        m.report()
    rows = [line.split()[1::2] for line in out.getvalue().splitlines()]
    assert [''.join(x) for x in zip(*rows,strict=True)]==['LHHHH','LHHLT','LHHLL','LHHLL']
    assert out.getvalue() in Path(__file__).with_name('MassTolerance.md').read_text()
    print(out.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
