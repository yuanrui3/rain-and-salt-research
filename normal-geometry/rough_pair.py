"""Roughness endpoint and order difference sweep on the registered normal sites."""
from itertools import product
from unittest.mock import patch
import numpy as np
from score import recover,stages,alt

WIDTHS = range(8,23)


def fields():
    capture = []
    original = alt.fields
    def observe(state,ref):
        result = original(state,ref)
        capture.append(result)
        return result
    with patch.object(alt,'fields',observe):
        inputs = recover()
    for (arm,(primary,secondary)),check in zip(inputs.items(),capture,strict=True):
        for name,i in [('byte',1),('continuous',0)]:
            assert np.array_equal(secondary[i],check[name+'_input'])
            a = stages.material(primary[i],primary[2])['rough']
            b = check[name+'_rough']
            assert a.shape==b.shape==(164,4,16)
            np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)
            yield arm,name,a,b


def decode(x,b,c,r):
    n = 2**b-1
    if r==0:
        assert b==c
        return np.rint(x*n)/n
    left,right = x[:,::2],x[:,1::2]
    d = left-right
    if abs(d).max()>r:
        raise OverflowError('difference')
    center = np.rint((left+right)*(.5*n))/n
    k = 2**(c-1)-1
    half = np.rint(d/r*k)/k*(.5*r)
    y = np.stack([center+half,center-half],axis=2).reshape(x.shape)
    if y.min()<0 or y.max()>1:
        raise OverflowError('endpoint')
    return y


def measure(x,y):
    def drift(z):
        return (z[:,0]-z[:,1])-(z[:,2]-z[:,3])
    exact = drift(x)
    e = np.linalg.norm(drift(y)-exact)
    ref = np.linalg.norm(exact)
    return abs(y-x).max(),e/ref if ref else (0 if not e else np.inf)


def main():
    data = list(fields())
    print('range b c bits worst_peak worst_relative status')
    for r in (0,1,.5,.25,.125):
        counts = dict(pass_gate=0,accuracy=0,difference=0,endpoint=0)
        valid = []
        for b,c in (product(WIDTHS,repeat=2) if r else zip(WIDTHS,WIDTHS)):
            try:
                a,d = np.max([measure(x,decode(x,b,c,r)) for _,_,x,_ in data],axis=0)
                status = 'pass_gate' if a<=1/1024 and d<=.1 else 'accuracy'
                if status=='pass_gate':
                    valid.append((b+c,b,c))
                print(r,b,c,b+c,f'{a:.12f}',f'{d:.12f}',status)
            except OverflowError as exc:
                status = str(exc)
                print(r,b,c,b+c,'- -',status)
            counts[status] += 1
        least = min(valid)[0] if valid else None
        print('summary',r,*counts.values(),least,*(f'{b}/{c}' for s,b,c in valid if s==least))


if __name__=='__main__':
    main()
