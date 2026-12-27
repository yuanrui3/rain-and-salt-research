"""Enumerate every endpoint word in scaled integers."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from fractions import Fraction as F
import quiet_binary as b


def oracle(*row):
    x,y,a,h = [int(v*4) for v in row]
    assert tuple(F(i,4) for i in (x,y,a,h))==row
    shifts = [0]
    den = 4
    flags = []
    for n in range(1,9):
        shifts = [3*s+(den//4)*g for s in shifts for g in (a,h)]
        assert len(shifts)==2**n
        ordered = sorted(set(shifts))
        assert max((v-u for u,v in zip(ordered,ordered[1:])),default=0)==(h-a)*3**(n-1)
        den *= 4
        x *= 3
        y *= 3
        def code(z):
            return (2*z+den)//(2*den)
        disc = any(code(x+s)!=code(y+s) for s in shifts)
        cont = x<y and code(x+min(shifts))!=code(y+max(shifts))
        flags.append((cont,disc))
    return flags


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    t = F(217,2)
    for d in (F(1,12),F(1,3)-F(1,10**20),F(1,3)):
        first = next(b.compare(t-d/2,t+d/2,t-F(1,2),t+F(1,2)))
        assert first==(True,d==F(1,3))
    out = StringIO()
    with redirect_stdout(out):
        b.report(oracle)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('QuietBinary.md').read_text()
