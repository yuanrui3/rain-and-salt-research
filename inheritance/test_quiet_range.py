"""Forward reachable intervals and an independent next-bin distance test."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import quiet_range as r
import quiet_window as q


def byte(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)


def replay(x,y,a,b,n,t):
    g = r.witness(y,a,t,n)
    assert a<=g<=b
    for _ in range(n):
        x += (g-x)/4
        y += (g-y)/4
    assert x<t<=y and byte(x)!=byte(y)
    return x,y


def check_grid():
    seen = set()
    totals = [[0]*3 for _ in range(2)]
    safe = spanning = distinct = 0
    for x,y,a,b in r.grid():
        seen.add((x,y,a,b))
        w = r.windows(x,y,a,b)
        low,high,gap = x,x,y-x
        flags = []
        for n in range(17):
            cut = byte(low)+F(1,2)
            split = gap>0 and high+gap>=cut
            assert split==any(i<=n and (j is None or n<=j) for i,j,_ in w)
            flags.append(split)
            low += (a-low)/4
            high += (b-high)/4
            gap -= gap/4
        assert all(i<=16 and (j is None or j<16) for i,j,_ in w)
        for i,j,t in w:
            u,v = replay(x,y,a,b,i,t)
            if j is None:
                assert a<=t<=b
                for _ in range(8):
                    u,v = (3*u+t)/4,(3*v+t)/4
                    assert u<t<=v
            if j is not None:
                replay(x,y,a,b,j,t)
        group = 2 if flags[-1] else int(any(flags))
        totals[0][group] += 1
        if not flags[0]:
            totals[1][group] += 1
            if a==b and not any(flags):
                safe += 1
                distinct += int(x!=y and byte(a)!=byte(x))
                spanning += int(byte(a)!=byte(x))
    assert len(seen)==2025
    assert 2*F(3,4)**16<F(1,4)
    assert totals==[[591,578,856],[591,114,240]]
    assert (safe,spanning,distinct)==(147,66,18)


def stress():
    for k in q.WINDOWS:
        x,y = [v*q.SCALE for v in q.STARTS]
        g = q.SCALE*q.goal(k)
        t = F(217,2)
        assert r.windows(x,y,g,g)==[(k+1,k+1,t)]
        replay(x,y,g,g,k+1,t)
    top = F(867,4)
    w = r.windows(0,top,0,top)
    assert w==[(0,None,F(2*j+1,2)) for j in range(217)]
    for _,_,t in w:
        replay(F(0),top,F(0),top,17,t)
    for args in [(1,0,0,1),(0,1,1,0),(0,1,0,217),(0,1.,0,1)]:
        try:
            r.windows(*args)
        except ValueError:
            continue
        raise AssertionError(args)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check_grid()
    stress()
    buf = StringIO()
    with redirect_stdout(buf):
        r.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietRange.md').read_text()
