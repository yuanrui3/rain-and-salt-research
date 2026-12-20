"""Independent sign certificates for the specific released fields and table."""
from fractions import Fraction as F
from pathlib import Path
from math import comb

HERE = Path(__file__).resolve().parent


def cast(p):
    # Degree elevation to four on [0,1] with no changes of variable.
    return [sum(p[j]*comb(i,j)/comb(4,j) for j in range(min(i+1,len(p))))
            for i in range(5)]


def number(q):
    return f'{float(q):+.5e}'.replace('e-0','e-').replace('-','−')


def check():
    records = (HERE/'results.txt').read_text().splitlines()[1:]
    assert len(records)==60
    seen, rows = set(), {}
    for line in records:
        time,ch,a,b,mode,gap,signs,roots,coeff = line.split()
        key = time,ch,a,b,mode
        assert key not in seen
        seen.add(key)
        p = list(map(F,coeff.split(',')))
        assert len(p)<=5
        assert sum(v/2**i for i,v in enumerate(p))==F(gap)
        if time in ('2','14','16'):
            assert p==[0] and signs=='0' and roots=='-'
        elif b=='omitted':
            assert max(cast(p))<0 and signs=='-' and roots=='-'
        elif mode=='matched':
            assert min(cast(p))>0 and signs=='+' and roots=='-'
        else:
            c,d,e = p
            assert d<0 and d+2*e<0 and signs=='+-' and F(gap)<0
            lo,hi,m = map(F,roots.split(':'))
            assert 0<lo<hi<1 and hi-lo<=F(1,2**24) and m==1
            assert c+lo*(d+lo*e)>0>c+hi*(d+hi*e)
            width, = {f'{10*float(x):.5f}' for x in (lo,hi)}
            rows[time,ch,'width'] = width
        if b=='table' and time in ('8','12'):
            rows[time,ch,mode] = number(F(gap))
    table = [line for line in (HERE/'Results.md').read_text().splitlines() if line.startswith('| ')][1:]
    expected = []
    for time in ('8','12'):
        for ch,name in (('rough','Roughness'),('normal','Normal')):
            cells = [rows[time,ch,k] for k in ('reference','matched','width')]
            expected.append('| '+' | '.join([time+' s',name,*cells])+' |')
    assert table==expected, expected
    print('PASS 60 polynomials, four strictly decreasing crossings and four table rows')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
