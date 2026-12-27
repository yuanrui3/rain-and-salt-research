"""Reconstruct probability threshold claims from exact registration reports."""
from fractions import Fraction as F
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def extract(path,key):
    lines = (root/'registration-law'/path).read_text().splitlines()
    match, = [line.split() for line in lines if line.startswith(key)]
    return match


def claims():
    for mode,prob in [('low',0),('high',F(123,256))]:
        _,_,_,_,a,b,w,l,h = extract('ZeroCov.md',mode+' ')
        w = F(w)
        assert 0<w<1 and w*int(a)+(1-w)*int(b)==0
        assert F(l)==F(h)==prob
    yield 'two distributions with zero correlation'
    yield '0% and 48.05%'
    assert round(100*prob,2)==F(4805,100)
    upper = 2*F(extract('CovLimit.md','256 ')[-1])
    assert upper/2<F(855,10000)
    yield 'less than 8.55 percentage points'
    lo,hi,a,b,g,h = map(F,extract('CovRefine.md','6 ')[1:])
    assert 0<a<b<hi<upper and 0<g<h and lo-b<=g<=h<=hi-a
    u,v = map(F,extract('CovRefine.md','threshold ')[1:])
    assert F(5969,10000)<u==F(1,10)/hi<v==F(1,10)/a<F(5978,10000)
    yield 'impossible at A = 0.5969'
    yield 'feasible at A = 0.5978'
    assert h*100<F(1064,100000)
    yield 'within 0.01064 percentage points'


def audit(text,items):
    for s in items:
        if text.count(s)!=1:
            raise ValueError(s)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    appendix = (root/'Appendices.md').read_text().split('## D. Registration')[1].split('## E.')[0]
    summary = (root/'article/Evidence.md').read_text().split('## 4.')[1].split('## 5.')[0]
    items = list(claims())
    for text,parts in [(appendix,items),(summary,items[:2])]:
        audit(text,parts)
        for item in parts:
            try:
                audit(text.replace(item,'?'),parts)
            except ValueError:
                continue
            raise AssertionError(item)
    print('PASS exact mixture and threshold claims and eight removed phrases')
