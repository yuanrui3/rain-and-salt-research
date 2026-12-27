"""Check the screen against a scalar recurrence and count replay visits anew."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from math import inf,nextafter
from pathlib import Path
from unittest.mock import patch
import liquid_screen as s
import test_liquid_product as baseline


def verify_path(h,seconds,a,b):
    x,y = F(h),float(h)
    for i in range(0,int(seconds),1800):
        dt = F(min(1800,int(seconds)-i),3600)
        if a<0:
            assert min(x,F(y))>=8*abs(F(a))
        new = (x+F(a)*dt)/(1+F(b)*dt)
        value = (y+float(a)*float(dt))/(1+float(b)*float(dt))
        assert new>=x/2>0 and value>=y/2>0
        x,y = new,value


def controls():
    for n in (1,2,3,32,64):
        for seconds in (n*1800,(n-1)*1800+1):
            for exponent in (-200,0,199):
                threshold = 2.**exponent
                a = -threshold/2**(n+2)
                assert not s.screen(nextafter(threshold,0),seconds,a,1.5)
                for h in (threshold,nextafter(threshold,inf)):
                    assert s.screen(h,seconds,a,1.5)
                    verify_path(h,seconds,a,1.5)
    small,large = 2.**-200,2.**200
    sub = nextafter(0.,1.)
    for h,a,b in ((small,large,sub),(large,large,1.5),(small,-sub,1.5),(small,0.,sub)):
        assert s.screen(h,64*1800,a,b)
        verify_path(h,64*1800,a,b)
    for case in ((sub,1800,0,1),(nextafter(large,inf),1800,0,1),
                 (1,1800,nextafter(large,inf),1),(1,1800,0,nextafter(1.5,inf)),
                 (1,0,0,1),(1,1800.5,0,1),(1,65*1800,0,1),(1,1,0,0)):
        assert not s.screen(*case)
    # Ignoring damping would allow this positive linear endpoint.
    assert 1.25-1>0 and not s.screen(1.25,3600,-1,1.5)
    assert not s.g.strict(1.25,3600,-1.,1.5)


def audit():
    original = s.g.p.liquid
    counts = [0,0,0,0]
    def recompute(h,sec,a,b):
        proposed = original(h,sec,a,b)
        for i,v in enumerate(proposed):
            if v<=0:
                continue
            args = float(h[i]),int(sec[i]),float(a[i]),float(b[i])
            x,t,source,damping = args
            n = len(range(0,t,1800))
            expected = (1<=n<=64 and F(1,2**200)<=x<=2**200 and
                        abs(source)<=2**200 and 0<damping<=1.5 and
                        F(x)>=max(0,-F(source))*4*2**n)
            assert s.screen(*args)==expected
            if expected:
                verify_path(*args)
                counts[int(source<0)] += 1
            else:
                ok,cost = s.g.guard(*args)
                counts[2] += 1
                counts[3] += cost
                if not ok:
                    proposed[i] = 0.
        return proposed
    with patch.object(s.g.p,'liquid',recompute):
        baseline_result = baseline.replay()
    assert counts==[355,38,324,928]
    buf = StringIO()
    with redirect_stdout(buf):
        s.report()
    output = buf.getvalue()
    assert output.startswith(baseline_result)
    lines = output.splitlines()
    assert lines[-4]=='training guards 717 928'
    assert lines[-2]=='training 355 38 324 928'
    assert list(map(int,lines[-3].split()[2:]))==[0,0,88,0,0,88,0,0]
    assert lines[-1].split()[1:3]==['0','0']
    return output


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    controls()
    text = Path(__file__).with_name('LiquidScreen.md').read_text()
    output = audit()
    for i in (0,1,2,3,5,6,8):
        assert output.splitlines()[i] in text
    print(output,end='')
