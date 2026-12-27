"""Check boundary identities independently of the library's last-bit rounding."""
from fractions import Fraction as F
from itertools import product
from math import nextafter,inf
from pathlib import Path
import liquid_zero as z


def verify():
    data = iter(z.cases())
    for b,n,tail in product((F(1,2),F(1),F(2),F(4)),range(2,13),(0,900)):
        q = 1+b/2
        u = F(tail,3600)
        initial = sum(q**j/2 for j in range(n))+q**n*u
        center = float(initial)
        for expected,h in enumerate((nextafter(center,-inf),center,nextafter(center,inf))):
            side,used,actual,exact,old = next(data)
            assert side==expected-1
            dt = u or F(1,2)
            residue = (F(h)-initial)/q**(n-int(not tail))
            heat = residue if residue<=0 else residue/(1+b*dt)
            rime = 3*dt/8 if heat<0 else 0
            assert exact==(heat,rime)
            assert actual==old if not used else actual[0]>0 and actual[1]==0
            for v,x in (actual,old,exact):
                depth = max(0,-F(v))
                assert depth<F(1,10**10) and 0<=x<=1
                # Both smoothstep arguments are bounded by depth.
                assert 255*3*depth**2<F(1,2) and z.codes(v,x)==(0,0)
    assert next(data,None) is None
    text = Path(__file__).with_name('LiquidZero.md').read_text()
    lines = text.split('```')[1].strip().splitlines()
    assert len(lines)==3
    for side,line in enumerate(lines):
        n,used,*rest = map(int,line.split()[1:])
        assert n==88 and 0<=used<=n
        values = [used if side<2 else 0,n-used if side==2 else 0,used if side==0 else 0,0]
        assert rest==values*2


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    z.report()
