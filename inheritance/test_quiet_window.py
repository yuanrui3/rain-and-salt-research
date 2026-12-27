"""Check the construction by iterating, rounding with integer remainders."""
from fractions import Fraction as F
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import quiet_window as q
from test_frozen_product import iterate


def check(k):
    g = q.goal(k)
    assert 0<q.STARTS[0]<q.STARTS[1]<q.C<g<1
    assert q.SCALE*q.C==F(217,2)
    assert g-q.C<=F(81,56)*q.D
    x = list(q.STARTS)
    approx = [(-2.,float(v)) for v in x]
    floating = q.binary(k)
    for n,expected in enumerate(q.exact(k)):
        assert x[1]-x[0]==F(1,4096)*F(3,4)**n
        values = []
        for v in x:
            base,rem = divmod(255*17*v.numerator,20*v.denominator)
            values.append(base+int(2*rem>=20*v.denominator))
        assert tuple(values)==expected
        assert expected==((108,108) if n<=k else (108,109) if n==k+1 else (109,109))
        assert all(h==-2 for h,_ in approx)
        assert tuple(int(255*(.85*v)+.5) for _,v in approx)==floating[n]
        x = [v+(g-v)/4 for v in x]
        approx = [iterate(h,v,1800,0.,1.,float(g),.5) for h,v in approx]
    if k>=128:
        assert set(floating)=={(108,108)}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for k in q.WINDOWS:
        check(k)
    buf = StringIO()
    with redirect_stdout(buf):
        q.report()
    assert buf.getvalue() in Path(__file__).with_name('QuietWindow.md').read_text()
    print(buf.getvalue(),end='')
