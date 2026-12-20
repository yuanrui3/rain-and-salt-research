"""Trailing exposures on the frozen histories. Times are relative to closing."""
from pathlib import Path
import numpy as np
import finite
import study

WIDTHS = (0,90,120)
TOL = 1e-10


def integrate(duration,events,raw,packed):
    if not 0<=duration<=120:
        raise ValueError('invalid duration')
    if duration==0:
        return packed(0),raw(0)
    t = sorted({-duration,0.,*(v for v in events if -duration<v<0)})
    b = sum((r-l)*packed((l+r)/2) for l,r in zip(t,t[1:]))/duration
    nodes,weights = np.polynomial.legendre.leggauss(16)
    c = sum(w*raw((x-1)*duration/2) for x,w in zip(nodes,weights,strict=True))/2
    return b,c


def scores(b,c,g):
    if not b.shape==c.shape==g.shape==(64,) or not np.isfinite((b,c,g)).all():
        raise ValueError('expected three complete site and light fields')
    endpoint,camera,time = [study.rms(a) for a in (b-g,b-c,c-g)]
    cross = 2*np.mean((b-c)*(c-g))
    assert abs(endpoint**2-camera**2-time**2-cross)<=1e-14
    return endpoint,camera,time,cross


def decision(short,long):
    def sign(x):
        return 'higher' if x>TOL else 'lower' if x< -TOL else 'tie'
    a,b = (sign(long[i]-short[i]) for i in range(2))
    return a,b,'reversal' if {a,b}=={'higher','lower'} else 'no_reversal'


def measure():
    z = finite.starts()
    saved = z.copy()
    events = [t for t,_,_ in finite.transitions(z)]
    model = study.load_model()
    archived = [s.split() for s in Path(__file__).with_name('finite.txt').read_text().splitlines()]
    results = {}
    for mode in ('reference','neural'):
        def sample(t,byte=False):
            f = finite.read(z,t)
            return finite.drift(np.rint(255*f)/255 if byte else f,mode,model)
        g = sample(0)
        rows = {}
        for h in WIDTHS:
            b,c = integrate(h,events,sample,lambda t:sample(t,True))
            rows[h] = b,c,g,scores(b,c,g)
        [old] = [float(row[2]) for row in archived if row[:2]==[mode,'0']]
        assert abs(rows[0][-1][0]-old)<=TOL
        results[mode] = rows
    assert np.array_equal(z,saved)
    return results


def emit(results):
    print('material seconds endpoint camera temporal twice_product')
    for mode,rows in results.items():
        for h,(*_,values) in rows.items():
            print(mode,h,*(f'{x:.13e}' for x in values))
        print(mode,'120_vs_90',*decision(rows[90][-1],rows[120][-1]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from trailing_check import verify
    data = measure()
    verify(data)
    emit(data)
