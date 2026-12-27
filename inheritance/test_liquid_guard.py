"""Validate the sign gate and replay the independent work and state checks."""
from contextlib import redirect_stdout
from io import StringIO
from math import nextafter,inf
from pathlib import Path
from unittest.mock import patch
import liquid_guard as g
import test_liquid_product as baseline


def check():
    assert not g.guard(1.5,3600,-1.,2.)[0]
    tiny = nextafter(1.5,inf)
    assert g.strict(tiny,3600,-1.,2.) and not g.guard(tiny,3600,-1.,2.)[0]
    for a in (-.5,0.,.5):
        for duration in (1801,3600,4091):
            sample = (10.,duration,a,1.)
            assert g.strict(*sample) and g.guard(*sample)==(True,(duration+1799)//1800)
    for args in ((1,1800.5,0,1),(1,1800,0,0),(inf,1800,1,1),(1,3600,-1,inf)):
        assert g.guard(*args)==(False,0)
    original = g.p.liquid
    counts = []
    def replay(h,seconds,a,b):
        end = original(h,seconds,a,b)
        for i in range(len(end)):
            if end[i]>0:
                ok,cost = g.guard(float(h[i]),int(seconds[i]),float(a[i]),float(b[i]))
                counts.append(cost)
                if not ok:
                    end[i] = -1.
        return end
    with patch.object(g.p,'liquid',replay):
        first = baseline.replay()
    assert len(counts)==717 and sum(counts)==2174
    buf = StringIO()
    with redirect_stdout(buf):
        g.report()
    text = buf.getvalue()
    assert text.startswith(first)
    assert text.splitlines()[-2]=='training guards 717 2174'
    assert list(map(int,text.splitlines()[-1].split()[2:]))==[0,0,88,0,0,88,0,0]
    assert '2,174' in Path(__file__).with_name('LiquidGuard.md').read_text()
    print(text,end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
