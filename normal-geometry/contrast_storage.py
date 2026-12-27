"""Signed contrast retention at fixed component ranges."""
import numpy as np
from score import observations
from panel_quant import panels, contrast
from native_depth import rms, gram


def quant(x,bits,limit):
    n = 2**(bits-1)-1
    y = np.rint(np.clip(x/limit,-1,1)*n)
    return y*(limit/n)


def difference(x):
    return x[:,0]-x[:,1]


def metrics(a,b,kind,bits,limit):
    basis = panels()['ring'] if kind=='ring' else np.eye(3)
    target = contrast(a)
    active = np.linalg.norm(target,axis=-1)>1e-12
    x = target @ basis.T
    coded = quant(x,bits,limit)
    decoded = coded @ np.linalg.inv(basis).T
    raw = difference(target)
    obs = difference(decoded)
    errors = np.array([rms(obs),rms(obs-raw)])/rms(raw)
    # Project endpoints first on the second reconstruction, use integer codes
    # and the quadratic form of the inverse without reconstructing the chord.
    y = contrast(b @ basis.T)
    n = 2**(bits-1)-1
    code = np.clip(np.rint(y*(n/limit)),-n,n).astype(np.int64)
    est = difference(code)*(limit/n)
    exact = difference(y)
    norm = gram if kind=='ring' else rms
    check = np.array([norm(est),norm(est-exact)])/norm(exact)
    np.testing.assert_allclose(check,errors,atol=1e-10,rtol=0)
    lost = (active & (coded==0).all(axis=-1)).sum()
    return (abs(x)>limit).sum(),lost/active.sum(),*errors


def main():
    fields = list(observations())
    print('kind limit bits arm frost clipped lost_fraction rms_ratio vector_error')
    for kind in ('direct','ring'):
        for limit in (2,1,1/32,1/64):
            passed,clean = [],[]
            for bits in range(8,19):
                results = []
                for arm,name,a,b in fields:
                    count,lost,ratio,err = metrics(a,b,kind,bits,limit)
                    print(kind,limit,bits,arm,name,count,f'{lost:.8f}',f'{ratio:.8f}',f'{err:.8f}')
                    results.append((count,err))
                if all(e<=.1 for c,e in results):
                    passed.append(bits)
                    if not any(c for c,e in results):
                        clean.append(bits)
            print('summary',kind,limit,'clean',*(clean or ['none']),'any',*(passed or ['none']))


if __name__=='__main__':
    main()
