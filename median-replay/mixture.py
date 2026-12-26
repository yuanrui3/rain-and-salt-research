"""Post hoc forecast sensitivity of two fixed rules from printed channel RMS."""
from fractions import Fraction as Q
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def margins(text,prior,normal):
    # Use the upper end of the previously reported cut-width rounding cell.
    width = Q(re.search(r'Total cut enclosure width is ([0-9.e+-]+)\.',prior)[1])
    assert 0<width<=Q('1e-15')
    error = width*Q('1.000001')*(4 if normal else 1)
    section = text.split('## Normal chord\n')[1].split('## Roughness\n')[int(not normal)]
    out = []
    for t in ('-2','-3','-4'):
        def bounds(name):
            prefix = '| '+t+' | '+name+' | '
            row, = [s for s in section.splitlines() if s.startswith(prefix)]
            raw = row.split('|')[-2].strip()
            assert re.fullmatch(r'0\.\d{12}',raw)
            v,h = Q(raw),Q('5e-13')
            assert v>h
            return (v-h)**2-error,(v+h)**2+error
        l,h = bounds('Equal blend')
        x,y = bounds('Median heat')
        out.append((l-y,h-x))
    return tuple(out)


def threshold(a,b):
    if not a[0]<=a[1]<0<b[0]<=b[1]:
        raise ValueError('Expected a negative margin and a positive margin')
    return tuple(v/(v-u) for u,v in zip(a,b))


def mean(u,v):
    return tuple((x+y)/2 for x,y in zip(u,v))


def nearest(a,b,c):
    # Starting from thirds, break even after the largest gain is exhausted.
    if not (c[0]>b[1] and b[0]+2*a[0]>0):
        raise ValueError('Requires ordered gains and a positive second leg')
    return tuple(x-Q(1,3) for x in threshold(a,b))


def summaries(text,prior):
    for n in (True,False):
        a,b,c = margins(text,prior,n)
        yield threshold(a,b),threshold(a,c),threshold(a,mean(b,c)),nearest(a,b,c)


if __name__=='__main__':
    for results in summaries((HERE/'Results.md').read_text(),
                             (HERE.parent/'return-risk/Results.md').read_text()):
        print([tuple(round(float(x)*100,7) for x in pair) for pair in results])
