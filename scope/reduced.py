"""Reconstruct three aggregates from prior scores and bound interaction drift."""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path
import re

from test_margins import bounds

METHODS = ('main','both','scaled','coarse','step60','limit','endpoint','history','schedule')
CHANNELS = ('ice','rough','normal')
COMPARATORS = ('main','scaled','coarse')
HALF = F(5,10**12)


def read(text):
    rows = {}
    found_header = False
    for line in text.splitlines():
        cells = line.split()
        if cells[:1]!=['modes']:
            continue
        if cells=='modes method channel B H S I drift'.split() and not found_header:
            found_header = True
            continue
        if not found_header or len(cells)!=8:
            raise ValueError('malformed modes table')
        key = tuple(cells[1:3])
        if key in rows or any(not re.fullmatch(r'[0-9]+\.[0-9]{11}',s) for s in cells[3:]):
            raise ValueError(f'duplicate or malformed score {key}')
        values = tuple(map(F,cells[3:]))
        if abs(4*values[3]-values[4])>6*HALF:
            raise ValueError(f'drift check failed {key}')
        rows[key] = values
    if set(rows)!=set(product(METHODS,CHANNELS)):
        raise ValueError('expected nine methods crossed with three channels')
    return rows


def reduced(rms):
    b,u,v,i = (x*x for x in rms)
    return b+u+v+i,4*(u+i),4*(v+i)


def intervals(rms):
    if len(rms)!=4 or min(rms)<0:
        raise ValueError('expected four nonnegative magnitudes')
    fixed = bounds(*reduced(rms))
    endpoints = [(max(F(0),x-HALF),x+HALF) for x in rms]
    corners = [bounds(*reduced(row)) for row in product(*endpoints)]
    outer = min(p[0] for p in corners),max(p[1] for p in corners)
    assert outer[0]<=fixed[0]<=16*rms[3]**2<=fixed[1]<=outer[1]
    return fixed,outer


def rank(a,b):
    if a[1]<b[0]:
        return 'lower'
    if b[1]<a[0]:
        return 'higher'
    return 'tie' if a[0]==a[1]==b[0]==b[1] else 'unresolved'


def display(square,up=False):
    """Round RMS outwards on a decimal grid without a floating square root."""
    scaled = F(square)*10**28
    units = isqrt(scaled.numerator//scaled.denominator)
    if up and units**2<scaled:
        units += 1
    return f'{units//10**14}.{units%10**14:014d}'


def tables(text):
    from reduced_check import verify
    rows = read(text)
    ranges = {k:intervals(row[:4]) for k,row in rows.items()}
    scores = ['| Channel | Method | Printed drift | Fixed low | Fixed high | Outer low | Outer high |',
              '|---|---|---:|---:|---:|---:|---:|']
    decisions = ['| Channel | Comparator | Printed | Fixed | Outer |',
                 '|---|---|---|---|---|']
    for c in CHANNELS:
        for m in METHODS:
            d = rows[m,c][-1]
            values = [display(d*d),*(display(x,j==1) for pair in ranges[m,c]
                                      for j,x in enumerate(pair))]
            scores.append('| '+' | '.join([c,m,*values])+' |')
        for m in COMPARATORS:
            actual = [rows[name,c][-1]**2 for name in ('both',m)]
            a,b = ([(x,x),*ranges[name,c]] for x,name in zip(actual,('both',m),strict=True))
            choices = [rank(x,y) for x,y in zip(a,b,strict=True)]
            decisions.append('| '+' | '.join([c,m,*choices])+' |')
    result = '\n'.join(decisions+['',*scores])
    verify(text,result,ranges)
    return result


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    here = Path(__file__).resolve().parent
    result = tables((here.parent/'penalties/weather.txt').read_text())
    assert result in (here/'ArchiveResults.md').read_text()
    print('PASS 27 intervals and nine paired decisions under both reporting rules')
