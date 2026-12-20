"""Check aggregate identities, decision rules and printed values separately."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

from surface import HEADER,CHANNELS,verify_slopes


def parse(text,prior):
    rows = iter(text.splitlines())
    assert next(rows)==HEADER
    results = {}
    for step,fit,signal in product(('2','10'),('original','svd'),CHANNELS):
        tokens = next(rows).split()
        assert tokens[:3]==[step,fit,signal] and len(tokens)==20
        n,*hits = map(int,tokens[3:12])
        assert n==(1 if signal=='frost' else 64)
        for p,m,z,k in (hits[:4],hits[4:]):
            assert p+m+z==512*n and min(p,m,z,k)>=0 and k<=min(512,p,m)
        assert hits[4]<=hits[0] and hits[5]<=hits[1] and hits[7]<=hits[3]
        a,b,d,gap = map(D,tokens[12:16])
        fraction = tokens[16]
        ps = list(map(D,tokens[17:]))
        tol = D('2e-14')
        assert min(a,b,d,gap)>=0 and a<=b+tol and abs(d-b-gap)<=tol
        assert (gap>0)==(hits[3]>0)
        if d:
            assert abs(D(fraction)-gap/d)<=tol and 0<=D(fraction)<=1
        else:
            assert fraction=='undefined'
        if signal=='frost':
            assert b==d and not hits[3]
        if not hits[0] or not hits[1]:
            assert abs(a-d)<=tol
        for x,y in zip(ps,(a,b,d),strict=True):
            assert abs(10*x-y)<=tol
        verify_slopes(prior,step,signal,(float(a),float(b)))
        results[step,fit,signal] = hits,ps,gap,fraction
    assert next(rows,None) is None
    return results


def table(data):
    for (step,fit,signal),(hits,values,gap,fraction) in data.items():
        if fit!='original':
            continue
        proportion = '–' if fraction=='undefined' else format(float(fraction)*100,'.5g')+'%'
        cells = [step,signal,*map(str,hits[:4]),str(hits[7]),
                 *(format(float(v),'.7g') for v in values),format(float(gap),'.6g'),proportion]
        yield '| '+' | '.join(cells)+' |'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    root = Path(__file__).resolve().parent
    prior = (root/'results.txt').read_text('ascii').splitlines()
    data = parse((root/'spatial.txt').read_text('ascii'),prior)
    paper = (root/'Surface.md').read_text('utf8')
    assert list(table(data))==[r for r in paper.splitlines() if r.startswith(('| 2 |','| 10 |'))]
    print('PASS sign counts, nesting, archive slopes, 10% widths, fractions and display')
