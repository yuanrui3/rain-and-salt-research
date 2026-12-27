"""Centered integer and rational checks of the four replays."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import quiet_replay as a


def update(v,g):
    diff = F(float(g-F(v)))
    quarter = F(float(diff/4))
    return float(F(v)+quarter)


def check():
    text = Path(__file__).with_name('QuietStorage.md').read_text()
    assert 'witness '+a.PREFIX+' '+a.PERIOD in text
    assert (len(a.PREFIX),len(a.PERIOD),a.N)==(25,15,17520)
    word = a.PREFIX+a.PERIOD*1167
    lo,hi = -1,1
    f = [0,4096]
    x,y = [0.,1.],[108.,109.]
    returns = []
    hits = [[],[],[],[]]
    for i,(record,b) in enumerate(zip(a.replay(),word)):
        assert record==(lo<0<=hi,tuple(f),tuple(x),tuple(y))
        if i>=25 and (i-25)%15==0:
            returns.append(tuple(f))
        for row,flag in zip(hits,[lo<0<=hi,f[0]<2048<=f[1],x[0]<.5<=x[1],y[0]<108.5<=y[1]]):
            if flag:
                row.append(i)
        g = int(b)
        d = (2*g-1)*(1<<(2*i))
        lo,hi = 3*lo+d,3*hi+d
        f = [round(F(3*v+4096*g,4)) for v in f]
        x = [update(v,g) for v in x]
        y = [update(v,108+g) for v in y]
    assert i==17519 and len(returns)==1167 and len(set(returns))==1
    assert hits[0]==hits[2]==hits[3] and len(hits[0])==4 and hits[0][-1]==25
    assert hits[1]==hits[0][:3]+list(range(25,17520,15))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    buf = StringIO()
    with redirect_stdout(buf):
        a.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietReplay.md').read_text()
