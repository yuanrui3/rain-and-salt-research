"""Endpoint byte depth and fidelity of the drift vector."""
import numpy as np
from panel_quant import panels
from phase_budget import nearest
from score import observations


def drift(a):
    return a[:,0]-a[:,1]-a[:,2]+a[:,3]


def rms(d):
    return np.sqrt((d*d).sum()/2624)


def gram(d):
    # (4/3)I - (2/9)11ᵀ
    return np.sqrt((4/3*(d*d).sum()-2/9*(d.sum(axis=-1)**2).sum())/2624)


def score(a,b,bits):
    ring = panels()['ring']
    def capture(field):
        x = field @ ring.T
        assert x.min()>0 and x.max()<=1
        if bits=='grid':
            return nearest(x*255,128)/255
        n = 2**bits-1
        return np.rint(x*n)/n
    y = drift(capture(a))
    pred = np.linalg.solve(ring,y.reshape(-1,3).T).T.reshape(y.shape)
    raw = drift(a)
    r = rms(raw)
    pair = np.array([rms(pred),rms(pred-raw)])/r
    z = drift(capture(b))
    p = drift(b @ ring.T)
    check = np.array([gram(z),gram(z-p)])/gram(p)
    np.testing.assert_allclose(pair,check,atol=1e-10,rtol=0)
    return pair,rms(pred)


def sign(g):
    return '+' if g>1e-12 else '-' if g< -1e-12 else '='


def main():
    fields = list(observations())
    def gaps(d):
        return [d['both',kind]-d['main',kind] for kind in ('byte','continuous')]
    baseline = gaps({(arm,name):rms(drift(a)) for arm,name,a,b in fields})
    print('order',*(arm+'-'+name for arm,name,a,b in fields))
    print('true gaps byte continuous',*(f'{v:.11f}' for v in baseline))
    print('bits (ratio vector_error)x4 gap_byte gap_continuous signs rms_pass vector_pass')
    for bits in [*range(8,17),'grid']:
        results = {(arm,name):score(a,b,bits) for arm,name,a,b in fields}
        errors = np.stack([v[0] for v in results.values()])
        diff = gaps({k:v[1] for k,v in results.items()})
        print(bits,*(f'{x:.6f}' for x in errors.flat),*(f'{x:.11f}' for x in diff),
              ''.join(sign(v) for v in diff),abs(errors[:,0]-1).max()<=.1,errors[:,1].max()<=.1)


if __name__=='__main__':
    main()
