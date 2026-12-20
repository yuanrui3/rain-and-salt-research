"""Invented field, threshold and report controls."""
from itertools import product
from fractions import Fraction as F
import numpy as np

from check_transmission import parse,table
from transmit import DEPTHS,GATES,MODES,HEADER,EPS,decision,contrasts,masks,evaluate


def run():
    f = np.zeros((2,2,16,4))
    f[0,0,3] = [3.,4.,0.,12.]
    assert contrasts(f)==(3.,1.25)
    assert contrasts(f[::-1])==contrasts(f[:,:,::-1])
    f[0,1] = f[0,0]
    assert contrasts(f)==(0.,0.)
    assert decision([0,0],[2*EPS,2*EPS])
    assert not decision([0,0],[EPS,2*EPS])
    assert not decision([EPS,0],[2*EPS,2*EPS])
    for seconds in (2,10):
        a,b = masks((F(0),F(3)),seconds)
        assert 0<a<1 and b==0
    raw = np.array([[.20,.34],[.18,.33]])
    for mode in MODES:
        x,y = evaluate(raw,raw,np.ones(2),mode)
        assert x==y and min(x)>EPS
        a,b = evaluate(raw,raw,np.zeros(2),mode)
        assert max(*a,*b)<=EPS
    for bad in (f[:1],f[...,:3],f+np.nan):
        try:
            contrasts(bad)
        except ValueError:
            continue
        raise AssertionError('accepted invalid geometry')
    records = [HEADER]
    for depth,gate,model in product(DEPTHS,GATES,MODES):
        weight = '0' if gate=='closed' else '1'
        scores = ('0 0 0 0 0 0 no' if gate=='closed' or depth=='control'
                  else '0 1 1 0 2 2 yes')
        records.append(' '.join([depth,gate,weight,weight,model,scores]))
    data = '\n'.join(records)
    assert len(list(table(parse(data))))==8
    for a,b in [('1 1 reference','0 1 reference'),('2 2 yes','2 1 yes'),
                ('yes','no'),('closed 0','closed 1'),('open 1','open 0')]:
        try:
            parse(data.replace(a,b,1))
        except AssertionError:
            continue
        raise AssertionError('missed altered table')
    print('PASS invented channel norms, tolerance, masks and five altered reports')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
