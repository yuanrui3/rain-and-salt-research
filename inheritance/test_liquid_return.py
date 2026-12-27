"""Independently round the closed-form suffix and check both references."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import liquid_return as r


def rounding(value):
    whole,rem = divmod(value.numerator*255,value.denominator)
    return whole+int(2*rem>=value.denominator)


def closed(initial,i):
    h,x = initial
    depth = max(F(0),F(i,2)-F(h))
    goal = F(3,4)
    fraction = goal+(F(x)-goal)*goal**i
    def gate(t):
        return F(1) if t>=1 else 3*t**2-2*t**3
    return rounding(gate(depth*F(4,5))),rounding(fraction*17/20*gate(depth*F(5,8)))


def verify():
    hist = Counter()
    for side,used,actual,exact,old in r.z.cases():
        direct = [closed(exact,i) for i in range(49)]
        assert direct == r.extend(exact,True)[1]
        assert all(a==tuple(b) for a,b in zip(direct,r.extend(old,False)[1],strict=True))
        predicted = r.extend(actual,False)[1]
        assert all(a[0]==b[0] for a,b in zip(direct,predicted,strict=True))
        times = [i for i in range(49) if direct[i][1]!=predicted[i][1]]
        assert bool(times)==(actual[1]!=old[1])
        if times:
            assert side==-1 and used
            assert times==[i for i,x in enumerate(direct) if x!=closed(actual,i)]
        hist[tuple(times)] += 1
    assert sum(hist.values())==264
    a,b = r.control()
    for states,codes in (a,b):
        assert codes==[closed(states[0],i) for i in range(49)]
    assert r.differences(a,b)==((),tuple(range(1,14))+(15,17,27))
    assert a[1][27]==(255,163) and b[1][27]==(255,162)
    scale = F(255*17,20)
    assert b[0][27][1]*scale<F(325,2)<a[0][27][1]*scale
    assert F(325,2)<b[0][28][1]*scale<F(3,4)*scale<F(327,2)
    assert F(3,4)*scale==F(2601,16)
    assert r.span((1,2,4,6))==(1,6,(4,6)) and r.span(()) is None
    return hist


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    buf = StringIO()
    with redirect_stdout(buf):
        r.report()
    article = Path(__file__).with_name('LiquidReturn.md').read_text()
    assert buf.getvalue().splitlines()[-1] in article
    a,b = r.control()
    for i in (26,27,28):
        x,y = (float(row[0][i][1]*F(255*17,20)) for row in (a,b))
        assert f'| {i} | {x:.6f} | {y:.6f} | {a[1][i][1]} and {b[1][i][1]} |' in article
    print(buf.getvalue(),end='')
