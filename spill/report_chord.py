"""Bound changes on the same pairs, without evaluating a new probe."""
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

from chord import limits
from paths import coefficients, neural2, GAPS, RANGE2
from report_response import load_model, contract

HERE = Path(__file__).resolve().parent


def data():
    w = load_model()
    paths = coefficients(w)
    assert paths==contract(w)
    rows = [line.split() for line in (HERE/'response.txt').read_text().splitlines()[5:29]]
    archive = {(m,F(d),c):(float(old),p) for m,d,c,_,_,old,_,p,*_ in rows}
    assert len(archive)==24
    for k,method in enumerate(('absolute','centered')):
        deriv = tuple(row[k] for row in paths)
        rate = neural2(deriv)
        for d in GAPS:
            new = limits(d,deriv)
            for c in ('roughness','normal'):
                old = min(d*d*rate[c],RANGE2[c])
                previous,lower = archive[method,d,c]
                assert abs(sqrt(old)-previous)<=1e-12
                if c=='roughness':
                    baseline = (F('.48')+F('.18')*d)**2
                    product = final = new[c]
                else:
                    baseline = RANGE2[c]
                    product = new['normal_linear']
                    final = new['normal_chord']
                assert final<=product<=old and final<=baseline
                assert float(lower)<=sqrt(final)+1e-12
                yield method,d,c,old,product,final,baseline,lower


def report():
    print('method d channel original product final benchmark probe better tie product_gain geometry_gain')
    for m,d,c,a,b,f,t,l in data():
        print(m,d,c,*(f'{sqrt(x):.14e}' for x in (a,b,f,t)),l,
              int(f<t),int(f==t),int(b<a),int(f<b))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
