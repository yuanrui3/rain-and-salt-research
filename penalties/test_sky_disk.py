"""Complete squares and verify the horizontal direction independently."""
from fractions import Fraction as F
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
import sky_disk as s


def check():
    for offset in (0,F(-1,2),1):
        assert s.disk(1,0,1,0,0,offset)==('interior',(0,0,offset))
    assert s.disk(1,1,1,0,0,1)==('line',None)
    assert s.disk(1,0,1,-2,0,5)==('boundary',None)
    assert s.disk(1,0,1,-1,0,2)==('boundary',None)
    for mode,kind,m,_,_ in s.c.matrices():
        signs,method,pt = s.analyze(m)
        target = (mode,kind)==('continuous','transfer')
        assert signs==(['H','L'] if target else ['H','H'])
        def value(x,y):
            v = (3*x,3*y,99)
            return sum(v[i]*m[i][j]*v[j] for i in range(3) for j in range(3))/400
        a = (value(1,0)+value(-1,0))/2-value(0,0)
        d = (value(0,1)+value(0,-1))/2-value(0,0)
        b = (value(1,1)-value(-1,1)-value(1,-1)+value(-1,-1))/8
        if target:
            assert method=='line' and min(a,d)<0
            continue
        x,y,z = pt
        assert method=='interior' and x*x+y*y<1 and z==value(x,y)>0
        assert a>0 and d-b*b/a>0
        for u,v in ((0,0),(1,0),(0,1),(-1,0),(0,-1),(F(3,5),F(4,5))):
            assert value(u,v)==z+a*(u-x+b*(v-y)/a)**2+(d-b*b/a)*(v-y)**2


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    buf = StringIO()
    with redirect_stdout(buf):
        s.report()
    assert buf.getvalue() in Path(__file__).with_name('SkyDisk.md').read_text()
    print(buf.getvalue(),end='')
