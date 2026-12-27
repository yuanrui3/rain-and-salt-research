"""Integer midpoint and tie parity checks, restricted to this normal range."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import quiet_limit as a


def rn(x):
    if x==0:
        return F(0)
    assert x>0
    e = x.numerator.bit_length()-x.denominator.bit_length()
    if x < F(2)**e:
        e -= 1
    assert -100 <= e <= 10
    u = F(2)**(e-52)
    i, r = divmod(x,u)
    return (i+int(2*r>u or (2*r==u and i%2==1)))*u


def check(k):
    c = F(434,867)
    g = rn(c+F(9,8192)*3**(k+1)/(4**(k+1)-3**(k+1)))
    assert g == float(a.q.goal(k))
    x = [rn(c-F(i,4096)) for i in (5,4)]
    native, codes = a.trace(k)
    assert len(native)==len(codes)==161
    assert codes[:k+3]==a.q.binary(k)
    coeff = rn(F(17,20))
    for i in range(161):
        assert tuple(x)==native[i]
        assert tuple(int(rn(rn(255*rn(coeff*v))+F(1,2))) for v in x)==codes[i]
        x = [rn(v+rn(rn(g-v)/4)) for v in x]
    assert tuple(x)==native[-1]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert rn(1+F(1,2**53))==1
    assert rn(1+F(3,2**53))==1+F(1,2**51)
    for k in range(1,129):
        check(k)
    buf = StringIO()
    with redirect_stdout(buf):
        a.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietLimit.md').read_text()
