"""Recover excluded shares of pointwise contrast from rounded archive means."""
from fractions import Fraction as F
from pathlib import Path
import re

def band(token, digits, count):
    if not re.fullmatch(r'[0-9]+\.[0-9]{'+str(digits)+'}', token):
        raise ValueError('wrong printed precision')
    radius = F(1, 2*10**digits)
    return max(F(0),F(token)-radius)*count, (F(token)+radius)*count

def excluded(total, shared, exclusive):
    lo, hi = total
    a, b = shared
    if not (0<=lo<=hi and 0<=a<=b and a<=hi):
        raise ValueError('inconsistent sum bounds')
    if not exclusive and b<lo:
        raise ValueError('positive omitted sum with no exclusive sites')
    if lo==0:
        return None
    if not exclusive:
        return F(0), F(0)
    return max(F(0),1-b/lo), 1-a/hi

def rows(root):
    full = [s.split() for s in (root/'article/reader-action.txt').read_text().splitlines()]
    side = [s.split() for s in (root/'footprint/foot-boundary.txt').read_text().splitlines()]
    assert full[1]=='seconds channel direct order omission gap sites_positive'.split()
    assert side[0]=='seconds signed_mm changed shared wash_only stamp_only clear shared_changed rough normal excluded'.split()
    for t in ('10','12','13'):
        row, = [s for s in side if s[0]==t]
        n, left, right, dry = map(int,row[3:7])
        assert (n,left,right,dry)==((110,0,0,111) if t=='10' else (56,17,0,148))
        film = {'10':F(0),'12':F(17,41),'13':F(17,49)}[t]
        lo,hi=band(row[10],8,1)
        assert lo<=film<=hi
        yield t,'film',film,film
        for channel,col in [('rough',8),('normal',9)]:
            raw, = [s[3] for s in full if s[:2]==[t,channel]]
            result=excluded(band(raw,14,221),band(row[col],8,n),left+right)
            assert result is not None
            yield t,channel,*result

def percent(lo,hi):
    # Round the displayed endpoints outward to 0.00001 percentage point.
    scale = 10**7
    a,b = int(lo*scale), -((-hi*scale)//1)
    assert F(a,scale)<=lo<=hi<=F(b,scale)
    return f'{a/100000:.5f} {b/100000:.5f}'

def main(root):
    if not __debug__:
        raise SystemExit("Enable assertions")
    print("seconds channel omitted_percent_lower omitted_percent_upper")
    for t,c,lo,hi in rows(root):
        print(t,c,percent(lo,hi))

if __name__=='__main__':
    main(Path(__file__).resolve().parents[1])
