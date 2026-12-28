"""Reconcile the reader examples with the archived camera calculations."""
from fractions import Fraction as F
from pathlib import Path
from math import atan,degrees,ceil

HERE = Path(__file__).resolve().parent
OBS = HERE.parent/'observability'


def rows(name):
    return [line.split() for line in (OBS/name).read_text().splitlines()[1:]]


def facts():
    shifted, = [r for r in rows('contact-projection.txt')
                if r[:2]==['1500','3/5'] and r[3]=='1/16']
    assert shifted[-3:]==['separate','overlap','overlap']
    yield 0,f'{float(shifted[2]):.3f} pixel shift'
    yield 0,f'combined reading tolerance of {2*float(F(shifted[3])):.3f} pixel'
    cases = rows('opposed.txt')
    sel = {tuple(r[:4]) for r in cases if r[6:8]==['1','0']}
    assert len(sel)==10
    yield 0,f'{len(sel)} additional settings out of {len(cases)}'
    angles = rows('toe-angle.txt')
    assert len(angles)==len(sel) and {tuple(r[:4]) for r in angles}==sel
    for r in angles:
        assert r[6]=='attained'
        assert r[5]==f'{degrees(atan(float(F(r[4]))))*3600:.6f}'
    vals = [float(r[5]) for r in angles]
    yield 0,f'at most {max(vals):.3f} arcseconds per camera'
    yield 0,'No images of the pilot were recorded.'
    yield 2,f'{min(vals):.6f} and {max(vals):.6f} arcseconds'
    key = ['1500','3/5','1/16']
    a,b = [r for r in cases if r[:3]==key and r[3] in ('1/40','1/20')]
    assert a[6:8]==['1','0'] and b[6:8]==['1','1']
    assert F(a[3])<F(a[8])==F(b[8])<=F(b[3])
    yield 2,f'{float(F(a[8])*1000):.3f} µm'
    yield 1,f'{1000*F(a[3])} µm of vertical uncertainty'
    yield 1,f'Allowing {1000*F(b[3])} µm brought it back'
    angle, = [float(r[5]) for r in angles if r[:4]==a[:4]]
    assert angle<1.83
    yield 1,f'up to {ceil(100*angle)/100:.2f} arcseconds'
    yield 2,f'{angle:.6f} arcseconds per camera'


def check(text,claims):
    for i,phrase in claims:
        assert phrase in text[i],phrase


if __name__=='__main__':
    docs = [(HERE.parent/'PAPER.md').read_text(),(HERE/'Evidence.md').read_text(),
            (OBS/'Opposed.md').read_text()]
    claims = list(facts())
    check(docs,claims)
    for index,phrase in claims:
        altered = docs.copy()
        altered[index] = docs[index].replace(phrase,'?')
        try:
            check(altered,claims)
        except AssertionError:
            continue
        raise AssertionError(phrase)
    print('PASS',len(claims),'camera claims and mutations')
