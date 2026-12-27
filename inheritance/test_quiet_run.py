"""Independently enumerate all full histories, rounding with integer arithmetic."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
from pathlib import Path
import quiet_run as m


def words():
    flags = [[False]*3 for _ in range(13)]
    count = 0
    for word in product((108,109),repeat=13):
        count += 1
        x,y,den = 108,109,1
        last = True
        for i,g in enumerate(word):
            x,y,den = 3*x+g*den,3*y+g*den,4*den
            split = (2*x+den)//(2*den)!=(2*y+den)//(2*den)
            flags[i][0] |= last
            flags[i][1] |= split
            flags[i][2] |= last and split
            last = split
    assert count==8192
    assert list(m.rows())==[(i,*v) for i,v in enumerate(flags)]


def boundary():
    t = F(217,2)
    for d in [F(1,6)+F(i,1024) for i in (-1,0,1)]:
        for x in [t-d,t,t-d+F(1,2048),t-F(1,2048),t-d/2]:
            def split(u,v):
                return int(u+F(1,2))!=int(v+F(1,2))
            now = split(x,x+d)
            assert m.contains(x,d)==now
            for goal in (108,109):
                future = split((3*x+goal)/4,(3*(x+d)+goal)/4)
                assert m.persist(x,d,goal)==(now and future)
                if d<=F(1,6):
                    assert not (now and future)
    x,y = F(108),F(109)
    for _ in range(14):
        assert x<t<=y
        x,y = (3*x+t)/4,(3*y+t)/4


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    words()
    boundary()
    buf = StringIO()
    with redirect_stdout(buf):
        m.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietRun.md').read_text()
