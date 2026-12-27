"""All complete words through 17, plus a rational transition count through 127."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
from collections import defaultdict
import numpy as np
import quiet_chance as a


def check(p,counts,unequal,exact,lost,extra):
    s = 2**p
    trans = [[round(F(3*i+g,4)) for i in range(s+1)] for g in (0,s)]
    for row in trans:
        assert row==sorted(row)
    t = np.array(trans)
    words = np.arange(2**17,dtype=np.int64)
    l,h = np.zeros_like(words),np.full_like(words,s)
    x,y = np.full_like(words,-1),np.ones_like(words)
    for n in range(18):
        hit = (x<0)&(y>=0)
        saved = (2*l<s)&(2*h>=s)
        for bits,expected in [(hit,exact),(saved,counts),(hit&~saved,lost),(saved&~hit,extra)]:
            assert np.count_nonzero(bits)==expected[n]*2**(17-n)
        g = (words>>n)&1
        l,h = t[g,l],t[g,h]
        shift = (2*g-1)*4**n
        x,y = 3*x+shift,3*y+shift
    # Keep a single counted sink for all equal pairs, including its self transitions.
    masses = {(0,s):1}
    for n in range(128):
        assert sum(masses.values())==2**n
        assert sum(k for (i,j),k in masses.items() if i<s//2<=j)==counts[n]
        if n==127:
            break
        nxt = defaultdict(int)
        for (i,j),k in masses.items():
            for row in trans:
                v,w = row[i],row[j]
                nxt[(v,w) if v!=w else (0,0)] += k
        masses = nxt
    assert 2**127-masses[0,0]==unequal<2**127
    assert F(127*unequal,2**127-unequal)<F(71,10**12)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    buf = StringIO()
    with redirect_stdout(buf):
        a.report(check)
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietChance.md').read_text()
